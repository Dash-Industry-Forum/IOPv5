# Handoff: Part 3 to Part 12 (editor's candidate 0.3, 2026-12-24)

From branch `integration/work-p3` (commit 88633ec and the commit with this file).
`specs/part12-*`, `docs/reconciliation/part12/*` and `tools/conformance/*` were not edited.
IDs are those of `docs/reconciliation/part03/requirements.yaml`; statuses follow
`EDITOR-DIRECTIONS.md` section 1 (source class `v43`/`tm` = agreed, `ed` = editor-resolved,
direction F). No Part 3 requirement is `open`, so no Part 3 check needs to be experimental
for that reason. The inventory now records the clause numbers of the built document (for
example 7.7 for `#ondemand-profile`, recorded earlier as 4.6); anchors are stable.

## 1. Retired Part 3 IDs and the catalogue rows that use them

| Retired ID | Reason (short) | Catalogue row | Proposed Part 12 action |
|---|---|---|---|
| P3-R001 | editorial (definition) | P12-3-MAN-01 | retire the statement |
| P3-R003 | restated Part 2 (P2-R112, P2-R012) | P12-3-MPD-02 | remap to P3-R002 (+ P2-R112), keep `P3_PRESENTATION_DURATION_UNDETERMINED` |
| P3-R004 | restated Part 2 (P2-R113) | P12-3-MPD-03 | remap to P3-R002 (+ P2-R113), keep `P3_MINIMUM_UPDATE_PERIOD_PRESENT` |
| P3-R005, P3-R006 | restated Part 2 (P2-R114, should not) | P12-3-MPD-04, MPD-05 | remap to P3-R002 (+ P2-R114); severity warning (agreed level "should not", D-P3-03); no longer "forbidden" |
| P3-R007 | withdrawn (D-P3-03; AST permitted) | P12-3-XV-03 | retire the statement |
| P3-R008 | restated Part 2 (P2-R012) | P12-3-MPD-06 | remap to P2-R012; `P3_FIRST_PERIOD_START_NOT_ZERO` stays (basis "Part 2 P2-R012") |
| P3-R009 | withdrawn (D-P3-08; MPD@mediaPresentationDuration suffices) | P12-3-MPD-07 | retire; validator code `P3_LAST_PERIOD_DURATION_MISSING` removed. A Schematron or Conformance Software rule that requires `Period@duration` on the last static Period must not be treated as an IOP v5 failure |
| P3-R010 | restated Part 2 (P2-R022 with signalled gaps) | P12-3-MPD-08 | remap to P2-R022/P2-R198 (Part 2 code `P2_TIMELINE_PERIOD_NOT_COVERED`, warning); Part 3 code `P3_PERIOD_NOT_COVERED` removed |
| P3-R011 | informative restatement | P12-3-MAN-02 | retire |
| P3-R012 | moved to P2-R196 | P12-3-CLI-01 | remap to P2-R196 |
| P3-R014 | withdrawn (D-P3-03) | P12-3-MPD-10 | retire; code `P3_LIVE_STRUCTURE_DYNAMIC_ATTRIBUTE` removed |
| P3-R022 | always met with P3-R019 | P12-3-SEG-06 (second mapping) | drop P3-R022 from SEG-06 (this also resolves Part 13 item 3 for SEG-06) |
| P3-R025 | generic client description | P12-3-CLI-02 | retire |

## 2. Changed Part 3 IDs (same ID, reworded; history in the inventory)

| ID | Change | Status | Check |
|---|---|---|---|
| P3-R002 | MPD@type static and conformance to the Part 2 static-service rules | editor-resolved (F/D-P3-03) | P12-3-MPD-01 `P3_TYPE_NOT_STATIC`; also the codes of MPD-02 to MPD-05 |
| P3-R013 | live-profile structures = Part 2 simple/explicit addressing | agreed (v43 3.10.1) | P12-3-MPD-09 (permission, no check) |
| P3-R016 | Indexed Self-Initializing Media Segment with Part 2 indexed addressing; no "unless superseded" | agreed (v43 3.10.3.2) | P12-3-SEG-07 `P3_ONDEMAND_NOT_INDEXED` |
| P3-R017 | `SegmentBase@indexRange` named | agreed (v43 3.10.3.2) | P12-3-XV-01 `P3_ONDEMAND_INDEX_RANGE_MISSING` (MPD part) |
| P3-R018 | single `sidx` = Part 2 index segment | agreed (v43 3.10.3.2) | P12-3-SEG-01 |
| P3-R019 | `sidx` references every subsegment, in order, to the end of the Segment | agreed (v43 3.10.3.4.2) | P12-3-SEG-06 |
| P3-R020 | the MPD information of `#ondemand-profile-mpd-table` is present | agreed (v43 3.10.3.4.1) | P12-3-MPD-12; new codes `P3_ONDEMAND_MPD_INFORMATION_MISSING` (BaseURL, SegmentBase@timescale, Initialization@range), and `P3_ONDEMAND_SUBSEGMENT_*` |
| P3-R021 | `@indexRange` contains the complete `sidx` | agreed (v43 Table 6) | P12-3-XV-01 (cross part; no MPD-only code any more) |
| P3-R023 | start of every Period determinable | editor-resolved (F/D-P3-08) | P12-3-MPD-13 `P3_PERIOD_TIMING_NOT_EXPLICIT` only |
| P3-R024 | unchanged text; status editor-resolved (F) | editor-resolved | P12-3-XV-04 |
| P3-R028 | per-Adaptation-Set `@profiles` signalling (no Period@profiles) | editor-resolved (F/D-P3-02) | P12-3-MPD-15: codes `P3_MIXED_PROFILE_MISSING`, `P3_MIXED_PROFILE_MISMATCH`; the Conformance Software `MixedOnDemand.php` check (Period@profiles) contradicts it, see `handoff-p3.md` |
| P3-R029 | client supports indexed addressing and the live structures used | agreed (v43 3.10.4) | P12-3-CLI-04 |

