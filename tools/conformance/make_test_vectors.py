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


MPD = """<?xml version="1.0" encoding="UTF-8"?>
<MPD xmlns="urn:mpeg:dash:schema:mpd:2011" type="static" minBufferTime="PT2S"
     mediaPresentationDuration="PT8S"
     profiles="urn:mpeg:dash:profile:isoff-on-demand:2011,http://dashif.org/guidelines/dash-if-ondemand">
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

# vector -> statements that must not pass (all others that apply must pass)
EXPECTED = {
    "valid": set(),
    "two-sidx": {"P12-2-SEG-05", "P12-3-SEG-01", "P12-3-SEG-06"},
    "hierarchical-reference": {"P12-2-SEG-06", "P12-3-SEG-10"},
    "reference-id-differs": {"P12-2-SEG-06", "P12-3-SEG-11"},
    "mdhd-timescale-differs": {"P12-2-SEG-06", "P12-2-XV-01", "P12-3-SEG-12"},
    "sap-missing": {"P12-2-SEG-06", "P12-3-SEG-13"},
    "references-short": {"P12-3-SEG-06"},
    "index-range-short": {"P12-3-XV-01"},
    "segmentbase-timescale-missing": {"P12-2-XV-01"},
}


def write_all(out: Path) -> dict[str, Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths = {}
    for variant in EXPECTED:
        data, segbase = build(variant)
        seg = f"{variant}.mp4"
        (out / seg).write_bytes(data)
        mpd = out / f"{variant}.mpd"
        mpd.write_text(MPD.format(segment=seg, segbase=segbase), encoding="utf-8", newline="\n")  # LF on every platform (R12-20)
        paths[variant] = mpd
    return paths


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, p in write_all(Path(sys.argv[1])).items():
        print(name, p)
