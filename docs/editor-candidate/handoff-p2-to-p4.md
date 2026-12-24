# Handoff: Part 2 to Part 4

From the Part 2 editor's candidate (branch `integration/work-p2`, revision 0.3,
2026-12-24). Applied in the Part 2/4 reconciliation; see section 4 for the status. Each item names the Timing Model (TM) statement or the
Part 2 change, the proposed Part 4 home, and the Part 2 anchor that Part 4 refers to.
TM statement numbers are those of `docs/editor-candidate/timing-model-migration.md`.

## 1. Timing Model statements that belong in Part 4 (48)

| TM # | Topic | Proposed Part 4 home | Part 2 anchor for the common model |
|---|---|---|---|
| 39, 40 | `LeapSecondInformation` publication (TM "SHALL" for every dynamic presentation that can cross a leap second) and client processing | `#live-sync-service`, `#live-sync-client` (replace the note that the MPD time does not track leap seconds) | `#dynamic-services` (effective availability start time) |
| 45, 46, 47, 48, 49 | Time shift buffer: presenting samples, start of the buffer, `@timeShiftBufferDepth` presence, no seeking into removed content | `#time-shift-buffer` | `#segment-availability-general` |
| 50 to 55 | Presentation delay: client calculation, `@suggestedPresentationDelay` precedence and value constraint, seeking limits | presentation delay clause of `00-live-services` | `#segment-availability-general` |
| 56 to 65 | MPD update invariants (`@availabilityStartTime`, `Period@start`, `Period@duration`, `AdaptationSet@id`, set and order of Adaptation Sets and Representations, tracking by `@id`, changes well in advance) | `#live-updates-requirements` | `#mpd-updates`, `#explicit-addressing` (S element updates, P2-R144) |
| 66, 67, 68 | MPD validity and `@minimumUpdatePeriod` (incl. value 0: acquire a new MPD before using new segments) | `#live-mpd-snapshot-validity` | `#mpd-updates` |
| 69, 70 | In-band MPD validity events; services shall not require client support for them | `#live-segment-based` | `#mpd-updates` |
| 71 to 74 | Adding content (segment references not added before availability, combination with other changes, self-extending sequences) | `#live-mpd-add-content` | `#unnecessary-segment-references` (P2-R164 item 1) |
| 75 to 81 | Removing content (mechanisms, clients do not fail, explicit and repeating references, Periods before the time shift buffer) | `#live-mpd-remove-content` | `#unnecessary-segment-references` (P2-R164 item 4), `#explicit-addressing` |
| 82 to 87 | End of live content; conversion to a static presentation; dynamic MPD without further updates | `#live-mpd-end`, `#live-to-vod` | `#static-services`, `#first-last-period-timing` |
| 88, 89, 90 | MPD refreshes, conditional GET (cite RFC 9110 instead of the obsolete RFC 7232) | `#live-mpd-refreshes` | `#mpd-updates` |

## 2. Part 2 changes that Part 4 has to follow (contradictions K1 to K6 and Part 13 findings)

