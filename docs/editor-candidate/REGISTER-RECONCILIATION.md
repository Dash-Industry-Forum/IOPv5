# Reconciliation of the earlier decision register with the editor's candidate

Branch `integration/register-reconciliation`, based on 38b1ca2 (Part 2 0.5, Part 3 0.4,
Part 4 0.7, Part 12 0.8, Part 13 0.3). This file closes the items of the earlier Working Group
decision register with traceability to the editor directions of 2026-12-24
([`EDITOR-DIRECTIONS.md`](EDITOR-DIRECTIONS.md), directions A to H) and to the implemented
text. The questions that stay open are consolidated in [`OPEN-QUESTIONS.md`](OPEN-QUESTIONS.md)
(OQ-nn, V-nn).

Inputs (owner's assets, read-only): the integrated decision register of Parts 2, 3 and 4
(campaign 4) with its recommendation packages (the Part 2/Part 4 discussion package with clusters
A to I, the Part 4 decision package, the Part 3 investigation D-P3-01 to D-P3-11), the campaign 8
timing decisions D-T-01 to D-T-07, the campaign 9 independent reviews of Parts 2/3, 4 and 12 and
the campaign 9 validator comparison. Implementation records in this folder:
[`part02-resolution-log.md`](part02-resolution-log.md),
[`part03-resolution-log.md`](part03-resolution-log.md),
[`part04-resolution-log.md`](part04-resolution-log.md),
[`part12-resolution-log.md`](part12-resolution-log.md),
[`review-fixes-p2-p3.md`](review-fixes-p2-p3.md), [`review-fixes-p4.md`](review-fixes-p4.md),
[`p2-p4-consistency.md`](p2-p4-consistency.md),
[`timing-model-migration.md`](timing-model-migration.md),
[`feature-inventory-review.md`](feature-inventory-review.md),
[`feature-coverage-check.md`](feature-coverage-check.md) and the `handoff-*.md` files.

## Counts by status

| Status | Rows |
|---|---:|
| closed-implemented | 76 |
| closed-superseded | 7 |
| closed-no-change | 7 |
| open | 5 |
| **all** | **95** |

Status values:

- **closed-implemented**: the direction is implemented in the text, the inventory, the validators
  or Part 12. Where the direction chose differently from the earlier recommendation, the note says so.
- **closed-superseded**: the question no longer arises, because a direction or another resolution
  removed it.
- **closed-no-change**: resolved by keeping the existing text or rule.
- **open**: not settled. The row names the OQ, scope or tool entry of `OPEN-QUESTIONS.md`.

A row may be closed and still point to a residual question. For example, the template rule P3 is
closed, and whether `$Time$` and `$Number$` may be combined is OQ-02.

Conventions:

- `P2 #anchor` is an anchor of `specs/part02-core-cmaf/01-core-cmaf.inc.md`. P3 is
  `specs/part03-on-demand/01-on-demand.inc.md`, and P4 is `specs/part04-live-low-latency/`.
- Requirement IDs are those of `docs/reconciliation/part0N/requirements.yaml`. "ret." means that
  the record is retired.
- Part 12 statement IDs are those of `docs/reconciliation/part12/check-catalogue.csv`.
- Examples are under `specs/<part>/examples/` (`per-rule/` unless the path says otherwise).
- Every ID and anchor below was checked against the sources at 38b1ca2.

## 1. Register items

### 1.1 Step 1: sources and baseline (cluster A)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| W0 | r8: approving body and IPR review | Owner decides how to ask the WG | G | closed-superseded | P4 `#live-sources`, `#ll-r8-reconciliation`; inventory source `r8` | `docs/reconciliation/source-status.md`; Part 4 log "Source status" | Direction G makes r8 the technical starting point and states its source status. Approving body and IPR review are not recorded. This is a provenance fact, not a technical question |
| D-P2-08 Q2 | Part 2/4 replace or reference the Timing Model | Replace, with a coverage table (package 3.A) | A | closed-implemented | P2 `#scope`, `#timing-model-differences`; P4 `#live-timing-model`, P4-R180 to P4-R200 | `timing-model-migration.md`: 131 of 131 statements homed (83 Part 2, 48 Part 4), 9 deliberate differences | The deprecation notice is prepared but not executed. The Timing Model publication and its addresses are unchanged |
| D-P2-12 (Q1) | Edition baseline of ISO/IEC 23009-1 and 14496-12 | One coordinated move of all parts (package 3.A) | A | closed-implemented | Part 2 `.bs` biblio; P2 `#scope`, `#open-issues` | `docs/reconciliation/iso-23009-1-editions.md`; `docs/reconciliation/part12/editions.csv` | References stay on 23009-1:2022 and 14496-12:2022 (the ISOBMFF year is corrected from 2024). Unchecked clause numbers are marked; checking them is V-01 |
| D-P2-12 Q2 | `mdhd`, 2^53 − 1, the `tkhd` error of the Timing Model | Confirm both; report `tkhd` to the TM maintainers | A | closed-implemented | P2 `#indexed-addressing` P2-R039; `#timescale-constraints` P2-R134; `#timing-model-differences` | `timing-model-migration.md` statement 129 | The `tkhd` report is erratum candidate E-TM-1 |
| S-1 (A-1) | Schema edition used for validation | Keep both pins: 5th edition primary, 6th additional | H | closed-no-change | Part 12 `#edition-model`; `editions.csv` | `tests/test_mpd_schema.py --edition all`; `tests/mpd-schema-expectations.yaml` | Both editions are pinned by commit and SHA-256 |
| A-2 | Later-edition (6th) features in IOP scope | Treat them as "not defined in this part" (with D-P2-07 open 1) | B | closed-implemented | P2 `#segment-addressing-features` P2-R185 | examples `addressing-feature-failover-content`, `addressing-feature-tolerance` | Not used unless another part permits them (Part 5 permits `@pdDelta`). The list was completed from the 2022/2026 schemas (R23-15) |
| A-3 | `ServiceDescription@id` required by the 6th-edition schema | Ask whether the text says so | G | closed-implemented | P4 `#ll-so-requirements` P4-R275 | `P4_LL_SERVICE_DESCRIPTION_ID_MISSING` (ERROR); example `ll-service-description-id-missing` | Implemented by the R4-13 fix |
| A-4 | DVB-DASH edition; RFC 7232 for conditional GET | Verify | G | closed-implemented | P4 `#live-mpd-refreshes` (RFC 9110); Part 4 biblio `DVBDASH` | — | The RFC reference is updated. The DVB-DASH edition and clause numbers are still unchecked (V-05) |
| D-P3-01 | `dash-if-ondemand`: keep, new URI or deprecate | Keep the URI, restore the v4.3 constraints, delete "unless superseded" | F | closed-implemented | P3 `#ondemand-profile`, `#ondemand-profile-mpd`, `#service-offering`; P3-R016, R017, R020, R021, R030, R039 | `P3_ONDEMAND_PROFILE_NOT_IN_MPD`; example `ondemand-profile-not-in-mpd` | The Conformance Software checks `SegmentTemplate@indexRange` (upstream #787). For IOP v4.3 3.2.4 see OQ-06 |

### 1.2 Step 2: clock and availability (clusters B, C)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| D-P2-02 / PC-P2-02 | UTCTiming shall or should; schemes | Option (a): "shall", the four TM schemes, `http-ntp` in low latency only (package 3.B) | E | closed-implemented | P2 `#clock-sync` P2-R026, R027, R028, R137, R159; P4 `#live-sync-service` P4-R063, `#live-sync-client` P4-R066 | `P2_UTCTIMING_MISSING_DYNAMIC`, `P2_UTCTIMING_SCHEME_INVALID`, `P4_UTC_TIMING_MISSING` (ERROR); examples `utctiming-missing`, `utctiming-scheme-ntp` | P4-R064 ret. No default time source |
| D-P2-02 open 1 | Scheme rule for UTCTiming inside ProducerReferenceTime | — (open in the package) | E | closed-implemented | P2 `#clock-sync` P2-R165 | — | Part 13 finding 5 |
| D-P2-02 open 2 | UTCTiming in a static MPD with `@availabilityStartTime` | — (open in the package) | E | closed-implemented | P2 `#clock-sync` P2-R214 (should); P4 `#live-sync-service` P4-R274 (should); P3 `#live-to-ondemand` | `P2_UTCTIMING_MISSING_STATIC_AST` (WARNING); examples `static-availability-start-time-utctiming`, `static-availability-start-time-no-utctiming`; P12-4-MPD-82 | Implemented by R4-08 and the Part 13 refresh. Parts 2, 3 and 4 agree: "should" (IOP v4.3 4.7.2) |
| P7 | Low-latency restriction to three millisecond-accurate schemes | Keep, with D-P2-02 | E | closed-no-change | P4 `#ll-so-requirements` P4-R083 | — | Equal to the Part 2 low-latency set |
| Leap seconds (3.B) | TM "shall" for every dynamic presentation, or "should" for low latency only | None ("needs WG") | E | closed-implemented | P4 `#live-sync-service` P4-R208 (shall), P4-R269 | `P4_LL_LEAP_SECOND_INFORMATION_MISSING`; P12-4-MPD-62 | The TM "shall" is restored. The validator checks low-latency MPDs only, a recorded check gap (`handoff-p12.md`) |
| v4.3 4.7.2/4.7.3 | Scheme cautions; client rules | Needs WG | E | closed-implemented | P4 `#live-sync-service` P4-R207 and Note; `#live-sync-client` P4-R209 to P4-R212 | — | The cautions on `http-head` and `direct` are a Note. RFC 7164 is not cited |
| D-P2-01 / PC-P2-01 | `@availabilityTimeComplete` | Allow it for chunked delivery under MPEG-DASH semantics (package 3.C) | D | closed-implemented | P2 `#availability-time-complete` P2-R172 to P2-R174 (P2-R132 ret.); P4 `#ll-chunked-as` P4-R261, `#ll-segment-as` P4-R106, `#ll-client` P4-R143 | `P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE`; P12-2-MPD-60, P12-2-MPD-61 | General semantics are in Part 2, the low-latency use is in Part 4 |
| P1 | ATO/ATC rules in Chunked Adaptation Sets, incl. Representation level | Decide with D-P2-01 | D | closed-implemented | P2 `#segment-availability-general` P2-R169 (shall), P2-R206 (should); P4 `#ll-chunked-as` P4-R260 to P4-R262 | `P2_AVAILABILITY_WINDOW_DIFFERS`, `P2_AVAILABILITY_REPRESENTATION_LEVEL`; examples `availability-representation-level-same`, `availability-path-differs` | The same effective values per delivery path (R23-12, R4-14) |
| #41 (with #60) | Several `@availabilityTimeOffset` values: sum or deepest level | Ask the MPEG experts | D | closed-implemented | P2 `#availability-time-offset` P2-R171 | `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE`; P12-2-MPD-59 | One value per path, so both readings give the same value on conforming content (option iii). No question is kept |
| P11 | ATC named twice in r8 9.X.4.4 item 3; SSD wording | Correct | G | closed-implemented | P4 `#ll-segment-as` P4-R106; `#ll-introduction` | — | The second attribute is ATO |
| P2 | Client presentation-latency computation | Choose one r8 formula | E | closed-implemented | P4 `#ll-client` P4-R263 to P4-R265 | worked example (3.5 s) in `#ll-client` | PTA = `@presentationTime`. The legacy anchor uses the effective AST (R4-27) |
| P10 | `prft` flags and the WCA formula | Restore with corrections | E | closed-implemented | P4 `#ll-prft`, `#ll-prft-linkage` P4-R258 | — | WCA = WC − (PT − PTO)/TS. The meaning of the flag values is OQ-07 |
| D-P3-03 | Live-only attributes in static MPDs; AST; ATO | "should not"; AST permitted | F | closed-implemented | P3 `#common-mpd-requirements` P3-R002; P2 `#static-services` P2-R113, R114, R197; `#segment-availability-general` P2-R170 | `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT`, `P3_SUGGESTED_PRESENTATION_DELAY_PRESENT` (WARNING) | P3-R005, R006, R007, R014 ret. |

### 1.3 Step 3: timeline and addressing (cluster D)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| D-P2-03 / PC-P2-03 | Gaps in segment references | Package 3.D | C | closed-implemented | P2 `#signalled-gaps`, `#gap-client-behaviour`, `#gap-free-constraints`; P2-R022, R023, R160, R198 to R204, R210 | `P2_GAP_FREE_VIOLATION`, `P2_PERIOD_GAP`; examples `period-early-terminated`, `gap-free-early-terminated-period` | Direction C permits signalled gaps and defines a gap-free constraint set (`http://dashif.org/guidelines/gap-free-v5`) after evaluating the existing identifiers. The identifier is entered in the DASH-IF catalogue at publication |
| D-P2-07 / PC-P2-07 | Addressing restrictions (TM items 1 to 7) | Adopt the TM items | B | closed-implemented | P2 `#segment-list`, `#segment-addressing-features`, `#segment-information-inheritance`, `#template-variables`, `#segment-durations`, `#segment-template-parameters`, `#simple-addressing`; P2-R185, R190, R209 | `P2_EPTDELTA_OUT_OF_RANGE`, `P2_SIMPLE_TIME_ADDRESSING`; examples `simple-eptdelta-negative`, `simple-eptdelta-positive` | Part 13 open question 2 is closed. The `@eptDelta` range (R23-01) was added |
| D-P2-07 open 2 | Unnecessary segment references; single `sidx` index | Adopt the TM rules | B | closed-implemented | P2 `#unnecessary-segment-references` P2-R163, R164; `#index-segment-structure` P2-R192 | `P2_UNNECESSARY_SEGMENT_REFERENCE`; example `timeline-negative-repeat-after-end` | — |
| D-P2-07 item 6 | `S` element changes in MPD updates | Rules in Part 2; Part 4 refers to them | B | closed-implemented | P2 `#explicit-addressing` P2-R144; P4 `#live-mpd-update-constraints` P4-R193 | P12-2-XV-17 | Extended by R23-19 (finalising a negative `S@r`) and R4-32 (removal at the end) |
| D-P2-07 item 11 | `@endNumber` and the last Segment number | — | G | closed-implemented | P4 `#live-mpd-last-segment` P4-R201 to P4-R206 | — | `@endNumber` is not used (P2-R185) |
| P3 | "`$Number$` and `$Time$`" in r8 | "or" | B | closed-implemented | P4 `#ll-adaptation-set` P4-R101 | P12-2-MPD-22 (note) | Whether both may appear in one template is OQ-02 |
| P4 | How much the Segment duration may vary | Reuse v4.3 ±0.5·DUR, or refer to Part 2 | B | closed-implemented | P2 `#simple-addressing-inaccuracy` P2-R195; P4 `#ll-adaptation-set` P4-R102 | — | Part 4 refers to Part 2 |
| D-P3-09 | Gaps in an on-demand SegmentTimeline | Follow D-P2-03 | F, C | closed-implemented | P3 `#period-timing`, `#segment-information-derivation`; P2 `#signalled-gaps` | The Part 2 validator reports such gaps (`P3_PERIOD_NOT_COVERED` removed) | P3-R010, R011 ret. |
| D-P3-04 (#51) | `sidx` field values, `@subsegmentAlignment`, `@subsegmentStartsWithSAP` | Profile rules in Part 3 | F, B | closed-implemented | P3 `#ondemand-profile` P3-R018, R019, R031, R032, R033, R040 | `P3_ONDEMAND_SUBSEGMENT_SAP`; P12-3-SEG-09 | P3-R022 ret. Whether IOP v4.3 made all field values mandatory is V-06 |
| D-P3-07 | Preferred addressing; v4.3 Table 5 | State only the differences from Part 2 | F, B | closed-implemented | P3 `#ondemand-live-profile-structures` P3-R013; `#ondemand-profile-mpd` (`#ondemand-profile-mpd-table`) P3-R020 | — | No preferred mode beyond Part 2 |
| D-P3-08 | Presentation duration | Follow Part 2 | F, C | closed-implemented | P2 `#first-last-period-timing` P2-R012, R016, R017; P3 `#service-offering` P3-R023, R034 | `P3_LAST_PERIOD_DURATION_NOT_POSITIVE`, `P3_PERIOD_TIMING_INCONSISTENT` | P3-R003, R009 ret. The Part 5 IF-5 conflict is gone |

### 1.4 Step 4: Periods and profiles (cluster E)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| D-P2-04 / PC-P2-04 | Period connectivity | Option (a): TM text | C | closed-implemented | P2 `#period-connectivity-general`, `#period-connectivity`, `#period-continuity` | — | The existing descriptors are the only inter-Period signalling |
| D-P2-05 / PC-P2-05 | Samples on Period boundaries; rule P2-R158 | Option (a), with P2-R158 reviewed as a new proposal | C | closed-implemented | P2 `#samples-on-period-boundaries` | — | P2-R158 ret.: no decoding restriction beyond the established model |
| D-P2-06 / PC-P2-06 | Period splitting normative or informative | Option (a): informative | C | closed-implemented | P2 `#period-splitting`, `#good-multi-period` | — | No blanket random-access restriction |
| D-P2-10 | Multi-Period profile signalling | Decide with D-P3-02: per-Adaptation-Set `@profiles` | A, F | closed-implemented | P2 `#multi-period-profile-signalling` P2-R106, P2-R215 | `P3_PERIOD_PROFILES_NOT_IN_SCHEMA`; `period-profiles.mpd` schema-invalid under both editions (`tests/mpd-schema-expectations.yaml`) | `Period@profiles` is in no schema edition. P2-R106 follows IOP v4.3 2.4.2 (R23-04). The subset rule is OQ-04 |
| D-P3-02 | Mixed on-demand identifier and per-Period signalling | Option 1, decided with D-P2-10; one spelling | F | closed-implemented | P3 `#mixed-on-demand` P3-R028, R035 to R038 | `P3_MIXED_PROFILE_NOT_IN_MPD` (ERROR), `P3_MIXED_PROFILE_MISSING`; P12-3-MPD-20 | The spelling is `dash-if-mixed` (Part 1 Annex A). P3-R001 ret. The residual question is OQ-05 |
| E-1 | Low-latency client at Period boundaries (joining, catch-up) | WG question (no r8 source) | G | open | P4 `#ll-client` P4-R263 (latency within each Period) | — | OQ-13 |
| E-2 | Identifier registry and the low-latency identifier | — | G | open | P4 `#ll-so-general` | — | OQ-14; Part 1 erratum candidate E-P1-3 |

### 1.5 Step 5: MPD updates, end of live, live-to-VoD (cluster F)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| #50 (with #69) | Seeking in the effective time shift buffer | Package 3.F | G | closed-implemented | P4 `#presentation-delay` P4-R183 | — | TM rule restored |
| #83 | Interpretation of `@timeShiftBufferDepth` | Package 3.F | G | closed-no-change | P4 `#time-shift-buffer`, `#availability-window` P4-R020 | `P4_TIME_SHIFT_BUFFER_DIFFERS`; examples `time-shift-buffer-same`, `time-shift-buffer-differs` | TM semantics kept. P4-R020 also covers the element-level attribute (R4-12) |
| #84 | Client rules for dynamic MPD processing | Package 3.F | G | closed-implemented | P4 `#live-mpd-update-constraints` P4-R194, R272, R273; `#live-mpd-remove-content` P4-R198; `#live-mpd-refreshes` | — | — |
| #85 | Placement of the last-segment-number descriptor | Package 3.F | G | closed-implemented | P4 `#live-mpd-last-segment` | — | Adaptation Set or Representation |
| #86 | Not offering the last Segment signalled in the MPD | Package 3.F; draft issue comment | G | closed-implemented | P4 `#live-mpd-last-segment` P4-R201, R202 | — | An MPD update is preferred |
| #56 (with #75) | `lmsg` | Package 3.F | G | closed-implemented | P4 `#live-mpd-last-segment` P4-R203, R204, R206 | — | IOP v4.3 4.4.3.5 restored |
| D-P3-06 | Home of live-to-on-demand; non-zero first Period start | Part 4 owns the transition; Part 3 exception | C, F | closed-implemented | P4 `#live-to-vod`, `#live-to-vod-offering`, `#live-to-vod-transition` P4-R224, R226, R227, R232, R234, R240; P3 `#live-to-ondemand`; P2 `#static-services` | Part 4 examples `live2vod-scheduled-static.mpd`, `live2vod-scheduled-ended.mpd` (Part 3 expectation `{}`) | No Part 3 exception: live2vod sets `Period@start` to 0 and the PTO to the start time (P3-R008 ret.). live2vod is incorporated (direction C). The source formula is corrected (R4-07, E-L2V-1) |

### 1.6 Step 6: robustness (cluster G)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| P5 | Robustness and failover | Restore v4.3 4.8.2, 4.8.5, 4.8.6; generic HTTP handling in Part 2 | G | closed-implemented | P4 `#live-robustness` P4-R213 to P4-R223, `#ll-failover`; P2 `#segment-loss-handling` P2-R207, R208 | P12-2-CLI-27, P12-2-CLI-28 | v4.3 4.8.7/4.8.8 replaced by one requirement |
| #87 | 404 handling in live services | Restore v4.3 4.3.6, 4.8.5, 4.8.2 | G | closed-implemented | P4 `#live-robust-http`, `#live-robust-segment-unavailability` P4-R219; `#live-mpd-last-segment` P4-R205; P2 P2-R207 | — | The Date-header rule is unconditional (R4-09) |
| D-P3-10 | Part 3 client rules | Move to Part 2 if general | F | closed-implemented | P2 `#segment-time-mapping` P2-R196; P3 `#client-operation` P3-R026 | — | P3-R012, R025 ret. |

### 1.7 Any time (cluster H and scope)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| D-P2-08 Q1 / PC-P2-08 | CMAF scope: container or media profiles | Option (a): container in Part 2, media profiles in Parts 7 to 9 | A | closed-implemented | P2 `#cmaf-structural-model` P2-R002; `#cmaf-exceptions` P2-R205, R213 | `P2_PROFILE_MP2T`; example `profile-mp2t` | Exceptions and exclusions are listed. For the Part 7 wording see E-P7-1 |
| D-P2-09 | Timing of stand-alone text files | Option (a) | A | closed-implemented | P2 `#standalone-text-timing` P2-R129, R130; `#cmaf-exceptions` | — | A listed CMAF exception. The Part 9 scope is unchanged |
| D-P3-05 | Seeking, trick modes, restart, `#t=` | No Part 3 rules | F | closed-implemented | P3 `#seeking-trick-modes` | — | Trick modes are in Part 11 `#trick-mode` |
| #77, #82 | `#t=` media fragments; restart | Part 11 or Part 2 | A | open | none (no text in Part 2 or Part 3) | — | Scope question OQ-16 |
| D-P3-11 | DVB-DASH notes in Part 3 | Verify against TS 103 285 or remove | F | closed-implemented | P3 `#doc-references`, `#mixed-on-demand` (notes) | — | The claims could not be verified and were removed |
| D-P2-11 | Restrictions stricter than DASH | Confirm per record, last of cluster H | A–E | closed-implemented | P2 inventory dispositions `keep`: P2-R012, R020, R026, R031, R041, R131; P2-R132 replaced by P2-R172 to R174 | — | Inherited by Parts 3 and 4 |

### 1.8 Last: low latency (cluster I)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| P6 | `emsg` placement | Keep in Part 4 until Part 10 covers it | D, G | closed-no-change | P4 `#ll-chunked-as` P4-R113 to P4-R115 | — | Part 10 v5.0.0 has no contrary rule |
| P8 | Informative examples that contradicted the rules | Confirm the editor corrections | G | closed-implemented | P4 `#ll-ffmpeg-config`, `#ll-ffmpeg-examples` | FFmpeg 9.0.1 runs (R4-28) | Correction notes for Examples 2, 3, 5, 6 |
| P9 | Informative r8 text missing from the draft | Restore the listed sentences | G | closed-implemented | P4 `#ll-guidelines-general` | — | LL010, LL171, LL251 |
| #88 | Broadcast TV profile | No proposal | G | closed-no-change | P4 `#ll-multicast` (placeholder) | — | Deferred in r8; out of scope of this edition |
| I-3 | Level of `ProducerReferenceTime` | Option 1: Adaptation Set, or every Representation with the same mapping | E | closed-implemented | P2 `#producer-reference-time` P2-R175, R176; P4 `#ll-adaptation-set` P4-R094 | `P2_PRFT_LEVEL`, `P4_LL_PRFT_NOT_ON_EVERY_REPRESENTATION`; example `ll-prft-representation-level` | D-T-01. dashcheck does not read Representation-level PRFT (tool defect T-12) |
| I-3 (r8 example) | Internal inconsistencies of the r8 FFmpeg example | Editorial, with P8 | G | closed-implemented | P4 `#ll-ffmpeg-examples`, `#ll-prft` | — | `-write_prft 1`, `wallClockTime` spelling, escaped `&` (C52) |
| I-1 | Part 2 low-latency example: Part 4 conformance, or "not a Part 4 service" | Owner choice | A, G | closed-superseded | P2 `#terms-definitions` (dfn `#low-latency-service`); P4 `#ll-so-general` (Note) | `specs/part02-core-cmaf/examples/valid-low-latency-chunked.mpd` | Since R4-31, a service with `Latency@target` and without the profile is a Part 2 low-latency service and a Part 4 legacy offering. No example change is needed |
| R1 | FFmpeg writes `UTCTiming@value` without XML escaping | Owner decision; nothing posted | — | closed-no-change | — | P4 `#ll-ffmpeg-examples` (escaped in the text) | A tool defect (T-15), not a specification item |

### 1.9 Register sections 3 and 4

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| Reg. §3 | Part 12 agreement-status labels (agreed-published, agreed-cr, proposed, provisional) | Proposed rules for 304 candidate checks | H | closed-superseded | Part 12 `#conformance-check-classes`, `#statement-severity` | `part12_catalogue.py check`; catalogue column `agreement_status`; Part 12 log H-03, H-04 | Replaced by the classes agreed, editor-resolved and experimental (`EDITOR-DIRECTIONS.md` §1) |
| Reg. §4 (tools) | Conformance Software issues: `Period@profiles`, `SegmentTemplate@indexRange`, misspelled identifiers | Owner decisions | H | open | — | `docs/reconciliation/part12/upstream-issues.csv` | #787 and #786 are filed; the `MixedOnDemand.php` item is not filed (T-08). Listed as tool defects, not questions |
| Reg. §4 (branch) | Push the Part 3 branch as a draft PR | Owner decision | — | closed-superseded | — | Part 3 is integrated in the editor's candidate | No push in this work |

## 2. Other identifiers of the recommendation packages

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| C1–C3 | Part 4 contradictions on UTCTiming: presence, schemes, client without UTCTiming | With D-P2-02 | E | closed-implemented | as D-P2-02 | as D-P2-02 | — |
| C4 | Part 4 contradiction on `@availabilityTimeComplete` | With D-P2-01 | D | closed-implemented | as D-P2-01 | as D-P2-01 | r8 contradiction 6 (`false`) |
| C5 | Part 4 "gaps are possible" against Part 2 | With D-P2-03 | C | closed-implemented | P4 `#live-segment-derivation`, `#live-robust-encoder-failure` P4-R220 | as D-P2-03 | — |
| C6 | Negative `S@r` broader than the TM | With D-P2-07 | B | closed-implemented | P2 `#explicit-addressing` P2-R141, P2-R144; P4 P4-R193 | — | Negative `S@r` on the last `S` only (TM, agreed) |
| C7 | Representation-level availability attributes | With P1 | D | closed-implemented | as P1 | as P1 | — |
| C8 | "`$Number$` and `$Time$`" | With P3 | B | closed-implemented | as P3 | as P3 | — |
| C52 | Part 4 Example 1 (FFmpeg) | Editor correction | G | closed-implemented | P4 `#ll-ffmpeg-config`, `#ll-ffmpeg-examples` | — | `-re`, GOP 45, escaped `&` |
| K1–K3 | Timing Model against Part 4: clock | With D-P2-02 | E | closed-implemented | P2 `#clock-sync`; P4 `#live-sync-service` | `timing-model-migration.md` | — |
| K4 | Timing Model forbids `@availabilityTimeComplete` | With D-P2-01 | D | closed-implemented | P2 `#availability-time-complete`; `#timing-model-differences` | `timing-model-migration.md` | A listed difference from the TM |
| K5, K6 | Timing Model: no gaps; negative `S@r` | With D-P2-03, D-P2-07 | C, B | closed-implemented | P2 `#signalled-gaps`, `#explicit-addressing`; `#timing-model-differences` | `timing-model-migration.md` | Signalled gaps are a listed difference |
| K7 | Timing Model: unrelated Periods; discontinuous timelines | With D-P2-04 | C | closed-implemented | P2 `#period-connectivity-general` | — | — |
| R1–R7 (cond.) | Part 4 text under each Part 2 option (`conditional-resolutions.md`) | Start after steps 1–2 | A–G | closed-superseded | — | `docs/reconciliation/part04/conditional-resolutions.md` (history) | The options were decided by the directions |
| PKG4 §4 v4.3 4.11.3 | v4.3 4.11.3 largely superseded; confirm | Confirm | B, G | closed-superseded | P2 `#simple-addressing-inaccuracy` P2-R195 (4.11.3.4); P2 `#segment-loss-handling` (4.11.3.5) | `docs/reconciliation/part04/v43-migration-gap.md` | 4.11.3.2 and 4.11.3.3 are covered by the low-latency and update clauses |
| PKG4 §4 editorial | R004/R005 by reference; Part 2 biblio entry; "must not"; `Resync@marker` `true` | Editor confirmation | G | closed-implemented | P4-R004, R005 ret.; P4 `#ll-resync` | — | Two "it is recommended" sentences remain in informative text (P4 `#ll-prft`, `#ll-mpd-cmaf`), an editorial item |
| PKG4 §4 Part 5 | Part 5 Table 5: ATO indentation, "slate" error, broken references | Record | — | closed-no-change | — | `docs/reconciliation/part05/defects.md` D2, D3 | Published text: erratum candidate E-P5-1 |
| PKG4 §4 Part 2 example | Part 2 low-latency example and the Part 4 profile | Owner choice | A, G | closed-superseded | as I-1 | as I-1 | — |

## 3. Timing decisions D-T-01 to D-T-07 (campaign 8)

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| D-T-01 | PRFT signalling level (I-3) | Adaptation Set, or every Representation with the same mapping | E | closed-implemented | P2 `#producer-reference-time` P2-R175; P4 `#ll-adaptation-set` P4-R094 | `P2_PRFT_LEVEL`; example `ll-prft-representation-level` | — |
| D-T-01a | Adaptation Set and Representation PRFT together | Conflicting same-`@type` mappings prohibited | E | closed-implemented | P2 P2-R176 (P4-R256 ret.) | `P4_LL_PRFT_MAPPING_CONFLICT` | This also settles ambiguity S-2 (override or union): both readings give the same mapping |
| D-T-02 | Linkage of MPD PRFT and `prft` box; `@id` | Same Representation, `reference_track_ID`, `@type`↔flags; `@id` unique in the MPD | E | closed-implemented | P2 P2-R177, R178; P4 `#ll-prft-linkage` P4-R251, R252, R258 (P4-R253 ret.) | `P2_PRFT_TYPE_DUPLICATE`, `P2_PRFT_ID_DUPLICATE` | MPD-wide `@id` uniqueness is an editor decision (S-5). The flag correspondence is OQ-07 |
| D-T-03 | Timescale normalisation | Arithmetic in seconds; compare offsets with a tolerance | E | closed-implemented | P2 `#producer-reference-time` P2-R180 | `P2_PRFT_MAPPING_DIFFERS`, `P4_LL_PRFT_MAPPING_DIFFERS`; P12-2-XV-25 | "Within one sample" is the criterion. The 2 ms MPD-only bound is a working value reported as warn (Part 12 log H-11) |
| D-T-04 | `@presentationTimeOffset` and R098 | `@presentationTime` = PTO as "should"; consistency "shall" | E | closed-implemented | P2 P2-R181, P2-R180 (P4-R098, R255 ret.) | `P2_PRFT_PRESENTATION_TIME_NOT_PTO`, `P4_LL_PRFT_PRESENTATION_TIME` (WARNING) | — |
| D-T-05 | Edit lists: `prft` media time before or after `elst` | Ask MPEG; interim "should not"; report both readings | E | open | P2 `#producer-reference-time` P2-R183 (class open); P4 `#ll-adaptation-set` (Issue referring to Part 2; P4-R257 ret.) | P12-2-SEG-04 (experimental; replaces P12-4-XV-42) | OQ-01 |
| D-T-06 | `@wallClockTime` format | xs:dateTime in UTC whatever the scheme | E | closed-implemented | P2 P2-R179 (format, shall); P4 P4-R254 (UTC, should) | `P2_PRFT_WALLCLOCK_FORMAT` | — |
| D-T-07 | Negative and large media times | No negative media time; version 1 when 2^32 can be reached | E | closed-implemented | P2 P2-R182 (rebound by R23-17; P4-R259 ret.) | — | The non-negative clause is a Note (unsigned field) |

## 4. Independent reviews and the validator comparison (campaign 9)

One row per review. Each fix is in the review-fix logs, with its anchor, ID, code and commit.

| Old ID | Topic | Old recommendation | Dir. | Status | Where implemented | Evidence | Note |
|---|---|---|---|---|---|---|---|
| REV-P2P3 (R23-01..R23-20, Q1–Q8) | Review of Part 2 and Part 3 at c8ea0a8 | 20 findings, 8 questions | B, C, D, E, F | closed-implemented | `review-fixes-p2-p3.md` (Part 2 0.5, Part 3 0.4). New: P2-R209 to P2-R215, P3-R039, P3-R040. Rebound: P2-R106, R144, R169, R182, P3-R019, R028, R034, R036 ("should" → "shall") | 16 confirmed, 4 partly. New codes include `P2_EPTDELTA_OUT_OF_RANGE`, `P2_INDEXED_INIT_RANGE_MISSING`, `P2_PERIOD_GAP`; `tests/run_mpd_tests.py` | R23-04, R23-13 and R23-16 were limited to "should" with experimental checks (OQ-02, OQ-03, OQ-04). OQ-05 was found while fixing. Q2, Q7 and Q8 are settled by IOP v4.3 or the exclusion list |
| REV-P4 (R4-01..R4-32, Q1–Q9) | Review of Part 4 at c8ea0a8 | 32 findings, 9 questions | C, D, E, G | closed-implemented | `review-fixes-p4.md` (Part 4 0.7). New: P4-R270 to P4-R275. Retired: P4-R011, R033, R268. Rebound: P4-R012, R020, R047, R063, R175, R232, R234 | 23 confirmed, 9 partly. New codes include `P4_LIVE_EDGE_TIMELINE`, `P4_TIME_SHIFT_BUFFER_DIFFERS`, `P4_LL_SEGMENT_AVAILABILITY_PRESENT` | Findings that rest only on recalled ISO text got the smallest safe change and one question each (OQ-07 to OQ-12; edit lists stay OQ-01). Q4 (SAET) is settled in P2 `#segment-availability-general` |
| REV-P12 (R12-01..R12-25, Q1–Q9) | Review of Part 12 at 758338b | 25 findings, 9 questions | H | closed-implemented | Part 12 revision 0.9 (merge 70f1d07): ID ledger, classes, severity per check, finding-to-outcome mapping, result vocabulary with `incomplete`, per-campaign import | `review-fixes-p12.md`; `part12_catalogue.py check` (CI) | All 25 findings confirmed and fixed. Q3 (`Period@profiles`) settled by the schema; Q5 (`sidx` values) settled by IOP v4.3 3.10.3.4.2; Q6 and Q9 settled under direction H (see OPEN-QUESTIONS section 4). Q4 is OQ-18; Q1, Q2, Q8 are verification tasks |
| CMP-9 (R-1..R-5, Q1–Q3) | Cross-validator comparison at c8ea0a8 (Conformance Software 59d220b, dashcheck 3904445) | 5 suspected repository defects, 3 questions | H | closed-implemented | R-1/Q1: settled by the P4 `#ll-so-general` Note (R4-31). R-2, R-3: example MPDs completed and given distinct Segment URLs (merge 7c94043, `c9-example-fixes.md`). R-4: per-campaign importer; campaign 9 imported (`docs/reconciliation/part12/campaign9/`). R-5/Q2: settled by R23-04 (P3-R036 "shall") | campaign 9 `COMPARISON.md`; P12 crosswalk | Q3 is OQ-06. The tool defects are in `OPEN-QUESTIONS.md` section 7 |
