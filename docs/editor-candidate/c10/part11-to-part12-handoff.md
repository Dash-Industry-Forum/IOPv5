# Handoff: Part 11 to Part 12 (campaign 10, Part 11 revision 0.2)

From branch `campaign10/part11`. `specs/part12-*`, `docs/reconciliation/part12/*` and
`tools/conformance/*` were not edited. Requirement IDs are those of
`docs/reconciliation/part11/requirements.yaml`; statuses follow `EDITOR-DIRECTIONS.md` section 1.
No Part 12 statement ID is proposed: IDs come from the append-only ledger
(`docs/reconciliation/part12/id-ledger.csv`), so "new" means "allocate the next free
`P12-11-<kind>-nn`".

Severity follows the keyword (shall: error; should: warning). Class: `normative` for agreed and
editor-resolved requirements, `experimental` for open ones and for checks of 2026-edition
elements while D-P2-12 is open.

## 1. MPD checks with a local validator code

Local validator: `tools/validation/validate_part11_additional_mpd.py` (class-blind). Examples:
`specs/part11-additional-technologies/examples/` (3 complete MPDs, 18 per-rule MPDs; all valid
against the 2022 and 2026 MPD schemas).

| # | Proposed check | Requirement | Status | Class | Severity | Validator code | Example |
|---|---|---|---|---|---|---|---|
| 1 | trickmode descriptor has a non-empty `@value` | P11-R004 | agreed | normative | error | P11_TRICKMODE_VALUE_MISSING | per-rule/trickmode-value-missing.mpd |
| 2 | every `@value` token is the `@id` of an Adaptation Set of the same Period | P11-R004 | agreed | normative | error | P11_TRICKMODE_MAIN_UNKNOWN | per-rule/trickmode-main-unknown.mpd |
| 3 | the named Adaptation Set is not itself a Trick-Mode Adaptation Set | P11-R004 | agreed | normative | error | P11_TRICKMODE_MAIN_IS_TRICKMODE | per-rule/trickmode-main-is-trickmode.mpd |
| 4 | trick-mode Representation signals `@maxPlayoutRate` | P11-R006 | agreed | normative | warning | P11_TRICKMODE_MAX_PLAYOUT_RATE_MISSING | per-rule/trickmode-max-playout-rate-missing.mpd |
| 5 | dynamic MPD: trick-mode Segment duration equals or is an integer multiple of the main one | P11-R012 | agreed | normative | warning | P11_TRICKMODE_LIVE_SEGMENT_DURATION | per-rule/trickmode-live-segment-duration.mpd |
| 6 | each Representation of a Thumbnail Tile Adaptation Set carries the thumbnail_tile EssentialProperty | P11-R019 | editor-resolved | normative | error | P11_THUMBNAIL_DESCRIPTOR_MISSING | per-rule/thumbnail-descriptor-partial.mpd, thumbnail-descriptor-on-adaptation-set.mpd |
| 7 | thumbnail_tile `@value` is `<positive int>x<positive int>` | P11-R020 | agreed | normative | error | P11_THUMBNAIL_TILE_VALUE_INVALID | per-rule/thumbnail-tile-value-invalid.mpd |
| 8 | `@mimeType` is image/jpeg or image/png | P11-R021 | agreed | normative | error | P11_THUMBNAIL_MIME_TYPE | per-rule/thumbnail-mime-type.mpd |
| 9 | SegmentTemplate with `$Number$` and `@duration`; no SegmentTimeline, `$Time$`, SegmentBase or SegmentList | P11-R022 | agreed | normative | error | P11_THUMBNAIL_ADDRESSING | per-rule/thumbnail-timeline.mpd |
| 10 | no `SegmentTemplate@initialization` or Initialization element | P11-R023 | editor-resolved | normative | error | P11_THUMBNAIL_INITIALIZATION_PRESENT | per-rule/thumbnail-initialization-present.mpd |
| 11 | `@width` and `@height` present (Representation or Adaptation Set) | P11-R024 | agreed | normative | error | P11_THUMBNAIL_SIZE_MISSING | per-rule/thumbnail-size-missing.mpd |
| 12 | thumbnail_tile descriptor on an Adaptation Set whose `@contentType` is not image | definition (terms) | n/a | normative | error | P11_THUMBNAIL_CONTENT_TYPE | per-rule/thumbnail-content-type.mpd |
| 13 | image Adaptation Set without thumbnail_tile descriptor | plausibility | n/a | experimental | info | P11_IMAGE_WITHOUT_THUMBNAIL_DESCRIPTOR | per-rule/thumbnail-scheme-unspecified.mpd |
| 14 | tile not divisible into whole-pixel thumbnails | plausibility | n/a | experimental | info | P11_THUMBNAIL_GRID_NOT_DIVISIBLE | per-rule/thumbnail-grid-not-divisible.mpd |
| 15 | JPEG tile larger than 65535 pixels | plausibility | n/a | experimental | info | P11_THUMBNAIL_JPEG_TOO_LARGE | none |
| 16 | scheme `http://dashif.org/thumbnail_tile` (not DASH-IF) used | plausibility | n/a | experimental | info | P11_THUMBNAIL_SCHEME_UNSPECIFIED | per-rule/thumbnail-scheme-unspecified.mpd |

