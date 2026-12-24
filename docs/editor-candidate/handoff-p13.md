# Part 13 handoff: changes required in other parts

Source: feature inventory review of the editor's candidate (`docs/editor-candidate/feature-inventory-review.csv`, `.md`, `feature-coverage-check.md`, generator `.py`), Part 13 revision 0.3, baseline `758338b` (Part 2 0.4, Part 3 0.3, Part 4 0.6, Part 12 0.8), branch `integration/work-p13b`. The revision 0.2 items were raised on `bc76d78`.

Every anchor below exists at `758338b` (validated by the generator). Feature IDs refer to the records in Part 13 (`#feature-<id>`). Parts 1 and 5 to 10 are published: items for them are errata or next-edition candidates, not edits to the published versions.

Regenerate with `python docs/editor-candidate/feature-inventory-review.py`, then `python tools/conformance/part12_catalogue.py generate`; `--check` fails if the generated files are stale (CI runs it).

## Home changes

All home changes of revision 0.2 are done; the records use the new anchors:

| Record | Home at 758338b | Direction |
|---|---|---|
| `availability-window` | P2#segment-availability-general (live use P4#availability-window, P4#live-edge) | A, D |
| `availability-time-offset` | P2#availability-time-offset | D |
| `availability-time-complete` | P2#availability-time-complete | D |
| `mpd-time-shift-buffer-depth` | P4#time-shift-buffer (unchanged; no general definition moved) | A |
| `segment-gaps` | P2#signalled-gaps (now constrained) | C |
| `missing-content-segments` | P2#segment-loss-handling, P2#gap-client-behaviour | C |
| `profile-gap-free` | P2#gap-free-constraints | C |
| `live-to-vod` | P4#live-to-vod, P2#static-services, P3#live-to-ondemand | C |
| `period-splitting` | P2#period-splitting | C |
| `period-boundary-samples` | P2#samples-on-period-boundaries | C |
| `edit-lists` | P2#producer-reference-time | E |
| `mpd-patching` | none; note in P4#live-mpd-updates that MPD Patch is not covered | G |

## Part 1 (published; errata candidates)

