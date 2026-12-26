#!/usr/bin/env python3
"""Part 12 reference checks of Segments addressed by SegmentTemplate (live, low latency, Part 11).

Usage:
  python tools/conformance/check_template_segments.py MPD [--live-mpd MPD] [--json REPORT]
                                                          [--fail-on fail|warning|all] [--max-segments N]

The checker covers the defects of the campaign 10 and 11 real-media vectors that neither the DASH-IF
Conformance Software nor dashcheck detected (docs/editor-candidate/c11/CONFORMANCE-BACKLOG.md), so that
IOP v5 has a reference check for them. For every Representation addressed by SegmentTemplate (attributes
inherited from the Adaptation Set and the Period), the Initialization Segment and the Media Segments are
read from the local file system, relative to the MPD (BaseURL elements with an absolute URL are not
followed; no network access). The Segment list follows the template: SegmentTimeline (S@t, @d, @r) or
@duration with @startNumber and the Period duration; for a dynamic MPD without a Period end, the
Segments are read while the files exist (at most --max-segments). Dynamic MPDs of the campaign vectors
carry placeholders for availabilityStartTime and publishTime; the checks below do not need them.

Checks (statement IDs of the Part 12 catalogue; titles and basis in statements.yaml):
  P12-2-XV-25   prft wall-clock time agrees with the ProducerReferenceTime mapping within one sample
  P12-2-SEG-03  prft version 1 when the media time is 2^32 or larger (no truncated media_time)
  P12-2-SEG-04  no edit list in a Representation that carries prft (experimental: P2-R183 is open)
  P12-4-XV-43   ProducerReferenceTime@inband true: every Segment carries a prft box
  P12-4-XV-36   @segmentProfiles with lmsg: the last Segment of the Period carries the lmsg brand
  P12-4-MPD-61  a last Segment with the lmsg brand: @segmentProfiles includes lmsg
  P12-2-XV-05   @segmentAlignment true: Segments with the same number start at the same time
  P12-2-XV-10   (P2-R055) the same alignment test: the MPD signals no switching the media does not support
  P12-4-XV-37   with --live-mpd: the converted MPD uses the template variable of the live MPD
  P12-11-XV-01  trick-mode Segments start at Segment boundaries of the Main Adaptation Set
  P12-11-XV-02  @codingDependency false exactly when every trick-mode sample is a sync sample
  P12-11-MPD-09 each Thumbnail Tile is a JPEG or PNG image of the signalled @mimeType
  P12-11-MPD-12 each Thumbnail Tile has the pixel size @width x @height
  P12-11-XV-06  @bandwidth x tduration is at least the largest tile size in bits

The detection logic does not read the conformance class of a statement (class-blind); the outcome of a
finding follows the Part 12 result vocabulary (part12_outcomes.py) from the class and severity in the
catalogue, as for check_ondemand_segments.py, whose report format this tool uses. Earliest presentation
times are taken as tfdt plus the smallest composition offset of the first fragment (edit lists are not
applied); the alignment tolerance is one sample duration of the compared Representations.
Exit status: 1 if a result is at or above the --fail-on level (default: fail), 2 for unusable input, else 0.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_ondemand_segments as od  # noqa: E402  (report, statements, outcome vocabulary)
import isobmff  # noqa: E402
import part12_outcomes as po  # noqa: E402

NS = od.NS
D = "{urn:mpeg:dash:schema:mpd:2011}"
TOOL_VERSION = "0.1"
TRICKMODE = "http://dashif.org/guidelines/trickmode"
THUMBNAIL = "http://dashif.org/guidelines/thumbnail_tile"
PRFT_STATEMENTS = ("P12-2-XV-25", "P12-2-SEG-03", "P12-2-SEG-04", "P12-4-XV-43")
NTP_UNIX = 2208988800  # seconds from 1900-01-01 to 1970-01-01


# --------------------------------------------------------------------------- media

@dataclass
class Fragment:
    tfdt: int
    tfdt_version: int
    samples: int
    durations: list[int]
    sync: list[bool]
    min_cto: int


@dataclass
class Prft:
    version: int
    ntp: int
    media_time: int
    next_tfdt: int | None


@dataclass
class Segment:
    url: str
    brands: list[str]
    number: int = 0
    fragments: list[Fragment] = field(default_factory=list)
    prfts: list[Prft] = field(default_factory=list)

    @property
    def ept(self) -> int | None:
        return self.fragments[0].tfdt + self.fragments[0].min_cto if self.fragments else None

    @property
    def duration(self) -> int:
        return sum(sum(f.durations) for f in self.fragments)


@dataclass
class Init:
    timescale: int | None = None
    trex_duration: int = 0
    trex_flags: int = 0
    edit_shift: bool = False


def u32(d: bytes, o: int) -> int:
    return struct.unpack_from(">I", d, o)[0]


def read_init(data: bytes) -> Init:
    boxes = isobmff.parse_boxes(data)
    out = Init()
    ts = isobmff.media_timescales(data, boxes)
    out.timescale = ts[0] if ts else None
    trex = isobmff.find(boxes, "moov/mvex/trex")
    if trex:
        p = trex[0].payload + 4
        out.trex_duration, out.trex_flags = u32(data, p + 8), u32(data, p + 16)
    for elst in isobmff.find(boxes, "moov/trak/edts/elst"):
        p = elst.payload
        ver, count = data[p], u32(data, p + 4)
        q = p + 8
        for _ in range(count):
            media_time = struct.unpack_from(">q" if ver else ">i", data, q + (8 if ver else 4))[0]
            if media_time > 0:
                out.edit_shift = True
            q += 20 if ver else 12
    return out


def read_segment(url: str, data: bytes, init: Init) -> Segment:
    boxes = isobmff.parse_boxes(data)
    styp = [b for b in boxes if b.type == "styp"]
    brands = []
    if styp:
        b = styp[0]
        brands = [data[b.payload:b.payload + 4].decode("latin-1")] + [
            data[i:i + 4].decode("latin-1") for i in range(b.payload + 8, b.end, 4)]
    seg = Segment(url, brands)
    pending: list[tuple[int, int, int]] = []
    for b in boxes:
        if b.type == "prft":
            p = b.payload
            ver = data[p]
            ntp = struct.unpack_from(">Q", data, p + 8)[0]
            mt = struct.unpack_from(">Q", data, p + 16)[0] if ver == 1 else u32(data, p + 16)
            pending.append((ver, ntp, mt))
        elif b.type == "moof":
            frag = read_fragment(data, b, init)
            for ver, ntp, mt in pending:
                seg.prfts.append(Prft(ver, ntp, mt, frag.tfdt if frag else None))
            pending = []
            if frag:
                seg.fragments.append(frag)
    for ver, ntp, mt in pending:
        seg.prfts.append(Prft(ver, ntp, mt, None))
    return seg


def read_fragment(data: bytes, moof: isobmff.Box, init: Init) -> Fragment | None:
    trafs = isobmff.find(moof.children, "traf")
    if not trafs:
        return None
    traf = trafs[0]
    tfhd = isobmff.find(traf.children, "tfhd")
    tfdt = isobmff.find(traf.children, "tfdt")
    if not tfhd or not tfdt:
        return None
    flags = u32(data, tfhd[0].payload) & 0xFFFFFF
    p = tfhd[0].payload + 8
    p += 8 if flags & 0x1 else 0
    p += 4 if flags & 0x2 else 0
    d_dur = init.trex_duration
    if flags & 0x8:
        d_dur = u32(data, p)
        p += 4
    if flags & 0x10:
        p += 4
    d_flags = u32(data, p) if flags & 0x20 else init.trex_flags
    tv = data[tfdt[0].payload]
    bmdt = struct.unpack_from(">Q", data, tfdt[0].payload + 4)[0] if tv == 1 else u32(data, tfdt[0].payload + 4)
    durations, sync, ctos = [], [], []
    for trun in isobmff.find(traf.children, "trun"):
        tv_, tfl = data[trun.payload], u32(data, trun.payload) & 0xFFFFFF
        count = u32(data, trun.payload + 4)
        q = trun.payload + 8 + (4 if tfl & 0x1 else 0)
        first = None
        if tfl & 0x4:
            first = u32(data, q)
            q += 4
        for i in range(count):
            dur = d_dur
            fl = first if (i == 0 and first is not None) else d_flags
            cto = 0
            if tfl & 0x100:
                dur = u32(data, q)
                q += 4
            if tfl & 0x200:
                q += 4
            if tfl & 0x400:
                fl = u32(data, q)
                q += 4
            if tfl & 0x800:
                cto = struct.unpack_from(">i" if tv_ else ">I", data, q)[0]
                q += 4
            durations.append(dur)
            sync.append(not (fl >> 16) & 1)
            ctos.append(cto)
    return Fragment(bmdt, tv, len(durations), durations, sync, min(ctos) if ctos else 0)


# --------------------------------------------------------------------------- MPD

def duration_s(text: str | None) -> float | None:
    """xs:duration of the form PnDTnHnMnS (years and months are not used in MPDs)."""
    if not text:
        return None
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?)?", text.strip())
    if not m:
        return None
    d, h, mi, s = (float(x) if x else 0.0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def period_bounds(root: ET.Element) -> list[tuple[ET.Element, float, float | None]]:
    periods = root.findall("d:Period", NS)
    out, start = [], 0.0
    mpd_dur = duration_s(root.get("mediaPresentationDuration"))
    for i, p in enumerate(periods):
        st = duration_s(p.get("start"))
        start = st if st is not None else start
        dur = duration_s(p.get("duration"))
        if dur is None and i + 1 < len(periods) and duration_s(periods[i + 1].get("start")) is not None:
            dur = duration_s(periods[i + 1].get("start")) - start
        if dur is None and i + 1 == len(periods) and mpd_dur is not None:
            dur = mpd_dur - start
        out.append((p, start, dur))
        start = start + dur if dur is not None else start
    return out


def template_of(levels: list[ET.Element]) -> dict | None:
    """SegmentTemplate attributes and timeline merged from Period, AdaptationSet, Representation (lowest wins)."""
    attrs: dict = {}
    timeline = None
    found = False
    for el in levels:
        t = el.find("d:SegmentTemplate", NS)
        if t is None:
            continue
        found = True
        attrs.update(t.attrib)
        tl = t.find("d:SegmentTimeline", NS)
        if tl is not None:
            timeline = tl
    if not found:
        return None
    attrs["_timeline"] = timeline
    return attrs


def substitute(tpl: str, rid: str, bw: str, number: int, time: int | None) -> str:
    def rep(m: re.Match) -> str:
        name, fmt = m.group(1), m.group(2)
        val = {"RepresentationID": rid, "Bandwidth": bw, "Number": number, "Time": time}.get(name)
        if val is None:
            return m.group(0)
        if fmt and name != "RepresentationID":
            return ("%" + fmt[1:]) % int(val)
        return str(val)
    return re.sub(r"\$(RepresentationID|Bandwidth|Number|Time)(%0\d+d)?\$", rep, tpl).replace("$$", "$")


def segment_list(tpl: dict, period_dur: float | None, max_segments: int) -> list[tuple[int, int | None]]:
    """(number, time) of the Media Segments of a Representation, in template order."""
    start = int(tpl.get("startNumber", "1"))
    ts = int(tpl.get("timescale", "1"))
    out = []
    tl = tpl.get("_timeline")
    if tl is not None:
        t = 0
        for s in tl.findall("d:S", NS):
            t = int(s.get("t", t))
            d, r = int(s.get("d")), int(s.get("r", "0"))
            for _ in range((r if r >= 0 else max_segments) + 1):
                out.append((start + len(out), t))
                t += d
        return out[:max_segments]
    if "duration" not in tpl:
        return []
    dur = int(tpl["duration"])
    pto = int(tpl.get("presentationTimeOffset", "0"))
    n = math.ceil(period_dur * ts / dur - 1e-9) if period_dur is not None else max_segments
    return [(start + k, pto + k * dur) for k in range(min(n, max_segments))]


def local_path(mpd: Path, base: list[str], url: str) -> Path | None:
    prefix = ""
    for b in base:
        if re.match(r"^[a-z][a-z0-9+.-]*:", b, re.I) or b.startswith("/"):
            return None
        prefix = (prefix.rsplit("/", 1)[0] + "/" if "/" in prefix else "") + b
    if re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I):
        return None
    rel = (prefix.rsplit("/", 1)[0] + "/" if "/" in prefix else "") + url
    return (mpd.parent / rel).resolve()


def base_urls(*els: ET.Element) -> list[str]:
    out = []
    for el in els:
        b = el.find("d:BaseURL", NS)
        if b is not None and (b.text or "").strip():
            out.append(b.text.strip())
    return out


@dataclass
class Rep:
    where: str
    rid: str
    period: ET.Element
    aset: ET.Element
    el: ET.Element
    tpl: dict
    timescale: int
    init: Init | None
    segments: list[Segment]
    missing: list[str]
    last_number: int | None
    paths: dict[int, Path]


def attr(name: str, *els: ET.Element) -> str | None:
    for el in els:
        if el.get(name) is not None:
            return el.get(name)
    return None


def load_rep(mpd: Path, root: ET.Element, period: ET.Element, pdur: float | None, aset: ET.Element, rep: ET.Element,
             where: str, max_segments: int, image: bool) -> Rep | None:
    tpl = template_of([period, aset, rep])
    if tpl is None:
        return None
    rid, bw = rep.get("id", ""), rep.get("bandwidth", "")
    base = base_urls(root, period, aset, rep)
    ts = int(tpl.get("timescale", "1"))
    init = None
    missing = []
    if tpl.get("initialization") and not image:
        p = local_path(mpd, base, substitute(tpl["initialization"], rid, bw, 0, None))
        if p is not None and p.is_file():
            try:
                init = read_init(p.read_bytes())
            except (isobmff.BoxError, IndexError, struct.error):
                init = None
        else:
            missing.append(tpl["initialization"])
    segs, paths, last = [], {}, None
    dynamic_open = root.get("type") == "dynamic" and pdur is None
    for number, time in segment_list(tpl, pdur, max_segments):
        url = substitute(tpl.get("media", ""), rid, bw, number, time)
        p = local_path(mpd, base, url)
        if p is None or not p.is_file():
            if dynamic_open:
                break
            missing.append(url)
            continue
        paths[number] = p
        last = number
        if image:
            continue
        try:
            seg = read_segment(url, p.read_bytes(), init or Init())
            seg.number = number
            segs.append(seg)
        except (isobmff.BoxError, IndexError, struct.error):
            missing.append(url + " (not a box sequence)")
    if pdur is None:
        last = None  # the Period has no known end: no last Segment
    return Rep(where, rid, period, aset, rep, tpl, (init.timescale if init and init.timescale else ts), init, segs,
               missing, last, paths)


# --------------------------------------------------------------------------- checks

def prt_elements(aset: ET.Element, rep: ET.Element) -> list[ET.Element]:
    return rep.findall("d:ProducerReferenceTime", NS) or aset.findall("d:ProducerReferenceTime", NS)


def xs_datetime(text: str | None) -> float | None:
    if not text or "@@" in text:
        return None
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d(?:\.\d+)?)(Z|[+-]\d\d:\d\d)?", text.strip())
    if not m:
        return None
    import calendar
    y, mo, d, h, mi = (int(x) for x in m.groups()[:5])
    s = float(m.group(6))
    t = calendar.timegm((y, mo, d, h, mi, 0)) + s
    tz = m.group(7)
    if tz and tz != "Z":
        sign = 1 if tz[0] == "+" else -1
        t -= sign * (int(tz[1:3]) * 3600 + int(tz[4:6]) * 60)
    return t


def check_prft(report: od.Report, r: Rep) -> None:
    prts = prt_elements(r.aset, r.el)
    prfts = [(s, p) for s in r.segments for p in s.prfts]
    if not prfts and not prts:
        return
    ts = r.timescale
    # P12-2-XV-25: wall-clock of each prft against the mapping of the ProducerReferenceTime element
    if prts and prfts:
        bad, checked = [], 0
        for prt in prts:
            w, pt = xs_datetime(prt.get("wallClockTime")), prt.get("presentationTime")
            if w is None or pt is None:
                continue
            for s, p in prfts:
                frag = s.fragments[0] if s.fragments else None
                tol = (frag.durations[0] / ts) if frag and frag.durations else 0.0
                expected = w + (p.media_time - int(pt)) / ts
                actual = p.ntp / 2 ** 32 - NTP_UNIX
                checked += 1
                if abs(actual - expected) > tol + 1e-6:
                    bad.append(f"{s.url}: prft wall clock differs by {actual - expected:+.3f} s (tolerance {tol:.3f} s)")
        if checked:
            report.add("P12-2-XV-25", not bad, r.where, "; ".join(bad[:3]) + (f" (+{len(bad) - 3})" if len(bad) > 3 else "")
                       if bad else f"{checked} prft box(es) agree with the ProducerReferenceTime mapping")
        else:
            report.add("P12-2-XV-25", "inconclusive", r.where, "ProducerReferenceTime without a usable wallClockTime/presentationTime")
    # P12-2-SEG-03: no truncated media_time
    if prfts:
        trunc = [s.url for s, p in prfts if p.version == 0 and p.next_tfdt is not None and p.next_tfdt >= 2 ** 32]
        report.add("P12-2-SEG-03", not trunc, r.where,
                   f"prft version 0 for media times of 2^32 or more in {len(trunc)} Segment(s), first {trunc[0]}" if trunc
                   else f"{len(prfts)} prft box(es); version 1 wherever the media time needs 64 bits")
        if r.init is not None:
            report.add("P12-2-SEG-04", not r.init.edit_shift, r.where,
                       "the Initialization Segment has an edit list with media_time > 0 and the Segments carry prft"
                       if r.init.edit_shift else "no edit list shifts the presentation timeline")
    # P12-4-XV-43: @inband true needs prft in the Segments
    if any(p.get("inband") == "true" for p in prts):
        without = [s.url for s in r.segments if not s.prfts]
        if not r.segments:
            report.add("P12-4-XV-43", "not-run", r.where, "no Media Segment available locally")
        else:
            report.add("P12-4-XV-43", not without, r.where,
                       f"ProducerReferenceTime@inband true, but {len(without)} of {len(r.segments)} Segment(s) carry no prft "
                       f"(first {without[0]})" if without else f"every Segment of {len(r.segments)} carries prft")


def check_lmsg(report: od.Report, r: Rep) -> None:
    profiles = " ".join(x for x in (r.el.get("segmentProfiles"), r.aset.get("segmentProfiles")) if x)
    signalled = "lmsg" in re.split(r"[\s,]+", profiles)
    last = next((s for s in r.segments if r.last_number is not None and s.number == r.last_number), None)
    if signalled:
        if r.last_number is None:
            report.add("P12-4-XV-36", None, r.where, "the Period has no known end, so no last Segment")
        elif last is None:
            report.add("P12-4-XV-36", "not-run", r.where, f"last Segment (number {r.last_number}) not available locally")
        else:
            report.add("P12-4-XV-36", "lmsg" in last.brands, r.where,
                       f"@segmentProfiles includes lmsg; the last Segment {last.url} has the brands {last.brands}")
    if last is not None and "lmsg" in last.brands:
        report.add("P12-4-MPD-61", signalled, r.where,
                   f"the last Segment {last.url} carries lmsg; @segmentProfiles is {profiles or 'absent'}")


def starts(r: Rep) -> list[float]:
    return [s.ept / r.timescale for s in r.segments if s.ept is not None]


def frame_s(r: Rep) -> float:
    for s in r.segments:
        for f in s.fragments:
            if f.durations:
                return max(f.durations) / r.timescale
    return 0.0


def check_alignment(report: od.Report, reps: list[Rep], where: str) -> None:
    """@segmentAlignment true: the k-th Segments of all Representations start at the same time."""
    usable = [r for r in reps if r.segments]
    if len(usable) < 2:
        return
    ref = usable[0]
    problems = []
    for other in usable[1:]:
        tol = max(frame_s(ref), frame_s(other))
        for k, (a, b) in enumerate(zip(starts(ref), starts(other))):
            if abs(a - b) > tol + 1e-6:
                problems.append(f"Segment {k + 1}: {ref.rid} starts at {a:.3f} s, {other.rid} at {b:.3f} s")
                break
    msg = "; ".join(problems) if problems else f"{len(usable)} Representations: Segment start times agree"
    for sid in ("P12-2-XV-05", "P12-2-XV-10"):
        report.add(sid, not problems, where, msg)


def check_trick(report: od.Report, trick: Rep, mains: list[Rep]) -> None:
    main = next((m for m in mains if m.segments), None)
    if trick.segments and main is not None:
        ms = starts(main)
        tol = frame_s(main)
        end = ms[-1] + main.segments[-1].duration / main.timescale if ms else 0.0
        bad = [f"{s.url} starts at {t:.3f} s" for s, t in zip(trick.segments, starts(trick))
               if t < end and not any(abs(t - x) <= tol + 1e-6 for x in ms)]
        report.add("P12-11-XV-01", not bad, trick.where,
                   f"trick-mode Segments not at a Segment boundary of Main Representation {main.rid}: " + "; ".join(bad[:3])
                   if bad else f"{len(trick.segments)} trick-mode Segment(s) start at Segment boundaries of {main.rid}")
    elif trick.segments:
        report.add("P12-11-XV-01", "not-run", trick.where, "no Segment of the Main Adaptation Set available locally")
    if trick.segments:
        flags = [x for s in trick.segments for f in s.fragments for x in f.sync]
        all_sync = bool(flags) and all(flags)
        dep = attr("codingDependency", trick.el, trick.aset)
        ok = (dep == "false") == all_sync
        report.add("P12-11-XV-02", ok, trick.where,
                   f"{sum(flags)} of {len(flags)} samples are sync samples; @codingDependency is {dep or 'absent'}")


def check_thumbnails(report: od.Report, r: Rep) -> None:
    mime = attr("mimeType", r.el, r.aset) or ""
    w, h = attr("width", r.el, r.aset), attr("height", r.el, r.aset)
    if not r.paths:
        for sid in ("P12-11-MPD-09", "P12-11-MPD-12", "P12-11-XV-06"):
            report.add(sid, "not-run", r.where, "no Thumbnail Tile available locally")
        return
    kinds, sizes, biggest = [], [], 0
    for n, p in sorted(r.paths.items()):
        data = p.read_bytes()
        biggest = max(biggest, len(data))
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            kinds.append("image/png")
            sizes.append(struct.unpack_from(">II", data, 16) if len(data) >= 24 else None)
        elif data[:3] == b"\xff\xd8\xff":
            kinds.append("image/jpeg")
            sizes.append(jpeg_size(data))
        else:
            kinds.append("unknown")
            sizes.append(None)
    wrong = [f"tile {n}: {k}" for (n, _), k in zip(sorted(r.paths.items()), kinds) if k != mime]
    report.add("P12-11-MPD-09", not wrong, r.where,
               f"@mimeType {mime}; " + ("; ".join(wrong[:3]) if wrong else f"{len(kinds)} tile(s) of that format"))
    if w is None or h is None:
        report.add("P12-11-MPD-12", False, r.where, "@width or @height missing")
    else:
        off = [f"tile {n}: {s[0]}x{s[1]}" if s else f"tile {n}: size not readable"
               for (n, _), s in zip(sorted(r.paths.items()), sizes) if s != (int(w), int(h))]
        report.add("P12-11-MPD-12", not off, r.where,
                   f"@width x @height {w}x{h}; " + ("; ".join(off[:3]) if off else "every tile has that size"))
    ts = int(r.tpl.get("timescale", "1"))
    tdur = int(r.tpl["duration"]) / ts if "duration" in r.tpl else None
    bw = r.el.get("bandwidth")
    if tdur is None or bw is None:
        report.add("P12-11-XV-06", "inconclusive", r.where, "no @duration or @bandwidth")
    else:
        need = biggest * 8 / tdur
        report.add("P12-11-XV-06", int(bw) + 1e-9 >= need, r.where,
                   f"@bandwidth {bw}; largest tile {biggest} bytes over tduration {tdur:g} s needs {math.ceil(need)}")


def jpeg_size(data: bytes) -> tuple[int, int] | None:
    pos = 2
    while pos + 9 <= len(data) and data[pos] == 0xFF:
        marker, length = data[pos + 1], struct.unpack_from(">H", data, pos + 2)[0]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack_from(">HH", data, pos + 5)
            return w, h
        pos += 2 + length
    return None


def check_live_to_vod(report: od.Report, root: ET.Element, live: ET.Element) -> None:
    """P12-4-XV-37: each Representation of the converted MPD uses the template variable of the live MPD."""
    def variables(r: ET.Element) -> dict[str, str]:
        out = {}
        for p in r.findall("d:Period", NS):
            for a in p.findall("d:AdaptationSet", NS):
                for rep in a.findall("d:Representation", NS):
                    tpl = template_of([p, a, rep])
                    if tpl and tpl.get("media"):
                        out[rep.get("id", "")] = "$Time$" if "$Time" in tpl["media"] else "$Number$" if "$Number" in tpl["media"] else "none"
        return out
    conv, orig = variables(root), variables(live)
    for rid, v in sorted(conv.items()):
        if rid in orig:
            report.add("P12-4-XV-37", v == orig[rid], f"Representation[{rid}]",
                       f"live MPD uses {orig[rid]}, converted MPD uses {v}")


def run(mpd_path: Path, live_mpd: Path | None = None, max_segments: int = 200) -> od.Report:
    report = od.Report(od.load_statements(), mpd_path)
    root = ET.parse(mpd_path).getroot()
    for period, _pstart, pdur in period_bounds(root):
        pid = period.get("id", "")
        sets = period.findall("d:AdaptationSet", NS)
        loaded: dict[str, list[Rep]] = {}
        for ai, aset in enumerate(sets):
            image = aset.get("contentType") == "image" or (aset.get("mimeType") or "").startswith("image/")
            reps = []
            for ri, rep in enumerate(aset.findall("d:Representation", NS)):
                where = f"Period[{pid}]/AdaptationSet[{aset.get('id', ai)}]/Representation[{rep.get('id', ri)}]"
                r = load_rep(mpd_path, root, period, pdur, aset, rep, where, max_segments, image)
                if r is None:
                    continue
                if r.paths:
                    report.segments.update({str(p.relative_to(mpd_path.parent.resolve())).replace("\\", "/"):
                                            po.hashlib.sha256(p.read_bytes()).hexdigest() for p in r.paths.values()})
                reps.append(r)
                if image and any(e.get("schemeIdUri") == THUMBNAIL for e in rep.findall("d:EssentialProperty", NS)):
                    check_thumbnails(report, r)
                elif not image:
                    check_prft(report, r)
                    check_lmsg(report, r)
            loaded[aset.get("id", f"#{ai}")] = reps
            if aset.get("segmentAlignment") == "true" and not image:
                check_alignment(report, reps, f"Period[{pid}]/AdaptationSet[{aset.get('id', ai)}]")
        for ai, aset in enumerate(sets):
            descs = [e for e in aset.findall("d:EssentialProperty", NS) + aset.findall("d:SupplementalProperty", NS)
                     if e.get("schemeIdUri") == TRICKMODE]
            if not descs:
                continue
            mains = [r for v in (descs[0].get("value") or "").split() for r in loaded.get(v, [])]
            for trick in loaded.get(aset.get("id", f"#{ai}"), []):
                check_trick(report, trick, mains)
    if live_mpd is not None:
        check_live_to_vod(report, root, ET.parse(live_mpd).getroot())
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mpd", type=Path)
    ap.add_argument("--live-mpd", type=Path, help="the live MPD of a converted (live-to-VoD) MPD, for P12-4-XV-37")
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    ap.add_argument("--fail-on", choices=sorted(od.FAIL_LEVELS), default="fail")
    ap.add_argument("--max-segments", type=int, default=200, help="most Media Segments read per Representation")
    args = ap.parse_args(argv)
    try:
        report = run(args.mpd, args.live_mpd, args.max_segments)
    except (ET.ParseError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in report.results:
        tag = r["class"] + (f" {r['direction']}" if r["direction"] else "") + f", {r['severity']}"
        print(f"{r['outcome']:>14}  {r['statement']}@{r['rev']}  [{tag}]  {r['location']}: {r['message']}")
    print("summary:", json.dumps(report.summary(), sort_keys=True))
    if args.json:
        d = report.as_dict()
        d.update({"tool": "iopv5-part12-template-segments", "version": TOOL_VERSION})
        args.json.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    failing = od.FAIL_LEVELS[args.fail_on]
    return 1 if any(r["outcome"] in failing for r in report.results) else 0


if __name__ == "__main__":
    sys.exit(main())