Unchanged and still mapped: P3-R015 (MPD-11), P3-R026 (CLI-03), P3-R027 (MPD-14). Their
status is now `agreed` (source v43).

## 3. New Part 3 IDs (need statements)

| ID | Rule | Status | Class | Validator code | Proposed statement |
|---|---|---|---|---|---|
| P3-R030 | Extended ISO BMFF On-Demand profile conformance (number unchecked) | agreed (v43 3.10.3.2) | segment / manual | — | new SEG or MAN statement; can reuse the ISO profile checks of the Conformance Software |
| P3-R031 | `sidx` field values of Part 2 `#index-segment-structure` mandatory for the profile | agreed (v43 3.10.3.4.2) | segment | — | P12-3-SEG-02 to SEG-05 now have a requirement: set `requirements: [P3-R031]` (they say "no IOPv5 requirement (v4.3 rule not carried over; D-P3-04)" in `tools/conformance/statements.yaml`) |
| P3-R032 | `AdaptationSet@subsegmentAlignment` = true | agreed (v43 Table 6) | mpd | `P3_ONDEMAND_SUBSEGMENT_ALIGNMENT` | new MPD statement |
| P3-R033 | `AdaptationSet@subsegmentStartsWithSAP` 1 or 2 | agreed (v43 Table 6) | mpd | `P3_ONDEMAND_SUBSEGMENT_SAP` | new MPD statement; also cross-checks SEG-05 |
| P3-R034 | Period@start agrees with previous start + duration | editor-resolved (F/D-P3-08) | mpd | `P3_PERIOD_TIMING_INCONSISTENT` | split from P12-3-MPD-13 into a new statement |
| P3-R035 | one structure kind per Period in mixed content | agreed (v43 3.10.4) | mpd | `P3_MIXED_PERIOD_STRUCTURES_DIFFER`, `P3_MIXED_PROFILE_MISMATCH` | new MPD statement |
| P3-R036 | MPD@profiles also lists the identifiers used (should) | editor-resolved (F/D-P3-02) | mpd | `P3_MIXED_PROFILE_NOT_IN_MPD` (warning) | new MPD statement, severity warning |
| P3-R037 | content should not use `dash-if-mixed-ondemand` | editor-resolved (F/D-P3-02) | mpd | `P3_MIXED_IDENTIFIER_V43` (warning) | new MPD statement, severity warning |
| P3-R038 | clients treat `dash-if-mixed-ondemand` as `dash-if-mixed` | editor-resolved (F/D-P3-02) | client | — | new CLI statement (player test) |

## 4. Validator and vectors

- Removed codes: `P3_LAST_PERIOD_DURATION_MISSING`, `P3_PERIOD_NOT_COVERED`,
  `P3_LIVE_STRUCTURE_DYNAMIC_ATTRIBUTE`.
- New codes: `P3_ONDEMAND_MPD_INFORMATION_MISSING`, `P3_ONDEMAND_SUBSEGMENT_ALIGNMENT`,
  `P3_ONDEMAND_SUBSEGMENT_SAP`, `P3_MIXED_PERIOD_STRUCTURES_DIFFER`,
  `P3_MIXED_PROFILE_MISSING`, `P3_MIXED_PROFILE_MISMATCH`, `P3_MIXED_PROFILE_NOT_IN_MPD`,
  `P3_MIXED_IDENTIFIER_V43`.
- Changed: the profile of a Representation is now the `@profiles` of the lowest level that has
  the attribute (Representation, Adaptation Set, MPD), as in GPAC, instead of the union of
  all levels; `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT` and `P3_SUGGESTED_PRESENTATION_DELAY_PRESENT`
  are always warnings; `P3_ONDEMAND_INDEX_RANGE_MISSING` maps to P3-R017 only;
  `P3_PERIOD_TIMING_INCONSISTENT` maps to P3-R034.
- Vectors: `specs/part03-on-demand/examples/` has 10 new files (positive
  `valid-mixed-on-demand.mpd`, `per-rule/static-availability-start-time.mpd`; negative
  `per-rule/ondemand-subsegment-alignment.mpd`, `ondemand-subsegment-sap.mpd`,
  `ondemand-mpd-information-missing.mpd`, `mixed-*.mpd`) and 3 renamed files
  (`last-period-duration-from-mpd.mpd` and `signalled-gap-at-period-end.mpd` are now positive,
  `live-structure-time-shift-buffer-depth.mpd` a warning). All are schema-valid under the 5th
  and 6th edition schemas except `per-rule/period-profiles.mpd` (intentional, Period@profiles).
  The Part 4 vector `live2vod-scheduled-static.mpd` is now also a Part 3 positive vector.

## 5. Conformance Software and dashcheck traceability

- DASH-IF Conformance Software (59d220b): `app/Modules/IOP/MPD/OnDemand.php` tests
  `SegmentTemplate@indexRange` (should be `SegmentBase@indexRange`, P3-R017);
  `MixedOnDemand.php` and `schematron/schematron.sch` (Period rule, L370-376, L109) test
  `Period@profiles` (should be Adaptation Set/Representation `@profiles`, P3-R028) and use
  `dash-if-mixed` (consistent with P3-R037); `Live.php` misspells `isoff-live` and
  `dash-if-ondemand`. Record these as known deviations in the Part 12 traceability; filing
  issues needs the owner's approval.
- No dashcheck rule was changed or checked by this work.
