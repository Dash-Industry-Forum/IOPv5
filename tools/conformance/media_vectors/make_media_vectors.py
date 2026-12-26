#!/usr/bin/env python3
"""Generate the Part 12 real-media test vectors (campaigns 10 and 11).

usage: python tools/conformance/media_vectors/make_media_vectors.py OUTDIR [--index FILE] [--campaign N]

Campaign 10 defined the first 40 vectors (on-demand, live, multi-Period, live-to-VoD, low latency). Campaign 11 adds
12 vectors without changing the earlier ones: Part 11 Thumbnail Tile Adaptation Sets (th-*: JPEG and PNG tiles made
with the FFmpeg tile filter), Trick-Mode Adaptation Sets (tm-*: a 5 frame-per-second all-IDR Representation) and a
timed metadata track (meta-*: a URIMetaSampleEntry track built by this script, Part 10 signalling). --campaign sets
the vector ID prefix of the index (c<N>m:) and of the run list (C<N>M__), default 11.

Content is synthetic and free: FFmpeg lavfi test sources (testsrc2 pictures, a 1 kHz sine tone), encoded with
libx264 and the FFmpeg AAC encoder, packaged with GPAC MP4Box (DASH, CMAF brand cmfc). The MPDs are written by
this script. Negative vectors change exactly one property of a conforming vector, at the box level or in the MPD;
the change and the statements it is meant to violate are listed in VECTORS below (the vector expectations).

Output (OUTDIR):
  <vector id>/manifest.mpd and its media       one folder per vector
  _src/                                         the encoded sources (reused when present)
  vectors.tsv                                   id, MPD path, segment flag, kind, defect, statements
  index.csv                                     the vector index with expectations and the SHA-256 of each MPD
  SHA256SUMS                                    SHA-256 of every file below OUTDIR except itself

Dynamic MPDs contain the placeholders @@AST-<seconds>@@ and @@NOW@@; the campaign 10 HTTP router replaces them
at request time with T0 minus <seconds> and the current time (xs:dateTime, UTC); T0 is the time of the first
request of the MPD in a validator run. The router answers a Segment request before the Segment's availability
start time with 404, as a live origin does, and answers /utc with the time (urn:mpeg:dash:utc:http-iso:2014). A dynamic
vector whose Representations do not all have 2 s Segments has a router.json with the Segment duration of the
others (campaign 11 router). Box edits use only public box syntax; no ISO text is reproduced.

Tools: ffmpeg and MP4Box on PATH (or FFMPEG / MP4BOX). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
MP4BOX = os.environ.get("MP4BOX", "MP4Box")
VTS, ATS = 12800, 48000           # media timescales chosen by FFmpeg (video, 25 fps) and the AAC sample rate
SEG_S, N_SEG, DUR_S = 2, 10, 20   # Segment duration, Segments per Representation, content duration
DEFECT_SEG = 3                    # Segment that carries a Segment-level defect: the Conformance Software
                                  # downloads only the first three Segments of a template Representation
W0 = dt.datetime(2026, 12, 25, 0, 0, 0, tzinfo=dt.timezone.utc)  # wall clock of presentation time 0 (prft)
NTP_EPOCH = dt.datetime(1900, 1, 1, tzinfo=dt.timezone.utc)
T0_L2V = 3600                     # live-to-VoD: media time (s) at which the on-demand content starts
BIG_S = 400000                    # media time offset (s) above 2^32 / 12800: needs 64-bit tfdt and prft v1
ROUTER = "http://127.0.0.1:9010"

# --------------------------------------------------------------------------- vector table (expectations)
# id: (kind, description, defect or "", negative_for, positive_for). Statement IDs are Part 12 catalogue IDs.
VECTORS = {
    # on-demand (SegmentBase, indexed self-initialising Segment)
    "od-valid": ("ondemand", "DASH-IF On-Demand Profile: video 2 Representations + audio, SegmentBase@indexRange, one sidx", "",
                 "", "P12-2-SEG-05 P12-2-SEG-06 P12-2-XV-01 P12-3-SEG-01 P12-3-SEG-06 P12-3-SEG-07 P12-3-SEG-08 P12-3-SEG-09 "
                 "P12-3-SEG-10 P12-3-SEG-11 P12-3-SEG-12 P12-3-SEG-13 P12-3-XV-01 P12-3-XV-02 P12-3-MPD-16 P12-3-MPD-17 P12-3-MPD-22"),
    "od-index-range-short": ("ondemand", "SegmentBase@indexRange of v1 ends 16 bytes before the end of the sidx",
                             "MPD: indexRange end -16", "P12-3-XV-01", ""),
    "od-init-range-overlap": ("ondemand", "Initialization@range of v1 extends into the sidx",
                              "MPD: Initialization@range end = sidx offset + 8", "P12-3-XV-02", ""),
    "od-two-sidx": ("ondemand", "v1 carries two sidx boxes (the second a copy of the first); indexRange covers both",
                    "media: duplicated sidx, first_offset of the first adjusted", "P12-2-SEG-05 P12-3-SEG-01", ""),
    "od-sidx-gap": ("ondemand", "the last sidx reference of v1 is 64 bytes short, leaving bytes of the Segment unreferenced",
                    "media: referenced_size of the last reference -64 (file unchanged)", "P12-3-SEG-06", ""),
    "od-sidx-reftype": ("ondemand", "the first sidx reference of v1 has reference_type 1 (points to a sidx)",
                        "media: reference_type bit of reference 1 set", "P12-3-SEG-10 P12-2-SEG-06", ""),
    "od-sidx-refid": ("ondemand", "sidx reference_ID of v1 differs from the track_ID", "media: reference_ID = 7",
                      "P12-3-SEG-11 P12-2-SEG-06", ""),
    "od-sidx-timescale": ("ondemand", "sidx timescale of v1 differs from the mdhd timescale (and from SegmentBase@timescale)",
                          "media: sidx timescale = 90000", "P12-3-SEG-12 P12-2-XV-01 P12-2-SEG-06", ""),
    "od-sidx-sap": ("ondemand", "sidx reference 3 of v1 has starts_with_SAP 0 and SAP_type 0",
                    "media: SAP fields of reference 3 cleared", "P12-3-SEG-13 P12-2-SEG-06", ""),
    "od-subseg-two-fragments": ("ondemand", "v1 packaged with 1 s fragments: each 2 s subsegment holds two movie fragments",
                                "packaging: -frag 1000", "P12-3-SEG-09", ""),
    "od-elst-bframes": ("ondemand", "on-demand video with B-frames: composition offsets with an edit list (trun v0 + elst)", "",
                        "", "P12-2-SEG-01"),
    # live, SegmentTemplate
    "live-number": ("live", "static, simple addressing ($Number$, @duration), 2 video + audio, CMAF", "",
                    "", "P12-2-XV-23 P12-2-XV-26 P12-2-XV-27 P12-2-MPD-73 P12-2-MPD-74 P12-2-MPD-75 P12-2-SEG-01"),
    "live-time": ("live", "static, explicit addressing ($Time$, SegmentTimeline), 2 video + audio", "",
                  "", "P12-2-XV-23 P12-2-MPD-72 P12-2-MPD-75"),
    "live-number-dynamic": ("live", "dynamic, simple addressing, UTCTiming at the local server, LeapSecondInformation", "",
                            "", "P12-4-MPD-17 P12-4-MPD-58 P12-4-MPD-59 P12-4-MPD-60 P12-4-MPD-62 P12-4-XV-03 P12-4-XV-26"),
    "live-time-dynamic": ("live", "dynamic, explicit addressing; the last S element ends before the publish time", "",
                          "", "P12-4-XV-26 P12-4-XV-27 P12-4-XV-03"),
    "live-time-tfdt-jump": ("live", "explicit addressing; tfdt of Segment 3 of v1 is 0.2 s later than its S@t",
                            "media: tfdt +2560 in v1 Segment 3", "P12-2-XV-23", ""),
    "live-number-drift-ok": ("live", "simple addressing; every video Segment starts 0.4 s late (tfdt +5120 throughout), within 50 % (a permitted deviation, not a defect)",
                             "", "", "P12-2-XV-26 P12-2-XV-27 P12-2-XV-23"),
    "live-number-drift-bad": ("live", "simple addressing; every video Segment starts 1.2 s late (tfdt +15360 throughout), over 50 %",
                              "media: tfdt +15360 in every video Segment", "P12-2-XV-27", ""),
    "live-number-msd-short": ("live", "MPD@maxSegmentDuration PT1S while the Segments last 2 s",
                              "MPD: maxSegmentDuration PT1S", "P12-2-MPD-75", ""),
    "live-number-not-sap": ("live", "Segment 3 of v1 starts with a sample flagged as non-sync (startWithSAP 1)",
                            "media: first_sample_flags of v1 Segment 3 = non-sync", "P12-2-SEG-01", ""),
    "live-misaligned": ("live", "segmentAlignment true, but v2 has 2.4 s GOPs and Segments (v1 2 s)",
                        "media: v2 encoded with keyint 60, Segments of 2.4 s", "P12-2-XV-05 P12-2-XV-10", ""),
    "live-lmsg": ("live", "dynamic, @segmentProfiles lmsg, last Segment of each Representation carries the lmsg brand", "",
                  "", "P12-4-XV-36 P12-4-MPD-61"),
    "live-lmsg-missing": ("live", "@segmentProfiles lmsg but the last Segment of v1 lacks the lmsg brand",
                          "media: lmsg removed from the styp of the last v1 Segment", "P12-4-XV-36", ""),
    "live-lmsg-unsignalled": ("live", "the last Segment carries lmsg but @segmentProfiles is absent",
                              "MPD: @segmentProfiles removed", "P12-4-MPD-61", ""),
    # multi-Period
    "multiperiod": ("live", "static, two Periods of 10 s from one encoding; Period 2 @presentationTimeOffset 10 s, startNumber 6", "",
                    "", "P12-3-MPD-18 P12-2-XV-23 P12-2-XV-27"),
    "multiperiod-pto-wrong": ("live", "Period 2 @presentationTimeOffset 1.2 s too small for video",
                              "MPD: PTO of Period 2 video -15360", "P12-2-XV-27", ""),
    "multiperiod-start-mismatch": ("live", "Period 1 @duration PT9S while Period 2 @start is PT10S",
                                   "MPD: Period 1 @duration PT9S", "P12-3-MPD-18", ""),
    # live-to-VoD
    "l2v-live": ("live", "the live service (dynamic, SegmentTimeline, media time starts at 3600 s) before conversion", "",
                 "", "P12-4-XV-26 P12-4-XV-27"),
    "l2v-static": ("live", "the converted static MPD: Period@start removed, PTO = T0, SegmentTimeline, no TSBD/MUP, same URLs", "",
                   "", "P12-4-MPD-63 P12-4-MPD-65 P12-4-MPD-66 P12-4-MPD-68 P12-4-XV-37 P12-2-XV-23"),
    "l2v-pto-missing": ("live", "converted static MPD without @presentationTimeOffset (media starts at 3600 s)",
                        "MPD: PTO removed", "P12-4-MPD-68 P12-2-XV-23", ""),
    "l2v-tsbd-kept": ("live", "converted static MPD that keeps MPD@timeShiftBufferDepth and MPD@minimumUpdatePeriod",
                      "MPD: TSBD and MUP kept", "P12-4-MPD-65", ""),
    "l2v-urls-changed": ("live", "converted static MPD that uses $Time$ URLs where the live service used $Number$",
                         "MPD + media: $Time$ names", "P12-4-XV-37", ""),
    # low latency
    "ll-chunked": ("ll", "dynamic low-latency chunked: 4 CMAF chunks per Segment, ATO 1.5 s, ATC false, prft before every moof, "
                   "ProducerReferenceTime with the same mapping, ServiceDescription", "",
                   "", "P12-2-XV-25 P12-2-SEG-03 P12-2-SEG-04 P12-4-SEG-09 P12-4-MPD-36 P12-4-MPD-72 P12-4-MPD-79 P12-4-MPD-80 "
                   "P12-4-MPD-85 P12-4-XV-43 P12-2-MPD-63 P12-2-MPD-66 P12-2-MPD-67 P12-2-MPD-68"),
    "ll-prft-mismatch": ("ll", "prft media_time of v1 Segment 3 is 1 s off the MPD mapping",
                         "media: prft media_time +12800 in v1 Segment 3", "P12-2-XV-25", ""),
    "ll-prft-v0-truncated": ("ll", "media time above 2^32 (tfdt v1); prft version 0 with the media time truncated to 32 bits",
                             "media: prft v0, media_time mod 2^32", "P12-2-SEG-03", ""),
    "ll-prft-v1-big": ("ll", "media time above 2^32 (tfdt v1), prft version 1", "", "", "P12-2-SEG-03 P12-2-XV-25"),
    "ll-inband-no-prft": ("ll", "ProducerReferenceTime@inband true but the Segments carry no prft",
                          "media: prft removed", "P12-4-XV-43", ""),
    "ll-single-chunk": ("ll", "low-latency chunked MPD but one movie fragment per Segment",
                        "packaging: -frag 2000", "P12-4-SEG-09", ""),
    "ll-elst-prft": ("ll", "low-latency chunked with prft and a video edit list that shifts the presentation timeline by 80 ms",
                     "media: elst media_time 1024 added to the v1 init", "P12-2-SEG-04", ""),
    "ll-ato-zero-atc-false": ("ll", "@availabilityTimeComplete false with @availabilityTimeOffset 0",
                              "MPD: ATO 0", "P12-2-MPD-61 P12-4-MPD-79", ""),
    # ---- campaign 11: Part 11 (thumbnail tiles, trick modes) and a timed metadata track
    # thumbnails: static live service (v1, v2, a1 of live-number) plus a Thumbnail Tile Adaptation Set
    "th-valid": ("thumb", "Thumbnail Tile Adaptation Set: JPEG tiles, two Representations (5x1 tiles of 320x180 every 10 s; "
                 "10x1 tiles of 160x90 every 20 s), $Number$ and @duration, no Initialization Segment", "",
                 "", "P12-11-MPD-05 P12-11-MPD-06 P12-11-MPD-07 P12-11-MPD-08 P12-11-MPD-09 P12-11-MPD-10 P12-11-MPD-11 "
                 "P12-11-MPD-12 P12-11-MPD-13 P12-11-XV-06 P12-11-SEG-01"),
    "th-png": ("thumb", "Thumbnail Tile Adaptation Set with PNG tiles and @mimeType image/png", "",
               "", "P12-11-MPD-05 P12-11-MPD-07 P12-11-MPD-08 P12-11-MPD-09 P12-11-MPD-10 P12-11-MPD-11 P12-11-MPD-12 "
               "P12-11-XV-06"),
    "th-mime-mismatch": ("thumb", "@mimeType image/jpeg but the tiles are PNG images", "media: PNG tiles under image/jpeg",
                         "P12-11-MPD-09", ""),
    "th-size-mismatch": ("thumb", "@width 1280 while the tiles are 1600 pixels wide (the MPD attributes are present)",
                         "MPD: @width 1280", "P12-11-MPD-12", ""),
    "th-bandwidth-low": ("thumb", "@bandwidth half of the largest tile size in bits divided by tduration",
                         "MPD: @bandwidth / 2", "P12-11-XV-06", ""),
    # trick modes: static live service plus a Trick-Mode Adaptation Set (5 frames per second, every picture an IDR)
    "tm-valid": ("trick", "Trick-Mode Adaptation Set (EssentialProperty trickmode naming the Main Adaptation Set 1): one "
                 "Representation at 5 frames per second, every sample a SAP of type 1, @codingDependency false, "
                 "@maxPlayoutRate 5, 2 s Segments aligned with the main ones", "",
                 "", "P12-11-MPD-01 P12-11-MPD-02 P12-11-MPD-03 P12-11-XV-01 P12-11-XV-02"),
    "tm-misaligned": ("trick", "trick-mode Segments start 0.4 s later than the main Segments (tfdt +0.4 s throughout)",
                      "media: tfdt +0.4 s in every trick-mode Segment", "P12-11-XV-01", ""),
    "tm-coding-dependency-true": ("trick", "@codingDependency true although every trick-mode sample is a SAP of type 1",
                                  "MPD: @codingDependency true", "P12-11-XV-02", ""),
    "tm-live": ("trick", "dynamic live service: trick-mode Segments of 8 s, each aggregating four main Segments", "",
                "", "P12-11-MPD-01 P12-11-MPD-02 P12-11-XV-01 P12-11-XV-03 P12-11-XV-04"),
    "tm-live-duration-3s": ("trick", "dynamic live service: trick-mode Segments of 3 s with main Segments of 2 s",
                            "packaging: trick-mode Segments of 3 s", "P12-11-XV-04", ""),
    # timed metadata track (Part 10 MPD signalling; Part 11 adds no rule). Editor decision Q3 (campaign 12): the
    # approved technical correction of Part 10 requires @contentType application; P12-10-MPD-01 is experimental until
    # the corrected Part 10 is published, so meta-urim (the published Part 10 5.0.0 signalling) is never failed by it.
    "meta-urim": ("meta", "timed metadata Adaptation Set as in the published Part 10 5.0.0 (contentType meta, codecs urim, "
                  "metadataconfiguration descriptor) with a URIMetaSampleEntry track, one sample per 2 s Segment",
                  "MPD: @contentType meta (published Part 10 5.0.0; application after the approved correction Q3)",
                  "P12-10-MPD-01", ""),
    "meta-urim-application": ("meta", "the same timed metadata track with @contentType application (Part 10 as corrected "
                              "by decision Q3; schema-valid)", "", "", "P12-10-MPD-01"),
}


# --------------------------------------------------------------------------- tools

def run(cmd: list[str], cwd: Path | None = None) -> None:
    p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        raise SystemExit(f"command failed ({p.returncode}): {' '.join(cmd)}\n{p.stderr[-2000:]}")


def encode(src: Path) -> dict[str, Path]:
    src.mkdir(parents=True, exist_ok=True)
    x264 = ["-c:v", "libx264", "-profile:v", "main", "-preset", "veryfast", "-sc_threshold", "0", "-pix_fmt", "yuv420p",
            "-an", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-threads", "1"]
    jobs = {
        "v1": ["-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25", "-t", str(DUR_S)] + x264
              + ["-b:v", "200k", "-g", "50", "-keyint_min", "50", "-bf", "0"],
        "v2": ["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=25", "-t", str(DUR_S)] + x264
              + ["-b:v", "400k", "-g", "50", "-keyint_min", "50", "-bf", "0"],
        "v2g": ["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=25", "-t", str(DUR_S)] + x264
               + ["-b:v", "400k", "-g", "60", "-keyint_min", "60", "-bf", "0"],
        "vb": ["-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25", "-t", str(DUR_S)] + x264
              + ["-b:v", "200k", "-g", "50", "-keyint_min", "50", "-bf", "2"],
        "a1": ["-f", "lavfi", "-i", "sine=frequency=1000:sample_rate=48000", "-t", str(DUR_S), "-c:a", "aac", "-b:a", "64k",
               "-ac", "1", "-fflags", "+bitexact", "-flags:a", "+bitexact"],
        # campaign 11: trick-mode video, 5 frames per second, every picture an IDR picture (SAP type 1)
        "vt": ["-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25", "-t", str(DUR_S), "-vf", "fps=5"] + x264
              + ["-b:v", "150k", "-g", "1", "-keyint_min", "1", "-bf", "0"],
    }
    out = {}
    for name, args in jobs.items():
        f = src / f"{name}.mp4"
        if not f.exists():
            run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + args + [str(f)])
        out[name] = f
    return out


def package(dst: Path, inputs: list[tuple[Path, str, str]], profile: str, frag_ms: int = 2000, seg_ms: int = 2000,
            name: str = "$RepresentationID$/$Number$") -> Path:
    """MP4Box DASH packaging; inputs (file, kind, Representation id). Returns the folder."""
    dst.mkdir(parents=True, exist_ok=True)
    args = [MP4BOX, "-quiet", "-dash", str(seg_ms), "-frag", str(frag_ms), "-rap", "-profile", profile, "--cmaf=cmfc"]
    if profile == "live":
        args += ["-subsegs-per-sidx", "-1", "-segment-name", name]
    args += ["-out", str(dst / "gpac.mpd")]
    args += [f"{f.as_posix()}#{k}:id={rid}" for f, k, rid in inputs]
    run(args)
    (dst / "gpac.mpd").unlink()
    for d in dst.iterdir():  # MP4Box names the init segment of the template "<RepresentationID>/.mp4"
        if d.is_dir() and (d / ".mp4").exists():
            (d / ".mp4").rename(d / "init.mp4")
    for f in list(dst.rglob("*.mp4")):  # init segments and on-demand files: no wall-clock times (reproducible bytes)
        f.write_bytes(zero_times(f.read_bytes()))
    for f in list(dst.rglob("*.m4s")):
        # campaign 11 (V-2): MP4Box marks the last Segment of every live packaging with the lmsg brand; without
        # @segmentProfiles lmsg that is the defect of live-lmsg-unsignalled (P4-R203), and it hid the defect of
        # live-lmsg-missing. The brand is removed here and added only where a vector needs it.
        data = f.read_bytes()
        if find(data, ["styp"]):
            f.write_bytes(set_styp(data, remove=[b"lmsg"]))
    if (dst / "a1" / "init.mp4").exists():
        # the AAC encoder delay edit list of the audio track is removed, so that the earliest presentation time of
        # every audio Segment equals its tfdt and the SegmentTimeline can be written from the tfdt values
        f = dst / "a1" / "init.mp4"
        f.write_bytes(remove_edts(f.read_bytes()))
    return dst


# --------------------------------------------------------------------------- boxes

def boxes(d: bytes, start: int = 0, end: int | None = None):
    end = len(d) if end is None else end
    pos = start
    while pos + 8 <= end:
        size, t = struct.unpack_from(">I4s", d, pos)
        hdr = 8
        if size == 1:
            size, hdr = struct.unpack_from(">Q", d, pos + 8)[0], 16
        elif size == 0:
            size = end - pos
        yield t.decode("latin-1"), pos, size, hdr
        pos += size


def find(d: bytes, path: list[str], start: int = 0, end: int | None = None):
    """All (offset, size, header) of boxes at path below [start, end)."""
    out = []
    for t, off, size, hdr in boxes(d, start, end):
        if t == path[0]:
            out += [(off, size, hdr)] if len(path) == 1 else find(d, path[1:], off + hdr, off + size)
    return out


def mkbox(t: bytes, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), t) + payload


def mkfull(t: bytes, version: int, flags: int, payload: bytes) -> bytes:
    return mkbox(t, struct.pack(">I", (version << 24) | flags) + payload)


def add_size(d: bytearray, off: int, delta: int) -> None:
    struct.pack_into(">I", d, off, struct.unpack_from(">I", d, off)[0] + delta)


def set_tfdt(seg: bytes, fn) -> bytes:
    """Rewrite baseMediaDecodeTime of every moof with fn(old); upgrades tfdt to version 1 where needed."""
    d = bytearray(seg)
    pos = 0
    while True:
        moofs = [(o, s, h) for t, o, s, h in boxes(bytes(d)) if t == "moof" and o >= pos]
        if not moofs:
            break
        mo, ms, mh = moofs[0]
        traf = find(bytes(d), ["traf"], mo + mh, mo + ms)[0]
        to, ts_, th = find(bytes(d), ["tfdt"], traf[0] + traf[2], traf[0] + traf[1])[0]
        ver = d[to + 8]
        old = struct.unpack_from(">Q" if ver else ">I", d, to + 12)[0]
        new = fn(old)
        if ver == 1:
            struct.pack_into(">Q", d, to + 12, new)
            grow = 0
        elif new < 2 ** 32:
            struct.pack_into(">I", d, to + 12, new)
            grow = 0
        else:
            d[to:to + ts_] = mkfull(b"tfdt", 1, 0, struct.pack(">Q", new))
            grow = 4
            add_size(d, traf[0], 4)
            add_size(d, mo, 4)
            for tro, trs, trh in find(bytes(d), ["trun"], traf[0] + traf[2], traf[0] + traf[1] + 4):
                if struct.unpack_from(">I", d, tro + 8)[0] & 1:  # data_offset present
                    struct.pack_into(">i", d, tro + 16, struct.unpack_from(">i", d, tro + 16)[0] + 4)
        pos = mo + ms + grow
    return bytes(d)


def tfdts(seg: bytes) -> list[int]:
    out = []
    for mo, ms, mh in find(seg, ["moof"]):
        for to, _, _ in find(seg, ["traf", "tfdt"], mo + mh, mo + ms):
            out.append(struct.unpack_from(">Q" if seg[to + 8] else ">I", seg, to + 12)[0])
    return out


def set_first_sample_non_sync(seg: bytes) -> bytes:
    d = bytearray(seg)
    mo, ms, mh = find(seg, ["moof"])[0]
    tro = find(seg, ["traf", "trun"], mo + mh, mo + ms)[0][0]
    flags = struct.unpack_from(">I", d, tro + 8)[0] & 0xFFFFFF
    if not flags & 4:
        raise SystemExit("trun without first_sample_flags")
    off = tro + 16 + (4 if flags & 1 else 0)
    struct.pack_into(">I", d, off, 0x01010000)  # sample_depends_on 1, sample_is_non_sync_sample 1
    return bytes(d)


def ntp(t: dt.datetime) -> int:
    s = (t - NTP_EPOCH).total_seconds()
    return (int(s) << 32) | int((s - int(s)) * 2 ** 32)


def add_prft(seg: bytes, timescale: int, version: int = 1, media_shift: int = 0, wall_shift_s: float = 0.0,
             truncate: bool = False) -> bytes:
    """Insert a prft before every moof: wall clock W0 + tfdt/timescale (the MPD mapping), media_time = tfdt."""
    out, last = bytearray(), 0
    for mo, ms, mh in find(seg, ["moof"]):
        bmdt = tfdts(seg[mo:mo + ms])[0]
        wall = W0 + dt.timedelta(seconds=bmdt / timescale - wall_shift_s)
        mt = bmdt + media_shift
        if version == 0:
            payload = struct.pack(">IQI", 1, ntp(wall), mt % 2 ** 32 if truncate else mt)
        else:
            payload = struct.pack(">IQQ", 1, ntp(wall), mt)
        out += seg[last:mo] + mkfull(b"prft", version, 0, payload)
        last = mo
    out += seg[last:]
    return bytes(out)


def set_styp(seg: bytes, add: list[bytes] = (), remove: list[bytes] = ()) -> bytes:
    so, ss, sh = find(seg, ["styp"])[0]
    major, minor = seg[so + 8:so + 12], seg[so + 12:so + 16]
    compat = [seg[i:i + 4] for i in range(so + 16, so + ss, 4)]
    compat = [b for b in compat if b not in remove] + [b for b in add if b not in compat]
    return seg[:so] + mkbox(b"styp", major + minor + b"".join(compat)) + seg[so + ss:]


def add_elst(init: bytes, media_time: int, mvhd_duration: int = 0) -> bytes:
    """Insert edts/elst (one entry, segment_duration 0, media_time) into the first trak of the init segment."""
    d = bytearray(init)
    mo, ms, mh = find(init, ["moov"])[0]
    tko, tks, tkh = find(init, ["trak"], mo + mh, mo + ms)[0]
    if find(init, ["edts"], tko + tkh, tko + tks):
        raise SystemExit("init already has an edit list")
    mdia = find(init, ["mdia"], tko + tkh, tko + tks)[0][0]
    edts = mkbox(b"edts", mkfull(b"elst", 0, 0, struct.pack(">IIiHH", 1, mvhd_duration, media_time, 1, 0)))
    d[mdia:mdia] = edts
    add_size(d, tko, len(edts))
    add_size(d, mo, len(edts))
    return bytes(d)


def zero_times(data: bytes) -> bytes:
    """Set creation_time and modification_time of mvhd, tkhd and mdhd to 0: MP4Box writes the packaging time there,
    which would make every run produce different bytes."""
    d = bytearray(data)
    for path in (["moov", "mvhd"], ["moov", "trak", "tkhd"], ["moov", "trak", "mdia", "mdhd"]):
        for o, s, h in find(data, path):
            n = 8 if d[o + h] == 1 else 4
            d[o + h + 4:o + h + 4 + 2 * n] = bytes(2 * n)
    return bytes(d)


def remove_edts(init: bytes) -> bytes:
    """Remove the edts box of the first trak (the AAC encoder delay edit list of the audio track)."""
    d = bytearray(init)
    mo, ms, mh = find(init, ["moov"])[0]
    tko, tks, tkh = find(init, ["trak"], mo + mh, mo + ms)[0]
    e = find(init, ["edts"], tko + tkh, tko + tks)
    if not e:
        return init
    eo, es, _ = e[0]
    del d[eo:eo + es]
    add_size(d, tko, -es)
    add_size(d, mo, -es)
    return bytes(d)


def sidx_at(d: bytes) -> tuple[int, int]:
    o, s, h = find(d, ["sidx"])[0]
    return o, s


def sidx_fields(d: bytes) -> dict:
    o, s = sidx_at(d)
    ver = d[o + 8]
    p = o + 12
    ref_id, ts = struct.unpack_from(">II", d, p)
    p += 8
    ept, first = struct.unpack_from(">QQ" if ver else ">II", d, p)
    p += 16 if ver else 8
    count = struct.unpack_from(">H", d, p + 2)[0]
    return {"offset": o, "size": s, "version": ver, "refs": p + 4, "count": count, "ref_id_at": o + 12,
            "ts_at": o + 16, "first_at": o + 20 + (8 if ver else 4), "first_len": 8 if ver else 4}


# --------------------------------------------------------------------------- campaign 11: Part 11 and metadata media

TH_REPS = [  # Representation id, thumbnail size, grid (htiles x vtiles), tduration (s)
    ("th1", 320, 180, (5, 1), 10),
    ("th2", 160, 90, (10, 1), 20),
]
META_TS, META_URI = 1000, "tag:example.com,2026:iopv5-c11:test-metadata"


def thumbnail_tiles(src: Path, fmt: str, rid: str, w: int, h: int, grid: tuple[int, int], tdur: int) -> Path:
    """Thumbnail Tiles of the synthetic picture: one thumbnail every tdur / (htiles x vtiles) seconds, combined
    left to right, row by row, into one JPEG or PNG image per tile (FFmpeg fps and tile filters)."""
    folder = src / f"tiles-{fmt}-{rid}"
    if folder.is_dir() and any(folder.iterdir()):
        return folder
    folder.mkdir(parents=True, exist_ok=True)
    per = tdur / (grid[0] * grid[1])
    codec = ["-c:v", "mjpeg", "-q:v", "5", "-pix_fmt", "yuvj420p"] if fmt == "jpg" else ["-c:v", "png", "-pix_fmt", "rgb24"]
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=25",
         "-t", str(DUR_S), "-vf", f"scale={w}:{h},fps=1/{per:g},tile={grid[0]}x{grid[1]}", "-fflags", "+bitexact",
         "-flags:v", "+bitexact", "-threads", "1"] + codec + ["-start_number", "1", str(folder / f"tile%d.{fmt}")])
    return folder


def image_size(data: bytes) -> tuple[int, int]:
    """Pixel size of a PNG (IHDR) or baseline JPEG (SOF0/SOF2) image."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack_from(">II", data, 16)
    pos = 2
    while pos + 4 <= len(data):
        marker, length = data[pos + 1], struct.unpack_from(">H", data, pos + 2)[0]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack_from(">HH", data, pos + 5)
            return w, h
        pos += 2 + length
    raise SystemExit("image size not found")