| # | Part 2 rule (anchor, ID) | Current Part 4 text | Needed in Part 4 |
|---|---|---|---|
| 1 | UTCTiming shall be present in a dynamic MPD; four schemes plus `http-ntp` in low-latency services; no `urn:mpeg:dash:utc:ntp:2014`; no default time source; rule also applies to UTCTiming inside ProducerReferenceTime (`#clock-sync`, P2-R026 to R028, R137, R159, R165) | "should", six schemes, client falls back to the system clock (`#live-sync-service`, `#live-sync-client`) | Refer to `#clock-sync`; keep only the low-latency restriction to `http-xsdate`, `http-iso`, `http-ntp` (P4-R083) and latency use |
| 2 | `@availabilityTimeOffset`: not on Representation-level elements; one value per path (segment information or BaseURL); effective value (`#segment-availability-general`, `#availability-time-offset`, P2-R169, R171) | Sum over levels (`00-live-services` availability window); r8 allows Representation level (Issue in `#ll-chunked-as`) | Replace the sum rule by a reference to the effective value; close the r8 Issue with P2-R169 |
| 3 | `@availabilityTimeComplete`: only with `@availabilityTimeOffset` on the same element; `false` only with a positive finite effective offset; `true` not signalled (`#availability-time-complete`, P2-R172 to R174) | r8 item 5 rule not stated in `#ll-chunked-as`; client rule at `02-low-latency` | State that a Low-Latency Chunked Adaptation Set uses chunked availability as defined in Part 2 (ATO > 0 and ATC = false on the same SegmentTemplate), keep the client behaviour |
| 4 | Signalled gaps permitted with explicit addressing; client behaviour; gap-free constraint set (`#signalled-gaps`, `#gap-client-behaviour`, `#gap-free-constraints`) | "Gaps are possible" in `#live-segment-derivation` | Refer to Part 2 for gaps; live clients refresh the MPD; a missing future segment at the live edge is not a gap |
| 5 | Negative `S@r` only on the last `S` element (P2-R141) | "A negative `@r` repeats until the next `@t` or the Period end" | Use the Part 2 rule |
| 6 | Simple addressing inaccuracy ±50 % normative (`#simple-addressing-inaccuracy`, P2-R195; question P4 option (i)) | P4-R102 "as indicated in the MPD" | P4-R102 refers to `#simple-addressing-inaccuracy` |
| 7 | `$Time$` and `$Number$` together not forbidden by Part 2 (P2-R188 retired) | `#ll-adaptation-set` requires both (r8 LL064) | Keep; Part 13 open question 3 (whether ISO/IEC 23009-1 allows both in one template) stays with Part 4 |
| 8 | ProducerReferenceTime general rules: level (AS or every Representation with the same mapping), no conflicting same-`@type` mappings, one per `@type` and level, unique `@id`, `@wallClockTime` as `xs:dateTime` with time zone, offset arithmetic, consistency within one sample, anchor at PTO as a "should", `prft` `media_time` non-negative and version 1 (`#producer-reference-time`, P2-R175 to R183; D-T-01 to D-T-07) | P4-R094 "at least one PRFT"; proposed P4-R098 `@presentationTime` = PTO (shall); spelling `@wallclockTime` | Keep the low-latency obligation (P4-R094), replace P4-R098 by a reference to P2-R181 (should), correct the spelling, take latency calculation (r8 PTA/WCA, questions P2 and P10) on top of the Part 2 offset `O_mpd = W − P/TS` |
| 9 | Edit lists: open question on `prft` `media_time` (Issue in `#producer-reference-time`); interim P2-R183 | — | Part 4 latency rules state that they rely on P2-R183 |
| 10 | Static last Period: `Period@duration` or `MPD@mediaPresentationDuration` (P2-R012, R017) | `#live-period-timing`, `#live-to-vod` | Keep the live-specific difference only; conversion procedure (live2vod, steps 1 to N, transition, grace period `@minimumUpdatePeriod` + `@maxSegmentDuration`) stays in Part 4 and refers to `#static-services` for the result |
| 11 | Duplicates: Period timing and `MPD@publishTime` | `#live-period-timing`, `#live-so-requirements`, `#live-updates-requirements` | Refer to `#first-last-period-timing` and `#mpd-updates` |
| 12 | Missing media in live: client retry, BaseURL fallback, then gap handling (P2-R204) | `#live-client` (robustness and failure handling, to be completed under direction G) | Refer to `#segment-loss-handling`; Part 4 keeps live-specific failure handling |

## 3. Latency calculation

Part 2 defines only the mapping (`#producer-reference-time`) and the media to
presentation time mapping (`#segment-time-mapping`). The latency formulas of r8 (PTA,
WCA, presentation latency; questions P2 and P10 of the Part 4 package) belong to Part 4.
With the Part 2 offset, the corrected r8 formula is `WCA = WC − (PT − PTO)/TS`.

