# Campaign 11, stream "validation" (Part 11 validation, conformance backlog, Part 12 0.11): report

Branch `campaign11/validation` from c76865f. Local commits only (nothing pushed, filed, commented, merged or
deployed). Campaign data in the owner's assets folder `campaign11/validation/` (vectors, snapshot, validator
comparison, each with SHA256SUMS).

## Commits

| commit | content |
|---|---|
| 0aa71d4 | Part 11 media vectors (th-*, tm-*, meta-*; generator `--campaign`, router.json), Conformance mapping of the 21 automatable P12-11 statements (code reading of 59d220b), vector index, tests; snapshot commit of campaign 11 |
| c3209f5 | `tools/conformance/check_template_segments.py` (reference checks of template-addressed Segments, 14 statements, class-blind, tests `TemplateSegments`); generator revision 2 (vector defects V-2 and V-3) |
| a7d9f2b | generator revision 3 (vector defect V-4: thumbnail `MPD@maxSegmentDuration`) |
| 4b359f6 | campaign 11 imported (`docs/reconciliation/part12/campaign11/`, campaigns.csv row 11); `import-campaign` names media assets relative to the `campaign<N>` folder; `CONFORMANCE-BACKLOG.md`; Part 12 revision 0.11; READMEs |
| (this report) | `docs/editor-candidate/c11/validation-report.md` |

## Results

- **Part 11 statements.** All 33 P12-11 statements are assessed at their current revision (campaign 11, commit
  0aa71d4; before: 33 not assessed). Crosswalk buckets: both 2 (MPD-08, MPD-12), Conformance only 1 (MPD-07),
  dashcheck only 1 (MPD-09), neither 15, outside automated validation 14. Every active statement (500) is assessed at
  its current revision; only retired statements (41) are not.
- **Validator runs.** 294 vectors (242 repository MPDs of 0aa71d4, MPD level; 52 media vectors, Segment level):
  DASH-IF Conformance Software `development` 59d220b (image rebuilt, ID
  `sha256:e12315deae94066c6815d7e111d7a8cf10f5bc805056add4636c6fe2b4a0261a`, removed at the end), dashcheck 3904445
  (dashcheck #27 still open). Repository validators equal `tests/mpd-expectations.yaml` on 290 runs; schema test
  235 valid / 7 invalid per edition, as expected.
- **Disagreements** (1,214 pairs; 0 unattributed): Conformance defect 727, dashcheck defect 36, IOP spec issue 2
  (Part 10 `@contentType` meta, already recorded in Part 11; +S-1 unchanged), vector defect 1 (V-1 of campaign 10,
  open), scope 183 (low-latency applicability 127, editor-resolved/older text 40, advisory 16), coverage gap 138,
  mapping granularity 115, consistent with rejection 12.
- **Media defects.** 33 negative media vectors: Conformance detected 2, dashcheck 13, neither 20 (the 14 of campaign
  10 and 6 Part 11); the repository reference checks detect all 20, class-blind.
- **Backlog** (`CONFORMANCE-BACKLOG.md`): 25 items, P1 8 (6 media defects, dashcheck thumbnail gating, Conformance
  abort on tiles), P2 8, P3 9; deduplicated against #786 to #794, dashcheck #26, CS-D01 to CS-D32 and the campaign 10
  drafts (C10-GAP-1 to -8, C10-DC-2). All 6 P1 media defects are detected locally (before this stream: the on-demand
  checker and the MPD validators for 3; `check_template_segments.py` for 3).
- **New tool finding** C11-CS-1 (draft, unfiled): with Segment checks the Conformance Software writes no report for an
  MPD with a Thumbnail Tile Adaptation Set (CMAF Segments module, DataOffsets.php line 45); diagnosed by removing the
  thumbnail Adaptation Set. dashcheck: thumbnail rule gated on IOP v4 identifiers, image Segments not checked,
  `image/png` not in its IOP MIME list (coverage items, not filed).

## Gates

`gates.sh` on 4b359f6: all 15 rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests,
part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory).
`tests/test_conformance_poc.py`: 40 tests OK. `part12_catalogue.py check`: 0 problems; sync, generate and
`feature-inventory-review.py` stable (a second pass changes nothing).

Part 12 built with `--die-on warning` (0 warnings) and as PDF (67 pages); copies with SHA256SUMS in the assets folder
`campaign11/validation/part12-build-4b359f6/`.

## Hand-offs

- **Part 11 owner, S-2 (possible IOP spec issue).** P11-R005 "time-aligned" is undefined. Read as Segment boundaries,
  P11-R012 (*should*) is weaker than P11-R005 and tm-live-duration-3s also fails P12-11-XV-01. Proposed question for
  the editor; no text changed.
- **Part 2 owner, OQ-19 (open).** The Part 2 validator reports `P2_CODECS_MISSING` and `P2_TIMESCALE_MISSING` on every
  thumbnail Representation and does not compare image Segments with `MPD@maxSegmentDuration` (backlog BL-24).
- **Part 2 owner, V-1 (open since campaign 10).** `utctiming-http-ntp-low-latency-profile.mpd`.
- **Tool coordination (F-02 of campaign 10).** C11-CS-1 and the backlog items BL-07, BL-08, BL-13 to BL-16 are new;
  to be raised only within #794 / dashcheck #26 after the editor's approval.
- **Vector defects V-2, V-3, V-4** are fixed in the generator; campaign 10 results for live-lmsg-missing and the drift
  vectors were obtained on vectors that did not carry exactly one defect (the detection counts did not change).

## Monitoring (read-only)

DASH-IF-Conformance #786 to #794: no new replies (#786 and #794 carry only the editor's comments). dashcheck #26: no
comments; dashcheck #27 open, not merged (head 3904445). av2-isobmff #184: no comments.

## Open items

- `rag/reports/` not touched. The 12 client and manual P12-11 statements keep the Conformance mapping
  "not-assessed", as the client and manual statements of the other Parts.
- Media assets: `campaign11/validation/vectors/` (about 100 MB), `validator-comparison/` (runs, tools,
  SHA256SUMS), `snapshot-0aa71d4/`. Disk at the end: see the hand-back summary.
