#!/usr/bin/env python3
"""Generate the synthetic test vectors of the Part 12 on-demand proof of concept.

Usage: python tools/conformance/make_test_vectors.py OUTDIR

Each vector is an MPD plus one indexed self-initialising Segment built from scratch: ftyp, moov
(one track: tkhd, mdhd), sidx, and four moof+mdat subsegments. The boxes carry only the fields the
checks read; the media payload is filler, so the files are not playable. Negative vectors change one
property each. EXPECTED maps each vector to the statements that must not pass.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

TIMESCALE, TRACK_ID, SUBSEGMENTS, DURATION = 12800, 1, 4, 25600


def box(btype: bytes, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), btype) + payload


def full(btype: bytes, version: int, payload: bytes) -> bytes:
    return box(btype, struct.pack(">I", version << 24) + payload)


def init_segment(track_id: int = TRACK_ID, timescale: int = TIMESCALE) -> bytes:
    ftyp = box(b"ftyp", b"iso6" + struct.pack(">I", 0) + b"iso6dashcmfc")
    tkhd = full(b"tkhd", 0, struct.pack(">IIII", 0, 0, track_id, 0) + bytes(64))
    mdhd = full(b"mdhd", 0, struct.pack(">IIII", 0, 0, timescale, 0) + bytes(4))
    moov = box(b"moov", box(b"trak", tkhd + box(b"mdia", mdhd)))
    return ftyp + moov


def subsegment(seq: int) -> bytes:
    moof = box(b"moof", full(b"mfhd", 0, struct.pack(">I", seq)))
    return moof + box(b"mdat", bytes(200 + seq))


def sidx(refs: list[tuple[int, int, int, int, int]], reference_id: int = TRACK_ID,
         timescale: int = TIMESCALE) -> bytes:
    """refs: (reference_type, size, duration, starts_with_SAP, SAP_type)."""
    body = struct.pack(">IIIIHH", reference_id, timescale, 0, 0, 0, len(refs))
    for rtype, size, dur, sws, sap in refs:
        body += struct.pack(">III", (rtype << 31) | size, dur, (sws << 31) | (sap << 28))
    return full(b"sidx", 0, body)


def build(variant: str) -> tuple[bytes, str]:
    """Return (segment bytes, SegmentBase attributes and children) for a variant."""
    init = init_segment(timescale=12000 if variant == "mdhd-timescale-differs" else TIMESCALE)
    subs = [subsegment(i + 1) for i in range(SUBSEGMENTS)]
    refs = [(0, len(s), DURATION, 1, 1) for s in subs]
    if variant == "sap-missing":
        refs[2] = (0, len(subs[2]), DURATION, 0, 0)
    if variant == "hierarchical-reference":
        refs[0] = (1, len(subs[0]), DURATION, 1, 1)
    if variant == "references-short":
        refs = refs[:-1]
    ref_id = 7 if variant == "reference-id-differs" else TRACK_ID
    index = sidx(refs, reference_id=ref_id)
    extra = sidx(refs, reference_id=ref_id) if variant == "two-sidx" else b""
    media = b"".join(subs)
    if variant == "two-sidx":
        # A second index placed after the media: still a well-formed file with two top-level sidx.
        data = init + index + media + extra
    else:
        data = init + index + media
    lo, hi = len(init), len(init) + len(index) - 1
    if variant == "index-range-short":
        hi -= 12
    ts = "" if variant == "segmentbase-timescale-missing" else f' timescale="{TIMESCALE}"'
    segbase = (f'<SegmentBase{ts} indexRange="{lo}-{hi}" indexRangeExact="true">'
               f'<Initialization range="0-{len(init) - 1}"/></SegmentBase>')
    return data, segbase


ONDEMAND = "urn:mpeg:dash:profile:isoff-on-demand:2011,http://dashif.org/guidelines/dash-if-ondemand"
MPD = """<?xml version="1.0" encoding="UTF-8"?>
<MPD xmlns="urn:mpeg:dash:schema:mpd:2011" type="static" minBufferTime="PT2S"
     mediaPresentationDuration="PT8S"
     profiles="{profiles}">
  <Period id="1" start="PT0S">
    <AdaptationSet id="1" contentType="video" mimeType="video/mp4" segmentAlignment="true"
                   subsegmentAlignment="true" subsegmentStartsWithSAP="1">
      <Representation id="v1" codecs="avc1.64000d" bandwidth="100000" width="320" height="180">
        <BaseURL>{segment}</BaseURL>
        {segbase}
      </Representation>
    </AdaptationSet>
  </Period>
