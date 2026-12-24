# Campaign 10, stream part11: report

Branch `campaign10/part11` (from 04e76b2). Local commits only; nothing pushed.

## What changed

Commit 6882844 (Part 11 revision 0.2 with inventory, validator, examples and handoffs):

- `specs/part11-additional-technologies/`: Part 11 revision 0.2, editor's candidate (was a
  97-line shell with 4 Issue boxes). Trick modes (IOP v4.3 3.2.9, 4.10), thumbnail tiles
  (IOP v4.3 6.2.6, timing of Part 2 simple addressing), metadata-track boundary with Part 10,
  MPD Patch, CMCD, Content Steering, URL query and header parameters (variable substitution,
  tokens), MPD anchors and restart by reference, registration and documentation process.
  `.bs`: Revision 0.2, Date, Abstract, Document Status, Key Words, biblio entries
  (DASHIF-IOP43, DASHIF-STEERING, CTA5004, DASHIF-IOP-FEATURES, JPEG, PNG). Editor field and
  template conventions unchanged. Anchors `#trick-mode`, `#thumbnail-tracks`,
  `#specific-metadata-tracks`, `#registration-process` kept.
- Requirement inventory: `tools/reconciliation/inventory-parts.yaml` (part11 entry),
  `tools/reconciliation/part11_annotations.tsv`, generated
  `docs/reconciliation/part11/requirements.yaml` and `traceability.md`; `.gitattributes` (LF for
  the two generated files, as for Parts 2 to 4).
- Validator `tools/validation/validate_part11_additional_mpd.py` (class-blind; 11 requirement
  codes, 6 definition or plausibility codes).
- Examples `specs/part11-additional-technologies/examples/` (3 complete, 18 per-rule); expectations
  in `tests/mpd-expectations.yaml` (Part 11 group; the four trick-mode MPDs also checked by the
  Part 2, Part 3 and Part 4 validators, all accepted) and `tests/mpd-schema-expectations.yaml`
  (all valid, 2022 and 2026 schemas).
- Part 3 `#seeking-trick-modes`: one informative sentence pointing to Part 11 `#mpd-anchors`.
- Part 4: Note in `#live-mpd-updates` points to Part 11 `#mpd-patch`; new Note in
  `#live-mpd-update-constraints` on restart (points to Part 11 `#restart`); the Note in
  `#live-to-vod-client` ("Trick modes for live services ... are not part of this edition") now
  points to Part 11 `#trick-mode-live`. Notes only; no Part 3 or Part 4 requirement changed.
- Part 12 coupling (needed for the gates, not a Part 12 content change):
  `docs/reconciliation/part12/code-links.csv` gets 17 rows `action none` for the Part 11 codes
  (reason: statement proposed in the Part 12 handoff); `checks.csv`, `vectors.csv` and
  `specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md` regenerated with
  `part12_catalogue.py generate`. No statement, ID or class was added.
- Part 13 coupling: `feature-inventory-review.csv`, `feature-coverage-check.md` and
  `specs/part13-feature-inventory/02-inventory-tables.inc.md` regenerated with
  `feature-inventory-review.py` (new P11 anchors in `coverage_other_parts`; Part 11 now
  mentions 37 features). No curated record was changed.
- Documents: `docs/editor-candidate/part11-resolution-log.md` (D-P11-01 to D-P11-14),
  `docs/editor-candidate/c10/part11-boundaries.md`, `part11-to-part12-handoff.md`,
  `part11-to-part13-handoff.md`, this report.
- Public sources stored in the owner's assets with SHA-256: `public-sources/
  dash-if-iop-extensions-f5b3b22/` (DASH-IF-IOP specs/cmcd, content-steering, mpd-patch,
  varsub), `public-sources/etsi-ts-103998-v1.1.1/` (PDF and text).

Commit 6882844 also contains a first version of this report; the following commit completes it.

## Key numbers

- Requirements: 33 (25 agreed from IOP v4.3, 7 editor-resolved, 1 open). Editor-resolved:
  P11-R019 (thumbnail descriptor on each Representation), P11-R023 (no Initialization Segment),
  P11-R026 (tile timing = Part 2 simple addressing), P11-R030 (CMCD by reference), P11-R031 and
  P11-R032 (Content Steering by reference), P11-R033 (URL parameters by reference, should).
  Open: P11-R029 (a service with MPD Patch also offers the complete MPD; interim rule of OQ-15).
- Issue boxes: 3 (was 4): `#specific-metadata-tracks` (Part 10 `@contentType="meta"` not
  schema-valid), `#mpd-patch` (profile MPD Patch?), `#mpd-anchors` (`#t=` reference point).
- Treatment of the six functions:
  - MPD Patch: ISO/IEC 23009-1 by reference; not profiled; complete MPD also offered (open);
    Issue for the IOP TF on the DASH-IF draft provisions.
  - CMCD: CTA-5004 by reference (client shall follow it); MPD signalling only in the 2026 schema.
  - Content Steering: ETSI TS 103 998 V1.1.1 by reference (clause 5.2 signalling, clause 7
    client). CTA-5005 named in the brief is not Content Steering (it is the DASH-HLS
    interoperability specification); not cited.
  - Variable substitution, query and token parameters: ISO/IEC 23009-1 flexible insertion of URL
    parameters (urlparam:2014; RequestParam with urlparam:2025 in 2026); should; application token
    APIs out of scope. Resolves OQ-17 part 1 and E-P1-5 by reference.
  - Temporal fragments (`#t=`): ISO/IEC 23009-1 MPD anchors by reference; Issue (MPEG).
  - Restart: Part 4 (MPD@availabilityStartTime shall not change in an update); no Part 11 rule;
    Part 4 Note added.
