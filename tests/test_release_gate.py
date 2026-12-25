"""Run the gate of release-site.yml with good and bad settings. Needs bash and jq.

    python tests/test_release_gate.py

GitHub is replaced by a small script, so nothing is sent and nothing can be published.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import check_approvals  # noqa: E402
import release_dry_run  # noqa: E402

GATE = yaml.safe_load((ROOT / ".github/workflows/release-site.yml").read_text(encoding="utf-8"))["jobs"]["gate"]["steps"][0]["run"]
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
        self.assertIn("nothing to release", check(self.present, self.ok)[0])
        self.assertIn("every release needs it", check(self.present, [self.entry])[0])
        self.assertIn("changed since", check({**self.present, "specs/a": "3" * 40}, [*self.ok, self.entry])[0])
        self.assertIn("changed since", check({**self.present, "specs/_boilerplate": "3" * 40}, [*self.ok, self.entry])[0])
        self.assertIn("without by", check(self.present, [*self.ok, {**self.entry, "by": ""}])[0])
        self.assertIn("more than one", check(self.present, [*self.ok, self.entry, self.entry])[0])
        self.assertIn("not a document", check(self.present, [*self.ok, {**self.entry, "item": "specs/x"}])[0])

    def test_every_document_is_listed(self):
        self.assertEqual(len(check_approvals.items()), 15)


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