def init_info(init: bytes) -> tuple[str, int]:
    """RFC 6381 codecs string of an AVC init segment (from avcC) and its media timescale (mdhd)."""
    mo, ms, mh = find(init, ["moov"])[0]
    md = find(init, ["trak", "mdia", "mdhd"], mo + mh, mo + ms)[0]
    ver = init[md[0] + 8]
    ts = struct.unpack_from(">I", init, md[0] + 12 + (16 if ver else 8))[0]
    i = init.find(b"avcC")
    return f"avc1.{init[i + 5]:02X}{init[i + 6]:02X}{init[i + 7]:02X}", ts


def metadata_init(timescale: int = META_TS, uri: str = META_URI) -> bytes:
    """Initialization Segment of a timed metadata track (handler meta, null media header, URIMetaSampleEntry)."""
    matrix = struct.pack(">9I", 0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000)
    mvhd = mkfull(b"mvhd", 0, 0, struct.pack(">IIIIIH10x", 0, 0, timescale, 0, 0x10000, 0x100) + matrix + bytes(24)
                  + struct.pack(">I", 2))
    tkhd = mkfull(b"tkhd", 0, 3, struct.pack(">IIIII8xHHH2x", 0, 0, 1, 0, 0, 0, 0, 0) + matrix + struct.pack(">II", 0, 0))
    mdhd = mkfull(b"mdhd", 0, 0, struct.pack(">IIIIHH", 0, 0, timescale, 0, 0x55C4, 0))  # language und
    hdlr = mkfull(b"hdlr", 0, 0, struct.pack(">I4s12x", 0, b"meta") + b"IOPv5 c11 metadata\x00")
    urim = mkbox(b"urim", bytes(6) + struct.pack(">H", 1) + mkfull(b"uri ", 0, 0, uri.encode("utf-8") + b"\x00"))
    stbl = mkbox(b"stbl", mkfull(b"stsd", 0, 0, struct.pack(">I", 1) + urim) + mkfull(b"stts", 0, 0, struct.pack(">I", 0))
                 + mkfull(b"stsc", 0, 0, struct.pack(">I", 0)) + mkfull(b"stsz", 0, 0, struct.pack(">II", 0, 0))
                 + mkfull(b"stco", 0, 0, struct.pack(">I", 0)))
    minf = mkbox(b"minf", mkfull(b"nmhd", 0, 0, b"") + mkbox(b"dinf", mkfull(b"dref", 0, 0, struct.pack(">I", 1)
                                                                              + mkfull(b"url ", 0, 1, b""))) + stbl)
    trak = mkbox(b"trak", tkhd + mkbox(b"mdia", mdhd + hdlr + minf))
    mvex = mkbox(b"mvex", mkfull(b"trex", 0, 0, struct.pack(">IIIII", 1, 1, 0, 0, 0)))
    ftyp = mkbox(b"ftyp", b"cmfc" + struct.pack(">I", 0) + b"iso6cmfc")
    return ftyp + mkbox(b"moov", mvhd + trak + mvex)