## 2. Checks that need Segments, the client or 2026-edition elements (no local code)

| # | Proposed check | Requirement | Status | Class | Kind |
|---|---|---|---|---|---|
| 17 | trick-mode Representations time-aligned with the Main Adaptation Set (Segment start times or `sidx` earliest presentation times) | P11-R005 | agreed | normative | segment |
| 18 | `@codingDependency="false"` only (and recommended) when every sample is SAP type 1 | P11-R007 | agreed | normative | segment |
| 19 | tile `@bandwidth` x tduration ≥ largest tile size in bits | P11-R025 | agreed | normative | segment |
| 20 | tile is a JPEG or PNG image (magic bytes) of `@width` x `@height` pixels | P11-R021, P11-R024 | agreed | normative | segment |
| 21 | client does not select an EssentialProperty trickmode Adaptation Set for regular playout | P11-R010 | agreed | normative | client |
| 22 | live trick mode: client prefers longer Segments | P11-R015 | agreed | normative (should) | client |
| 23 | ContentSteering at most once per parent, on MPD or ServiceDescription; `@serviceLocation` characters `[A-Za-z0-9._-]` when content steering is used (ETSI TS 103 998 5.2 items 1 and 3) | P11-R031 | editor-resolved | experimental (2026 schema only, D-P2-12) | mpd |
| 24 | ContentSteering `@defaultServiceLocation` names existing `BaseURL@serviceLocation` values | P11-R031 | editor-resolved | experimental | mpd |
| 25 | client steering procedure (ETSI TS 103 998 clause 7) | P11-R032 | editor-resolved | experimental | client |
| 26 | CMCD keys and syntax as in CTA-5004 | P11-R030 | editor-resolved | experimental | client |
| 27 | a service with PatchLocation also serves the complete MPD | P11-R029 | open | experimental | manual |

## 3. Cross-validator evidence (for the crosswalk)

- DASH-IF Conformance Software, `schematron/schematron.sch` lines 480 to 486 (clone at
  59d220b): thumbnail_tile `@value` has two parts separated by `x`, and the parent
  Representation has `@bandwidth`, `@width`, `@height` (the latter two also from the Adaptation
  Set). A descriptor on the Adaptation Set fails the `@bandwidth` assertion (parent is not a
  Representation), which is one reason for P11-R019. Maps to checks 6, 7, 11 (partial).
- dashcheck rule MPD-THUMBNAIL (`mpdcheck/profiles.go`, clone at 3904445): the same three
  checks, on Representations only; dashcheck exempts image Representations from `@codecs`.
  Maps to checks 7, 11 (partial).
- Neither tool checks the trickmode descriptor (no rule found by a search for `trickmode`,
  `maxPlayoutRate` and `codingDependency`, apart from the Schematron rule that common
  attributes are not on both levels).
- The tools were not run on the Part 11 examples in this stream (no Go toolchain and no
  Conformance Software container started); a run belongs to the Part 12 campaign runner.

## 4. Feature coverage rows

`docs/reconciliation/part12/feature-coverage.csv` rows `trick-mode-attributes` and `thumbnails`
can now name requirements (P11-R001 to P11-R016; P11-R017 to P11-R028) and the codes above.
