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

GATE = yaml.safe_load((ROOT / ".github/workflows/release-site.yml").read_text(encoding="utf-8"))["jobs"]["gate"]["steps"][0]["run"]
BASH = os.environ.get("BASH_EXE") or shutil.which("bash")
FAKE_GH = """#!/usr/bin/env bash
case "$2" in
  */commits/main) echo "$FAKE_HEAD";;
  */deployment-branch-policies) [ "$FAKE_BRANCHES" != fail ] || exit 1; echo "$FAKE_BRANCHES";;
  */environments/github-pages) [ "$FAKE_RULES" != fail ] || exit 1; echo "$FAKE_RULES";;
  *) exit 9;;
esac
"""
RULES = {"can_admins_bypass": False, "deployment_branch_policy": {"protected_branches": False, "custom_branch_policies": True},
         "protection_rules": [{"type": "branch_policy"},
                              {"type": "required_reviewers", "prevent_self_review": True, "reviewers": [{"type": "User"}]}]}


def gate(rules=RULES, **changes) -> tuple[bool, str]:
    env = {"COMMIT": "a" * 40, "GITHUB_SHA": "a" * 40, "FAKE_HEAD": "a" * 40, "CONFIRM": "publish", "GITHUB_REF": "refs/heads/main",
           "GITHUB_RUN_ATTEMPT": "1", "GITHUB_REPOSITORY": "o/r", "FAKE_BRANCHES": "main",
           "FAKE_RULES": rules if isinstance(rules, str) else json.dumps(rules), **changes}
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

    def test_everything_else_is_stopped(self):
        reviewer = {"type": "required_reviewers", "prevent_self_review": True, "reviewers": [{"type": "User"}]}
        cases = {
            "repeated run": (dict(GITHUB_RUN_ATTEMPT="2"), "cannot be repeated"),
            "other branch": (dict(GITHUB_REF="refs/heads/draft"), "from main only"),
            "other commit": (dict(COMMIT="b" * 40), "not the head"),
            "main moved on": (dict(FAKE_HEAD="b" * 40), "moved on"),
            "no confirmation": (dict(CONFIRM=""), "confirmation"),
            "settings unreadable": (dict(rules="fail"), "cannot be read"),
            "no reviewer": (dict(rules=changed(protection_rules=[])), "no required reviewer"),
            "empty reviewer list": (dict(rules=changed(protection_rules=[{**reviewer, "reviewers": []}])), "no required reviewer"),
            "self-review": (dict(rules=changed(protection_rules=[{**reviewer, "prevent_self_review": False}])), "could approve it"),
            "admin bypass": (dict(rules=changed(can_admins_bypass=True)), "bypass"),
            "every branch": (dict(rules=changed(deployment_branch_policy=None)), "selected branches"),
            "extra branch": (dict(FAKE_BRANCHES="main,draft"), "main only"),
            "branch rule unreadable": (dict(FAKE_BRANCHES="fail"), "cannot be read"),
        }
        for name, (change, message) in cases.items():
            with self.subTest(name):
                passed, output = gate(**change)
                self.assertFalse(passed, name)
                self.assertIn(message, output)


class Approvals(unittest.TestCase):
    present = {"specs/a": "1" * 40}
    entry = {"item": "specs/a", "id": "1" * 40, "by": "N", "date": "2027-01-31", "reference": "r"}

    def test_exact_content_only(self):
        check = check_approvals.problems
        self.assertEqual(check(self.present, [self.entry]), [])
        self.assertIn("not approved", check(self.present, [])[0])
        self.assertIn("changed since", check({"specs/a": "2" * 40}, [self.entry])[0])
        self.assertIn("without by", check(self.present, [{**self.entry, "by": ""}])[0])
        self.assertIn("more than one", check(self.present, [self.entry, self.entry])[0])

    def test_every_document_is_listed(self):
        self.assertEqual(len(check_approvals.items()), 15)


if __name__ == "__main__":
    unittest.main()
