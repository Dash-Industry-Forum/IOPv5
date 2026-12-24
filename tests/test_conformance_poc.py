"""Tests of Part 12: statement catalogue (tools/conformance/part12_catalogue.py) and the proof of
concept (tools/conformance): statement registry, on-demand Segment checks, result vocabulary."""
from __future__ import annotations

import copy
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "conformance"))

import check_ondemand_segments as chk  # noqa: E402
import make_test_vectors as mk  # noqa: E402
import map_findings as mf  # noqa: E402
import part12_catalogue as pc  # noqa: E402
import part12_outcomes as po  # noqa: E402

FIELDS = {"title", "requirements", "basis", "part12_row", "class", "direction", "severity", "state", "rev",
          "refers_to"}


class Registry(unittest.TestCase):
    def test_entries_complete(self):
        for sid, st in chk.load_statements().items():
            with self.subTest(sid):
                self.assertRegex(sid, r"^P12-\d+-(SEG|XV|MPD)-\d\d$")
                self.assertEqual(FIELDS, set(st) & FIELDS, "missing fields")
                self.assertIn(st["class"], pc.CLASSES)
                self.assertIn(st["severity"], pc.SEVERITIES)
                self.assertIn(st["state"], ("active", "retired"))
                for rid in st["requirements"]:
                    self.assertRegex(rid, r"^P\d+-R\d{3}$")
                if not st["requirements"]:
                    self.assertEqual("experimental", st["class"], "no requirement: experimental only")

    def test_every_active_statement_has_a_negative_vector(self):
        covered = {s for e in mk.EXPECTED.values() for s, o in e.items() if o in ("fail", "warn", "observation")}
        active = {s for s, st in chk.load_statements().items() if st["state"] == "active"}
        missing = active - covered - {"P12-3-XV-02"}  # plausibility only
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
                not_passing = {r["statement"]: r["outcome"] for r in report.results if r["outcome"] != "pass"}
                self.assertEqual(mk.EXPECTED[name], not_passing)

    def test_outcome_follows_class_and_severity(self):
        for mpd in self.paths.values():
            for r in chk.run(mpd).results:
                self.assertIn(r["outcome"], chk.OUTCOMES)
                if r["outcome"] in ("not-applicable", "not-run", "inconclusive"):
                    continue
                if r["class"] == "experimental":
                    self.assertIn(r["outcome"], ("pass", "observation"), r)
                elif r["outcome"] != "pass":
                    self.assertEqual({"error": "fail", "warning": "warn"}.get(r["severity"], "observation"),
                                     r["outcome"], r)

    def test_experimental_never_fails(self):
        st = {"class": "experimental", "severity": "error"}
        self.assertEqual("observation", chk.outcome_of(st, False))
        self.assertEqual("observation", chk.outcome_of({"class": "agreed", "severity": "permission"}, False))
        self.assertEqual("warn", chk.outcome_of({"class": "editor-resolved", "severity": "warning"}, False))

    def test_retired_statements_are_not_run(self):
        stm = chk.load_statements()
        stm["P12-3-SEG-10"]["state"] = "retired"
        report = chk.Report(stm, Path("x.mpd"))
        report.add("P12-3-SEG-10", False, "here", "message")
        report.add("P12-3-SEG-11", True, "here", "message")
        self.assertEqual(["P12-3-SEG-11"], [r["statement"] for r in report.results])

    def test_cli_exit_codes_and_json(self):
        out = Path(self.tmp.name) / "report.json"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(1, chk.main([str(self.paths["two-sidx"]), "--json", str(out)]))  # P2-R192 fails
            # P2-R193 (should) gives warn, P3-R031 (shall, on-demand profile) gives fail
            self.assertEqual(1, chk.main([str(self.paths["hierarchical-reference"])]))
            outcomes = {r["statement"]: r["outcome"] for r in chk.run(self.paths["hierarchical-reference"]).results
                        if r["outcome"] != "pass"}
            self.assertEqual({"P12-2-SEG-06": "warn", "P12-3-SEG-10": "fail"}, outcomes)
            self.assertEqual(1, chk.main([str(self.paths["references-short"])]))  # P3-R019 (agreed) fails
            self.assertEqual(0, chk.main([str(self.paths["valid"]), "--fail-on", "all"]))
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual("iopv5-part12-poc", data["tool"])
        # R12-09: catalogue revision, input hash, editions, per-class summary, editor-resolved failures, verdict
        self.assertTrue({"part12_revision", "catalogue_sha256", "input", "editions", "summary_by_class",
                         "editor_resolved_failures", "verdict", "not_covered_by_verdict"} <= set(data))
        self.assertRegex(data["input"]["sha256"], "^[0-9a-f]{64}$")
        self.assertEqual("does not conform", data["verdict"])
        self.assertTrue(all({"class", "rev", "requirements", "refers_to", "outcome"} <= set(r) for r in data["results"]))

    def test_profile_gating_and_incomplete_verdict(self):
        """R12-07: Part 3 statements only for on-demand-profile content; R12-08/R12-10: not-run gives 'incomplete'."""
        rep = chk.run(self.paths["cmaf-profile-reference-id-differs"]).as_dict()
        self.assertEqual("conforms", rep["verdict"])
        self.assertTrue(all(r["outcome"] == "not-applicable" for r in rep["results"] if r["statement"].startswith("P12-3-")))
        with redirect_stdout(io.StringIO()):
            self.assertEqual(0, chk.main([str(self.paths["cmaf-profile-reference-id-differs"])]))
        rep = chk.run(self.paths["segment-missing"]).as_dict()
        self.assertEqual("incomplete", rep["verdict"])
        self.assertTrue(rep["not_covered_by_verdict"])
        rep = chk.run(self.paths["sidx-truncated"]).as_dict()
        self.assertEqual(set(chk.SEGMENT_STATEMENTS), {r["statement"] for r in rep["results"]})


