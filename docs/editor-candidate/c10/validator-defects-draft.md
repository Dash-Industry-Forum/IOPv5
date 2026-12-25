# Campaign 10: draft texts for validator defects (unfiled)

Status: drafts for the editor. Nothing here has been filed, commented or sent. Filing needs the editor's approval
and, for entries that touch the coordination proposal (DASH-IF-Conformance #794, dashcheck #26), the agreed
coordination route.

Evidence: campaign 10 validator comparison (221 repository MPDs of commit 4ff3942 and 40 real-media vectors;
DASH-IF Conformance Software `development` 59d220b, dashcheck 3904445). Vector generator:
`tools/conformance/media_vectors/make_media_vectors.py`; vector index: `tools/conformance/media_vectors/vectors-index.csv`.

## Deduplication

Every campaign 10 tool finding attributed to a defect was checked against:

1. the open issues DASH-IF-Conformance #786 to #794 and dashcheck #26 (filed by this work), and the upstream
   issue list of DASH-IF-Conformance (state 2026-12-25, searched for the file and the check text);
2. the list of upstream defects kept in the dashcheck repository (`docs/dashif-upstream-bugs.md`), whose entries
   are pending with their author and are not to be filed by this work;
3. the unfiled drafts of campaign 8 (CS-D01 to CS-D32, `defect-reconciliation/RECONCILIATION.csv`) and the
   "not filed" items of campaign 9.

Already known (no new draft): #772, #773 (with CS-D26 and #719), #781, #787, #789, #791; dashcheck-list entries
#22, #23, #29, #52, #53; CS-D16, CS-D23 (timescale read from the Representation, still an unfiled campaign 8 draft,
now reconfirmed on real media). Only the entries below are new.

## DASH-IF Conformance Software

### C10-CS-1. CMAF 7.3.3.3 "Each subsegment referenced in the 'sidx' box SHALL be a single fragment" tests only the reference type

- Where: `app/Modules/CMAF/Segments/SegmentIndex.php`, `validateSegment()` (59d220b, lines 41-64).
- Problem: the check collects `getSIDXReferenceTypes()` and fails only when a reference has
  `reference_type` other than 0. It never counts the movie fragments of a referenced subsegment, so a subsegment
  of two fragments passes.
- Reproduction: vector `od-subseg-two-fragments` (on-demand, SegmentBase, MP4Box `-frag 1000`: each 2 s subsegment
  holds two 1 s movie fragments). Report: "Only valid reference types found" (PASS). dashcheck reports
  `SEG-CMAF-SIDX` "subsegment with 2 fragments".
- Expected: FAIL for every subsegment whose byte range contains more than one `moof`.
- Suggested fix: for each reference with `reference_type` 0, count the `moof` boxes in
  [offset, offset + referenced_size) and fail when the count is not 1. Keep the reference-type check as its own
  test case (it is the check that today carries the name).
- Statements: P12-3-SEG-09 (and P12-2-XV-09).

## dashcheck

### C10-DC-1. MPD-LL-CHUNKED message says "without @availabilityTimeOffset" when @availabilityTimeOffset="0" is present

- Where: `mpdcheck/lowlatency.go`, around line 222 (`if r.ATO <= 0`).
- Problem: the condition is right (a chunked Representation needs a positive offset), the message is not: it reports
  a missing attribute for a present value 0.
- Reproduction: vector `ll-ato-zero-atc-false` (`availabilityTimeOffset="0"`, `availabilityTimeComplete="false"`).
- Suggested fix: "chunked Representation with @availabilityTimeOffset %v (must be greater than 0)" when the attribute
  is present.
- Severity: message accuracy only (low).

### C10-DC-2. No finding when every Segment of a static Representation lies after the end of its Period

- Problem: a static MPD whose SegmentTimeline starts at 3600 s (timescale 12800, `S@t="46080000"`) without
  `@presentationTimeOffset`, in a 20 s Period, gives 0 Segments checked and no finding. The Segments are silently
  left out. This is the typical live-to-VoD conversion error (the presentation time offset of the live Period not
  carried over).
- Reproduction: vector `l2v-pto-missing` (`-all`).
- Expected: a finding, for example "Representation has no Segment in the Period [0 s, 20 s); first Segment
  starts at 3600 s (missing @presentationTimeOffset?)". `LIVE-NO-SEGMENTS` exists for dynamic MPDs only.
- Statements: P12-2-XV-23, P12-4-MPD-68.

## Coverage requests (not defects; to be raised only within the coordination proposal)

| ID | Tool | Not checked | Vector(s) | Statements |
|---|---|---|---|---|
| C10-GAP-1 | both | `prft` against the MPD ProducerReferenceTime (presentation time and wall-clock mapping), truncated `prft` v0, inband events without `prft` | ll-prft-mismatch, ll-prft-v0-truncated, ll-inband-no-prft | P12-2-XV-25, P12-2-SEG-03, P12-4-XV-43 |
| C10-GAP-2 | both | Segment boundary alignment across the Representations of an Adaptation Set with `@segmentAlignment="true"` | live-misaligned | P12-2-XV-05, P12-2-XV-10 |
| C10-GAP-3 | both | `lmsg` brand on the last Segment, and its signalling in `@segmentProfiles` | live-lmsg-missing, live-lmsg-unsignalled | P12-4-XV-36, P12-4-MPD-61 |
| C10-GAP-4 | both | live-to-VoD conversion (`MPD@timeShiftBufferDepth` kept in the static MPD, Segment URLs changed) | l2v-tsbd-kept, l2v-urls-changed | P12-4-MPD-65, P12-4-XV-37 |
| C10-GAP-5 | both | `sidx` reference_ID, timescale and SAP fields of static on-demand Representations (dashcheck `SEG-LL-SIDX` applies to dynamic low-latency Representations only; the Conformance CMAF sidx check tests the reference type only) | od-sidx-refid, od-sidx-timescale, od-sidx-sap | P12-3-SEG-11 to -13, P12-2-SEG-06, P12-2-XV-01 |
| C10-GAP-6 | Conformance | `@indexRange` and `Initialization@range` (the SegmentBase file is downloaded whole) | od-index-range-short, od-init-range-overlap | P12-3-XV-01, P12-3-XV-02 |
| C10-GAP-7 | both | edit list combined with `prft` (the wall-clock mapping of the presentation time after the edit) | ll-elst-prft | P12-2-SEG-04 |
| C10-GAP-8 | both | Period@start against the Segment times of the previous Period (multi-Period) | multiperiod-start-mismatch | P12-3-MPD-18 |

## On hold (needs verification before any draft)

- **S-1, dashcheck MPD-SEGBASE-TSBD.** dashcheck rejects `SegmentTemplate@timeShiftBufferDepth` (30 s) smaller than
  `MPD@timeShiftBufferDepth` (60 s) on the Part 4 positive example `time-shift-buffer-same.mpd` (P4-R020, R4-12),
  citing ISO/IEC 23009-1 5.3.9.2. That clause has not been verified (clause to be verified). Verification task: read
  the 6th-edition text on the element-level `@timeShiftBufferDepth`. If it states the constraint, the Part 4 example is
  a vector defect (hand-off to Part 4); otherwise this becomes a dashcheck draft.