1. Done: `profile-dashif-mixed` (P3#mixed-on-demand now uses the Part 1 spelling).
2. Open: `profile-dashif-low-latency`: the identifier of P4#ll-so-general is not listed in P1#annex-interoperability-points or registered.
3. Open: `request-params`: P1#part-11-additional says Part 11 covers query and token mechanisms; P11#scope does not.
4. Done: `text-standalone` (P2#cmaf-exceptions no longer conflicts with P1#part-9-text).
5. Open: `specs/part01-overview/02-architecture.inc.md` line 105: the reference for Part 10 (events) cites `[[!DASHIF-IOP5-PART6]]`.

## Part 2

Done (revision 0.4): Timing Model migration (P2#segment-availability-general, P2#availability-time-offset, P2#availability-time-complete); gaps (P2#signalled-gaps, P2#gap-client-behaviour, P2#gap-free-constraints); period boundaries (P2#samples-on-period-boundaries, P2#period-splitting); addressing (P2#segment-list, P2#template-variables, P2#segment-addressing-features incl. `@pdDelta`, ContentComponent in P2#cmaf-exceptions); ProducerReferenceTime and UTCTiming (P2#clock-sync, P2#producer-reference-time); CMAF exceptions (P2#cmaf-exceptions, D-P2-08 closed); static presentations (P2#first-last-period-timing); `mpd-max-segment-duration` (P2#segment-durations).

Open:

1. New: P2#clock-sync says Part 4 "recommends" UTCTiming in a static MPD with MPD@availabilityStartTime; P4#live-sync-service requires it. Align the wording with Part 4 (`utc-timing`).
2. New: P2#cmaf-exceptions says Part 7 defines only CMAF video media profiles; P7#cmaf-media-profiles (published) lists none and points to the non-CMAF video profiles of IOP v4.3. Reword to state the exclusion without the claim about Part 7, or reference the Part 7 erratum (`cmaf-video-profiles`).
3. The exclusions of `profile-other-iso`, `cmaf-video-profiles` and `profile-dashif-legacy` in P2#cmaf-exceptions have no requirement sentence, so they have no requirement ID and no Part 12 statement. Add requirement sentences if they are meant to be testable.
4. Issue in P2#template-variables: may one template use `$Time$` and `$Number$` together? Check ISO/IEC 23009-1:2026.
5. Issue D-T-05 in P2#producer-reference-time (edit lists).
6. Plain MPD syntax without text (decide whether IOP adds anything): `period-bitstream-switching`, `switching-signalling`, `extended-bandwidth`, general xlink rules (`period-xlink`, today only P5#ad-if7c-remote-periods). `mpd-min-buffer-time` has only a note in P2#bandwidth-signalling; `mpd-size-limits` is a placeholder (P2#mpd-size-limits).
7. Requirements outside the home clause (`period-id`, `period-splitting`, `adaptation-set-structure`, `presentation-time-offset`, `mpd-timeline`, `profile-cmaf`): no change needed if the home stays informative; listed in `feature-coverage-check.md`.

## Part 3

Done (revision 0.3): `MPD@mediaPresentationDuration` wording (P3#common-mpd-requirements); addressing and coverage by reference (P3#segment-information-derivation, P3#period-timing); mixed on-demand identifier and per-Adaptation-Set `@profiles` (P3#mixed-on-demand); trick modes by reference to Part 11 (P3#seeking-trick-modes); live-to-on-demand result (P3#live-to-ondemand); DASH-IF On-Demand profile kept (P3#ondemand-profile).

Open:

1. New: P3#live-to-ondemand lets a converted on-demand MPD keep MPD@availabilityStartTime but does not say whether UTCTiming is then required, which P4#live-sync-service requires for static MPDs with MPD@availabilityStartTime (`utc-timing`).

## Part 4

Done (revision 0.6): clock synchronization (P4#live-sync-service, P4#live-sync-client); `$Number$ or $Time$` (P4#ll-adaptation-set); `@availabilityTimeOffset` and `@availabilityTimeComplete` (P4#ll-chunked-as with Part 2); ProducerReferenceTime by reference to P2#producer-reference-time; P4#live-segment-derivation follows Part 2; duplicates removed (P4#live-period-timing, P4#live-so-requirements); coverage (P4#live-mpd-update-constraints, P4#live-mpd-last-segment, P4#live-robustness, P4#ll-client, P4#ll-latency-control, P4#ll-so-requirements); `leap-seconds` for every dynamic presentation (P4#live-sync-service).

Open:

1. Low-latency identifier of P4#ll-so-general: host `www.dashif.org` unlike the other DASH-IF identifiers; confirm and register (Q2; `profile-dashif-low-latency`).
2. `MPD@availabilityEndTime` has only a note (P4#availability-window); `playback-restrictions` has no text; `ll-multicast` and `fast-switching` are placeholders (P4#ll-multicast, P4#ll-fast-switching).
3. MPD Patch: decide whether it gets IOP text (note in P4#live-mpd-updates; `mpd-patching`).

## Part 5 (published; errata candidates)

1. Done: `period-timing` (P2#first-last-period-timing permits MPD@mediaPresentationDuration alone).
2. Done: `@pdDelta` (P2#segment-addressing-features names Part 5 as the part that permits it).

## Part 6 (published; next edition)

1. `mpd-level-content-protection`: state whether MPD- and Period-level ContentProtection with `@ref`/`@refId` is permitted (P6#SignalingDRM).
2. Draft files in `specs/part06-*` that the `.bs` does not include are not covered by the review.

## Part 7 (published; next edition)

1. `cmaf-video-profiles`: P7#cmaf-media-profiles lists no video CMAF media profile and points to the non-CMAF video profiles of IOP v4.3, which P2#cmaf-exceptions excludes (new conflict).
2. `specs/part07-*/` lines 138 and 148 refer to "subclause 5.1" and "subclause 5.2" without naming the document.

## Part 9 (published)

1. Done: `text-standalone` (P2#cmaf-exceptions applies the timing rules only where another part or profile permits sidecar files; consistent with P9#scope).

## Part 11

1. Done: `trick-mode-attributes` (P3#seeking-trick-modes references P11#trick-mode).
2. Open: `request-params`: add the query and token topic claimed by Part 1, or Part 1 erratum.
3. Open: `timed-metadata`: P11#specific-metadata-tracks asks for a split with Part 10.

## Part 12

Done (revision 0.8): 449 of 449 active statements are traced to a feature; 13 of the 15 features of revision 0.2 without a statement now have one (not `ll-multicast`, `fast-switching`); `P12-2-MPD-22` maps P2-R044 (P2#explicit-addressing); Parts 5, 7, 8 and 9 have feature-level statements; `P12-3-SEG-06` maps one requirement.

Open:

1. `tools/conformance/part12_catalogue.py`, `NO_STATEMENT`: add reasons for `mpd-availability-end-time`, `mpd-min-buffer-time` and `profile-other-iso`; Annex A.4 (`specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md`) shows an empty reason for them.
2. Move the mappings kept in the Part 13 generator into the catalogue column `feature_ids`: `P12_FEATURES` (`P12-3-XV-02` and the 24 feature-level statements of Parts 5, 7, 8 and 9) and `EXTRA_REQ` (P2-R127, P2-R162, P4-R062, P4-R081, P4-R088, P4-R101, P4-R170).
3. `P12-3-XV-01` still maps two requirements (P3-R017, P3-R021); confirm this is intended.
4. Parts 1, 6, 10 and 11 have no Part 12 statements.
