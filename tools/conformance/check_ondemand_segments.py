#!/usr/bin/env python3
"""Part 12 proof of concept: on-demand media segment and MPD-against-segment checks.

Usage:
  python tools/conformance/check_ondemand_segments.py MPD [--json REPORT] [--fail-on fail|warning|all]

For every Representation addressed by SegmentBase (directly or inherited from the Adaptation Set or
Period), the single Segment named by BaseURL is read from the local file system (relative to the
MPD; no network access) and checked against the statements of statements.yaml.

Every result carries the statement ID and revision, the IOP v5 requirement IDs, the conformance
class (agreed, editor-resolved with its direction, or experimental) and the part revision the
statement refers to; class, severity and state come from the Part 12 statement catalogue
(docs/reconciliation/part12/check-catalogue.csv). Outcomes follow the Part 12 result vocabulary
(part12_outcomes.py): pass, fail, warn, observation, not-applicable, not-run (input not available,
for example a Segment that is not on the local file system) and inconclusive (the input is there
but the check cannot decide, for example an index that cannot be read). Statements of Part 3
(P12-3-*) apply only to Representations signalled with an on-demand profile identifier in
MPD@profiles, AdaptationSet@profiles or Representation@profiles (R12-07).

The JSON report (R12-09) names the catalogue revision, the input and its SHA-256, the part
editions the statements refer to, the verdict (conforms, does not conform, incomplete), a summary
per outcome and per class, and the editor-resolved failures separately. Exit status: 1 if a result
is at or above the --fail-on level (default: fail), 2 for unusable input, else 0.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import isobmff  # noqa: E402
import part12_outcomes as po  # noqa: E402

NS = {"d": "urn:mpeg:dash:schema:mpd:2011"}
HERE = Path(__file__).resolve().parent
CATALOGUE = HERE.parents[1] / "docs" / "reconciliation" / "part12" / "check-catalogue.csv"
TOOL_VERSION = "0.3-poc"
OUTCOMES = po.OUTCOMES
# Profile identifiers of the DASH-IF On-Demand Profile (Part 3, #ondemand-profile).
ONDEMAND_PROFILES = {"urn:mpeg:dash:profile:isoff-on-demand:2011", "urn:mpeg:dash:profile:isoff-ext-on-demand:2014",
                     "http://dashif.org/guidelines/dash-if-ondemand"}
# Every statement the checker runs on an indexed Representation (a result for each on every path, R12-08).
SEGMENT_STATEMENTS = ("P12-2-SEG-05", "P12-3-SEG-01", "P12-3-SEG-06", "P12-2-SEG-06", "P12-3-SEG-10", "P12-3-SEG-11",
                      "P12-3-SEG-12", "P12-3-SEG-13", "P12-3-XV-01", "P12-3-XV-02", "P12-2-XV-01")
FAIL_LEVELS = {"fail": {"fail"}, "warning": {"fail", "warn"}, "all": {"fail", "warn", "observation"},
               "agreed": {"fail"}, "draft": {"fail", "warn", "observation"}}  # agreed, draft: 0.1 names


def load_statements() -> dict[str, dict]:
    """statements.yaml (title, basis) merged with the catalogue (class, severity, state, revision)."""
    stm = yaml.safe_load((HERE / "statements.yaml").read_text(encoding="utf-8"))["statements"]
    with open(CATALOGUE, encoding="utf-8", newline="") as fh:
        cat = {r["proposed_statement_id"]: r for r in csv.DictReader(fh)}
    for sid, st in stm.items():
        row = cat[sid]
        st.update({"class": row["agreement_status"], "direction": row["direction"] or None,
                   "severity": row["severity"], "state": row["statement_state"], "rev": int(row["statement_rev"]),
                   "refers_to": row["part_revision"]})
    return stm


def outcome_of(st: dict, ok: bool | str | None) -> str:
    """ok: True (met), False (not met), None (not applicable), or an outcome name (not-run, inconclusive)."""
    if isinstance(ok, str):
        return ok
    if ok is None:
        return "not-applicable"
    if ok:
        return "pass"
    return po.finding_outcome(st["class"], st["severity"])


class Report:
    def __init__(self, statements: dict[str, dict], mpd: Path):
        self.statements, self.mpd, self.results = statements, mpd, []
        self.ondemand, self.segments = True, {}

    def add(self, sid: str, ok: bool | str | None, where: str, message: str) -> None:
        st = self.statements[sid]
        if st["state"] != "active":
            return  # retired statements are listed, not run
        if sid.startswith("P12-3-") and not self.ondemand:
            ok, message = None, "not an on-demand-profile Representation (no on-demand identifier in @profiles)"
        self.results.append({
            "statement": sid,
            "rev": st["rev"],
            "title": st["title"],
            "requirements": st["requirements"],
            "class": st["class"],
            "direction": st["direction"],
            "refers_to": st["refers_to"],
            "basis": st["basis"],
            "severity": st["severity"],
            "outcome": outcome_of(st, ok),
            "location": where,
            "message": message,
        })

    def summary(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.results:
            out[r["outcome"]] = out.get(r["outcome"], 0) + 1
        return out

    def rest(self, sids, outcome: str, where: str, message: str) -> None:
        """Give every statement of sids that has no result yet for this location the outcome (R12-08)."""
        done = {r["statement"] for r in self.results if r["location"] == where}
        for sid in sids:
            if sid not in done:
                self.add(sid, outcome, where, message)

    def as_dict(self) -> dict:
        return {"tool": "iopv5-part12-poc", "version": TOOL_VERSION, **po.catalogue_revision(),
                "input": {"mpd": self.mpd.name, "sha256": po.sha256_text(self.mpd), "hash_basis": "MPD with LF line endings",
                          "segments": self.segments},
                "editions": {"refers_to": sorted({r["refers_to"] for r in self.results if r["refers_to"]}),
                             "schema": "not checked by this tool; see tests/test_mpd_schema.py (5th and 6th edition)"},
                "verdict": po.verdict(self.results), "summary": self.summary(),
                "summary_by_class": po.summary_by_class(self.results),
                "editor_resolved_failures": po.editor_resolved_failures(self.results),
                "not_covered_by_verdict": po.unresolved_normative(self.results), "results": self.results}


def inherited(elements: list[ET.Element], tag: str) -> ET.Element | None:
    """Nearest element `tag` among Representation, AdaptationSet, Period (in that order)."""
    for el in elements:
        hit = el.find(f"d:{tag}", NS)
        if hit is not None:
            return hit
    return None


def base_url(mpd_root: ET.Element, period: ET.Element, aset: ET.Element, rep: ET.Element) -> str | None:
    parts = []
    for el in (mpd_root, period, aset, rep):
        b = el.find("d:BaseURL", NS)
        if b is not None and (b.text or "").strip():
            parts.append(b.text.strip())
    if not parts:
        return None
    url = ""
    for p in parts:
        if urlparse(p).scheme or p.startswith("/"):
            url = p
        else:
            url = (url.rsplit("/", 1)[0] + "/" if "/" in url else "") + p
    return url


def parse_range(text: str | None) -> tuple[int, int] | None:
    if not text:
        return None
    a, _, b = text.partition("-")
    try:
        lo, hi = int(a), int(b)
    except ValueError:
        return None
    return (lo, hi) if 0 <= lo <= hi else None


def check_representation(rep_report: Report, where: str, data: bytes, segbase: ET.Element) -> None:
    try:
        boxes = isobmff.parse_boxes(data)
    except isobmff.BoxError as e:
        for sid in ("P12-2-SEG-05", "P12-3-SEG-01"):
            rep_report.add(sid, False, where, f"Segment is not a well-formed box sequence: {e}")
        rep_report.rest(SEGMENT_STATEMENTS, "inconclusive", where, f"Segment cannot be parsed: {e}")
        return
    sidx_boxes = [b for b in boxes if b.type == "sidx"]
    for sid in ("P12-2-SEG-05", "P12-3-SEG-01"):
        rep_report.add(sid, len(sidx_boxes) == 1, where,
                       f"{len(sidx_boxes)} top-level sidx box(es); expected exactly 1")
    if not sidx_boxes:
        for sid in ("P12-2-SEG-06", "P12-3-SEG-10", "P12-3-SEG-11", "P12-3-SEG-12", "P12-3-SEG-13",
                    "P12-3-SEG-06", "P12-3-XV-01", "P12-2-XV-01"):
            rep_report.add(sid, None, where, "no sidx box")
        return
    try:
        sidx = isobmff.read_sidx(data, sidx_boxes[0])
    except (isobmff.BoxError, IndexError, ValueError) as e:  # truncated sidx
        rep_report.add("P12-3-SEG-06", False, where, f"sidx cannot be read: {e}")
        rep_report.rest(SEGMENT_STATEMENTS, "inconclusive", where, f"sidx cannot be read: {e}")
        return
    refs = sidx.references
    hier = [i for i, r in enumerate(refs) if r.reference_type != 0]
    # P12-2-SEG-06 (P2-R193, should) and P12-3-SEG-10..13 (P3-R031, shall for the on-demand profile)
    # check the field values of the Part 2 index segment structure.
    ok_type = not hier
    rep_report.add("P12-3-SEG-10", ok_type, where,
                   "reference_type: all references point to media" if not hier
                   else f"reference_type: references {hier} point to another sidx")
    rep_report.add("P12-2-SEG-06", not hier, where,
                   "reference_type: all references point to media" if not hier
                   else f"reference_type: references {hier} point to another sidx")
    tids, tss = isobmff.track_ids(data, boxes), isobmff.media_timescales(data, boxes)
    for sid in ("P12-3-SEG-11", "P12-2-SEG-06"):
        rep_report.add(sid, len(tids) == 1 and sidx.reference_id == tids[0], where,
                       f"reference_ID: sidx {sidx.reference_id}; track_ID(s) {tids}")
    for sid in ("P12-3-SEG-12", "P12-2-SEG-06"):
        rep_report.add(sid, len(tss) == 1 and sidx.timescale == tss[0], where,
                       f"timescale: sidx {sidx.timescale}; mdhd timescale(s) {tss}")
    bad_sap = [i for i, r in enumerate(refs)
               if not (r.starts_with_sap == 1 and r.sap_type in (1, 2) and r.sap_delta_time == 0)]
    for sid in ("P12-3-SEG-13", "P12-2-SEG-06"):
        rep_report.add(sid, bool(refs) and not bad_sap, where,
                       f"SAP: {len(refs)} subsegment(s); not starting with SAP 1/2 at delta 0: {bad_sap}" if refs
                       else "SAP: sidx has no references")
    # Subsegments: first one starts first_offset bytes after the end of the sidx; together they
    # must reach the end of the file, and each must start with a moof (after optional styp/emsg/prft).
    pos, problems = sidx.end + sidx.first_offset, []
    starts = {b.offset: b for b in boxes}
    for i, r in enumerate(refs):
        b = starts.get(pos)
        k = pos
        while b is not None and b.type in ("styp", "emsg", "prft", "free", "skip"):
            k = b.end
            b = starts.get(k)
        if b is None or b.type != "moof":
            problems.append(f"subsegment {i} at offset {pos} does not start with moof")
        pos += r.referenced_size
    if pos != len(data):
        problems.append(f"references end at offset {pos}, file ends at {len(data)}")
    rep_report.add("P12-3-SEG-06", not problems, where,
                   "; ".join(problems) or f"{len(refs)} subsegment(s) tile the Segment")
    rng = parse_range(segbase.get("indexRange"))
    if rng is None:
        rep_report.add("P12-3-XV-01", False, where, "SegmentBase@indexRange missing or not a byte range")
    else:
        lo, hi = rng
        ok = lo <= sidx.offset and hi >= sidx.end - 1
        rep_report.add("P12-3-XV-01", ok, where,
                       f"indexRange {lo}-{hi}; sidx occupies {sidx.offset}-{sidx.end - 1}")
    init = segbase.find("d:Initialization", NS)
    irng = parse_range(init.get("range")) if init is not None else None
    if irng is None:
        rep_report.add("P12-3-XV-02", None, where, "no Initialization@range")
    else:
        moov = [b for b in boxes if b.type == "moov"]
        ok = bool(moov) and irng[0] == 0 and irng[1] >= moov[0].end - 1 and irng[1] < sidx.offset
        rep_report.add("P12-3-XV-02", ok, where,
                       f"Initialization range {irng[0]}-{irng[1]}; moov ends at {moov[0].end - 1 if moov else 'n/a'}; sidx at {sidx.offset}")
    ts = segbase.get("timescale")
    if ts is None:
        rep_report.add("P12-2-XV-01", False, where, "SegmentBase@timescale missing")
    else:
        ok = int(ts) == sidx.timescale and tss == [int(ts)]
        rep_report.add("P12-2-XV-01", ok, where,
                       f"SegmentBase@timescale {ts}; sidx {sidx.timescale}; mdhd {tss}")


def run(mpd_path: Path) -> Report:
    report = Report(load_statements(), mpd_path)
    root = ET.parse(mpd_path).getroot()
    for pi, period in enumerate(root.findall("d:Period", NS)):
        for ai, aset in enumerate(period.findall("d:AdaptationSet", NS)):
            for ri, rep in enumerate(aset.findall("d:Representation", NS)):
                where = f"Period[{period.get('id', pi)}]/AdaptationSet[{aset.get('id', ai)}]/Representation[{rep.get('id', ri)}]"
                segbase = inherited([rep, aset, period], "SegmentBase")
                if segbase is None:
                    continue  # not indexed addressing; the MPD validator reports P3_ONDEMAND_NOT_INDEXED
                profiles = {p.strip() for el in (root, aset, rep) for p in (el.get("profiles") or "").split(",")}
                report.ondemand = bool(profiles & ONDEMAND_PROFILES)
                url = base_url(root, period, aset, rep)
                if url is None or urlparse(url).scheme not in ("", "file"):
                    report.rest(SEGMENT_STATEMENTS, "not-run", where, f"Segment not available locally: {url!r}")
                    continue
                seg = (mpd_path.parent / unquote(urlparse(url).path)).resolve()
                if not seg.is_file():
                    report.rest(SEGMENT_STATEMENTS, "not-run", where, f"Segment file not found: {url}")
                    continue
                data = seg.read_bytes()
                report.segments[url] = po.hashlib.sha256(data).hexdigest()
                check_representation(report, where, data, segbase)
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mpd", type=Path)
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    ap.add_argument("--fail-on", choices=sorted(FAIL_LEVELS), default="fail",
                    help="lowest outcome that gives exit status 1 (agreed and draft are the 0.1 names)")
    args = ap.parse_args(argv)
    try:
        report = run(args.mpd)
    except (ET.ParseError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in report.results:
        tag = r["class"] + (f" {r['direction']}" if r["direction"] else "") + f", {r['severity']}"
        print(f"{r['outcome']:>14}  {r['statement']}@{r['rev']}  [{tag}]  {r['location']}: {r['message']}")
    print("summary:", json.dumps(report.summary(), sort_keys=True))
    if args.json:
        args.json.write_text(json.dumps(report.as_dict(), indent=2) + "\n", encoding="utf-8")
    failing = FAIL_LEVELS[args.fail_on]
    return 1 if any(r["outcome"] in failing for r in report.results) else 0


if __name__ == "__main__":
    sys.exit(main())
