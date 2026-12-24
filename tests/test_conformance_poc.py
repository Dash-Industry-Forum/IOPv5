"""Tests of the Part 12 proof of concept (tools/conformance): statement registry and on-demand checks."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "conformance"))

import check_ondemand_segments as chk  # noqa: E402
import make_test_vectors as mk  # noqa: E402

AGREEMENT = ("agreed-published", "agreed-cr", "proposed", "plausibility")
FIELDS = {"title", "requirements", "id_status", "agreement", "decision", "basis", "severity", "part12_row"}


class Registry(unittest.TestCase):
    def test_entries_complete(self):
        for sid, st in chk.load_statements().items():
            with self.subTest(sid):
                self.assertRegex(sid, r"^P12-\d+-(SEG|XV|MPD)-\d\d$")
                self.assertEqual(FIELDS, set(st) & FIELDS, "missing fields")
                self.assertTrue(st["agreement"] in AGREEMENT or st["agreement"].startswith("provisional/"))
                self.assertIn(st["severity"], ("error", "warning"))
                for rid in st["requirements"]:
                    self.assertRegex(rid, r"^P\d+-R\d{3}$")

    def test_every_statement_has_a_negative_vector(self):
        covered = set().union(*mk.EXPECTED.values())
        missing = set(chk.load_statements()) - covered - {"P12-3-XV-02"}  # plausibility only
        self.assertFalse(missing, f"statements without a negative vector: {sorted(missing)}")


class Vectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.paths = mk.write_all(Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_expected_outcomes(self):
        for name, mpd in self.paths.items():
            with self.subTest(name):
                report = chk.run(mpd)
                not_passing = {r["statement"] for r in report.results if r["outcome"] not in ("pass",)}
                self.assertEqual(mk.EXPECTED[name], not_passing)

    def test_unagreed_statements_never_report_errors(self):
        for mpd in self.paths.values():
            for r in chk.run(mpd).results:
                if r["agreement"] != "agreed-published":
                    self.assertNotEqual("fail", r["outcome"], r)

    def test_cli_exit_codes_and_json(self):
        out = Path(self.tmp.name) / "report.json"
        self.assertEqual(0, chk.main([str(self.paths["two-sidx"]), "--json", str(out)]))
        self.assertEqual(1, chk.main([str(self.paths["two-sidx"]), "--fail-on", "draft"]))
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual("iopv5-part12-poc", data["tool"])
        self.assertTrue(all("agreement" in r and "requirements" in r for r in data["results"]))


if __name__ == "__main__":
    unittest.main()