## 4. Status after the Part 2/4 reconciliation (2026-12-24)

Applied on branch `integration/work-p24` (Part 2 revision 0.4, Part 4 revision 0.6). The
Timing Model statements of section 1 are mapped to Part 4 anchors and requirement IDs,
statement by statement, in `timing-model-migration.md`.

| Item | Status | Part 4 anchor (requirement IDs) |
|---|---|---|
| 1: TM 39, 40 | done | `#live-sync-service` (P4-R208, P4-R269); the Timing Model "shall" is restored |
| 1: TM 45 to 49 | done | `#time-shift-buffer` (P4-R025..R028, R180, R181) |
| 1: TM 50 to 55 | done | `#presentation-delay` (P4-R029..R031, R182..R184) |
| 1: TM 56 to 65 | done | `#live-mpd-update-constraints` (P4-R188..R192, R194), `#live-updates-requirements` (P4-R185) |
| 1: TM 66 to 68 | done | `#live-mpd-snapshot-validity` (P4-R036..R038) |
| 1: TM 69, 70 | done | `#live-mpd-snapshot-validity` (P4-R186, R187), not `#live-segment-based` |
| 1: TM 71 to 74 | done | `#live-mpd-add-content` (P4-R041, R042, R195, R196) |
| 1: TM 75 to 81 | done | `#live-mpd-remove-content` (P4-R047..R049, R197..R199), P4-R042 |
| 1: TM 82 to 87 | done | `#live-mpd-end` (P4-R050..R053, R200), `#live-to-vod-transition` (P4-R238, R240; TM 85 changed) |
| 1: TM 88 to 90 | done | `#live-mpd-refreshes` (P4-R054..R056) |
| 2.1 UTCTiming | done | `#live-sync-service` (P4-R063), `#live-sync-client` (P4-R066, P4-R068), `#ll-so-requirements` (P4-R083); validator checks both scheme lists |
| 2.2 `@availabilityTimeOffset` | done | `#availability-window`, `#ll-chunked-as` (P4-R260); r8 Issue closed; Part 2 rule changed to "same effective values" (P2-R169) |
| 2.3 `@availabilityTimeComplete` | done | `#ll-chunked-as` (P4-R261, R262) |
| 2.4 gaps | done | `#live-segment-derivation`, `#live-robust-encoder-failure`; a Segment not yet available at the live edge is handled by `#live-robust-http` and `#live-robust-segment-unavailability` (clock check, MPD refresh), not as a gap |
| 2.5 negative `S@r` | done | `#live-segment-derivation` refers to Part 2 `#explicit-addressing` |
| 2.6 simple addressing inaccuracy | done | `#ll-adaptation-set` (P4-R102) |
| 2.7 `$Time$` and `$Number$` | not applicable | Part 4 uses "or" (P4-R101), so it does not require both; whether ISO/IEC 23009-1 permits both is an open question in Part 2 `#template-variables` |
| 2.8 ProducerReferenceTime | done | `#ll-adaptation-set` (P4-R094), `#ll-prft-linkage` (P4-R258); P4-R098, R253, R255..R257, R259 retired; spelling `@wallClockTime` |
| 2.9 edit lists | done | Issue in `#ll-adaptation-set` refers to Part 2 `#producer-reference-time` (P2-R183) |
| 2.10 static last Period | done | `#live-to-vod-offering` refers to Part 2 `#first-last-period-timing` |
| 2.11 duplicates | done | `#live-so-requirements` (P4-R016) refers to Part 2 `#mpd-updates` |
| 2.12 missing media | done | `#live-robust-general`, `#live-robust-encoder-failure` refer to Part 2 `#segment-loss-handling`, `#gap-client-behaviour` |
| 3 latency calculation | done | `#ll-prft` (corrected WCA formula), `#ll-client` |
