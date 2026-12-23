#!/usr/bin/env python3
"""Part 12 proof of concept: on-demand media segment and MPD-against-segment checks.

Usage:
  python tools/conformance/check_ondemand_segments.py MPD [--json REPORT] [--fail-on draft]

For every Representation addressed by SegmentBase (directly or inherited from the Adaptation Set or
Period), the single Segment named by BaseURL is read from the local file system (relative to the
MPD; no network access) and checked against the statements in statements.yaml.

Every result carries the statement ID, the IOPv5 requirement IDs, the agreement status and the open
decision. Results of statements that are not agreed are reported with outcome "draft-fail", never as
conformance errors. Exit status: 1 if an agreed statement fails (or any statement, with
--fail-on draft), 2 for unusable input, else 0.
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlparse

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import isobmff  # noqa: E402

NS = {"d": "urn:mpeg:dash:schema:mpd:2011"}
HERE = Path(__file__).resolve().parent
TOOL_VERSION = "0.1-poc"


def load_statements() -> dict[str, dict]:
    return yaml.safe_load((HERE / "statements.yaml").read_text(encoding="utf-8"))["statements"]


def is_agreed(agreement: str) -> bool:
    # agreed-cr (r8) is reported as agreed-cr, kept apart from agreed-published, and counts as
    # agreed only when the caller asks for it (W0 unresolved).
    return agreement == "agreed-published"


class Report:
    def __init__(self, statements: dict[str, dict], mpd: Path):
        self.statements, self.mpd, self.results = statements, mpd, []

    def add(self, sid: str, ok: bool | None, where: str, message: str) -> None:
        st = self.statements[sid]
        if ok is None:
            outcome = "not-applicable"
        elif ok:
            outcome = "pass"
        else:
            outcome = "fail" if is_agreed(st["agreement"]) else "draft-fail"
        self.results.append({
            "statement": sid,
            "title": st["title"],
            "requirements": st["requirements"],
            "agreement": st["agreement"],
            "decision": st.get("decision"),
            "basis": st["basis"],
            "severity": st["severity"] if outcome == "fail" else ("info" if outcome == "draft-fail" else None),
            "outcome": outcome,
            "location": where,
            "message": message,
        })

    def summary(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.results:
            out[r["outcome"]] = out.get(r["outcome"], 0) + 1
        return out

    def as_dict(self) -> dict:
        return {"tool": "iopv5-part12-poc", "version": TOOL_VERSION, "mpd": self.mpd.name,
                "summary": self.summary(), "results": self.results}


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
        rep_report.add("P12-3-SEG-01", False, where, f"Segment is not a well-formed box sequence: {e}")
        return
    sidx_boxes = [b for b in boxes if b.type == "sidx"]
    rep_report.add("P12-3-SEG-01", len(sidx_boxes) == 1, where,
                   f"{len(sidx_boxes)} top-level sidx box(es); expected exactly 1")
    if not sidx_boxes:
        for sid in ("P12-3-SEG-02", "P12-3-SEG-03", "P12-3-SEG-04", "P12-3-SEG-05", "P12-3-SEG-06",
                    "P12-3-XV-01", "P12-2-XV-01"):
            rep_report.add(sid, None, where, "no sidx box")
        return
    try:
        sidx = isobmff.read_sidx(data, sidx_boxes[0])
    except (isobmff.BoxError, IndexError, ValueError) as e:  # truncated sidx
        rep_report.add("P12-3-SEG-06", False, where, f"sidx cannot be read: {e}")
        return
    refs = sidx.references
    hier = [i for i, r in enumerate(refs) if r.reference_type != 0]
    rep_report.add("P12-3-SEG-02", not hier, where,
                   "all references point to media" if not hier else f"references {hier} point to another sidx")
    tids, tss = isobmff.track_ids(data, boxes), isobmff.media_timescales(data, boxes)
    rep_report.add("P12-3-SEG-03", len(tids) == 1 and sidx.reference_id == tids[0], where,
                   f"sidx reference_ID {sidx.reference_id}; track_ID(s) {tids}")
    rep_report.add("P12-3-SEG-04", len(tss) == 1 and sidx.timescale == tss[0], where,
                   f"sidx timescale {sidx.timescale}; mdhd timescale(s) {tss}")
    bad_sap = [i for i, r in enumerate(refs)
               if not (r.starts_with_sap == 1 and r.sap_type in (1, 2) and r.sap_delta_time == 0)]
    rep_report.add("P12-3-SEG-05", bool(refs) and not bad_sap, where,
                   f"{len(refs)} subsegment(s); not starting with SAP 1/2 at delta 0: {bad_sap}" if refs
                   else "sidx has no references")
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
                url = base_url(root, period, aset, rep)
                if url is None or urlparse(url).scheme not in ("", "file"):
                    report.add("P12-3-SEG-01", None, where, f"Segment not available locally: {url!r}")
                    continue
                seg = (mpd_path.parent / unquote(urlparse(url).path)).resolve()
                if not seg.is_file():
                    report.add("P12-3-SEG-01", None, where, f"Segment file not found: {url}")
                    continue
                check_representation(report, where, seg.read_bytes(), segbase)
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mpd", type=Path)
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    ap.add_argument("--fail-on", choices=["agreed", "draft"], default="agreed")
    args = ap.parse_args(argv)
    try:
        report = run(args.mpd)
    except (ET.ParseError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in report.results:
        tag = r["agreement"] + (f", {r['decision']}" if r["decision"] else "")
        print(f"{r['outcome']:>14}  {r['statement']}  [{tag}]  {r['location']}: {r['message']}")
    print("summary:", json.dumps(report.summary(), sort_keys=True))
    if args.json:
        args.json.write_text(json.dumps(report.as_dict(), indent=2) + "\n", encoding="utf-8")
    failing = {"fail"} if args.fail_on == "agreed" else {"fail", "draft-fail"}
    return 1 if any(r["outcome"] in failing for r in report.results) else 0


if __name__ == "__main__":
    sys.exit(main())