</MPD>
"""

# vector -> outcome of every statement that does not pass (all other applicable statements pass).
# Statements of Part 3 (P12-3-*) apply only to on-demand-profile content (R12-07).
_P3 = ("P12-3-SEG-01", "P12-3-SEG-06", "P12-3-SEG-10", "P12-3-SEG-11", "P12-3-SEG-12", "P12-3-SEG-13",
       "P12-3-XV-01", "P12-3-XV-02")
_ALL = ("P12-2-SEG-05", "P12-2-SEG-06", "P12-2-XV-01") + _P3
EXPECTED: dict[str, dict[str, str]] = {
    "valid": {},
    "two-sidx": {"P12-2-SEG-05": "fail", "P12-3-SEG-01": "fail", "P12-3-SEG-06": "fail"},
    "hierarchical-reference": {"P12-2-SEG-06": "warn", "P12-3-SEG-10": "fail"},
    "reference-id-differs": {"P12-2-SEG-06": "warn", "P12-3-SEG-11": "fail"},
    "mdhd-timescale-differs": {"P12-2-SEG-06": "warn", "P12-2-XV-01": "fail", "P12-3-SEG-12": "fail"},
    "sap-missing": {"P12-2-SEG-06": "warn", "P12-3-SEG-13": "fail"},
    "references-short": {"P12-3-SEG-06": "fail"},
    "index-range-short": {"P12-3-XV-01": "fail"},
    "segmentbase-timescale-missing": {"P12-2-XV-01": "fail"},
    # R12-07: the same Segment under a live-profile identifier: Part 2 recommendation only.
    "cmaf-profile-reference-id-differs": {"P12-2-SEG-06": "warn", **{s: "not-applicable" for s in _P3}},
    # R12-08: input not available -> not-run; index that cannot be read -> inconclusive.
    "segment-missing": {s: "not-run" for s in _ALL},
    "sidx-truncated": {"P12-3-SEG-06": "fail", **{s: "inconclusive" for s in _ALL
                                                   if s not in ("P12-2-SEG-05", "P12-3-SEG-01", "P12-3-SEG-06")}},
}
PROFILES = {"cmaf-profile-reference-id-differs": "urn:mpeg:dash:profile:cmaf:2019"}
BUILD_AS = {"cmaf-profile-reference-id-differs": "reference-id-differs"}


def write_all(out: Path) -> dict[str, Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for variant in EXPECTED:
        data, segbase = build(BUILD_AS.get(variant, variant))
        if variant == "sidx-truncated":  # cut the last reference off the sidx box (size field unchanged)
            i = data.index(b"sidx") - 4
            size = int.from_bytes(data[i:i + 4], "big")
            data = data[:i] + (size - 12).to_bytes(4, "big") + data[i + 4:i + size - 12] + data[i + size:]
        seg = f"{variant}.mp4"
        if variant != "segment-missing":
            (out / seg).write_bytes(data)
        mpd = out / f"{variant}.mpd"
        mpd.write_text(MPD.format(segment=seg, segbase=segbase, profiles=PROFILES.get(variant, ONDEMAND)),
                       encoding="utf-8", newline="\n")  # LF on every platform (R12-20)
        paths[variant] = mpd
    return paths


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, p in write_all(Path(sys.argv[1])).items():
        print(name, p)
