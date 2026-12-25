# Part 12 conformance proof of concept

This folder is an isolated proof of concept for IOP v5 Part 12. It does not change or replace the
DASH-IF Conformance Software. It shows three things:

1. **Stable statement IDs.** `statements.yaml` gives each check an ID (`P12-<part>-<class>-<nn>`). Each
   ID is linked to IOPv5 requirement IDs, the source clause, the open decision and the agreement status.
2. **Agreement status in every result.** A check that is not agreed (proposed, provisional, a v4.3 rule
   not yet carried over, or a plausibility check) is reported as `draft-fail`, never as a conformance
   error. `agreed-cr` (CR r8) is kept separate from `agreed-published` until W0 is settled.
3. **Segment and cross checks for the on-demand profile.** These are checks that MPD-only validators
   cannot do: a single `sidx`, the `sidx` field values (IOP v4.3), whether the subsegments tile the
   Segment, whether `SegmentBase@indexRange` contains the `sidx`, and `Initialization@range`.

Usage:

    python tools/conformance/make_test_vectors.py OUTDIR          # synthetic positive and negative vectors
    python tools/conformance/check_ondemand_segments.py OUTDIR/valid.mpd --json report.json
    python tools/conformance/check_template_segments.py VECTOR/manifest.mpd [--live-mpd LIVE.mpd] [--json report.json]
    python tests/test_conformance_poc.py

The checker reads the Segment named by BaseURL from the local file system, relative to the MPD; it
makes no network access. It uses only the Python standard library and PyYAML. The synthetic vectors are
structurally valid but not playable. Real packager output (for example MP4Box `-profile onDemand`)
can be checked the same way.

`check_template_segments.py` (campaign 11) does the same for SegmentTemplate addressing (`$Number$` and
`$Time$`/SegmentTimeline): `prft` against ProducerReferenceTime, truncated `prft` media times, edit lists with
`prft`, `prft` with `@inband`, the `lmsg` brand of the last Segment and its signalling, Segment alignment,
live-to-VoD URL continuity (with `--live-mpd`), trick-mode alignment and `@codingDependency`, and the format,
pixel size and `@bandwidth` of Thumbnail Tiles. Earliest presentation times are `tfdt` plus the smallest
composition offset; the alignment tolerance is one sample duration. Its statements are in `statements.yaml`;
tests in `tests/test_conformance_poc.py` (class `TemplateSegments`).

## Real-media vectors (campaigns 10 and 11)

`media_vectors/make_media_vectors.py OUTDIR [--index FILE]` generates 40 vectors from free synthetic
content (FFmpeg lavfi test pictures and a sine tone, libx264 and AAC, GPAC MP4Box `--cmaf=cmfc`): 13
conforming and 27 with one documented defect each, for on-demand indexing, live addressing (`$Number$`,
`$Time$`/SegmentTimeline, static and dynamic), Segment timing, multi-Period, live-to-VoD conversion and
chunked low latency with `prft` and edit lists. The vector table (`VECTORS` in the script) is the
expectation: defect, `negative_for` and `positive_for` statements. Generation is byte-deterministic
(box creation times are zeroed). `media_vectors/vectors-index.csv` is the generated index with the
SHA-256 of each MPD; the media (about 76 MB) are kept outside the repository with a `SHA256SUMS`.
Dynamic MPDs carry the placeholders `@@AST-<s>@@` and `@@NOW@@`, which the HTTP router of the validator
comparison replaces at request time. Tools: ffmpeg and MP4Box on PATH (or `FFMPEG`, `MP4BOX`).

Campaign 11 adds 12 vectors: Part 11 Thumbnail
Tile Adaptation Sets (`th-*`: JPEG and PNG tiles from the FFmpeg `tile` filter; MIME type, pixel size and
`@bandwidth` defects), Trick-Mode Adaptation Sets (`tm-*`: a 5 frame-per-second all-IDR Representation;
time alignment, `@codingDependency` and live Segment duration defects) and a timed metadata track (`meta-*`: a
URIMetaSampleEntry track built by the script, with the Part 10 MPD signalling and with `@contentType`
`application`). Since campaign 12 (editor decision Q3: a Part 10 timed metadata Adaptation Set has `@contentType`
`application`) the metadata vectors name the experimental feature-level statement P12-10-MPD-01: `meta-urim` (the
published Part 10 5.0.0 signalling) is negative and `meta-urim-application` positive; the statement never fails
until the corrected Part 10 is published. `--campaign N` sets the vector ID prefix of the index (default 11, `c11m:`); a dynamic vector whose
Representations do not all have 2 s Segments has a `router.json` for the HTTP router (about 100 MB in all).
Generator revision 2 removes the `lmsg` brand that MP4Box writes into the last Segment of every live packaging
(it hid the defect of `live-lmsg-missing`) and shifts both video Representations of the drift vectors, so all
live vectors change; revision 3 sets `MPD@maxSegmentDuration` of the thumbnail vectors to the tile duration.
