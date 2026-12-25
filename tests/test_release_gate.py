"""Run the gate of release-site.yml with good and bad settings. Needs bash and jq.

    python tests/test_release_gate.py

GitHub is replaced by a small script, so nothing is sent and nothing can be published.
"""
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import check_approvals  # noqa: E402
import release_dry_run  # noqa: E402
import restore_site  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
import test_workflows  # noqa: E402

WORKFLOW = yaml.safe_load((ROOT / ".github/workflows/release-site.yml").read_text(encoding="utf-8"))
GATE = WORKFLOW["jobs"]["gate"]["steps"][0]["run"]
BUILD_STEPS = WORKFLOW["jobs"]["build"]["steps"]
TAKE = next(s for s in BUILD_STEPS if s.get("name", "").startswith("Take the site as deployed now"))
BASH = os.environ.get("BASH_EXE") or shutil.which("bash")
FAKE_GH = """#!/usr/bin/env bash
case "$2" in
  graphql) [ "$FAKE_GQL" != fail ] || exit 1; echo "$FAKE_GQL";;
  */commits/main) echo "$FAKE_HEAD";;
  */deployment-branch-policies) [ "$FAKE_BRANCHES" != fail ] || exit 1; echo "$FAKE_BRANCHES";;
  */environments/github-pages) [ "$FAKE_RULES" != fail ] || exit 1
    [ "$FAKE_RULES" != 404 ] || { echo "gh: Not Found (HTTP 404)" >&2; exit 1; }; echo "$FAKE_RULES";;
  *) exit 9;;
esac
"""
RULES = {"can_admins_bypass": False, "deployment_branch_policy": {"protected_branches": False, "custom_branch_policies": True},
         "protection_rules": [{"type": "branch_policy"},
                              {"type": "required_reviewers", "prevent_self_review": True, "reviewers": [{"type": "User"}]}]}
# What GraphQL returns when the REST API hides the environment: the protection rules only.
GQL = [{"type": "BRANCH_POLICY", "preventSelfReview": False, "reviewers": {"totalCount": 0}},
       {"type": "REQUIRED_REVIEWERS", "preventSelfReview": True, "reviewers": {"totalCount": 1}}]


def gate(rules=RULES, **changes) -> tuple[bool, str]:
    env = {"COMMIT": "a" * 40, "GITHUB_SHA": "a" * 40, "FAKE_HEAD": "a" * 40, "CONFIRM": "publish", "GITHUB_REF": "refs/heads/main",
           "GITHUB_RUN_ATTEMPT": "1", "GITHUB_REPOSITORY": "o/r", "FAKE_BRANCHES": "main",
           "FAKE_RULES": rules if isinstance(rules, str) else json.dumps(rules), "FAKE_GQL": "fail", **changes}
    with tempfile.TemporaryDirectory() as folder:
        fake = Path(folder, "gh")
        fake.write_text(FAKE_GH, encoding="utf-8", newline="\n")
        fake.chmod(0o755)
        script = f'export PATH="$(cd "$FAKE_DIR" && pwd):$PATH"\n{GATE}'
        res = subprocess.run([BASH, "-c", script], env={**os.environ, **env, "FAKE_DIR": folder}, capture_output=True, text=True, timeout=60)
    return res.returncode == 0, res.stdout + res.stderr


def changed(**top):
    return {**copy.deepcopy(RULES), **top}