def metadata_segment(k: int, styp: bytes, duration: int = SEG_S * META_TS) -> bytes:
    """Media Segment k (1-based) of the metadata track: one sync sample of `duration` ticks."""
    payload = f"IOPv5 campaign 11 test metadata, sample {k}\n".encode("ascii")
    tfhd = mkfull(b"tfhd", 0, 0x020000, struct.pack(">I", 1))
    tfdt = mkfull(b"tfdt", 1, 0, struct.pack(">Q", (k - 1) * duration))
    trun = mkfull(b"trun", 0, 0x000305, struct.pack(">IiIII", 1, 0, 0x02000000, duration, len(payload)))
    moof = mkbox(b"moof", mkfull(b"mfhd", 0, 0, struct.pack(">I", k)) + mkbox(b"traf", tfhd + tfdt + trun))
    d = bytearray(moof)
    tro = find(bytes(d), ["moof", "traf", "trun"])[0][0]
    struct.pack_into(">i", d, tro + 16, len(moof) + 8)
    return styp + bytes(d) + mkbox(b"mdat", payload)


# --------------------------------------------------------------------------- MPD text

def mpd(attrs: str, body: str, profiles: str) -> str:
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<MPD xmlns="urn:mpeg:dash:schema:mpd:2011" profiles="{profiles}" '
            f'{attrs}>\n{body}</MPD>\n')