- Validator codes 17; examples 21; MPD tests 287 of 287; schema tests all as expected.
- Handoffs: Part 12 27 proposed checks (16 with local codes); Part 13 11 feature rows (2 owned
  by Part 11, 7 by external specifications with a Part 11 pointer including a proposed new row
  mpd-anchors, 2 Part 10 rows annotated); Part 10 1 erratum candidate; Part 2 3 items; Part 1/publication 2 items;
  open questions 3 status updates.

## Gate results

All 15 CI-equivalent gates rc=0 on the tree of 6882844 (run `gates2`): workflows,
release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build
(strict), build_template, mpd (287 of 287), poc, schema (2022 and 2026 editions), mcp,
part12_catalogue, part13_inventory. A first run (`gates1`) failed poc and part12_catalogue
(Part 11 codes not in code-links.csv; stale vectors and checks) and part13_inventory (stale
review); fixed by the code-links rows and the regeneration described above.

Part 11 strict build and template build: warning-free (in the gates). PDF:
`c10/p11/part11-additional-technologies.pdf` in the scratchpad (17 pages, built from the template HTML).

## Handoffs to other streams

Part 10 (published; not edited):
1. Erratum candidate: Part 10 clause 9 (MPD signalling, item 5) and examples 9-1 and 9-2 use
   `@contentType="meta"`, which the MPD schemas of the 2022 and 2026 editions do not allow
   (enumeration text, image, audio, video, application, font). Candidate correction to be decided
   by the Part 10 editor (for example `application`, or no `@contentType`), possibly with an MPEG
   question. Not a Part 11 decision.

Part 2 (not edited):
1. `validate_part2_core_cmaf_mpd.py` reports P2_CODECS_MISSING, P2_TIMESCALE_MISSING and
   P2_SEGMENT_INIT_MISSING for a Thumbnail Tile Adaptation Set (`valid-thumbnails.mpd`). Under
   Part 2 `#cmaf-exceptions` item 4 these rules do not apply to image Segments; the validator
   should exempt Adaptation Sets with `@contentType` image and the thumbnail_tile descriptor
   (dashcheck already exempts images from `@codecs`). The Part 11 thumbnail MPDs are therefore not
   listed under the Part 2 validator.
2. Question for the Part 2 editor: does the `@timescale` rule of `#timing-sampletimeline` apply to
   image Adaptation Sets? Part 11 keeps IOP v4.3 (absent: seconds).
3. `#cmaf-exceptions` item 4 can name the Part 11 anchors `#thumbnail-tile-signalling` and
   `#thumbnail-timing`.

Part 1 and publication (not edited):
1. E-P1-5 (Part 1 says Part 11 covers query and token mechanisms) is resolved by
   Part 11 `#url-parameters`; no erratum needed. Part 1 5.4.11 could add trick modes.
2. `publication/parts.yaml` Part 11 summary ("Thumbnails, query and token mechanisms, metadata
   tracks.") could read "Trick modes, thumbnails; MPD Patch, CMCD, Content Steering, URL
   parameters and MPD anchors by reference."

Open questions file (not edited; questions stream):
1. OQ-15: MPD Patch remains open (Issue in Part 11 `#mpd-patch`); CMCD, Content Steering and
   variable substitution are settled by reference (D-P11-09 to D-P11-11).
2. OQ-16: trick-mode ownership and restart settled (D-P11-01, D-P11-13); `#t=` remains open as an
   MPEG question (D-P11-12).
3. OQ-17: query and token mechanisms settled by reference; metadata split settled (Part 10), with
   the new `@contentType="meta"` question.
4. Record E-V43-2 (IOP v4.3 6.2.6 thumbnail example interchanges width and height) beside E-V43-1.

Part 12 and Part 13: `part11-to-part12-handoff.md`, `part11-to-part13-handoff.md`.

## Candidate MPEG questions

1. MPD anchors: for a dynamic MPD with `Period@start`, is the time of `t` counted from
   `MPD@availabilityStartTime` or from the Period start, and what happens for a time between
   Periods (DASH-IF-IOP issue 416)?
2. `@contentType` of timed metadata Adaptation Sets: the schema enumeration has no `meta`; which
   value identifies them?

## Open items and limits

- Not run: DASH-IF Conformance Software and dashcheck on the Part 11 examples (no Go toolchain,
  no container started). Their thumbnail rules were read in source and are recorded in the Part 12
  handoff.
- Not checked: ISO/IEC 23009-1 clause numbers (MPD anchors, URL parameters, MPD Patch); the
  CTA-5004 edition; `PatchLocation@ttl` semantics (V-P11-1 to V-P11-3).
- The editor-resolved class of the seven decisions rests on direction A and campaign 10
  instruction B; the editor should confirm it.
