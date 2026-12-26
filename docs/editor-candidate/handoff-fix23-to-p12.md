# Handoff: Part 2/3 review fixes to Part 12

From branch `integration/fix-p2p3` (Part 2 revision 0.5, Part 3 revision 0.4). The Part 12
catalogue files were regenerated with `tools/conformance/part12_catalogue.py sync` and
`generate`; `check` reports 0 problems. Every row of Parts 2 and 3 now shows the source
revision "Part 2 0.5" / "Part 3 0.4"; only the rows below changed in substance. Verdicts and
reasons: `review-fixes-p2-p3.md`.

No requirement ID and no Part 12 statement was retired. No ID was reused.

## New requirements and statements

| Requirement | Anchor | Keyword | Class | Statement | Validator code |
|---|---|---|---|---|---|
| P2-R209 | `#simple-addressing` | shall | editor-resolved (B, R23-01) | P12-2-MPD-83 | `P2_EPTDELTA_OUT_OF_RANGE` (ERROR) |
| P2-R210 | `#gap-free-constraints` | shall not | editor-resolved (C) | P12-2-MPD-84 | `P2_GAP_FREE_VIOLATION` |
| P2-R211 | `#template-variables` | should not | experimental (open) | P12-2-MPD-85 | `P2_TEMPLATE_NUMBER_AND_TIME` (WARNING) |
| P2-R212 | `#explicit-addressing` | should not | experimental (open) | P12-2-MPD-86 | `P2_TIMELINE_WITH_DURATION` (WARNING) |
| P2-R213 | `#cmaf-exceptions` | shall not | editor-resolved (A, profile-other-iso) | P12-2-MPD-87 | `P2_PROFILE_MP2T` (ERROR) |
| P2-R214 | `#clock-sync` | should | agreed (IOP v4.3) | P12-2-MPD-88 | `P2_UTCTIMING_MISSING_STATIC_AST` (WARNING) |
| P2-R215 | `#multi-period-profile-signalling` | should | experimental (open) | P12-2-MPD-89 | `P2_PROFILES_NOT_SUBSET` (WARNING) |
| P3-R039 | `#ondemand-profile` | shall | agreed (IOP v4.3 2.4.2) | P12-3-MPD-22 | `P3_ONDEMAND_PROFILE_NOT_IN_MPD` (ERROR) |
| P3-R040 | `#ondemand-profile` | shall | agreed (IOP v4.3) | P12-3-SEG-09 | segment check (one movie fragment per subsegment) |

## Changed requirements (ID kept, statement revised)

| Requirement | Change | Statement |
|---|---|---|
| P2-R040 | not reworded; now checked by the MPD validator | P12-2-XV-07 names `P2_INDEXED_INIT_RANGE_MISSING` |
| P2-R106 | "shall be signalled in `MPD@profiles`, may additionally be signalled on Adaptation Sets/Representations" (was "or") | P12-2-MPD-28 rev 3 |
| P2-R144 | MPD update may also finalise a negative `S@r` of the last S, and remove S / decrease `S@r` for content removed at the end (Part 4 `#live-mpd-remove-content`) | P12-2-XV-17 rev 2 (cross check over two MPD versions) |
| P2-R169 | same effective availability values per delivery path (BaseURL), not per Adaptation Set only | P12-2-MPD-57 rev 3 |
| P2-R182 | testable: `prft` `media_time` not truncated, version 1 at or above 2^32 | P12-2-SEG-03 rev 2 |
| P3-R019 | "(movie fragment)" parenthesis removed; the one-fragment rule is P3-R040 | P12-3-SEG-06 rev 3 |
| P3-R028 | identifier lists are examples, `cmaf:2019` named | P12-3-MPD-15 rev 3 |
| P3-R034 | uses the derived start of the previous Period (early terminated Periods) | P12-3-MPD-18 rev 2 |
| P3-R036 | should → shall; class editor-resolved → agreed (IOP v4.3 2.4.2) | P12-3-MPD-20 rev 2; `P3_MIXED_PROFILE_NOT_IN_MPD` now ERROR |

## Validator codes without a new requirement ID

| Code | Severity | Basis |
|---|---|---|
| `P2_PERIOD_GAP` | WARNING | informative: early terminated Period (`#period-timing-general`); no ID |
| `P2_PERIOD_ZERO_DURATION` / `P2_MPD_DURATION_MISMATCH` | ERROR | now also for a derived last Period duration of zero or less (P2-R010, P2-R016) |
| `P2_UNNECESSARY_SEGMENT_REFERENCE` | ERROR | now also for a trailing S with `@r < 0` starting at or after the Period end (P2-R163) |
| `P3_LAST_PERIOD_DURATION_NOT_POSITIVE` | ERROR | other basis (P2-R010/P2-R016) |
| feature detection of `S@pE`, `S@ssp`, SegmentSequenceProperties, `@tolerance`, FailoverContent | ERROR | P2-R185 (existing code) |

`P2_PRFT_MAPPING_DIFFERS` stays in `EXPERIMENTAL_CODES` (R23-16 partly rejected).

## Vectors added (per-rule examples)

Part 2 (`specs/part02-core-cmaf/examples/per-rule/`): `utctiming-http-ntp-low-latency-profile`,
`utctiming-http-ntp-latency-without-target`, `simple-eptdelta-negative`, `simple-eptdelta-positive`,
`simple-eptdelta-before-period`, `simple-eptdelta-negative-start`, `period-early-terminated`,
`gap-free-early-terminated-period`, `last-period-duration-zero`,
`last-period-mpd-duration-before-start`, `timeline-negative-repeat-after-end`,
`indexed-initialization-range-missing`, `template-number-and-time`,
`addressing-feature-failover-content`, `addressing-feature-tolerance` (6th-edition schema only),
`availability-low-latency-baseurl`, `availability-path-differs`,
`static-availability-start-time-utctiming`, `static-availability-start-time-no-utctiming`,
`profile-mp2t`.

Part 3 (`specs/part03-on-demand/examples/per-rule/`): `mixed-ondemand-period-isoff-profile`,
`mixed-live-period-cmaf-profile`, `ondemand-profile-not-in-mpd`,
`period-timing-inconsistent-derived-start`, `last-period-duration-not-positive`.

The Part 4 vector `specs/part04-live-low-latency/examples/live2vod-scheduled-static.mpd` now
expects `P2_UTCTIMING_MISSING_STATIC_AST` (WARNING) under the Part 2 validator.