@unittest.skipUnless(os.environ.get("CI") or (BASH and shutil.which("jq")), "needs bash and jq")
class Gate(unittest.TestCase):
    def test_correct_release_passes(self):
        self.assertEqual(gate(), (True, ""))

    def test_restore_with_a_listed_name_passes(self):
        self.assertEqual(gate(RESTORE="site-2026-08-13"), (True, ""))

    def test_rules_from_graphql_pass_with_a_warning(self):
        passed, output = gate(rules="404", FAKE_GQL=json.dumps(GQL))
        self.assertTrue(passed, output)
        self.assertIn("Confirm them on the settings page", output)

    def test_everything_else_is_stopped(self):
        reviewer = {"type": "required_reviewers", "prevent_self_review": True, "reviewers": [{"type": "User"}]}
        cases = {
            "repeated run": (dict(GITHUB_RUN_ATTEMPT="2"), "cannot be repeated"),
            "other branch": (dict(GITHUB_REF="refs/heads/draft"), "from main only"),
            "other commit": (dict(COMMIT="b" * 40), "not the head"),
            "main moved on": (dict(FAKE_HEAD="b" * 40), "moved on"),
            "no confirmation": (dict(CONFIRM=""), "confirmation"),
            "settings unreadable": (dict(rules="fail"), "cannot be read"),
            "REST error other than 404": (dict(rules="fail", FAKE_GQL=json.dumps(GQL)), "cannot be read"),
            "no reviewer": (dict(rules=changed(protection_rules=[])), "no required reviewer"),
            "empty reviewer list": (dict(rules=changed(protection_rules=[{**reviewer, "reviewers": []}])), "no required reviewer"),
            "self-review": (dict(rules=changed(protection_rules=[{**reviewer, "prevent_self_review": False}])), "could approve it"),
            "admin bypass": (dict(rules=changed(can_admins_bypass=True)), "bypass"),
            "every branch": (dict(rules=changed(deployment_branch_policy=None)), "selected branches"),
            "extra branch": (dict(FAKE_BRANCHES="main,draft"), "main only"),
            "branch rule unreadable": (dict(FAKE_BRANCHES="fail"), "cannot be read"),
            "GraphQL: no reviewer": (dict(rules="404", FAKE_GQL=json.dumps(GQL[:1])), "no required reviewer"),
            "GraphQL: reviewer list empty": (dict(rules="404", FAKE_GQL=json.dumps(
                [GQL[0], {**GQL[1], "reviewers": {"totalCount": 0}}])), "no required reviewer"),
            "GraphQL: self-review": (dict(rules="404", FAKE_GQL=json.dumps([GQL[0], {**GQL[1], "preventSelfReview": False}])), "could approve it"),
            "GraphQL: every branch": (dict(rules="404", FAKE_GQL=json.dumps(GQL[1:])), "selected branches"),
            "GraphQL: no environment": (dict(rules="404", FAKE_GQL=""), "cannot be read"),
            "restore: odd name": (dict(RESTORE="../site"), "Not the name of an earlier site"),
        }
        for name, (change, message) in cases.items():
            with self.subTest(name):
                passed, output = gate(**change)
                self.assertFalse(passed, name)
                self.assertIn(message, output)


class Approvals(unittest.TestCase):
    present = {"specs/a": "1" * 40}
    entry = {"item": "specs/a", "id": "1" * 40, "by": "N", "date": "2027-01-31", "reference": "r"}

    shared = {s: "9" * 40 for s in check_approvals.SHARED}
    present = {"specs/a": "1" * 40, "specs/b": "2" * 40, **shared}
    ok = [{"item": s, "id": "9" * 40, "by": "N", "date": "2027-01-31", "reference": "r"} for s in check_approvals.SHARED]
    entry = {"item": "specs/a", "id": "1" * 40, "by": "N", "date": "2027-01-31", "reference": "r"}

    def test_each_document_on_its_own(self):
        decide = check_approvals.decide
        self.assertEqual(decide(self.present, [*self.ok, self.entry]), (["specs/a"], []))     # b is left out
        both = [*self.ok, self.entry, {**self.entry, "item": "specs/b", "id": "2" * 40}]
        self.assertEqual(decide(self.present, both), (["specs/a", "specs/b"], []))

    def test_what_stops_a_release(self):
        check = check_approvals.problems
        self.assertIn("every release needs it", check(self.present, [self.entry])[0])
        self.assertIn("changed since", check({**self.present, "specs/a": "3" * 40}, [*self.ok, self.entry])[0])
        self.assertIn("changed since", check({**self.present, "specs/_boilerplate": "3" * 40}, [*self.ok, self.entry])[0])
        self.assertIn("without by", check(self.present, [*self.ok, {**self.entry, "by": ""}])[0])
        self.assertIn("more than one", check(self.present, [*self.ok, self.entry, self.entry])[0])
        self.assertIn("not a document", check(self.present, [*self.ok, {**self.entry, "item": "specs/x"}])[0])

    def test_pdf_only_release(self):
        # D3: with no document approved, the release carries the published PDFs only. The shared items
        # (parts.yaml holds the PDFs and their checksums) still need their approvals.
        self.assertEqual(check_approvals.decide(self.present, self.ok), ([], []))
        self.assertIn("every release needs it", check_approvals.problems(self.present, self.ok[:1])[0])

    def test_every_document_is_listed(self):
        self.assertEqual(len(check_approvals.items()), 15)