PROF_LIVE = "urn:mpeg:dash:profile:isoff-live:2011,urn:mpeg:dash:profile:cmaf:2019"
PROF_OD = "urn:mpeg:dash:profile:isoff-on-demand:2011,http://dashif.org/guidelines/dash-if-ondemand"
PROF_LL = "urn:mpeg:dash:profile:isoff-live:2011,urn:mpeg:dash:profile:cmaf:2019,http://www.dashif.org/guidelines/low-latency-live-v5"
UTC = f'<UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="{ROUTER}/utc"/>'
VREPS = [("v1", "avc1.4D400D", 320, 180, 210000), ("v2", "avc1.4D401E", 640, 360, 420000)]


def timeline(durs: list[int], t0: int = 0) -> str:
    out, i = [], 0
    while i < len(durs):
        j = i
        while j + 1 < len(durs) and durs[j + 1] == durs[i]:
            j += 1
        r = f' r="{j - i}"' if j > i else ""
        out.append(f'<S{f" t={chr(34)}{t0}{chr(34)}" if i == 0 else ""} d="{durs[i]}"{r}/>')
        i = j + 1
    return "<SegmentTimeline>" + "".join(out) + "</SegmentTimeline>"


def seg_durations(folder: Path, rid: str, ts: int, n: int = N_SEG, names: str = "{n}.m4s") -> list[int]:
    starts = [tfdts((folder / rid / names.format(n=k)).read_bytes())[0] for k in range(1, n + 1)]
    end = starts[-1] + round(SEG_S * ts) if ts == VTS else None
    durs = [b - a for a, b in zip(starts, starts[1:])]
    if end is None:  # audio: last Segment ends at the total sample duration of the content (1024 per AAC frame)
        last = folder / rid / names.format(n=n)
        end = starts[-1] + sample_total(last.read_bytes())
    durs.append(end - starts[-1])
    return durs


