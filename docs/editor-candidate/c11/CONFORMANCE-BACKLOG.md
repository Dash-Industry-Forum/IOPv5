# Campaign 11: conformance development backlog

Status: working backlog for the editor. Nothing here has been filed, commented or sent. Entries for the two
external tools are to be raised only within the agreed coordination route (DASH-IF-Conformance #794, dashcheck #26)
and after the editor's approval (decision F-02 of campaign 10).

Evidence: campaign 11 validator comparison (`docs/reconciliation/part12/campaign11/`): 242 repository MPDs of
commit 0aa71d4 and 52 real-media vectors (generator revision 3), DASH-IF Conformance Software `development`
59d220b, dashcheck 3904445 (dashcheck #27 not merged), and the repository reference checks
(`tools/conformance/check_ondemand_segments.py`, `tools/conformance/check_template_segments.py`, the MPD
validators of Parts 2, 3, 4 and 11).

## Scope

1. The 14 documented media defects that neither external tool detected in campaign 10, re-run in campaign 11 on
   vectors of generator revision 3 (the live vectors of revision 1 carried an unintended `lmsg` brand and an
   asymmetric drift, vector defects V-2 and V-3, see the validation report).
2. The Part 11 media defects of campaign 11 that neither external tool detected.
3. Tool coverage items that make a whole group of statements unreachable (not a single defect).

Each item: vector, IOP requirement and Part 12 statement, interoperability impact, detection approach, natural
home, effort (S up to a day, M a few days, L more), priority with rationale, and its duplicate check.

Priorities:

- **P1**: a client following the MPD gets wrong timing or no playback (wrong seek position, wrong latency,
  stall at a boundary), and the check is cheap; or a single gating fix that re-enables a group of checks.
- **P2**: degraded behaviour (switching artefacts, end-of-stream detection, catalogue inconsistency) or an
  error that a client usually tolerates.
- **P3**: signalling or informative checks, *should* statements, and checks whose requirement needs an
  interpretation first.

Duplicate check: against DASH-IF-Conformance #786 to #794 (none covers these checks: #786 live-profile
identifiers, #787 SegmentBase@indexRange, #788 CLI state, #789 Schematron assertions, #790 xs:duration, #791
inheritance, #792 bitstream switching, #793 availabilityStartTime/publishTime proposal, #794 coordination
proposal), dashcheck #26 (coordination proposal, no comments), the unfiled campaign 8 drafts (CS-D01 to CS-D32),
and the campaign 10 drafts (`docs/editor-candidate/c10/validator-defects-draft.md`, C10-CS-1, C10-DC-1, C10-DC-2,
C10-GAP-1 to -8). Where an item restates a campaign 10 coverage request, the request ID is given; the backlog
adds the priority, effort and the local reference check, not a new request.

## Summary

| priority | items | detected by the repository reference checks |
|---|---|---|
| P1 | 8 (6 of the 14, 2 coverage items: dashcheck thumbnail gating, Conformance abort on tiles) | 6 of 6 media defects |
| P2 | 8 (4 of the 14, 3 Part 11, 1 coverage item) | 7 of 7 media defects |
| P3 | 9 (4 of the 14, 3 Part 11, 2 coverage items) | 7 of 7 media defects (one as an observation) |
| total | 25 (14 + 6 Part 11 media defects, 5 coverage items) | 20 of 20 |

All 14 campaign 10 misses and the 6 Part 11 misses are detected locally (20 of 20); the P1 media defects were
detected locally before this backlog (on-demand `sidx` and the MPD validators) or with
`check_template_segments.py` (campaign 11, tests in `tests/test_conformance_poc.py`, class `TemplateSegments`).
Detection is class-blind: the checks evaluate the statement on every vector and do not read the vector design.

## P1

| ID | vector | requirement, statement | impact | detection approach | home | effort | duplicate of | local |
|---|---|---|---|---|---|---|---|---|
| BL-01 | ll-prft-mismatch | P2-R180, P12-2-XV-25 | the client computes a wrong wall-clock mapping and misses its latency target | parse `prft` in each Segment; compare its media time and NTP time with `ProducerReferenceTime@presentationTime` and `@wallClockTime` (tolerance one sample) | Conformance LowLatency Segments; dashcheck SEG-LL | M | C10-GAP-1 | XV-25 fail |
| BL-02 | ll-prft-v0-truncated | P2-R182, P12-2-SEG-03 | the 32-bit media time of a version 0 `prft` wraps; the mapping is wrong after the wrap | reject version 0 when the media time does not fit in 32 bits (compare with `tfdt`) | Conformance LowLatency Segments; dashcheck SEG-LL | S | C10-GAP-1 | SEG-03 fail, XV-25 fail |
| BL-03 | live-misaligned | P2-R030, P2-R055; P12-2-XV-05, P12-2-XV-10 | switching between Representations of an aligned Adaptation Set yields overlaps or gaps | compare the earliest presentation time of Segment n across the Representations when `@segmentAlignment="true"` | Conformance cross-Representation module; dashcheck switching | M | C10-GAP-2 | XV-05 warn, XV-10 fail |
| BL-04 | multiperiod-start-mismatch | P3-R034, P12-3-MPD-18 | a gap or overlap at the Period boundary; stall or skipped media | compare `Period@start` with the end of the previous Period (its duration and its last Segment end) | Conformance Schematron or MPD module; dashcheck MPD | M | C10-GAP-8 | P3_PERIOD_TIMING_INCONSISTENT, P2_PERIOD_GAP |
| BL-05 | l2v-pto-missing | P2-R162, P4-R232; P12-2-XV-23, P12-4-MPD-68 | no Segment lies in the Period; nothing plays | report a Representation whose Segment timeline lies entirely outside its Period | dashcheck (C10-DC-2: Segments silently dropped); Conformance MPD | S | C10-DC-2 (dashcheck); new for Conformance | P2_UNNECESSARY_SEGMENT_REFERENCE, P2_TIMELINE_PERIOD_NOT_COVERED |
| BL-06 | od-sidx-timescale | P3-R031, P2-R039; P12-3-SEG-12, P12-2-XV-01 | seeking lands at wrong positions (durations in the wrong timescale) | compare `sidx` timescale with the track timescale (`mdhd`) in static on-demand Representations | Conformance CMAF Segments; dashcheck SEG (not only SEG-LL-SIDX) | S | C10-GAP-5 | SEG-12 fail, XV-01 fail |
| BL-07 | (coverage) all Part 11 thumbnail MPD examples | P11-R017 to P11-R027; P12-11-MPD-07 to -12 | the dashcheck MPD-THUMBNAIL rule never runs for IOP v5 MPDs, which use ISO and CMAF profile identifiers; every thumbnail MPD error passes | run the thumbnail rule on the `thumbnail_tile` descriptor, independent of the IOP v4 profile prefix (`mpdcheck/profiles.go` line 362) | dashcheck | S | new | Part 11 validator (P11_THUMBNAIL_*) |
| BL-08 | (coverage, tool defect C11-CS-1) th-valid, th-png and the three negative th vectors | P11-R017 to P11-R027; P12-11-MPD-05 to -13, XV-06, SEG-01 | the Conformance Software writes no report at all for an MPD with a Thumbnail Tile Adaptation Set when Segment checks run: the CMAF Segments module stops with "Undefined array key 0" (DataOffsets.php line 45) on the JPEG or PNG tiles; every other check of that MPD is lost | skip the ISO BMFF Segment modules for `image/*` Representations (and add an image check, see BL-13, BL-14) | Conformance | S | new (none of #786 to #794; diagnostic: the same MPD without the thumbnail Adaptation Set gives a complete report) | n/a |

## P2

| ID | vector | requirement, statement | impact | detection approach | home | effort | duplicate of | local |
|---|---|---|---|---|---|---|---|---|
| BL-09 | ll-inband-no-prft | P4-R258, P12-4-XV-43 | inband events cannot be mapped to wall-clock time in low latency | when an InbandEventStream is signalled in a low-latency Representation, require `prft` in the Segments carrying `emsg` | Conformance LowLatency; dashcheck SEG-LL | M | C10-GAP-1 | XV-43 fail |
| BL-10 | live-lmsg-missing | P4-R204, P12-4-XV-36 | the client does not detect the end of the live presentation and keeps polling | at the last Segment of a static or final MPD, require the `lmsg` brand when `@segmentProfiles` signals it | Conformance IOP Segments; dashcheck SEG | S | C10-GAP-3 | XV-36 fail |
| BL-11 | l2v-urls-changed | P4-R230, P12-4-XV-37 | caches and clients that kept the live URLs fail after the conversion | two-MPD check: the static MPD keeps the Segment URLs of the live MPD | repository validator or dashcheck (two-MPD mode); not natural for Conformance | M | C10-GAP-4 | XV-37 fail (with --live-mpd) |
| BL-12 | od-sidx-sap | P3-R031, P12-3-SEG-13 | seeking to a subsegment that does not start with a SAP shows corrupt pictures | compare `sidx` starts_with_SAP and SAP_type with the first sample of the subsegment | Conformance CMAF Segments; dashcheck SEG | S | C10-GAP-5 | SEG-13 fail |
| BL-13 | th-mime-mismatch | P11-R021, P12-11-MPD-09 | the client cannot decode the tiles with the signalled decoder | sniff the image signature (JPEG, PNG) of each tile against `@mimeType` | dashcheck (image Segments are skipped: "segments with @mimeType image/* are not checked"); Conformance has no image module | S | new | MPD-09 fail |
| BL-14 | th-size-mismatch | P11-R024, P12-11-MPD-12 | tiles are cut at the wrong positions | read the image size; compare with `@width`, `@height` and the grid of the `thumbnail_tile` value | dashcheck; Conformance (Schematron R20 checks the MPD only) | S | new | MPD-12 fail |
| BL-15 | tm-misaligned | P11-R005, P12-11-XV-01 | the client cannot switch between the trick-mode and the main Representation at the same time | compare the Segment boundaries of the trick-mode Representation with those of the main Adaptation Set (see S-2 on the meaning of "time-aligned") | dashcheck switching; Conformance cross-Representation | M | new (related C10-GAP-2) | XV-01 fail |
| BL-16 | (coverage) dashcheck IOP MIME list | P11-R021; P12-11-MPD-09 | PNG tiles are rejected once BL-07 is fixed | add `image/png` to the allowed IOP MIME types (`mpdcheck/profiles.go` lines 152 to 155, 290) | dashcheck | S | new | n/a |

## P3

| ID | vector | requirement, statement | impact | detection approach | home | effort | duplicate of | local |
|---|---|---|---|---|---|---|---|---|
| BL-17 | ll-elst-prft | P2-R183, P12-2-SEG-04 | the wall-clock mapping is off by the edit list shift | report the combination; the mapping rule after an edit needs an editor interpretation first (P12-2-SEG-04 is an observation) | Conformance LowLatency; dashcheck SEG-LL | M | C10-GAP-7 | SEG-04 observation |
| BL-18 | live-lmsg-unsignalled | P4-R203, P12-4-MPD-61 | the `lmsg` brand is present but not signalled; clients relying on signalling miss it | report `lmsg` in a Segment when `@segmentProfiles` lacks it | Conformance IOP Segments; dashcheck | S | C10-GAP-3 | MPD-61 warn |
| BL-19 | l2v-tsbd-kept | P4-R227, P12-4-MPD-65 | a static MPD with a time-shift buffer; clients may restrict seeking | report `MPD@timeShiftBufferDepth` in a static MPD for any profile (dashcheck MPD-IOP-STATIC runs for IOP v4 identifiers only) | dashcheck; Conformance Schematron | S | C10-GAP-4 | P2_STATIC_DYNAMIC_ATTRIBUTE, P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT |
| BL-20 | od-sidx-refid | P3-R031, P12-3-SEG-11 | most clients ignore reference_ID; a strict parser rejects the index | compare `sidx` reference_ID with the track ID | Conformance CMAF Segments; dashcheck SEG | S | C10-GAP-5 | SEG-11 fail |
| BL-21 | th-bandwidth-low | P11-R025, P12-11-XV-06 | the client underestimates the tile download | compare `@bandwidth` with the largest tile size in bits divided by its duration | dashcheck; repository validator | S | new | XV-06 fail |
| BL-22 | tm-coding-dependency-true | P11-R007, P12-11-XV-02 | a client may skip a trick-mode Representation it could decode (should) | when every sample of the trick-mode Representation is a sync sample, recommend `@codingDependency="false"` | dashcheck; Conformance | S | new | XV-02 warn |
| BL-23 | tm-live-duration-3s | P11-R012, P12-11-XV-04 | in a live trick-mode Adaptation Set the trick-mode Segments are not longer than the main ones (should), so a client fetches as many requests at a higher rate | compare the trick-mode Segment duration with that of the main Adaptation Set in a dynamic MPD | dashcheck; repository validator (P11_TRICKMODE_LIVE_SEGMENT_DURATION already) | S | new | P11_TRICKMODE_LIVE_SEGMENT_DURATION warning; XV-01 fail under the Segment-boundary reading of "time-aligned" (S-2) |
| BL-24 | (coverage) repository Part 2 validator on image Representations | P2-R191; P12-2-MPD-75 | thumbnail Representations are reported for missing `@codecs` and `@timescale` (open question OQ-19) and are not compared with `MPD@maxSegmentDuration` | apply the Part 11 exceptions in the Part 2 validator once OQ-19 is decided | repository validator | S | OQ-19 | n/a |
| BL-25 | (coverage) Conformance and dashcheck on timed metadata | Part 10 `@contentType` meta | the MPD schemas reject `contentType="meta"` (dashcheck MPD-XSD); a Part 10 conflict already recorded in Part 11 | no tool change before Part 10 is revised | Part 10 (spec) | n/a | Part 11 table of boundaries | n/a |

## Campaign 11 tool results on the Part 11 vectors

| vector | design | Conformance Software 59d220b | dashcheck 3904445 | repository |
|---|---|---|---|---|
| th-valid, th-png | conforming | no report (C11-CS-1) | no finding ("segments with @mimeType image/* are not checked") | no Part 11 finding |
| th-mime-mismatch, th-size-mismatch, th-bandwidth-low | negative | no report (C11-CS-1) | no finding | MPD-09, MPD-12, XV-06 fail |
| tm-valid, tm-live | conforming | no trick-mode check | no finding | no finding |
| tm-misaligned, tm-coding-dependency-true, tm-live-duration-3s | negative | no trick-mode check | no finding | XV-01 fail, XV-02 warn, XV-04 (P11_TRICKMODE_LIVE_SEGMENT_DURATION) |
| meta-urim, meta-urim-application | evidence | XSD rejects `contentType="meta"` | MPD-XSD rejects `contentType="meta"` | n/a (no statement) |

On the 21 Part 11 example MPDs (MPD level), the Schematron thumbnail assertions R20.2 to R20.4 reject the descriptor on
the Adaptation Set and the missing size; dashcheck reports none of the thumbnail defects (BL-07). Before generator
revision 3 dashcheck reported MPD-MAXSEGDUR on every thumbnail vector: a vector defect (V-4, `MPD@maxSegmentDuration`
did not cover the 10 s and 20 s tile Segments), fixed in the generator and re-run.

## Draft text C11-CS-1 (unfiled; for the coordination route of #794 only)

**Title.** Segment analysis aborts the whole report when an MPD contains a Thumbnail Tile Adaptation Set
(`DataOffsets.php` line 45, "Undefined array key 0").

**Observed.** `php artisan app:analyze-manifest <mpd> "IOP MPD" "IOP Segments" "CMAF Segments"` with Segment
download enabled, on a static MPD with video, audio and an `image/jpeg` (or `image/png`) Adaptation Set carrying the
`http://dashif.org/guidelines/thumbnail_tile` descriptor: the command prints the exception and writes no JSON report.
The same MPD without the image Adaptation Set gives a complete report.

**Expected.** The ISO BMFF Segment modules skip Representations whose `@mimeType` is `image/*`, and the report of the
other Representations is written.

**Evidence.** Campaign 11 vectors th-valid, th-png, th-mime-mismatch, th-size-mismatch, th-bandwidth-low (synthetic,
generator `tools/conformance/media_vectors/make_media_vectors.py`); root cause in the module not analysed beyond the
line reported.
