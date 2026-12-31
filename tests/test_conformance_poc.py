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
        # the statements of check_template_segments.py have their negative vectors in TemplateSegments (synthetic Segments)
        missing = active - covered - {"P12-3-XV-02"} - TemplateSegments.NEGATIVE  # P12-3-XV-02: plausibility only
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
        # FR-03: the class follows the status of the part (Part 4 `disposition`), not the agreement of the source
        q = {"id": "P9-R003", "agreement": "Published DASH-IF IOP v4.3 (agreed DASH-IF text)", "disposition": "editor-resolved",
             "source": {"id": "v43", "locator": "4.7.2"}, "depends_on": ["dir-E", "D-P2-02"], "rationale": "umbrella shall"}
        self.assertEqual(("editor-resolved", "", "E D-P2-02"), pc.classify(q))
        q["disposition"] = "agreed"
        self.assertEqual("agreed", pc.classify(q)[0])
        with self.assertRaises(ValueError):
            pc.classify({"id": "x", "agreement": "something new"})
        self.assertEqual("error", pc.severity_of(["should", "shall"]))
        self.assertEqual("permission", pc.severity_of(["may"]))

    def test_iso_verification_pending_notes(self):
        """B1-2: the 'ISO verification pending' note is matched in the source to the requirement it follows,
        and a statement that could fail on the unverified ISO claim alone is held experimental."""
        kw = '<span class=modal-keyword>{}</span>'
        src = "\n".join([
            "## Clause ## {#c}", "",
            f"A rule A {kw.format('shall')} hold.", "",
            "An explanation without a keyword.", "",
            "Note: An ordinary note.", "",
            "Note: ISO verification pending (V-30): claim about rule A; interim treatment.", "",
            f"- Item B {kw.format('should')} hold.",
            f"    Item C {kw.format('shall')} hold.", "",
            "    Note: ISO verification pending (V-31): claim about item C.", "",
            "- An item without a keyword.", "",
            "Note: ISO verification pending (V-32): follows no requirement.", "",
            "## Other ## {#d}", "",
            "Note: ISO verification pending (V-33): a heading ends the search.", ""])
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "s.inc.md").write_text(src, encoding="utf-8")
            req = {f"P9-R00{i}": {"id": f"P9-R00{i}", "file": "s.inc.md", "anchor": "c", "text": t}
                   for i, t in ((1, "A rule A shall hold."), (2, "Item B should hold."), (3, "Item C shall hold."))}
            self.assertEqual({"P9-R001": "V-30", "P9-R003": "V-31"}, pc.iso_pending(req, Path(d)))
            notes = [(v, hit) for v, hit, _line in pc._iso_notes(Path(d) / "s.inc.md", list(req.values()))]
            self.assertEqual([("V-30", ["P9-R001"]), ("V-31", ["P9-R003"]), ("V-32", []), ("V-33", [])], notes)
        row = {"proposed_statement_id": "P12-9-MPD-01", "severity_keywords": ""}
        q = {"keywords": ["shall"], "_iso_pending": "V-30", "source": {"id": "dash"}}
        self.assertTrue(pc.iso_rule(row, q, []).startswith("ISO verification pending (V-30)"))
        self.assertEqual("", pc.iso_rule(row, dict(q, source={"id": "v43"}), []))  # agreed DASH-IF source of its own
        self.assertEqual("", pc.iso_rule(row, dict(q, keywords=["should"]), []))  # a warning cannot fail
        link = {"statement_id": "P12-9-MPD-01", "action": "link", "check_severity": "error"}
        self.assertTrue(pc.iso_rule(row, dict(q, keywords=["should"]), [link]))  # unless a code fails with error
        self.assertEqual("", pc.iso_rule(row, dict(q, _iso_pending=""), []))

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