class Catalogue(unittest.TestCase):
    """The catalogue is in sync with the inventories, the generated files are current (CI-style check)."""

    @classmethod
    def setUpClass(cls):
        cls.rows = pc.read_csv(pc.CATALOGUE)
        cls.req = pc.load_requirements()

    def test_check_passes(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = pc.main(["check"])
        self.assertEqual(0, rc, buf.getvalue())

    def test_retired_requirements_have_retired_statements(self):
        for r in self.rows:
            if r["requirement_id"] and self.req[r["requirement_id"]].get("status") == "retired":
                self.assertEqual("retired", r["statement_state"], r["proposed_statement_id"])

    def test_every_active_requirement_has_a_statement(self):
        have = {r["requirement_id"] for r in self.rows}
        missing = [i for i, q in self.req.items() if q.get("status") != "retired" and i not in have]
        self.assertFalse(missing)

    def test_classes(self):
        q = {"id": "P9-R001", "agreement": "editor-resolved", "source": {"id": "ed", "locator": "B/D-P2-07"}}
        self.assertEqual(("editor-resolved", "", "B D-P2-07"), pc.classify(q))
        q = {"id": "P9-R002", "agreement": "Editor-resolved under the IOPv5 editor directions", "source": {"id": "ed", "locator": "dir-E"},
             "rationale": "D-T-04 option B"}
        self.assertEqual("E D-T-04", pc.classify(q)[2])
        self.assertEqual("agreed", pc.classify({"id": "x", "agreement": "Published DASH-IF guideline (Timing Model)"})[0])
        self.assertEqual("experimental", pc.classify({"id": "x", "agreement": "open"})[0])
        with self.assertRaises(ValueError):
            pc.classify({"id": "x", "agreement": "something new"})
        self.assertEqual("error", pc.severity_of(["should", "shall"]))
        self.assertEqual("permission", pc.severity_of(["may"]))

    def test_new_requirement_is_a_data_update(self):
        """A new Part 3 requirement (as the Part 3 revision will deliver) gets the next free ID."""
        req = copy.deepcopy(self.req)
        req["P3-R999"] = {"id": "P3-R999", "_part": 3, "agreement": "editor-resolved", "anchor": "x", "clause": "1",
                          "source": {"id": "ed", "locator": "F/D-P3-01"}, "keywords": ["shall"], "testability": "mpd",
                          "text": "A rule.", "fingerprint": "abc", "tests": []}
        rows, log = pc.sync(self.rows, req)
        new = [r for r in rows if r["requirement_id"] == "P3-R999"]
        self.assertEqual(1, len(new))
        self.assertTrue(new[0]["proposed_statement_id"].startswith("P12-3-MPD-"))
        self.assertEqual(("editor-resolved", "F D-P3-01", "error"),
                         (new[0]["agreement_status"], new[0]["direction"], new[0]["severity"]))
        self.assertFalse(pc.rule_check(rows))

    def test_changed_requirement_bumps_the_revision_and_retirement_keeps_the_id(self):
        req = copy.deepcopy(self.req)
        rid = "P2-R013"
        req[rid]["fingerprint"] = "changed"
        rows, _ = pc.sync(self.rows, req)
        old = next(r for r in self.rows if r["requirement_id"] == rid)
        new = next(r for r in rows if r["requirement_id"] == rid)
        self.assertEqual(int(old["statement_rev"]) + 1, int(new["statement_rev"]))
        req[rid]["status"], req[rid]["retired_because"] = "retired", "test"
        rows, _ = pc.sync(self.rows, req)
        new = next(r for r in rows if r["requirement_id"] == rid)
        self.assertEqual(("retired", old["proposed_statement_id"]), (new["statement_state"], new["proposed_statement_id"]))


class Mapping(unittest.TestCase):
    """Q9 / R12-04 to R12-06, R12-10, R12-11: Part 12 maps validator findings to outcomes."""

    def test_outcome_rules(self):
        self.assertEqual("observation", po.finding_outcome("experimental", "error"))
        self.assertEqual("observation", po.finding_outcome("agreed", "permission"))
        self.assertEqual("warn", po.finding_outcome("agreed", "error", method="approximate"))
        self.assertEqual("fail", po.finding_outcome("editor-resolved", "error", mapping="part"))
        self.assertEqual("inconclusive", po.finding_outcome("agreed", "error", mapping="related"))
        self.assertEqual("pass", po.quiet_outcome("full"))
        self.assertEqual("inconclusive", po.quiet_outcome("part"))

    def test_verdict_needs_evidence(self):
        self.assertEqual("incomplete", po.verdict([{"class": "agreed", "outcome": "not-run"}]))
        self.assertEqual("incomplete", po.verdict([{"class": "experimental", "outcome": "pass"}]))
        self.assertEqual("conforms", po.verdict([{"class": "agreed", "outcome": "pass"},
                                                 {"class": "experimental", "outcome": "observation"}]))
        self.assertEqual("does not conform", po.verdict([{"class": "agreed", "outcome": "fail"}]))

    def test_every_validator_code_is_mapped(self):
        rows = pc.read_csv(pc.OUT_CHECKS)
        self.assertFalse([r["code"] for r in rows if r["outcome_on_finding"] == "UNLINKED"])
        self.assertTrue(all(r["outcome_on_finding"] != "fail" for r in rows if r["class"] == "experimental"))

    def test_repository_finding_fails_its_statement(self):
        rep = mf.run(ROOT / "specs/part04-live-low-latency/examples/per-rule/ll-prft-id-not-unique.mpd")
        self.assertEqual("does not conform", rep["verdict"])
        self.assertIn(("P12-2-MPD-66", "fail"), {(r["statement"], r["outcome"]) for r in rep["results"]})
        self.assertTrue({"catalogue_sha256", "input", "editions", "summary_by_class"} <= set(rep))

    def test_part5_finding_is_an_observation(self):
        rep = mf.run(ROOT / "specs/part05-ad-insertion/examples/scte35/invalid-scte35-eventstream.mpd")
        self.assertFalse([r for r in rep["results"] if r["outcome"] == "fail"])
        self.assertIn("observation", {r["outcome"] for r in rep["results"]})
        self.assertEqual("incomplete", rep["verdict"])

    def test_approximate_check_warns(self):
        rep = mf.run(ROOT / "specs/part04-live-low-latency/examples/per-rule/ll-leap-second-information-missing.mpd")
        self.assertIn(("P12-4-MPD-62", "warn"), {(r["statement"], r["outcome"]) for r in rep["results"]})

    def test_split_requirement_has_one_severity_per_statement(self):
        rows = {(r["code"], r["statement_id"]): r for r in pc.read_csv(pc.OUT_CHECKS)}
        self.assertEqual("warn", rows[("P4_LL_SEGMENT_DURATION_ABOVE_RECOMMENDED", "P12-4-MPD-84")]["outcome_on_finding"])
        self.assertEqual("fail", rows[("P4_LL_SEGMENT_DURATION_TOO_LONG", "P12-4-MPD-46")]["outcome_on_finding"])
        self.assertNotIn(("P4_LL_SEGMENT_DURATION_ABOVE_RECOMMENDED", "P12-4-MPD-46"), rows)
        self.assertEqual("fail", rows[("P2_S_R_NEGATIVE_NOT_LAST", "P12-2-MPD-47")]["outcome_on_finding"])


class Ledger(unittest.TestCase):
    """R12-01: the committed identifier ledger catches what the current catalogue alone cannot."""

    @classmethod
    def setUpClass(cls):
        cls.rows = pc.read_csv(pc.CATALOGUE)
        cls.req = pc.load_requirements()
        cls.ledger = pc.read_csv(pc.LEDGER)

    def problems(self, rows):
        synced, _ = pc.sync(rows, self.req)
        ledger, _ = pc.ledger_update(synced, self.ledger)
        return pc.ledger_check(synced, ledger, self.req)

    def test_current_catalogue_matches_the_ledger(self):
        self.assertEqual([], self.problems(self.rows))

    def test_repointed_id_fails(self):
        rows = copy.deepcopy(self.rows)
        next(r for r in rows if r["proposed_statement_id"] == "P12-2-MPD-02")["requirement_id"] = "P2-R014"
        self.assertTrue(any("P12-2-MPD-02" in p and "repointed" in p for p in self.problems(rows)))

    def test_deleted_top_id_fails(self):
        rows = [r for r in self.rows if r["proposed_statement_id"] != "P12-4-SEG-08"]
        self.assertTrue(any("P12-4-SEG-08" in p and "never deleted" in p for p in self.problems(rows)))

    def test_reactivated_id_fails(self):
        rows = copy.deepcopy(self.rows)
        r = next(r for r in rows if r["proposed_statement_id"] == "P12-3-SEG-02")
        r["statement_state"] = "active"
        self.assertTrue(any("P12-3-SEG-02" in p and "stays retired" in p for p in self.problems(rows)))


if __name__ == "__main__":
    unittest.main()
