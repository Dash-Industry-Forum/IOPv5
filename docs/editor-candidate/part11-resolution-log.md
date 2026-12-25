# Part 11 resolution log (editor's candidate 0.2, 2026-12-24)

Branch `campaign10/part11` (base 04e76b2, integration branch `integration/editor-candidate-p2-p3-p4-p12`).
This log records how Part 11 revision 0.2 treats each function assigned to it, with the
sources and the reasons. "Where" names the Part 11 anchor and the requirement identifiers of
`docs/reconciliation/part11/requirements.yaml`. Status: **resolved** (implemented),
**handoff** (implemented in Part 11; another part or stream has to act), **open** (an Issue
in the text; the sources cannot settle it).

Clause numbers of ISO/IEC 23009-1 were not checked against a licensed text. ISO/IEC 23009-1 is
cited by element and attribute name only; where an element exists only in a later MPD schema,
this was checked against the public schemas of MPEGGroup/DASHSchema (branches 4th-AMD1, 5th-Ed,
6th-Ed; local clone at cc941bd).

## Sources used

| Source | Status | Used for | Copy (owner's assets) |
|---|---|---|---|
| DASH-IF IOP v4.3 (2018-11-15), clauses 3.2.9, 3.2.14, 3.9.2, 3.9.5.2, 4.10, 6.2.6, Table 3 | published, agreed | trick modes, thumbnails | `public-sources/iop-v4.3/` |
| DASH-IF IOP v5 Part 10 v5.0.0 (2023-01), clause 9 | published | metadata-track boundary | `published-pdfs/` |
| DASH-IF IOP v5 Part 1 v5.0.0, 5.4.11 | published | scope claim of Part 11 | `published-pdfs/` |
| ETSI TS 103 998 V1.1.1 (2024-01), "DASH-IF: Content Steering for DASH" | published PAS of DASH-IF | Content Steering | `public-sources/etsi-ts-103998-v1.1.1/` (PDF, text, SHA-256) |
| CTA-5004 (Common Media Client Data, 2020; revisions -A and -B later) | published (CTA) | CMCD | not available locally; cited without restating |
| DASH-IF-IOP `specs/mpd-patch`, `specs/cmcd`, `specs/content-steering`, `specs/varsub` at f5b3b22 | drafts (LD 0.1); the last three are stubs pointing to working documents | MPD Patch provisions; confirmation that the other three have no text | `public-sources/dash-if-iop-extensions-f5b3b22/` (SHA-256) |
| MPEGGroup/DASHSchema (MPD, MPD-UP, MPD-PATCH schemas; examples G6, G28-x, G29-1, K6.4) | public schema repository | element names, schema editions, scheme URIs | local clone |
| dash.js (`src/streaming/thumbnail/`, `Constants.js`, at c4a32a8) | implementation evidence | thumbnail timing and scheme recognition | read with the GitHub API |
| DASH-IF Conformance Software (Schematron, at 59d220b) and dashcheck (MPD-THUMBNAIL, at 3904445) | implementation evidence | thumbnail descriptor checks | local clones |
| IOPv5 issues #30, #77, #82; DASH-IF-IOP issues 288, 416 | public issues | tokens, `#t=`, restart | read with `gh` |

## Decisions

| ID | Topic | Resolution | Basis | Where | Status |
|---|---|---|---|---|---|
| D-P11-01 | Ownership of trick modes (handoff-p3 Part 11 item 1; OQ-16 part 2) | Part 11 owns trick-mode signalling and client behaviour for on-demand and live services; anchor `#trick-mode` kept. IOP v4.3 3.2.9 migrated: Trick-Mode Adaptation Sets, the `http://dashif.org/guidelines/trickmode` descriptor (Essential or Supplemental), `@value` = `@id` of the Main Adaptation Set(s), time alignment, `@maxPlayoutRate`, `@codingDependency`, differentiation, `@bandwidth`; client rule (no regular playout). The v4.3 "must" of time alignment is written "shall". Notes: `@value` refers to the same Period; the Supplemental form lets unaware clients play the Adaptation Set | v4.3 (agreed); MPEGGroup/DASHSchema example G6 uses the same descriptor | `#trick-mode-adaptation-sets`, `#trick-mode-client`; P11-R001 to P11-R010 | resolved |
| D-P11-02 | Trick modes for live services (v4.3 4.10) | Migrated to Part 11 (`#trick-mode-live`, `#trick-mode-live-to-vod`), consistent with the Part 4 migration record (`docs/reconciliation/part04/v43-migration-gap.md`, 4.10.x routed to Part 11). The Part 4 Note "Trick modes for live services ... are not part of this edition" is replaced by a pointer to Part 11; consistent-delay live services stay out. The v4.3 "single Indexed Media Segment per Period" is written as indexed addressing (Part 2); the per-Adaptation-Set time shift buffer depth refers to Part 4 `#availability-window`, which requires one value per Adaptation Set, so separate Trick-Mode Adaptation Sets with different depths are consistent with Part 4 | v4.3 (agreed) | P11-R011 to P11-R016; Part 4 `#live-to-vod-client` Note | resolved |
| D-P11-03 | Trick modes with `ssix` and SubRepresentation; `@maximumSAPPeriod`, `@scanType` | Not specified in this edition (stated in `#trick-mode-general`); the attributes keep their ISO/IEC 23009-1 meaning. No source specifies their interoperable use for trick modes | no source | `#trick-mode-general` | resolved (explicitly unsupported) |
| D-P11-04 | Timing of thumbnail tiles | IOP v4.3 6.2.6 gives the tile time as (tnumber - 1) x tduration - pto, which ignores `@startNumber` and subtracts the presentation time offset. Part 2 is the common technical reference (direction A) and Part 2 `#cmaf-exceptions` item 4 applies its timing and addressing rules to image Segments: the time span of a tile is that of the Segment with the same number under simple addressing. The two agree for `@startNumber` 1 and no PTO, which covers the v4.3 example. dash.js derives the tile from the regular Segment model. A Note records the v4.3 expression | direction A; Part 2 `#simple-addressing`; dash.js evidence | `#thumbnail-timing`; P11-R026 (editor-resolved), P11-R027, P11-R028 | resolved; editor to confirm |
| D-P11-05 | Thumbnail signalling details | Kept from v4.3: `@contentType` image, JPEG or PNG, `$Number$` with `@duration` only (no SegmentTimeline, no `$Time$`), `@width`/`@height` of the whole tile, `@bandwidth` definition, value "htiles x vtiles" (positive integers: a zero count defines no tile). Added (editor-resolved): the descriptor is required on each Representation (P11-R019; the v4.3 example places it there, and the DASH-IF Conformance Software Schematron, dashcheck and dash.js all read it from the Representation; a descriptor on the Adaptation Set only fails the Schematron `@bandwidth` assertion); no Initialization Segment (P11-R023; Part 2 `#cmaf-exceptions` item 4 delegates the remaining constraints to Part 11). `@timescale` may be absent as in v4.3 (the tile duration is then in seconds) | v4.3; direction A; implementation evidence | `#thumbnail-tile-signalling`; P11-R017 to P11-R025 | resolved; Part 2 handoff (validator exemptions) |
| D-P11-06 | Error in the v4.3 thumbnail example | v4.3 6.2.6 gives the thumbnail size as "256 vertical and 180 horizontal"; with `@width` 6400, `@height` 180 and 25x1 tiles the thumbnail is 256 wide and 180 high. Corrected in the Part 11 example, with a Note. For the record only (v4.3 is superseded), like E-V43-1 | arithmetic | `#thumbnail-example` | resolved (record as E-V43-2) |
| D-P11-07 | Metadata tracks (OQ-17 part 2) | Part 10 (published) specifies timed metadata Representations: carriage, MPD signalling, timing, dispatch, event message tracks. Part 11 adds no rule and states the boundary; thumbnails are not metadata. Part 10 clause 9 requires `@contentType="meta"`, which neither the 2022 nor the 2026 MPD schema allows (enumeration text, image, audio, video, application, font): Issue in `#specific-metadata-tracks`, Part 10 erratum handoff | Part 10 v5.0.0; MPD schemas | `#specific-metadata-tracks` | open (Issue); handoff to the errata stream |
| D-P11-08 | MPD Patch (OQ-15) | Specified by ISO/IEC 23009-1 (`PatchLocation`, patch namespace `urn:mpeg:dash:schema:mpd-patch:2020`; `PatchLocation` is in the MPD schemas from the fourth-edition amendment on, so also in the 2022 schema). Not profiled. The Part 4 interim rule (the complete MPD is also offered) becomes P11-R029, class open; Part 4 keeps its Note with a pointer. New evidence since OQ-15 was written: the DASH-IF draft *MPD Patch* 0.1 (not published) with dash.js and livesim2 support; whether its provisions become IOP v5 rules is the Issue | ISO/IEC 23009-1 by reference; Part 4 interim rule | `#mpd-patch`; P11-R029 | open (Issue) |
| D-P11-09 | CMCD (OQ-15) | By reference to CTA-5004 (P11-R030). MPD signalling with `ServiceDescription/ClientDataReporting` (scheme `urn:mpeg:dash:cta-5004:2023` in the public schema example K6.4) exists only in the 2026 schema and depends on the edition choice (D-P2-12). No IOP-specific constraint: no interoperability problem is known that CTA-5004 leaves open. The edition of CTA-5004 to cite (2020; -A, -B) is a verification task | campaign 10 instruction B | `#cmcd`; P11-R030 | resolved; verification task |
| D-P11-10 | Content Steering (OQ-15) | By reference to ETSI TS 103 998 V1.1.1 (DASH-IF Content Steering, published PAS): signalling clause 5.2 (P11-R031), client clause 7 (P11-R032). The brief named "CTA-5005" for Content Steering; CTA-5005 is the DASH-HLS interoperability specification (and CTA-5006 is CMSD), so it is not cited. TS 103 998 cites a committee draft amendment of ISO/IEC 23009-1:2022; the elements are in the 2026 schema only (D-P2-12). Clause numbers of TS 103 998 were checked against its text. Cover-page defect of the ETSI document ("DASH-IF CPIX") noted, not relevant | campaign 10 instruction B; TS 103 998 text | `#content-steering`; P11-R031, P11-R032 | resolved |
| D-P11-11 | URL query and header parameters, variable substitution, token mechanisms (OQ-15, OQ-17 part 1, #30, E-P1-5) | By reference to the flexible insertion of URL parameters of ISO/IEC 23009-1 (UrlQueryInfo, ExtUrlQueryInfo, ExtHttpHeaderInfo with `urn:mpeg:dash:urlparam:2014`, and RequestParam with `urn:mpeg:dash:urlparam:2025` in the 2026 edition, both scheme URIs seen in the public schema examples; annex number not checked). Recommendation (should) that an MPD instructing clients to add parameters uses it (P11-R033). The DASH-IF draft *varsub* has no text beyond its title ("Variable Substitution using query and header parameter", key word "Annex I"), so nothing else is reconciled. Token handling through application interfaces (dash.js RequestModifier, issue #30) and CDN URL signing are out of scope: no MPD signalling. This makes the Part 1 claim (5.4.11: Part 11 covers "Query and Token Mechanisms") true by reference, which resolves E-P1-5 without an erratum | campaign 10 instruction B | `#url-parameters`; P11-R033 | resolved; Part 1 / errata handoff (close E-P1-5) |
| D-P11-12 | `#t=` media fragments and MPD anchors (OQ-16 part 1, #77) | Part 11 hosts the functional pointer to the MPD anchors of ISO/IEC 23009-1 (`t` and `period` parameters, as quoted in DASH-IF-IOP issue 416; annex clause number to be verified); no IOP rule. Part 3 `#seeking-trick-modes` points to it. The question of issue 416 (reference point of `t` with `Period@start` in a dynamic MPD) depends on the ISO definition: Issue, candidate MPEG question | ISO/IEC 23009-1 by reference | `#mpd-anchors`; Part 3 pointer | open (Issue) |
| D-P11-13 | Restart of a presentation (OQ-16, #82) | Restarting a live presentation with a new `MPD@availabilityStartTime` at the same MPD URL is an MPD update that Part 4 `#live-mpd-update-constraints` does not permit ("shall not change", agreed text); Part 4 robustness clauses give the means to use. No Part 11 rule; a Note is added in Part 4 | Part 4 (agreed text) | `#restart`; Part 4 `#live-mpd-update-constraints` Note | resolved |
| D-P11-14 | Registration and documentation process | Informative: feature descriptions are developed in the DASH-IF-IOP repository and become IOP v5 text or a DASH-IF specification; identifiers go to the identifier registry of Part 1; the documentation items of the 0.1 Issue are listed. No requirement (no source) | 0.1 Issue text | `#registration-process` | resolved |

## Issue boxes in revision 0.2

1. `#specific-metadata-tracks`: `@contentType="meta"` of Part 10 is not allowed by the MPD schemas (D-P11-07).
2. `#mpd-patch`: whether IOP v5 profiles MPD Patch with the provisions of the DASH-IF draft (D-P11-08).
3. `#mpd-anchors`: reference point of `#t=` for a dynamic MPD with `Period@start` (D-P11-12).

The four Issue boxes of revision 0.1 are resolved by D-P11-01/02 (trick mode), D-P11-04/05
(thumbnails), D-P11-07 (metadata tracks) and D-P11-14 (registration process).

## Requirement statuses

33 requirements: 25 agreed (IOP v4.3), 7 editor-resolved (P11-R019, P11-R023 and P11-R026
under direction A or instruction B; P11-R030 to P11-R033 under instruction B), 1 open
(P11-R029). The generated matrix (`docs/reconciliation/part11/traceability.md`) is
authoritative.

The status `editor-resolved` is used here for decisions taken in this editor's candidate under
editor direction A (Part 2 is the common reference) and the campaign 10 instruction B (refer to
authoritative external specifications). The inventory records this source class as "to be
confirmed by the editor".

## Verification tasks

- V-P11-1: edition of CTA-5004 to cite (2020 original, -A, -B).
- V-P11-2: ISO/IEC 23009-1 clause or annex numbers for MPD anchors, the flexible insertion of URL
  parameters and the MPD Patch framework, against the licensed text (with V-01).
- V-P11-3: the semantics of `PatchLocation@ttl` in ISO/IEC 23009-1 (the draft describes it as an
  availability end time relative to `publishTime`).

## Campaign 12: editor decisions (revision 0.3)

The IOPv5 editor's Campaign 12 instruction (blocks A to E, 2026-12-25) confirms the Part 11
decisions. Report: `docs/editor-candidate/c12/profiles-report.md`.

- Recommendation 2.1 and block B1: the seven editor-resolved requirements P11-R019 (thumbnail
  descriptor on each Representation), P11-R023 (no Initialization Segment), P11-R026 (tile
  timing), P11-R030 (CMCD), P11-R031 and P11-R032 (Content Steering) and P11-R033 (URL
  parameters) are confirmed by the editor; the agreement text of the source class `ed` in
  `tools/reconciliation/inventory-parts.yaml` says so. Their Part 12 class stays editor-resolved.
- Recommendation 2.2: MPD Patch by reference to ISO/IEC 23009-1 only. The Issue of `#mpd-patch`
  is now a Note; not profiling MPD Patch is stated not to be a prohibition (qualification B1-1).
  P11-R029 stays open (OQ-15).
- Recommendation 2.3 and FR-04: a Note in `#thumbnail-tile-signalling` points to the Part 3
  exception `#ondemand-thumbnails` and states that the CMAF track constraints do not apply to
  Thumbnail Tiles.
- `#mpd-anchors`: the Issue is now the note "ISO verification pending (V-14)" (OQ-16).
- Recommendation 2.32: `#open-issues` removed; its rows are kept in `OPEN-QUESTIONS.md`
  (OQ-15, OQ-16, OQ-17, V-13, V-14). The Issue on the timed metadata `@contentType` in
  `#specific-metadata-tracks` belongs to question Q3 and is left to that change.