def sample_total(seg: bytes) -> int:
    """Sum of the sample durations of a Segment (trun durations, else tfhd default)."""
    total = 0
    for mo, ms, mh in find(seg, ["moof"]):
        tf = find(seg, ["traf", "tfhd"], mo + mh, mo + ms)[0][0]
        tflags = struct.unpack_from(">I", seg, tf + 8)[0] & 0xFFFFFF
        p = tf + 16
        if tflags & 1:
            p += 8
        if tflags & 2:
            p += 4
        default = struct.unpack_from(">I", seg, p)[0] if tflags & 8 else 0
        for tro, _, _ in find(seg, ["traf", "trun"], mo + mh, mo + ms):
            fl = struct.unpack_from(">I", seg, tro + 8)[0] & 0xFFFFFF
            cnt = struct.unpack_from(">I", seg, tro + 12)[0]
            q = tro + 16 + (4 if fl & 1 else 0) + (4 if fl & 4 else 0)
            per = sum(4 for b in (0x100, 0x200, 0x400, 0x800) if fl & b)
            for i in range(cnt):
                total += struct.unpack_from(">I", seg, q + i * per)[0] if fl & 0x100 else default
    return total


def video_as(template: str, reps=VREPS, as_attrs: str = 'segmentAlignment="true" startWithSAP="1"', rep_extra: dict | None = None,
             as_children: str = "", as_id: int = 1) -> str:
    reps_x = "".join(f'      <Representation id="{r}" bandwidth="{bw}" codecs="{c}" width="{w}" height="{h}" sar="1:1"'
                     f'{(rep_extra or {}).get(r, ("", ""))[0]}>{(rep_extra or {}).get(r, ("", ""))[1]}</Representation>\n'
                     for r, c, w, h, bw in reps)
    mx = f'maxWidth="{max(r[2] for r in reps)}" maxHeight="{max(r[3] for r in reps)}"'
    return (f'    <AdaptationSet id="{as_id}" contentType="video" mimeType="video/mp4" frameRate="25" par="16:9" {mx} {as_attrs}>\n'
            f'{as_children}      {template}\n{reps_x}    </AdaptationSet>\n')


def audio_as(template: str, as_attrs: str = 'segmentAlignment="true" startWithSAP="1"', as_children: str = "", as_id: int = 2,
             rep_attrs: str = "") -> str:
    return (f'    <AdaptationSet id="{as_id}" contentType="audio" mimeType="audio/mp4" lang="en" {as_attrs}>\n{as_children}'
            f'      {template}\n      <Representation id="a1" bandwidth="70000" codecs="mp4a.40.2" audioSamplingRate="48000"{rep_attrs}>'
            '<AudioChannelConfiguration schemeIdUri="urn:mpeg:dash:23003:3:audio_channel_configuration:2011" value="1"/>'
            '</Representation>\n    </AdaptationSet>\n')


def tpl_number(ts: int, extra: str = "", start: int = 1, pto: int = 0, media: str = "$RepresentationID$/$Number$.m4s") -> str:
    p = f' presentationTimeOffset="{pto}"' if pto else ""
    return (f'<SegmentTemplate timescale="{ts}" duration="{SEG_S * ts}" startNumber="{start}"{p} '
            f'initialization="$RepresentationID$/init.mp4" media="{media}"{extra}/>')


def tpl_time(ts: int, tl: str, extra: str = "", pto: int = 0, media: str = "$RepresentationID$/t$Time$.m4s", start: int = 0) -> str:
    p = f' presentationTimeOffset="{pto}"' if pto else ""
    s = f' startNumber="{start}"' if start else ""
    return (f'<SegmentTemplate timescale="{ts}"{p}{s} initialization="$RepresentationID$/init.mp4" media="{media}"{extra}>'
            f'{tl}</SegmentTemplate>')


# --------------------------------------------------------------------------- builders

def copy_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def edit(path: Path, fn) -> None:
    path.write_bytes(fn(path.read_bytes()))


def time_copies(folder: Path, rid: str, n: int = N_SEG) -> list[int]:
    """Add t<tfdt>.m4s copies of the numbered Segments (for $Time$ addressing); returns the tfdts."""
    out = []
    for k in range(1, n + 1):
        data = (folder / rid / f"{k}.m4s").read_bytes()
        t = tfdts(data)[0]
        (folder / rid / f"t{t}.m4s").write_bytes(data)
        out.append(t)
    return out