# Stands in for "gh release download NAME --repo R --pattern FILE --dir DIR": copies FILE from
# the folder FAKE_RELEASES/NAME/, as if it were the asset of the GitHub release NAME.
FAKE_RELEASE_GH = """#!/usr/bin/env bash
[ "$1 $2" = "release download" ] || exit 9
name=$3; shift 3
while [ $# -gt 0 ]; do case "$1" in --pattern) file=$2; shift 2;; --dir) dir=$2; shift 2;; *) shift;; esac; done
[ -f "$FAKE_RELEASES/$name/$file" ] || { echo "release not found" >&2; exit 1; }
mkdir -p "$dir" && cp "$FAKE_RELEASES/$name/$file" "$dir/"
"""
SITE = {"index.html": b"<p>home", "part-7/5.1.0/index.html": b"<p>5.1.0", "part-7/5.1.0/a.pdf": b"%PDF"}


def sums(files: dict) -> str:
    return "".join(f"{hashlib.sha256(d).hexdigest()}  ./{n}\n" for n, d in sorted(files.items()))


def tar(path: Path, files: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(path, "w:gz") as t:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))


class LatestRollbackPoint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old, restore_site.LISTS = restore_site.LISTS, Path(self.tmp.name)

    def tearDown(self):
        restore_site.LISTS = self.old
        self.tmp.cleanup()

    def lists(self, *names):
        for n in names:
            (restore_site.LISTS / f"{n}.sha256").write_text(sums(SITE), encoding="utf-8")

    def test_first_release_has_none(self):
        self.lists(restore_site.RECOVERY)
        self.assertIsNone(restore_site.latest())     # the recovery archive is never the site a release builds on

    def test_newest_approved_point(self):
        self.lists(restore_site.RECOVERY, "site-2027-03-01", "site-2027-11-30", "site-2027-04-15")
        (restore_site.LISTS / "site-2099-1-1.sha256").write_text("", encoding="utf-8")   # not a name of a rollback point
        self.assertEqual(restore_site.latest(), "site-2027-11-30")


