# Handoff: Part 2 to Part 3

From the Part 2 editor's candidate (branch `integration/work-p2`, revision 0.3,
2026-12-24). `specs/part03*` was not edited on this branch. Part 3 IDs (`P3-R…`) are
those of `docs/reconciliation/part03/requirements.yaml`.

| # | Part 3 location | Part 2 change | Proposed Part 3 change | Direction |
|---|---|---|---|---|
| 1 | `#common-mpd-requirements` (`MPD@mediaPresentationDuration` wording) | P2-R012/R017: the last Period of a static MPD has `Period@duration`, `MPD@mediaPresentationDuration`, or both; clients derive the last Period duration from `MPD@mediaPresentationDuration` (live2vod) | Refer to Part 2 `#first-last-period-timing`; remove the restated rule | F, C |
| 2 | `#segment-information-derivation`, "the `S` elements … define the media timeline, including any gaps" | Gaps are permitted only when signalled in a SegmentTimeline (`#signalled-gaps`, P2-R198); clients follow `#gap-client-behaviour` | Keep "including any gaps", add a reference to Part 2 `#signalled-gaps`; replace the restated addressing and coverage descriptions by references to `#segment-information`, `#necessary-references-static` | C, F |
| 3 | `#segment-information-derivation`, "Clients shall use presentation time, not download order, as the synchronization basis" (D-P3-10) | Moved into Part 2 `#segment-time-mapping` as P2-R196 | Replace the Part 3 sentence by a reference (retire the Part 3 ID with reason "moved to P2-R196") | F |
| 4 | `#client-operation`, first paragraph (parse MPD, derive request list, schedule by presentation time) | Covered by Part 2 `#segment-list-computation`, `#segment-time-mapping` | Keep the on-demand specific part (index retrieval), refer to Part 2 for the rest | F |
| 5 | `#mixed-on-demand`, "each Period shall explicitly signal the applicable profile" | `Period@profiles` does not exist in the schema; P2-R106: identifiers in `MPD@profiles` or Adaptation Set/Representation `@profiles` (`#multi-period-profile-signalling`) | Signal the mixed on-demand identifier on the Adaptation Sets (per-AS option 1 of the period-profiles investigation); fix the identifier spelling (`dash-if-mixed` in Part 1 Annex A versus `dash-if-mixed-ondemand` here) | F |
| 6 | `#ondemand-profile` (indexed addressing, `sidx`) | Index segment structure now in Part 2 `#index-segment-structure` (P2-R192, R193); unnecessary segment references allowed with indexed addressing (P2-R163) | Refer to Part 2 instead of restating | B, F |
| 7 | `#period-timing` | Static first Period at 0 with PTO at the earliest presentation time (live2vod); no exception for converted content (the D-P3-06 assumption of an exception is obsolete) | Refer to Part 2 `#first-last-period-timing` and `#static-services` | C, F |
| 8 | Static MPD constraints (P3-R008 and neighbours) | P2-R113 (no `@minimumUpdatePeriod`), P2-R114 (no `@timeShiftBufferDepth`/`@suggestedPresentationDelay`, "should not", from live2vod), P2-R170 (no availability attributes in static), P2-R197 (`@availabilityStartTime` may be present) | Check P3-R008 for consistency, refer to `#static-services` | F |
| 9 | Live-to-on-demand result | Part 2 `#static-services` note: static MPD from a live service follows the general static rules; Part 4 has the procedure | State the on-demand side with a reference to Part 2 and Part 4 `#live-to-vod` | C |
| 10 | Annotations referencing P2 IDs (P2-R012, R022, R111, R112, R113) | P2-R012 and P2-R022 reworded (IDs kept); R111 to R113 unchanged | Update the rationale text of the Part 3 annotations that quote the old wording | — |
