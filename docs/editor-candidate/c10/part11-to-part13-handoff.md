# Handoff: Part 11 to Part 13 (campaign 10, Part 11 revision 0.2)

From branch `campaign10/part11`. Part 13 (`specs/part13-feature-inventory/`) and
`docs/editor-candidate/feature-inventory-review.csv` were not edited. Proposed values for the
rows of `feature-inventory-review.csv` that now belong to Part 11 or to an external
specification. "Owner" is the proposed `owning_part`; "support" the proposed
`iop_support_status`. Decisions: `../part11-resolution-log.md`.

## 1. Features now owned by Part 11

| feature_id | Owner | Support | Constraints (short) | Requirements | Local codes |
|---|---|---|---|---|---|
| trick-mode-attributes | P11#trick-mode-adaptation-sets | constrained | trickmode descriptor (Essential or Supplemental) with `@value` = Main Adaptation Set `@id`(s); time-aligned; `@maxPlayoutRate` (should); `@codingDependency` false for all-SAP-1 (should); client: no regular playout; live: same or integer-multiple Segment duration; after conversion: indexed addressing. `@maximumSAPPeriod`, `@scanType`: ISO meaning, no rule. Other parts: P3#seeking-trick-modes, P4#live-to-vod-client | P11-R001 to P11-R016 | P11_TRICKMODE_VALUE_MISSING, P11_TRICKMODE_MAIN_UNKNOWN, P11_TRICKMODE_MAIN_IS_TRICKMODE, P11_TRICKMODE_MAX_PLAYOUT_RATE_MISSING, P11_TRICKMODE_LIVE_SEGMENT_DURATION |
| thumbnails | P11#thumbnail-tile-signalling | constrained | `@contentType` image; JPEG or PNG; thumbnail_tile EssentialProperty on each Representation, value htiles x vtiles; `$Number$` with `@duration`; no Initialization Segment; `@width`/`@height` of the tile; tile timing of Part 2 simple addressing (P11#thumbnail-timing). Exception to CMAF: P2#cmaf-exceptions | P11-R017 to P11-R028 | P11_THUMBNAIL_DESCRIPTOR_MISSING, P11_THUMBNAIL_TILE_VALUE_INVALID, P11_THUMBNAIL_MIME_TYPE, P11_THUMBNAIL_ADDRESSING, P11_THUMBNAIL_INITIALIZATION_PRESENT, P11_THUMBNAIL_SIZE_MISSING (and the plausibility codes) |

Exceptions column, `sub-representation`: "Trick-mode use of SubRepresentation and ssix is not
specified in this edition (P11#trick-mode-general)" (was "not addressed (see P11#trick-mode)").

## 2. Features specified by an external specification, with a Part 11 pointer

| feature_id | Owner | Support | Note for the row | Requirements |
|---|---|---|---|---|
| mpd-patching | ISO/IEC 23009-1 (P11#mpd-patch) | supported, not profiled | Not profiled in this edition; a service with PatchLocation also offers the complete MPD (open, OQ-15); MPD updates under P4#live-mpd-updates | P11-R029 (open) |
| cmcd | CTA-5004 (P11#cmcd) | supported by reference | MPD signalling (ClientDataReporting) only in the 2026 schema (D-P2-12) | P11-R030 |
| content-steering | ETSI TS 103 998 (P11#content-steering) | supported by reference | 2026 schema only (D-P2-12) | P11-R031, P11-R032 |
| base-url-service-location | ETSI TS 103 998 / ISO/IEC 23009-1 (P11#content-steering) | supported by reference | `@serviceLocation` used by Content Steering; `@rangeAccess` not addressed | P11-R031 |
| request-params | ISO/IEC 23009-1 flexible insertion of URL parameters (P11#url-parameters) | supported by reference | should use the ISO mechanism; token APIs out of scope; also P5#ad-if7a-decisioning-url-parameters. Resolves the "open" item in `handoff-p13.md` Part 1 item 3 (E-P1-5) | P11-R033 |
| varsub | ISO/IEC 23009-1 flexible insertion of URL parameters (P11#url-parameters) | supported by reference | the DASH-IF draft `specs/varsub` has no text; same mechanism as request-params (candidate to merge the two rows) | P11-R033 |
| (new or existing anchor feature) mpd-anchors | ISO/IEC 23009-1 MPD anchors (P11#mpd-anchors) | supported by reference | open question on `#t=` with `Period@start` (issue #77); P3#seeking-trick-modes points here | none |

## 3. Features that stay with Part 10 (boundary stated in Part 11)

| feature_id | Owner | Change |
|---|---|---|
| timed-metadata | P10#timed-metadata (unchanged) | add P11#specific-metadata-tracks to `coverage_other_parts`; inconsistency to record: P10 requires `@contentType="meta"`, not allowed by the 2022 and 2026 MPD schemas (Issue in P11#specific-metadata-tracks) |
| event-processing-model | P10#client-processing (unchanged) | `coverage_other_parts` already lists P11#specific-metadata-tracks; keep |

## 4. Restart

No feature row exists for restart (#82). If one is added: owner P4#live-mpd-update-constraints,
support "not supported" (a new `MPD@availabilityStartTime` at the same URL is not permitted),
pointer P11#restart.

## 5. Not assigned by this stream

The other unassigned features of the review (for example `mpd-metrics`, `failover-content`,
`playback-restrictions`, `alternative-media-presentation`) are left to the Part 13 stream. None of
them was given Part 11 text.