def build_all(out: Path) -> dict[str, str]:
    src = encode(out / "_src")
    pkg = out / "_pkg"
    if pkg.exists():
        shutil.rmtree(pkg)
    live = package(pkg / "live", [(src["v1"], "video", "v1"), (src["v2"], "video", "v2"), (src["a1"], "audio", "a1")], "live")
    ll = package(pkg / "ll", [(src["v1"], "video", "v1"), (src["v2"], "video", "v2"), (src["a1"], "audio", "a1")], "live", frag_ms=500)
    ll1 = package(pkg / "ll1", [(src["v1"], "video", "v1"), (src["v2"], "video", "v2"), (src["a1"], "audio", "a1")], "live")
    mis = package(pkg / "mis", [(src["v2g"], "video", "v2")], "live", seg_ms=2400, frag_ms=2400)
    od = package(pkg / "od", [(src["v1"], "video", "v1"), (src["v2"], "video", "v2"), (src["a1"], "audio", "a1")], "onDemand")
    od2 = package(pkg / "od2", [(src["v1"], "video", "v1")], "onDemand", frag_ms=1000)
    odb = package(pkg / "odb", [(src["vb"], "video", "v1")], "onDemand")
    made: dict[str, str] = {}

    def static_live_attrs(extra: str = "") -> str:
        return f'type="static" mediaPresentationDuration="PT{DUR_S}S" minBufferTime="PT2S" maxSegmentDuration="PT2.1S"{extra}'

    def dyn_attrs(extra: str = "", back: float = 16) -> str:
        # AST = T0 - 16 s, T0 being the first MPD request of the run (router): Segments 1 to 8 are available then
        # (also with the 1.5 s offset of the low-latency vectors), 9 and 10 within the next 4 s, and no Segment
        # beyond the last file becomes available within 5.5 s
        return (f'type="dynamic" availabilityStartTime="@@AST-{back}@@" publishTime="@@NOW@@" minimumUpdatePeriod="PT2S" '
                f'timeShiftBufferDepth="PT30S" suggestedPresentationDelay="PT4S" minBufferTime="PT2S" maxSegmentDuration="PT2.1S"{extra}')

    def write(vid: str, text: str) -> None:
        (out / vid / "manifest.mpd").write_text(text, encoding="utf-8", newline="\n")
        made[vid] = text

    # ---------------- on-demand
    def od_mpd(folder: Path, files: dict[str, str], ranges: dict[str, tuple[str, str]], ts_override: dict | None = None) -> str:
        def rep(rid, codecs, w, h, bw):
            ir, init = ranges[rid]
            ts = (ts_override or {}).get(rid, VTS)
            return (f'      <Representation id="{rid}" bandwidth="{bw}" codecs="{codecs}" width="{w}" height="{h}" sar="1:1">'
                    f'<BaseURL>{files[rid]}</BaseURL><SegmentBase timescale="{ts}" indexRange="{ir}">'
                    f'<Initialization range="{init}"/></SegmentBase></Representation>\n')
        vids = [r for r in VREPS if r[0] in files]
        body = (f'  <Period id="p0" duration="PT{DUR_S}S">\n'
                f'    <AdaptationSet id="1" contentType="video" mimeType="video/mp4" frameRate="25" par="16:9" '
                f'maxWidth="{max(r[2] for r in vids)}" maxHeight="{max(r[3] for r in vids)}" '
                'subsegmentAlignment="true" subsegmentStartsWithSAP="1">\n' + "".join(rep(*r) for r in vids) + '    </AdaptationSet>\n')
        if "a1" in files:
            ir, init = ranges["a1"]
            body += ('    <AdaptationSet id="2" contentType="audio" mimeType="audio/mp4" lang="en" subsegmentAlignment="true" '
                     'subsegmentStartsWithSAP="1">\n      <Representation id="a1" bandwidth="70000" codecs="mp4a.40.2" '
                     f'audioSamplingRate="48000"><AudioChannelConfiguration schemeIdUri="urn:mpeg:dash:23003:3:audio_channel_'
                     f'configuration:2011" value="1"/><BaseURL>{files["a1"]}</BaseURL><SegmentBase timescale="{ATS}" '
                     f'indexRange="{ir}"><Initialization range="{init}"/></SegmentBase></Representation>\n    </AdaptationSet>\n')
        body += "  </Period>\n"
        return mpd(f'type="static" mediaPresentationDuration="PT{DUR_S}S" minBufferTime="PT2S"', body, PROF_OD)

    def ranges_of(folder: Path, files: dict[str, str]) -> dict[str, tuple[str, str]]:
        r = {}
        for rid, f in files.items():
            d = (folder / f).read_bytes()
            sidxs = find(d, ["sidx"])
            moov = find(d, ["moov"])[0]
            r[rid] = (f"{sidxs[0][0]}-{sidxs[-1][0] + sidxs[-1][1] - 1}", f"0-{moov[0] + moov[1] - 1}")
        return r

    od_files = {"v1": "v1_dashinit.mp4", "v2": "v2_dashinit.mp4", "a1": "a1_dashinit.mp4"}
    for vid in [k for k in VECTORS if VECTORS[k][0] == "ondemand"]:
        folder = out / vid
        if vid == "od-subseg-two-fragments":
            copy_tree(od2, folder)
            files = {"v1": "v1_dashinit.mp4"}
        elif vid == "od-elst-bframes":
            copy_tree(odb, folder)
            (folder / "vb_dashinit.mp4").rename(folder / "v1_dashinit.mp4")
            files = {"v1": "v1_dashinit.mp4"}
        else:
            copy_tree(od, folder)
            files = dict(od_files)
        v1 = folder / "v1_dashinit.mp4"
        if vid == "od-two-sidx":
            d = bytearray(v1.read_bytes())
            f = sidx_fields(bytes(d))
            sb = bytes(d[f["offset"]:f["offset"] + f["size"]])
            struct.pack_into(">I" if f["first_len"] == 4 else ">Q", d, f["first_at"], len(sb))  # first sidx skips the copy
            d[f["offset"] + f["size"]:f["offset"] + f["size"]] = sb
            v1.write_bytes(bytes(d))
        elif vid in ("od-sidx-gap", "od-sidx-reftype", "od-sidx-refid", "od-sidx-timescale", "od-sidx-sap"):
            d = bytearray(v1.read_bytes())
            f = sidx_fields(bytes(d))
            ref = lambda i: f["refs"] + 12 * i  # noqa: E731
            if vid == "od-sidx-gap":
                last = ref(f["count"] - 1)
                struct.pack_into(">I", d, last, struct.unpack_from(">I", d, last)[0] - 64)
            elif vid == "od-sidx-reftype":
                struct.pack_into(">I", d, ref(0), struct.unpack_from(">I", d, ref(0))[0] | 0x80000000)
            elif vid == "od-sidx-refid":
                struct.pack_into(">I", d, f["ref_id_at"], 7)
            elif vid == "od-sidx-timescale":
                struct.pack_into(">I", d, f["ts_at"], 90000)
            else:
                struct.pack_into(">I", d, ref(2) + 8, 0)
            v1.write_bytes(bytes(d))
        rng = ranges_of(folder, files)
        if vid == "od-index-range-short":
            a, b = rng["v1"][0].split("-")
            rng["v1"] = (f"{a}-{int(b) - 16}", rng["v1"][1])
        if vid == "od-init-range-overlap":
            a = int(rng["v1"][0].split("-")[0])
            rng["v1"] = (rng["v1"][0], f"0-{a + 8}")
        write(vid, od_mpd(folder, files, rng))

    # ---------------- live, simple and explicit addressing
    def live_static(vid: str, folder: Path, mode: str, msd: str = "PT2.1S", v_extra: dict | None = None) -> str:
        if mode == "number":
            vt, at = tpl_number(VTS), tpl_number(ATS)
        else:
            vt = tpl_time(VTS, timeline(seg_durations(folder, "v1", VTS), tfdts((folder / "v1" / "1.m4s").read_bytes())[0]))
            at = tpl_time(ATS, timeline(seg_durations(folder, "a1", ATS)))
        attrs = static_live_attrs().replace('maxSegmentDuration="PT2.1S"', f'maxSegmentDuration="{msd}"')
        return mpd(attrs, f'  <Period id="p0" start="PT0S">\n{video_as(vt, rep_extra=v_extra)}{audio_as(at)}  </Period>\n  {UTC}\n', PROF_LIVE)

    for vid in ("live-number", "live-time", "live-time-tfdt-jump", "live-number-drift-ok", "live-number-drift-bad",
                "live-number-msd-short", "live-number-not-sap"):
        folder = out / vid
        copy_tree(live, folder)
        mode = "time" if "time" in vid else "number"
        if mode == "time":
            for rid in ("v1", "v2", "a1"):
                time_copies(folder, rid)
        if vid == "live-time-tfdt-jump":
            # the media changes, the MPD keeps the timeline of the unmodified media (written from live-time's values)
            tl_v = timeline(seg_durations(folder, "v1", VTS))
            t3 = tfdts((folder / "v1" / f"{DEFECT_SEG}.m4s").read_bytes())[0]
            p = folder / "v1" / f"t{t3}.m4s"
            edit(p, lambda s: set_tfdt(s, lambda x: x + 2560))
            vt = tpl_time(VTS, tl_v)
            at = tpl_time(ATS, timeline(seg_durations(folder, "a1", ATS)))
            write(vid, mpd(static_live_attrs(), f'  <Period id="p0" start="PT0S">\n{video_as(vt)}{audio_as(at)}  </Period>\n  {UTC}\n', PROF_LIVE))
            continue
        if vid in ("live-number-drift-ok", "live-number-drift-bad"):
            # campaign 11 (V-3): the drift is applied to both video Representations, so that the Segments stay aligned
            # (@segmentAlignment true) and the vector keeps one property (campaign 10 shifted v1 only)
            shift = 5120 if vid.endswith("ok") else 15360
            for rid in ("v1", "v2"):
                for k in range(1, N_SEG + 1):
                    edit(folder / rid / f"{k}.m4s", lambda s: set_tfdt(s, lambda x: x + shift))
        if vid == "live-number-not-sap":
            edit(folder / "v1" / f"{DEFECT_SEG}.m4s", set_first_sample_non_sync)
        write(vid, live_static(vid, folder, mode, msd="PT1S" if vid == "live-number-msd-short" else "PT2.1S"))

    # misaligned: v1 from the 2 s packaging, v2 from the 2.4 s packaging, both $Number$
    folder = out / "live-misaligned"
    copy_tree(live, folder)
    shutil.rmtree(folder / "v2")
    shutil.copytree(mis / "v2", folder / "v2")
    v1t = f'<SegmentTemplate timescale="{VTS}" duration="{2 * VTS}" startNumber="1" initialization="$RepresentationID$/init.mp4" media="$RepresentationID$/$Number$.m4s"/>'
    v2t = f'<SegmentTemplate timescale="{VTS}" duration="{int(2.4 * VTS)}" startNumber="1" initialization="$RepresentationID$/init.mp4" media="$RepresentationID$/$Number$.m4s"/>'
    va = ('    <AdaptationSet id="1" contentType="video" mimeType="video/mp4" frameRate="25" par="16:9" maxWidth="640" maxHeight="360" segmentAlignment="true" startWithSAP="1">\n'
          f'      <Representation id="v1" bandwidth="210000" codecs="avc1.4D400D" width="320" height="180" sar="1:1">{v1t}</Representation>\n'
          f'      <Representation id="v2" bandwidth="420000" codecs="avc1.4D401E" width="640" height="360" sar="1:1">{v2t}</Representation>\n'
          '    </AdaptationSet>\n')
    write("live-misaligned", mpd(static_live_attrs().replace("PT2.1S", "PT2.5S"),
                                 f'  <Period id="p0" start="PT0S">\n{va}{audio_as(tpl_number(ATS))}  </Period>\n  {UTC}\n', PROF_LIVE))

    # dynamic
    for vid in ("live-number-dynamic", "live-time-dynamic", "live-lmsg", "live-lmsg-missing", "live-lmsg-unsignalled"):
        folder = out / vid
        copy_tree(live, folder)
        if vid == "live-time-dynamic":
            for rid in ("v1", "v2", "a1"):
                time_copies(folder, rid)
            vt = tpl_time(VTS, timeline(seg_durations(folder, "v1", VTS)))
            at = tpl_time(ATS, timeline(seg_durations(folder, "a1", ATS)))
        else:
            vt, at = tpl_number(VTS), tpl_number(ATS)
        extra_v = None
        a_rep = ""
        if vid.startswith("live-lmsg"):
            for rid in ("v1", "v2", "a1"):
                if not (vid == "live-lmsg-missing" and rid == "v1"):
                    edit(folder / rid / f"{N_SEG}.m4s", lambda s: set_styp(s, add=[b"lmsg"]))
            if vid != "live-lmsg-unsignalled":
                extra_v = {r[0]: (' segmentProfiles="lmsg"', "") for r in VREPS}
                a_rep = ' segmentProfiles="lmsg"'
            # the service ends: mediaPresentationDuration given, MUP removed (Part 4 #live-mpd-end)
            attrs = dyn_attrs().replace('minimumUpdatePeriod="PT2S" ', "") + f' mediaPresentationDuration="PT{DUR_S}S"'
        else:
            attrs = dyn_attrs()
        body = (f'  <Period id="p0" start="PT0S">\n{video_as(vt, rep_extra=extra_v)}{audio_as(at, rep_attrs=a_rep)}  </Period>\n'
                f'  {UTC}\n  <LeapSecondInformation availabilityStartLeapOffset="37"/>\n')
        write(vid, mpd(attrs, body, PROF_LIVE))

    # ---------------- multi-Period
    for vid in ("multiperiod", "multiperiod-pto-wrong", "multiperiod-start-mismatch"):
        folder = out / vid
        copy_tree(live, folder)
        half = N_SEG // 2
        a_start = tfdts((folder / "a1" / f"{half + 1}.m4s").read_bytes())[0]
        vpto = half * SEG_S * VTS - (15360 if vid == "multiperiod-pto-wrong" else 0)
        p1d = "PT9S" if vid == "multiperiod-start-mismatch" else f"PT{half * SEG_S}S"
        p1 = (f'  <Period id="p1" start="PT0S" duration="{p1d}">\n{video_as(tpl_number(VTS))}{audio_as(tpl_number(ATS))}  </Period>\n')
        p2 = (f'  <Period id="p2" start="PT{half * SEG_S}S">\n{video_as(tpl_number(VTS, start=half + 1, pto=vpto))}'
              f'{audio_as(tpl_number(ATS, start=half + 1, pto=a_start))}  </Period>\n')
        write(vid, mpd(static_live_attrs(), p1 + p2 + f"  {UTC}\n", PROF_LIVE))

    # ---------------- live-to-VoD
    for vid in ("l2v-live", "l2v-static", "l2v-pto-missing", "l2v-tsbd-kept", "l2v-urls-changed"):
        folder = out / vid
        copy_tree(live, folder)
        for rid, ts in (("v1", VTS), ("v2", VTS), ("a1", ATS)):
            for k in range(1, N_SEG + 1):
                edit(folder / rid / f"{k}.m4s", lambda s, ts=ts: set_tfdt(s, lambda x: x + T0_L2V * ts))
        if vid == "l2v-urls-changed":
            for rid in ("v1", "v2", "a1"):
                time_copies(folder, rid)
        tl_v = timeline(seg_durations(folder, "v1", VTS), T0_L2V * VTS)
        tl_a = timeline(seg_durations(folder, "a1", ATS), T0_L2V * ATS)
        media = "$RepresentationID$/t$Time$.m4s" if vid == "l2v-urls-changed" else "$RepresentationID$/$Number$.m4s"
        pto = 0 if vid == "l2v-pto-missing" else 1
        vt = tpl_time(VTS, tl_v, pto=T0_L2V * VTS * pto, media=media, start=1 if "Number" in media else 0)
        at = tpl_time(ATS, tl_a, pto=T0_L2V * ATS * pto, media=media, start=1 if "Number" in media else 0)
        if vid == "l2v-live":
            # live MPD: Period starts at availabilityStartTime; PTO maps media time T0 to the Period start
            body = f'  <Period id="p0" start="PT0S">\n{video_as(vt)}{audio_as(at)}  </Period>\n  {UTC}\n  <LeapSecondInformation availabilityStartLeapOffset="37"/>\n'
            write(vid, mpd(dyn_attrs(), body, PROF_LIVE))
            continue
        extra = ' timeShiftBufferDepth="PT30S" minimumUpdatePeriod="PT2S"' if vid == "l2v-tsbd-kept" else ""
        body = f'  <Period id="p0">\n{video_as(vt)}{audio_as(at)}  </Period>\n'
        write(vid, mpd(static_live_attrs(extra), body, PROF_LIVE))

    # ---------------- low latency
    for vid in ("ll-chunked", "ll-prft-mismatch", "ll-prft-v0-truncated", "ll-prft-v1-big", "ll-inband-no-prft",
                "ll-single-chunk", "ll-elst-prft", "ll-ato-zero-atc-false"):
        folder = out / vid
        copy_tree(ll1 if vid == "ll-single-chunk" else ll, folder)
        big = vid in ("ll-prft-v0-truncated", "ll-prft-v1-big")
        for rid, ts in (("v1", VTS), ("v2", VTS), ("a1", ATS)):
            for k in range(1, N_SEG + 1):
                p = folder / rid / f"{k}.m4s"
                if big:
                    edit(p, lambda s, ts=ts: set_tfdt(s, lambda x: x + BIG_S * ts))
                if vid == "ll-inband-no-prft":
                    continue
                ver = 0 if (vid == "ll-prft-v0-truncated" and rid == "v1") else 1
                shift = VTS if (vid == "ll-prft-mismatch" and rid == "v1" and k == DEFECT_SEG) else 0
                edit(p, lambda s, ts=ts, ver=ver, shift=shift: add_prft(
                    s, ts, version=ver, media_shift=shift, truncate=ver == 0, wall_shift_s=BIG_S if big else 0))
        # no Representation that carries prft has an edit list (P2-R183), except the defect of ll-elst-prft (the audio
        # edit list is already removed by package())
        if vid == "ll-elst-prft":
            edit(folder / "v1" / "init.mp4", lambda s: add_elst(s, 1024))
        ato = "0" if vid == "ll-ato-zero-atc-false" else "1.5"
        llx = f' availabilityTimeOffset="{ato}" availabilityTimeComplete="false"'
        vpto, apto = (BIG_S * VTS, BIG_S * ATS) if big else (0, 0)
        inband = ' inband="true"' if vid == "ll-inband-no-prft" else ""
        wall = (W0).strftime("%Y-%m-%dT%H:%M:%S.000Z")

        def prt(i: int, pt: int) -> str:
            return ('      <InbandEventStream schemeIdUri="urn:mpeg:dash:event:2012" value="1"/>\n'
                    f'      <ProducerReferenceTime id="{i}" type="encoder"{inband} wallClockTime="{wall}" presentationTime="{pt}">'
                    f'{UTC}</ProducerReferenceTime>\n')
        vt = tpl_number(VTS, llx, pto=vpto)
        at = tpl_number(ATS, llx, pto=apto)
        body = ('  <ServiceDescription id="0"><Latency target="4500" min="3000" max="8000" referenceId="0"/>'
                '<PlaybackRate min="0.96" max="1.04"/></ServiceDescription>\n'
                f'  <Period id="p0" start="PT0S">\n{video_as(vt, as_children=prt(0, vpto))}{audio_as(at, as_children=prt(1, apto))}'
                f'  </Period>\n  {UTC}\n  <LeapSecondInformation availabilityStartLeapOffset="37"/>\n')
        write(vid, mpd(dyn_attrs(), body, PROF_LL))

    # ---------------- campaign 11: thumbnail tiles (Part 11 #thumbnail-tracks)
    def thumb_as(reps: list[tuple], mime: str, ext: str, width_of=None, bandwidth_div: int = 1) -> str:
        out = f'    <AdaptationSet id="3" contentType="image" mimeType="{mime}">\n'
        for rid, w, h, (ht, vt_), tdur, folder in reps:
            tiles = sorted(folder.glob(f"tile*.{ext}"))
            sizes = [image_size(f.read_bytes()) for f in tiles]
            if any(s != (w * ht, h * vt_) for s in sizes):
                raise SystemExit(f"{rid}: tile size {sizes} differs from {w * ht}x{h * vt_}")
            bw = -(-max(f.stat().st_size for f in tiles) * 8 // tdur) // bandwidth_div
            tw = (width_of or {}).get(rid, w * ht)
            out += (f'      <Representation id="{rid}" bandwidth="{bw}" width="{tw}" height="{h * vt_}">\n'
                    f'        <EssentialProperty schemeIdUri="http://dashif.org/guidelines/thumbnail_tile" value="{ht}x{vt_}"/>\n'
                    f'        <SegmentTemplate media="$RepresentationID$/tile$Number$.{ext}" duration="{tdur}" startNumber="1"/>\n'
                    '      </Representation>\n')
        return out + "    </AdaptationSet>\n"

    tiles = {(fmt, r[0]): thumbnail_tiles(out / "_src", fmt, *r) for fmt in ("jpg", "png") for r in TH_REPS}
    for vid in ("th-valid", "th-png", "th-mime-mismatch", "th-size-mismatch", "th-bandwidth-low"):
        folder = out / vid
        copy_tree(live, folder)
        fmt = "jpg" if vid in ("th-valid", "th-size-mismatch", "th-bandwidth-low") else "png"
        reps = TH_REPS if vid == "th-valid" else TH_REPS[:1]
        for rid, *_ in reps:
            shutil.copytree(tiles[(fmt, rid)], folder / rid)
        mime = "image/png" if vid == "th-png" else "image/jpeg"
        tas = thumb_as([(*r, folder / r[0]) for r in reps], mime, fmt,
                       width_of={"th1": 1280} if vid == "th-size-mismatch" else None,
                       bandwidth_div=2 if vid == "th-bandwidth-low" else 1)
        body = (f'  <Period id="p0" start="PT0S">\n{video_as(tpl_number(VTS))}{audio_as(tpl_number(ATS))}{tas}  </Period>\n'
                f'  {UTC}\n')
        # generator revision 3: MPD@maxSegmentDuration covers the thumbnail Segments (one tile per tduration);
        # revision 2 kept PT2.1S, which the tiles of 10 s and 20 s exceed (vector defect V-4)
        msd = f'maxSegmentDuration="PT{max(r[4] for r in reps)}S"'
        write(vid, mpd(static_live_attrs().replace('maxSegmentDuration="PT2.1S"', msd), body, PROF_LIVE))

    # ---------------- campaign 11: trick modes (Part 11 #trick-mode)
    tm = package(pkg / "tm", [(src["vt"], "video", "vt")], "live")
    tm8 = package(pkg / "tm8", [(src["vt"], "video", "vt")], "live", seg_ms=8000, frag_ms=8000)
    tm3 = package(pkg / "tm3", [(src["vt"], "video", "vt")], "live", seg_ms=3000, frag_ms=3000)
    for vid in ("tm-valid", "tm-misaligned", "tm-coding-dependency-true", "tm-live", "tm-live-duration-3s"):
        folder = out / vid
        copy_tree(live, folder)
        tsrc, seg_s = {"tm-live": (tm8, 8), "tm-live-duration-3s": (tm3, 3)}.get(vid, (tm, SEG_S))
        shutil.copytree(tsrc / "vt", folder / "vt")
        codecs, tts = init_info((folder / "vt" / "init.mp4").read_bytes())
        if vid == "tm-misaligned":
            for f in sorted((folder / "vt").glob("*.m4s")):
                edit(f, lambda s: set_tfdt(s, lambda x: x + int(0.4 * tts)))
        dep = "true" if vid == "tm-coding-dependency-true" else "false"
        n_tm = len(list((folder / "vt").glob("*.m4s")))
        bw_tm = -(-max(f.stat().st_size for f in (folder / "vt").glob("*.m4s")) * 8 // seg_s)
        ttpl = (f'<SegmentTemplate timescale="{tts}" duration="{seg_s * tts}" startNumber="1" '
                'initialization="$RepresentationID$/init.mp4" media="$RepresentationID$/$Number$.m4s"/>')
        tas = ('    <AdaptationSet id="3" contentType="video" mimeType="video/mp4" segmentAlignment="true" startWithSAP="1" '
               'maxWidth="320" maxHeight="180" frameRate="5" par="16:9">\n'
               '      <EssentialProperty schemeIdUri="http://dashif.org/guidelines/trickmode" value="1"/>\n'
               f'      {ttpl}\n'
               f'      <Representation id="vt" bandwidth="{bw_tm}" codecs="{codecs}" width="320" height="180" sar="1:1" '
               f'maxPlayoutRate="5" codingDependency="{dep}"/>\n    </AdaptationSet>\n')
        body = f'  <Period id="p0" start="PT0S">\n{video_as(tpl_number(VTS))}{audio_as(tpl_number(ATS))}{tas}  </Period>\n  {UTC}\n'
        if vid.startswith("tm-live"):
            body += '  <LeapSecondInformation availabilityStartLeapOffset="37"/>\n'
            attrs = dyn_attrs().replace('maxSegmentDuration="PT2.1S"', f'maxSegmentDuration="PT{seg_s}.1S"')
            # the campaign 11 router answers 404 before a Segment's availability start time; it needs the Segment
            # duration of every Representation whose Segments are not 2 s long
            (folder / "router.json").write_text(json.dumps({"vt": seg_s, "vt_segments": n_tm}) + "\n", encoding="utf-8", newline="\n")
            write(vid, mpd(attrs, body, PROF_LIVE))
        else:
            write(vid, mpd(static_live_attrs().replace("PT2.1S", f"PT{seg_s}.1S"), body, PROF_LIVE))

    # ---------------- campaign 11: timed metadata track (Part 10 #timed-metadata; Part 11 #specific-metadata-tracks)
    for vid in ("meta-urim", "meta-urim-application"):
        folder = out / vid
        copy_tree(live, folder)
        (folder / "meta").mkdir()
        (folder / "meta" / "init.mp4").write_bytes(metadata_init())
        styp = (folder / "v1" / "1.m4s").read_bytes()
        so, ss, _ = find(styp, ["styp"])[0]
        for k in range(1, N_SEG + 1):
            (folder / "meta" / f"{k}.m4s").write_bytes(metadata_segment(k, styp[so:so + ss]))
        ct = "meta" if vid == "meta-urim" else "application"
        mas = (f'    <AdaptationSet id="3" contentType="{ct}" mimeType="application/mp4" codecs="urim" startWithSAP="1" '
               'segmentAlignment="true">\n'
               f'      <SupplementalProperty schemeIdUri="urn:dashif:events:metadataconfiguration:2022" value="{META_URI}"/>\n'
               f'      {tpl_number(META_TS)}\n'
               '      <Representation id="meta" bandwidth="8000"/>\n    </AdaptationSet>\n')
        body = f'  <Period id="p0" start="PT0S">\n{video_as(tpl_number(VTS))}{audio_as(tpl_number(ATS))}{mas}  </Period>\n  {UTC}\n'
        write(vid, mpd(static_live_attrs(), body, PROF_LIVE))
    shutil.rmtree(pkg)
    return made


# --------------------------------------------------------------------------- index

def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_index(out: Path, index: Path | None, campaign: int = 11) -> None:
    rows = []
    for vid, (kind, desc, defect, neg, pos) in VECTORS.items():
        m = out / vid / "manifest.mpd"
        text = m.read_text(encoding="utf-8")
        rows.append({"vector_id": f"c{campaign}m:{vid}", "folder": vid, "kind": kind, "type": "dynamic" if 'type="dynamic"' in text else "static",
                     "description": desc, "defect": defect or "none (conforming)", "negative_for": neg, "positive_for": pos,
                     "mpd_sha256": sha256(m),
                     "media_files": str(sum(1 for f in (out / vid).rglob("*") if f.is_file() and f.name != "manifest.mpd")),
                     "media_bytes": str(sum(f.stat().st_size for f in (out / vid).rglob("*") if f.is_file()))})
    cols = list(rows[0])
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    (out / "index.csv").write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    if index:
        # repository copy: the expectations and the MPD hashes, without the media sizes (stable across tool versions)
        keep = [c for c in cols if c not in ("media_files", "media_bytes")]
        b2 = io.StringIO()
        w = csv.DictWriter(b2, fieldnames=keep, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
        index.write_text(b2.getvalue(), encoding="utf-8", newline="\n")
    tsv = ["id\tport\tpath\tseg\tkind\ttype\tnegative_for\tpositive_for"]
    for r in rows:
        tsv.append("\t".join([f"C{campaign}M__" + r["folder"], "9010", f"{r['folder']}/manifest.mpd", "1", r["kind"], r["type"],
                              r["negative_for"], r["positive_for"]]))
    (out / "vectors.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8", newline="\n")
    sums = [f"{sha256(f)}  {f.relative_to(out).as_posix()}" for f in sorted(out.rglob("*"))
            if f.is_file() and f.name != "SHA256SUMS"]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--index", type=Path, help="also write the repository copy of the vector index")
    ap.add_argument("--campaign", type=int, default=11, help="campaign whose vector IDs are written (c<N>m:, C<N>M__; default 11; campaign 10 used c10m:)")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    made = build_all(a.out)
    write_index(a.out, a.index, a.campaign)
    print(f"{len(made)} vectors in {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
