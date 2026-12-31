# Handoff: Part 2 to Part 12 (conformance)

From the Part 2 editor's candidate (branch `integration/work-p2`, revision 0.3).
`specs/part12*`, `docs/reconciliation/part12/check-catalogue.csv` and
`tools/conformance/statements.yaml` were not edited on this branch. Validator:
`tools/validation/validate_part2_core_cmaf_mpd.py`. Existing finding codes were kept
(none renamed), so catalogue references stay valid.

## Changed severity or meaning of existing codes

| Code | Before | Now | Requirement IDs | Catalogue row |
|---|---|---|---|---|
| `P2_TIMELINE_GAP` | ERROR, gaps forbidden (P2-R160) | WARNING, a signalled gap (permitted, P2-R198); ERROR only through `P2_GAP_FREE_VIOLATION` | P2-R198 | P12-2-MPD-54 |
| `P2_TIMELINE_PERIOD_NOT_COVERED` | ERROR (P2-R022) | WARNING, gap at Period start or end | P2-R022, P2-R198 | P12-2-MPD-11 |
| `P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE` | ERROR unless `false` in a Low-Latency Chunked AS (P2-R132) | ERROR when ATC is on an element without ATO, or `false` without a positive finite effective ATO; no low-latency or PRFT condition | P2-R172, P2-R173 (P2-R132 retired) | P12-2-MPD-40 |
| `P2_STATIC_LAST_PERIOD_DURATION` | last Period needs `@duration` | `Period@duration` or `MPD@mediaPresentationDuration` | P2-R012 | P12-2-MPD-03 |
| `P2_ADDRESSING_MODE_UNDEFINED` | P2-R138 | also P2-R184 (SegmentList named) | P2-R138, P2-R184 | P12-2-MPD-45 |
| `P2_UTCTIMING_SCHEME_INVALID` | MPD children | also UTCTiming inside ProducerReferenceTime | + P2-R165 | P12-2-MPD-44, -53 |

## New codes

| Code | Severity | IDs | Note |
|---|---|---|---|
| `P2_GAP_FREE_VIOLATION` | ERROR | P2-R202, R203 | only when `http://dashif.org/guidelines/gap-free-v5` is in `MPD@profiles` |
| `P2_UNNECESSARY_SEGMENT_REFERENCE` | ERROR | P2-R163 | static, explicit addressing |
| `P2_AVAILABILITY_REPRESENTATION_LEVEL` | ERROR | P2-R169 | |
| `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE` | ERROR | P2-R171 | |
| `P2_AVAILABILITY_TIME_COMPLETE_TRUE` | WARNING | P2-R174 | |
| `P2_STATIC_AVAILABILITY_ATTRIBUTE` | WARNING | P2-R170 | |
| `P2_ADDRESSING_FEATURE_NOT_PERMITTED` | ERROR | P2-R185 | `@endNumber`, `@k`, `S@p`, `Pattern`, `$SubNumber$`, `@endSubNumber`; `@pdDelta` not checked (Part 5) |
| `P2_CONTENT_COMPONENT_PRESENT` | ERROR | P2-R205 | |
| `P2_SEGMENT_INFO_MIXED` | ERROR | P2-R186 | |
| `P2_SEGMENT_TIMELINE_MULTIPLE` | ERROR | P2-R187 | |
| `P2_INIT_TEMPLATE_VARIABLE` | ERROR | P2-R189 | |
| `P2_SIMPLE_TIME_ADDRESSING` | WARNING | P2-R190 | |
| `P2_SEGMENT_DURATION_EXCEEDS_MAX` | ERROR | P2-R191 | nominal durations only |
| `P2_PRFT_LEVEL` | ERROR | P2-R175 | |
| `P2_PRFT_MAPPING_DIFFERS` | WARNING | P2-R175, R176 | tolerance 1 ms (working value, D-T-03) |
| `P2_PRFT_TYPE_DUPLICATE` | ERROR | P2-R177 | |
| `P2_PRFT_ID_DUPLICATE` | ERROR | P2-R178 | |
| `P2_PRFT_WALLCLOCK_FORMAT` | ERROR | P2-R179 | |
| `P2_PRFT_PRESENTATION_TIME_NOT_PTO` | WARNING | P2-R181 | |

Each has a per-rule example under `specs/part02-core-cmaf/examples/per-rule/` (all
schema-valid in the 5th and 6th edition schemas).

## Requirements that need segment or cross checks (no MPD-only code)

P2-R162 (segment content matches its reference), P2-R180 (MPD PRFT versus `prft`,
within one sample), P2-R182 (`prft` `media_time`, version), P2-R183 (edit lists with
PRFT; report both readings, never fail on an edit-list-sized difference), P2-R192 and
R193 (`sidx` structure and field values), P2-R194 and R195 (simple addressing ±50 %).

## Retired identifiers still named by the catalogue

P2-R005 (P12-2-MAN-01), P2-R007 (P12-2-CLI-01), P2-R029 (P12-2-MAN-04), P2-R051
(P12-2-MAN-07), P2-R116 (P12-2-MAN-09), P2-R132 (P12-2-MPD-40, move to P2-R172/R173),
P2-R158 (P12-2-XV-21, delete: no decodability restriction). The status column of
catalogue rows for P2 IDs whose source is now "agreed" or "editor-resolved" (see
`docs/reconciliation/part02/traceability.md`) needs the Part 12 status vocabulary
(agreed / editor-resolved / experimental).