@unittest.skipUnless(os.environ.get("CI") or BASH, "needs bash")
class TakeTheDeployedSite(unittest.TestCase):
    """The step of release-site.yml that takes the site as deployed now, run with a made-up repository."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.repo = self.dir / "repo"
        (self.repo / "publication" / "tools").mkdir(parents=True)
        (self.repo / "publication" / "rollback").mkdir()
        for tool in ("restore_site.py", "check_deployed.py", "template.py"):
            shutil.copy2(ROOT / "publication" / "tools" / tool, self.repo / "publication" / "tools")
        shutil.copy2(ROOT / "publication" / "parts.yaml", self.repo / "publication")
        (self.repo / "publication" / "rollback" / f"{restore_site.RECOVERY}.sha256").write_text(sums({"index.html": b"old"}), encoding="utf-8")
        self.deployed = self.dir / "deployed"                      # stands in for https://dashif.org/IOPv5/
        self.deploy({"index.html": b"old"})                        # the preview of August 2026, without a manifest
        tar(self.dir / "releases" / restore_site.RECOVERY / f"{restore_site.RECOVERY}.tar.gz", {"index.html": b"old"})
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        for name, text in {"gh": FAKE_RELEASE_GH, "python": f'#!/usr/bin/env bash\nexec "{Path(sys.executable).as_posix()}" "$@"\n'}.items():
            (self.bin / name).write_text(text, encoding="utf-8", newline="\n")
            (self.bin / name).chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def deploy(self, files: dict, manifest: dict | None = None) -> None:
        """The site as deployed now; manifest: the files its site-manifest.sha256 lists, as a release deploys it."""
        shutil.rmtree(self.deployed, ignore_errors=True)
        for name, data in files.items():
            (self.deployed / name).parent.mkdir(parents=True, exist_ok=True)
            (self.deployed / name).write_bytes(data)
        if manifest is not None:
            (self.deployed / restore_site.MANIFEST).write_text(sums(manifest), encoding="utf-8", newline="\n")

    def point(self, name: str, listed: dict, archived: dict | None = None) -> None:
        (self.repo / "publication" / "rollback" / f"{name}.sha256").write_text(sums(listed), encoding="utf-8")
        if archived is not None:
            tar(self.dir / "releases" / name / f"{name}.tar.gz", archived)

    def run_step(self) -> tuple[bool, str]:
        summary = self.dir / "summary.md"
        script = f'export PATH="$(cd "$FAKE_BIN" && pwd):$PATH"\n{TAKE["run"]}'
        env = {**os.environ, "FAKE_BIN": str(self.bin), "FAKE_RELEASES": str(self.dir / "releases"),
               "GITHUB_REPOSITORY": "o/r", "GITHUB_STEP_SUMMARY": str(summary), "GH_TOKEN": "x",
               "DEPLOYED_SITE": str(self.deployed)}
        res = subprocess.run([BASH, "-c", script], cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        return res.returncode == 0, res.stdout + res.stderr + (summary.read_text(encoding="utf-8") if summary.exists() else "")

    def taken(self) -> dict:
        folder = self.repo / "previous"
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()} if folder.exists() else {}

    def test_runs_only_for_a_release(self):
        self.assertEqual(TAKE["if"], "inputs.restore == ''")

    def test_first_release_takes_nothing(self):
        passed, output = self.run_step()
        self.assertTrue(passed, output)
        self.assertIn("first release", output)
        self.assertEqual(self.taken(), {})         # not the recovery archive

    def test_latest_point_is_taken_and_checked(self):
        self.point("site-2027-01-15", {"index.html": b"r1"}, {"index.html": b"r1"})
        self.point("site-2027-03-01", SITE, SITE)
        self.deploy(SITE, SITE)
        passed, output = self.run_step()
        self.assertTrue(passed, output)
        self.assertIn("site-2027-03-01, 3 files, every checksum matches", output)
        self.assertEqual(self.taken(), SITE)

    def test_stale_or_wrong_rollback_point_is_refused(self):
        """WP5: a release must not build on a rollback point that is not the site deployed now."""
        r1 = {"index.html": b"r1", "part-7/5.1.0/index.html": b"5.1.0"}
        r2 = {**r1, "index.html": b"r2", "part-7/5.1.1/index.html": b"5.1.1"}
        cases = {
            # The rollback point of the last release (r2) was never added: the newest list is r1.
            "point of the last release missing": (["r1"], r2, r2, "missing or stale"),
            # A release was made, but the deployed site carries no manifest.
            "no manifest after a release": (["r1"], r1, None, f"has no {restore_site.MANIFEST}"),
            # The site was rolled back to r1 after r2.
            "site rolled back": (["r1", "r2"], r1, r1, "the site was rolled back"),
            # The site was put back to the recovery archive after a release.
            "recovery archive after a release": (["r1"], {"index.html": b"old"}, {"index.html": b"old"}, "recovery archive"),
            # The manifest is right, but a file of the deployed site is not.
            "deployed file differs": (["r1"], {**r1, "part-7/5.1.0/index.html": b"other"}, r1, "differs on the deployed site: part-7/5.1.0/index.html"),
            "deployed file missing": (["r1"], {"index.html": b"r1"}, r1, "missing on the deployed site: part-7/5.1.0/index.html"),
            # A version folder on the site that the rollback point does not hold.
            "version folder not in the point": (["r1"], {**r1, "part-7/5.0.0/index.html": b"5.0.0"}, r1,
                                                "version folder part-7/5.0.0/ is on the deployed site"),
            # Before the first release, the deployed home page must be the one of the recovery archive.
            "unknown site before the first release": ([], {"index.html": b"something else"}, None, "the deployed site is unknown"),
        }
        names = {"r1": ("site-2027-01-15", r1), "r2": ("site-2027-03-01", r2)}
        for case, (lists, deployed, manifest, message) in cases.items():
            with self.subTest(case):
                for old in (self.repo / "publication" / "rollback").glob("site-2027-*.sha256"):
                    old.unlink()
                shutil.rmtree(self.repo / "previous", ignore_errors=True)
                for key in lists:
                    self.point(names[key][0], names[key][1], names[key][1])
                self.deploy(deployed, manifest)
                passed, output = self.run_step()
                self.assertFalse(passed, case)
                self.assertIn(message, output)
                self.assertIn("Nothing is published", output)
                self.assertEqual(self.taken(), {})

    def test_unreadable_deployed_site_is_refused(self):
        shutil.rmtree(self.deployed)
        passed, output = self.run_step()
        self.assertFalse(passed)
        self.assertIn("cannot be read", output)

    def test_changed_file_is_refused(self):
        self.point("site-2027-03-01", SITE, {**SITE, "part-7/5.1.0/a.pdf": b"%PDF changed"})
        self.deploy(SITE, SITE)
        passed, output = self.run_step()
        self.assertFalse(passed)
        self.assertIn("changed: part-7/5.1.0/a.pdf", output)
        self.assertEqual(self.taken(), {})

    def test_missing_or_extra_file_is_refused(self):
        for archived, message in [({"index.html": SITE["index.html"]}, "missing: part-7/5.1.0/a.pdf"),
                                  ({**SITE, "part-7/5.1.0/x.html": b"x"}, "not in the list: part-7/5.1.0/x.html")]:
            with self.subTest(message):
                shutil.rmtree(self.repo / "previous", ignore_errors=True)
                self.point("site-2027-03-01", SITE, archived)
                self.deploy(SITE, SITE)
                passed, output = self.run_step()
                self.assertFalse(passed)
                self.assertIn(message, output)
                self.assertEqual(self.taken(), {})

    def test_missing_archive_stops_the_release(self):
        self.point("site-2027-03-01", SITE)                 # listed, but no GitHub release with the archive
        self.deploy(SITE, SITE)
        passed, output = self.run_step()
        self.assertFalse(passed)
        self.assertIn("release not found", output)


class WorkflowCarriesOverVersions(unittest.TestCase):
    """tests/test_workflows.py finds a release-site.yml that would not protect the version folders."""

    def problems(self, change) -> list[str]:
        steps = copy.deepcopy(BUILD_STEPS)
        change(steps)
        return test_workflows.previous_problems(steps)

    def test_present_workflow_passes(self):
        self.assertEqual(test_workflows.previous_problems(BUILD_STEPS), [])

    def test_broken_variants_are_found(self):
        take = next(i for i, s in enumerate(BUILD_STEPS) if s is TAKE)
        build = next(i for i, s in enumerate(BUILD_STEPS) if "assemble_site.py" in s.get("run", ""))

        def edit(i, old, new):
            return lambda steps: steps[i].__setitem__("run", steps[i]["run"].replace(old, new))
        cases = {
            "no step": (lambda steps: steps.pop(take), "not taken"),
            "not checked": (edit(take, 'restore_site.py "previous-archive/$name.tar.gz" "$name" previous',
                                 'tar -xzf "previous-archive/$name.tar.gz" -C previous'), "not checked against its list"),
            "only on restore": (lambda steps: steps[take].__setitem__("if", "inputs.restore != ''"), "for every release"),
            "after the assembly": (lambda steps: steps.insert(build + 1, steps.pop(take)), "after the assembly"),
            "no --previous": (edit(build, ' "${previous[@]}"', ""), "(--previous)"),
            "no guard": (edit(build, "[ -d previous ] ||", "true ||"), "was not taken"),
        }
        for name, (change, message) in cases.items():
            with self.subTest(name):
                found = self.problems(change)
                self.assertTrue(any(message in p for p in found), (name, found))


class DryRunHomePage(unittest.TestCase):
    """R-07: the rehearsal compares the row of each unreleased draft, not a status string anywhere on the page."""
    p3 = {"folder": "part03-on-demand", "number": 3, "status": "Working Draft", "version": "0.4"}
    p13 = {"folder": "part13-feature-inventory", "status": "Working Draft", "version": "0.4"}

    @staticmethod
    def home(p3_row: str) -> str:
        return ("<table><tbody>"
                f"<tr id=part-3><td class=no>3<th scope=row>On-Demand{p3_row}<td data-l=Changed><td data-l=Published>None yet"
                '<tr id=part13-feature-inventory><td class=no><th scope=row><a href="part13-feature-inventory.html">Feature Inventory</a>'
                '<td data-l=State><span class="pill draft">Working Draft 0.4</span><td data-l=Changed>25 December 2026</table>')

    def check(self, p3_row: str) -> list[str]:
        return release_dry_run.home_problems(self.home(p3_row), [self.p3, self.p13], ["part13-feature-inventory"])

    def test_same_status_string_of_a_released_document_passes(self):
        self.assertEqual(self.check('<td data-l=State><span class="pill draft">Working Draft</span>'), [])

    def test_version_of_the_unreleased_draft_is_found(self):
        found = self.check('<td data-l=State><span class="pill draft">Working Draft 0.4</span>')
        self.assertEqual(len(found), 1)
        self.assertIn("'Working Draft 0.4' of the unreleased part03-on-demand", found[0])

    def test_link_to_the_unreleased_draft_is_found(self):
        found = self.check('<td data-l=State><a href="part03-on-demand.html">x</a>')
        self.assertEqual(found, ["the home page links to the unreleased part03-on-demand"])

    def test_missing_row_is_found(self):
        home = self.home("").replace("<tr id=part-3>", "<tr>")
        found = release_dry_run.home_problems(home, [self.p3, self.p13], ["part13-feature-inventory"])
        self.assertEqual(found, ["the home page has no row for the unreleased part03-on-demand"])


if __name__ == "__main__":
    unittest.main()