class MediaVectors(unittest.TestCase):
    """Campaign 10: box edits of the real-media vector generator and the import of media vectors (R12-20 hash basis)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools" / "conformance" / "media_vectors"))
        import make_media_vectors as mmv  # noqa: E402
        cls.m = mmv

    def segment(self, bmdt=1000, samples=3):
        m = self.m
        import struct
        tfhd = m.mkfull(b"tfhd", 0, 0x020000, struct.pack(">I", 1))
        tfdt = m.mkfull(b"tfdt", 0, 0, struct.pack(">I", bmdt))
        # data_offset + sample_duration present
        trun_body = struct.pack(">Ii", samples, 0) + b"".join(struct.pack(">I", 512) for _ in range(samples))
        trun = m.mkfull(b"trun", 0, 0x101, trun_body)
        traf = m.mkbox(b"traf", tfhd + tfdt + trun)
        moof = m.mkbox(b"moof", m.mkfull(b"mfhd", 0, 0, struct.pack(">I", 1)) + traf)
        mdat = m.mkbox(b"mdat", b"x" * 10)
        # trun data_offset: from the moof start to the first byte of the mdat payload
        d = bytearray(moof + mdat)
        tro = m.find(bytes(d), ["moof", "traf", "trun"])[0][0]
        struct.pack_into(">i", d, tro + 16, len(moof) + 8)
        return m.mkbox(b"styp", b"msdhcmfc") + bytes(d)

    def test_tfdt_upgrade_keeps_data_offset(self):
        import struct
        m = self.m
        seg = self.segment()
        out = m.set_tfdt(seg, lambda x: x + 2 ** 33)
        self.assertEqual(m.tfdts(out), [1000 + 2 ** 33])
        mo, ms, _ = m.find(out, ["moof"])[0]
        tro = m.find(out, ["moof", "traf", "trun"])[0][0]
        self.assertEqual(struct.unpack_from(">i", out, tro + 16)[0], ms + 8)  # still points at the mdat payload
        self.assertEqual(out[mo + ms + 8:mo + ms + 18], b"x" * 10)
        self.assertEqual(m.sample_total(out), 3 * 512)

    def test_prft_and_styp(self):
        import struct
        m = self.m
        seg = m.add_prft(self.segment(), 12800, version=0, truncate=True)
        po_, ps, _ = m.find(seg, ["prft"])[0]
        self.assertEqual(seg[po_ + 8], 0)
        self.assertEqual(struct.unpack_from(">I", seg, po_ + 24)[0], 1000)
        seg = m.set_styp(seg, add=[b"lmsg"])
        self.assertIn(b"lmsg", seg[:24])
        self.assertNotIn(b"lmsg", m.set_styp(seg, remove=[b"lmsg"])[:24])

    def test_edit_list_insert_and_remove(self):
        m = self.m
        mdia = m.mkbox(b"mdia", b"")
        init = m.mkbox(b"ftyp", b"iso6\0\0\0\0") + m.mkbox(b"moov", m.mkbox(b"trak", m.mkfull(b"tkhd", 0, 7, bytes(80)) + mdia))
        with_elst = m.add_elst(init, 1024)
        self.assertEqual(len(m.find(with_elst, ["moov", "trak", "edts", "elst"])), 1)
        self.assertEqual(m.remove_edts(with_elst), init)

    def test_metadata_track_boxes(self):
        """Campaign 11: the timed metadata Initialization Segment (handler meta, nmhd, urim) and a Media Segment whose
        trun data_offset points at the mdat payload."""
        import struct
        m = self.m
        init = m.metadata_init()
        moov = m.find(init, ["moov"])[0]
        hdlr = m.find(init, ["moov", "trak", "mdia", "hdlr"])[0][0]
        self.assertEqual(init[hdlr + 16:hdlr + 20], b"meta")
        self.assertEqual(len(m.find(init, ["moov", "trak", "mdia", "minf", "nmhd"])), 1)
        self.assertIn(b"urim", init[moov[0]:])
        self.assertEqual(moov[0] + moov[1], len(init))
        styp = m.mkbox(b"styp", b"msdh\0\0\0\0msdhmsix")
        seg = m.metadata_segment(3, styp)
        self.assertEqual(m.tfdts(seg), [2 * m.SEG_S * m.META_TS])
        mo, ms, _ = m.find(seg, ["moof"])[0]
        tro = m.find(seg, ["moof", "traf", "trun"])[0][0]
        offset = struct.unpack_from(">i", seg, tro + 16)[0]
        mdat = m.find(seg, ["mdat"])[0][0]
        self.assertEqual(mo + offset, mdat + 8)

    def test_image_size(self):
        import struct
        m = self.m
        png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 1600, 180) + bytes(5)
        self.assertEqual(m.image_size(png), (1600, 180))
        jpeg = b"\xff\xd8" + b"\xff\xe0" + struct.pack(">H", 4) + b"JF" + b"\xff\xc0" + struct.pack(">HBHH", 11, 8, 90, 1600)
        self.assertEqual(m.image_size(jpeg), (1600, 90))

    def test_vector_table_names_catalogue_statements(self):
        ids = {r["proposed_statement_id"] for r in pc.read_csv(pc.CATALOGUE) if r["statement_state"] == "active"}
        for vid, (kind, desc, defect, neg, pos) in self.m.VECTORS.items():
            self.assertIn(kind, ("ondemand", "live", "ll", "thumb", "trick", "meta"))
            # every vector names the statements it is designed for; since campaign 12 (decision Q3) the timed metadata
            # vectors name the experimental P12-10-MPD-01 (@contentType application)
            self.assertTrue(neg or pos, vid)
            self.assertEqual(bool(defect), bool(neg), f"{vid}: a negative vector documents its one defect")
            for s in (neg + " " + pos).split():
                self.assertIn(s, ids, f"{vid}: {s} is not an active statement")

    def test_media_vector_import_checks_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            src, vec = base / "validator-comparison", base / "vectors"
            (src / "tools").mkdir(parents=True)
            (vec / "v1").mkdir(parents=True)
            mpd = b"<MPD/>\n"
            (vec / "v1" / "manifest.mpd").write_bytes(mpd)
            (vec / "v1" / "s.m4s").write_bytes(b"seg")
            d, ds = pc.sha256_bytes(mpd), pc.sha256_bytes(b"seg")
            (vec / "SHA256SUMS").write_text(f"{d}  v1/manifest.mpd\n{ds}  v1/s.m4s\n", encoding="utf-8")
            head = "id\tport\tpath\tseg\tmodules\ttype\tkind\tsha256\n"
            (src / "tools" / "vectors-media.tsv").write_text(head + f'C10M__v1\t9010\tv1/manifest.mpd\t1\t"IOP MPD" "Low Latency MPD"\tstatic\tlive\t{d}\n',
                                                            encoding="utf-8")
            rows = pc.media_vectors(src, "c10")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["vector_id"], "c10:C10M__v1")
            self.assertEqual(rows[0]["sha256"], d)
            self.assertEqual(rows[0]["modules"], "IOP MPD; Low Latency MPD")  # shell-quoted run-list field
            self.assertEqual(rows[0]["media_sha256"], pc.sha256_bytes(f"{d}  v1/manifest.mpd\n{ds}  v1/s.m4s\n".encode()))
            (vec / "v1" / "manifest.mpd").write_bytes(b"<MPD changed/>\n")
            with self.assertRaises(SystemExit):
                pc.media_vectors(src, "c10")


class TemplateSegments(unittest.TestCase):
    """Campaign 11: reference checks of template-addressed Segments (check_template_segments.py) for the defects that
    neither external validator detected (CONFORMANCE-BACKLOG.md). Each test writes a small service to a temporary
    folder: an Initialization Segment (mdhd timescale, trex) and Media Segments built with the box helpers of the
    real-media generator."""

    TS = 1000
    # statements for which a test below builds a negative case (fail, warn or observation)
    NEGATIVE = {"P12-2-XV-25", "P12-2-SEG-03", "P12-2-SEG-04", "P12-4-XV-43", "P12-4-XV-36", "P12-4-MPD-61", "P12-2-XV-05",
                "P12-2-XV-10", "P12-4-XV-37", "P12-11-XV-01", "P12-11-XV-02", "P12-11-MPD-09", "P12-11-MPD-12", "P12-11-XV-06"}

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools" / "conformance" / "media_vectors"))
        import make_media_vectors as mmv  # noqa: E402
        import check_template_segments as cts  # noqa: E402
        cls.m, cls.c = mmv, cts

    def init(self):
        import struct
        m = self.m
        mdhd = m.mkfull(b"mdhd", 0, 0, struct.pack(">IIIIHH", 0, 0, self.TS, 0, 0x55C4, 0))
        trex = m.mkfull(b"trex", 0, 0, struct.pack(">IIIII", 1, 1, 40, 0, 0))
        return m.mkbox(b"ftyp", b"cmfc\0\0\0\0cmfc") + m.mkbox(b"moov", m.mkbox(b"trak", m.mkbox(b"mdia", mdhd))
                                                               + m.mkbox(b"mvex", trex))

    def segment(self, start, n=50, dur=40, brands=b"msdhmsix", nonsync=False, prft=None):
        """One fragment of n samples of dur ticks from tfdt start; first sample sync, the others sync unless nonsync;
        prft = (version, wall-clock seconds since 1970, media_time) is placed before the moof."""
        import struct
        m = self.m
        flags = 0x00010000 if nonsync else 0
        tfhd = m.mkfull(b"tfhd", 0, 0x020000 | 0x20, struct.pack(">II", 1, flags))
        tfdt = m.mkfull(b"tfdt", 1, 0, struct.pack(">Q", start))
        trun = m.mkfull(b"trun", 0, 0x305, struct.pack(">IiI", n, 0, 0) + b"".join(struct.pack(">II", dur, 1) for _ in range(n)))
        moof = m.mkbox(b"moof", m.mkfull(b"mfhd", 0, 0, struct.pack(">I", 1)) + m.mkbox(b"traf", tfhd + tfdt + trun))
        out = m.mkbox(b"styp", b"msdh\0\0\0\0" + brands)
        if prft:
            ver, wall, mt = prft
            ntp = int((wall + 2208988800) * 2 ** 32)
            out += m.mkfull(b"prft", ver, 0, struct.pack(">IQ", 1, ntp) + (struct.pack(">Q", mt) if ver else struct.pack(">I", mt % 2 ** 32)))
        return out + moof + m.mkbox(b"mdat", b"x" * n)

    def service(self, tmp, reps, extra_as="", as_attrs='segmentAlignment="true"', mpd_attrs='type="static" mediaPresentationDuration="PT6S"',
                more=""):
        """reps: {rid: [segment bytes]} written as rid/init.mp4 and rid/<k>.m4s (2 s Segments); returns the MPD path."""
        d = Path(tmp)
        for rid, segs in reps.items():
            (d / rid).mkdir(parents=True, exist_ok=True)
            (d / rid / "init.mp4").write_bytes(self.init())
            for k, s in enumerate(segs, 1):
                (d / rid / f"{k}.m4s").write_bytes(s)
        body = "".join(f'<Representation id="{r}" bandwidth="1000"{extra_as.get(r, "") if isinstance(extra_as, dict) else ""}/>'
                       for r in reps)
        mpd = (f'<MPD xmlns="urn:mpeg:dash:schema:mpd:2011" profiles="urn:mpeg:dash:profile:isoff-live:2011" {mpd_attrs}>'
               f'<Period id="p" start="PT0S"><AdaptationSet id="1" contentType="video" mimeType="video/mp4" {as_attrs}>'
               f'{more}<SegmentTemplate timescale="{self.TS}" duration="2000" startNumber="1" '
               f'initialization="$RepresentationID$/init.mp4" media="$RepresentationID$/$Number$.m4s"/>{body}</AdaptationSet>'
               '</Period></MPD>')
        (d / "manifest.mpd").write_text(mpd, encoding="utf-8")
        return d / "manifest.mpd"

    def outcomes(self, mpd, sid, live=None):
        return sorted({r["outcome"] for r in self.c.run(mpd, live).results if r["statement"] == sid})

    def test_prft_mapping_and_truncation(self):
        prt = ('<ProducerReferenceTime id="0" type="encoder" wallClockTime="2026-12-25T00:00:00Z" presentationTime="0">'
               '<UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="http://example.com/utc"/></ProducerReferenceTime>')
        w0 = 1798156800  # 2026-12-25T00:00:00Z
        # P2-R180 selects the prft boxes it compares by the flags correspondence of r8, whose ISO semantics are pending
        # (V-10, Campaign 12 review fixes F-9): the statement is experimental, so a differing mapping is an observation
        for shift, want in ((0, ["pass"]), (1000, ["observation"])):
            with tempfile.TemporaryDirectory() as tmp:
                segs = [self.segment(k * 2000, prft=(1, w0 + 2 * k, k * 2000 + (shift if k == 1 else 0))) for k in range(3)]
                mpd = self.service(tmp, {"v": segs}, more=prt)
                self.assertEqual(self.outcomes(mpd, "P12-2-XV-25"), want, shift)
        big = 2 ** 32 + 1000
        with tempfile.TemporaryDirectory() as tmp:
            segs = [self.segment(big + k * 2000, prft=(0, w0, big + k * 2000)) for k in range(3)]
            mpd = self.service(tmp, {"v": segs}, more=prt.replace('presentationTime="0"', f'presentationTime="{big}"'))
            self.assertEqual(self.outcomes(mpd, "P12-2-SEG-03"), ["fail"])

    def test_edit_list_with_prft(self):
        prt = ('<ProducerReferenceTime id="0" type="encoder" wallClockTime="2026-12-25T00:00:00Z" presentationTime="0">'
               '<UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="http://example.com/utc"/></ProducerReferenceTime>')
        w0 = 1798156800
        for shift, want in ((0, ["pass"]), (80, ["observation"])):  # P2-R183 is open: the statement is experimental
            with tempfile.TemporaryDirectory() as tmp:
                mpd = self.service(tmp, {"v": [self.segment(k * 2000, prft=(1, w0 + 2 * k, k * 2000)) for k in range(3)]}, more=prt)
                if shift:
                    init = mpd.parent / "v" / "init.mp4"
                    data = init.read_bytes()
                    # add_elst needs a trak with an mdia box: the synthetic init has both
                    init.write_bytes(self.m.add_elst(data, shift))
                self.assertEqual(self.outcomes(mpd, "P12-2-SEG-04"), want, shift)

    def test_inband_prft_missing(self):
        prt = ('<ProducerReferenceTime id="0" type="encoder" inband="true" wallClockTime="2026-12-25T00:00:00Z" presentationTime="0">'
               '<UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="http://example.com/utc"/></ProducerReferenceTime>')
        with tempfile.TemporaryDirectory() as tmp:
            mpd = self.service(tmp, {"v": [self.segment(k * 2000) for k in range(3)]}, more=prt)
            self.assertEqual(self.outcomes(mpd, "P12-4-XV-43"), ["fail"])

    def test_lmsg(self):
        with tempfile.TemporaryDirectory() as tmp:
            segs = [self.segment(k * 2000) for k in range(3)]
            mpd = self.service(tmp, {"v": segs}, extra_as={"v": ' segmentProfiles="lmsg"'})
            self.assertEqual(self.outcomes(mpd, "P12-4-XV-36"), ["fail"])
        with tempfile.TemporaryDirectory() as tmp:
            segs = [self.segment(k * 2000, brands=b"msdhmsix" + (b"lmsg" if k == 2 else b"")) for k in range(3)]
            mpd = self.service(tmp, {"v": segs})
            self.assertEqual(self.outcomes(mpd, "P12-4-MPD-61"), ["warn"])
            mpd = self.service(tmp, {"v": segs}, extra_as={"v": ' segmentProfiles="lmsg"'})
            self.assertEqual(self.outcomes(mpd, "P12-4-XV-36"), ["pass"])
            self.assertEqual(self.outcomes(mpd, "P12-4-MPD-61"), ["pass"])

    def test_segment_alignment(self):
        with tempfile.TemporaryDirectory() as tmp:
            mpd = self.service(tmp, {"a": [self.segment(k * 2000) for k in range(3)],
                                     "b": [self.segment(k * 2000 + (400 if k else 0)) for k in range(3)]})
            self.assertEqual(self.outcomes(mpd, "P12-2-XV-05"), ["warn"])
            self.assertEqual(self.outcomes(mpd, "P12-2-XV-10"), ["fail"])
        with tempfile.TemporaryDirectory() as tmp:
            mpd = self.service(tmp, {"a": [self.segment(k * 2000) for k in range(3)], "b": [self.segment(k * 2000) for k in range(3)]})
            self.assertEqual(self.outcomes(mpd, "P12-2-XV-05"), ["pass"])

    def test_trick_mode_alignment_and_coding_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            mpd = self.service(tmp, {"v": [self.segment(k * 2000) for k in range(3)]})
            for shift, dep, nonsync in ((0, "false", False), (400, "false", False), (0, "true", False), (0, "false", True)):
                (d / "t").mkdir(exist_ok=True)
                (d / "t" / "init.mp4").write_bytes(self.init())
                for k in range(3):
                    (d / "t" / f"{k + 1}.m4s").write_bytes(self.segment(k * 2000 + shift, n=10, dur=200, nonsync=nonsync))
                text = mpd.read_text(encoding="utf-8").split("</Period>")[0]
                trick = ('<AdaptationSet id="2" contentType="video" mimeType="video/mp4">'
                         '<EssentialProperty schemeIdUri="http://dashif.org/guidelines/trickmode" value="1"/>'
                         f'<SegmentTemplate timescale="{self.TS}" duration="2000" startNumber="1" initialization="$RepresentationID$/init.mp4" '
                         f'media="$RepresentationID$/$Number$.m4s"/><Representation id="t" bandwidth="1000" codingDependency="{dep}"/></AdaptationSet>')
                m2 = d / "trick.mpd"
                m2.write_text(text + trick + "</Period></MPD>", encoding="utf-8")
                xv01, xv02 = self.outcomes(m2, "P12-11-XV-01"), self.outcomes(m2, "P12-11-XV-02")
                self.assertEqual(xv01, ["fail"] if shift else ["pass"], (shift, dep, nonsync))
                self.assertEqual(xv02, ["pass"] if (dep == "false") != nonsync else ["warn"], (shift, dep, nonsync))

    def test_thumbnail_tiles(self):
        import struct
        png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 1600, 180) + bytes(5) + bytes(1000)
        jpeg = b"\xff\xd8\xff\xe0" + struct.pack(">H", 4) + b"JF" + b"\xff\xc0" + struct.pack(">HBHH", 11, 8, 180, 1600) + bytes(1000)
        cases = (("image/jpeg", jpeg, "1600", "2000", {"P12-11-MPD-09": ["pass"], "P12-11-MPD-12": ["pass"], "P12-11-XV-06": ["pass"]}),
                 ("image/jpeg", png, "1600", "2000", {"P12-11-MPD-09": ["fail"]}),
                 ("image/png", png, "1280", "2000", {"P12-11-MPD-12": ["fail"]}),
                 ("image/jpeg", jpeg, "1600", "100", {"P12-11-XV-06": ["fail"]}))
        for mime, tile, width, bw, want in cases:
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                (d / "th").mkdir()
                for k in (1, 2):
                    (d / "th" / f"tile{k}.img").write_bytes(tile)
                (d / "m.mpd").write_text(
                    '<MPD xmlns="urn:mpeg:dash:schema:mpd:2011" profiles="urn:mpeg:dash:profile:isoff-live:2011" type="static" '
                    'mediaPresentationDuration="PT20S"><Period id="p" start="PT0S">'
                    f'<AdaptationSet id="3" contentType="image" mimeType="{mime}"><Representation id="th" bandwidth="{bw}" width="{width}" height="180">'
                    '<EssentialProperty schemeIdUri="http://dashif.org/guidelines/thumbnail_tile" value="5x1"/>'
                    '<SegmentTemplate media="$RepresentationID$/tile$Number$.img" duration="10" startNumber="1"/>'
                    '</Representation></AdaptationSet></Period></MPD>', encoding="utf-8")
                for sid, out in want.items():
                    self.assertEqual(self.outcomes(d / "m.mpd", sid), out, (mime, width, bw, sid))

    def test_live_to_vod_template_variable(self):
        with tempfile.TemporaryDirectory() as tmp:
            mpd = self.service(tmp, {"v": [self.segment(k * 2000) for k in range(3)]})
            live = Path(tmp) / "live.mpd"
            live.write_text(mpd.read_text(encoding="utf-8").replace("$Number$", "$Time$"), encoding="utf-8")
            self.assertEqual(self.outcomes(mpd, "P12-4-XV-37", live), ["fail"])
            self.assertEqual(self.outcomes(mpd, "P12-4-XV-37", mpd), ["pass"])


if __name__ == "__main__":
    unittest.main()
