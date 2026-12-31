# Campaign 10, stream "consolidation": report

Branch `campaign10/consolidation`, from the integration head 26ff351 (Part 11 0.2, open-question
recommendations, publication template, Part 13 0.4, Part 12 0.10). Local commits only; nothing
pushed, filed, merged or deployed.

Scope: the handoffs of the campaign 10 stream reports that need no editor decision. Everything
that needs one is listed in [`EDITOR-DECISIONS.md`](EDITOR-DECISIONS.md) (55 decisions, 14 of
them blocking a release, WG review or an errata version).

## 1. What changed

| Commit | Content |
|---|---|
| 19a220a | **Part 12: 33 statements P12-11-\*** for the Part 11 requirements (25 agreed, 7 editor-resolved, 1 experimental for the open P11-R029; class by the inventory rule). Part 11 added to the inventory parts of `part12_catalogue.py` (plus `editions.csv` row IOP5-P11; direction read from the source document; `D-P11-nn` register IDs). Titles and mapping notes carry the 27 proposed checks of `part11-to-part12-handoff.md` and the Schematron/dashcheck source-reading evidence. `code-links.csv`: the 17 placeholder rows replaced (11 codes now linked through the requirements; 6 codes excluded with the reasons used for Parts 2 to 4). `NO_STATEMENT` reasons for `mpd-availability-end-time` and `mpd-min-buffer-time`. Hand mappings `EXTRA_REQ` and `P12_FEATURES` moved into the catalogue column `feature_ids`; requirement lists of the review sorted and de-duplicated (fixes `chunked-transfer`, which listed P4-R143 twice: "agreed 3" becomes "agreed 2"). Coverage matrix: checked 128 → 135, specified 33 → 26. (The commit message gives the class split wrongly as 21/10/1; corrected in 3f552d5.) |
| 3f552d5 | `.gitattributes`: `text eol=lf` for `c10/feature-coverage-matrix.{csv,md}` and `specs/part13-feature-inventory/04-coverage-matrix.inc.md` (the generator writes LF); `git status` clean after regeneration |
| 62109d8 | **Publication structure** (publication-review PR-07 to PR-11, PR-22). Part 4: clause 2 "References" with the normative and informative references cited; the empty clause "Live Services" (#live-services-intro) removed; Change History at the end (`03-change-history.inc.md`, row 0.7.1); inventory clause numbers re-registered from the template build (live services now clause 4, low latency 5). Part 12: References clause; Annex A "(informative)"; Change History moved after the annexes as Annex B (informative); `rag/` report column and paths removed; Part 11 validator row added. Part 13: short informative Scope, References and Terms clauses; `rag/` paths replaced. Parts 2, 3, 11: comment in "Open Issues and Work Items" that the clause is removed before WG review (clauses kept). |
| 203308a | **Editorial wording and status.** Part 2 `#cmaf-exceptions` ("Part 7 does not include them", from `enhancements-part07.md`); Part 2 `#template-variables` informative sentence on Part 4 made precise. `OPEN-QUESTIONS.md`: status of OQ-15/16/17; new OQ-21 (image `@codecs`/`@timescale`) and OQ-22 (Part 2 coverage gaps, with the Part 5/6 items); V-12 (S-1) and V-13 (Part 11/13 editions and clauses); errata markers (E-P1-1, E-P1-4, E-P5-1, E-P7-1 in candidate; E-L2V-1, E-TM-1 prepared, not filed; E-P1-5 closed by P11 `#url-parameters`); new E-V43-2 and E-P10-1; T-22 to T-24 (C10-CS-1, C10-DC-1, C10-DC-2, not filed). `publication/parts.yaml` Part 11 summary. |
| c5200f8 | **Part 2 validator**: a Thumbnail Tile Representation is not reported for a missing `SegmentTemplate@initialization` (P2 `#cmaf-exceptions` item 4; P11-R023). `@codecs` and `@timescale` stay required (not explicit in Part 11 or IOP v4.3; OQ-21). Two new Part 2 expectations. **V-1**: `utctiming-http-ntp-low-latency-profile.mpd` is now a complete low-latency MPD; Part 2 verdict unchanged, Part 4 validator accepts it (new expectation). Part 3 inventory line numbers re-registered (stale since the Part 11 pointer in Part 3). |
| (this commit) | `EDITOR-DECISIONS.md` and this report |

## 2. Gates and checks

- `gates.sh`, 15 gates, on c5200f8 (outdir `c10/cons/gates1` in the scratchpad): all rc=0
  (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory,
  build, build_template, mpd 290 of 290, poc, schema, mcp, part12_catalogue, part13_inventory).
- Also rc=0: `tests/test_feature_inventory.py`, `tests/test_redirects.py`; `part12_catalogue.py
  check` 0 problems; `feature-inventory-review.py --check`; `requirements_inventory.py all check`
  (Parts 2, 3, 4, 11: 0 problems); `part02_baseline.py baseline` regenerated (no content change).
- Sync loop: `part12_catalogue.py` sync/generate and the review script alternated after every
  change; stable from the second pass each time.
- PDFs (template build, `make_pdf.py`, 100 % scale): Part 4 54 pages, Part 12 70, Part 13 86.
- **Release dry run** (`publication/tools/release_dry_run.py`, `--no-pdf`, nothing published):
  - Parts 4 + 12: passed; 0 pages with workspace paths, 0 broken links, rollback point restores
    the same 67 files.
  - Parts 13 + 3: passed (62 files).
  - Parts 7 + 2 (the CI rehearsal): passed (81 files).
  - Parts 4 + 12 + 13 together: the workspace-path check passes (0 pages), but the rehearsal
    fails on "the home page shows 'Working Draft 0.4' of the unreleased part03-on-demand". This is
    a false positive: Part 13 and Part 3 have the same status string, and the check compares
    strings, not documents. Not changed here (publication tool); listed as R-07.

## 3. Key numbers

- Part 12 statements: 541 in the ledger, 500 active (349 agreed, 93 editor-resolved, 58
  experimental), 41 retired; new: 33 P12-11 statements, with 11 Part 11 validator codes linked.
- Feature coverage (184 features): checked 135, specified 26, informative 2, by reference 2, not
  supported 8, future 11. All 9 Part 11 features are checked.
- MPD tests 290 of 290; schema tests valid against both editions as expected.

## 4. Not applied (needs the editor, or out of scope)

- Part 11 handoff: experimental override for the 2026-schema checks (T-05) and Part 12
  statements for the 4 plausibility checks (T-06): the class rule and the Parts 2 to 4 convention
  were applied instead; listed for confirmation.
- Part 2 validator exemptions for `@codecs` and `@timescale` of image Adaptation Sets: not explicit
  in Part 11 or IOP v4.3; OQ-21 (T-04).
- Part 4 `Period@start` clarification of the live-to-VoD formula (errata handoff 2): adds a rule
  sentence; T-28.
- All recommendations of the questions stream (OQ-01 to OQ-14, OQ-18) and their Part 12
  follow-ups (new checks, class changes): T-07 to T-20.
- Part 13 assignments (unsupported, `group`, status rule, `varsub` merge): T-21 to T-24.
- Part 2 coverage gaps (switching sets, xlink, bitstream switching, `ExtendedBandwidth`), Part 5
  and Part 6 items: recorded as OQ-22, not edited.
- `upstream-issues.csv` holds only filed issues, so the unfiled C10-CS-1, C10-DC-1, C10-DC-2 and
  T-21 are recorded in the tool-defect table of `OPEN-QUESTIONS.md` (T-21 to T-24), not there.
- Part 13 finding record of `template-variables` not changed (no open inconsistency was recorded
  for the Part 2 wording; the wording itself is fixed).
- Revision numbers of Parts 4, 12 and 13 not bumped (R-04).

## 5. Handoffs

- **Publication stream:** `release_dry_run.py` home-page check compares status strings (R-07);
  the PR-16 metadata lines and PR-17 old layout remain.
- **Part 2 editor:** OQ-21, OQ-22.
- **Part 10 editor:** E-P10-1 (`@contentType="meta"`).
- **Errata stream:** E-P1-5 is closed by Part 11 (no erratum; ENH-P1-3 stays an enhancement).
- **Coordinator:** the branch changes `tools/conformance/part12_catalogue.py`,
  `feature-inventory-review.py`, `validate_part2_core_cmaf_mpd.py`, the Part 4 and Part 12 include
  lists (new `03-change-history.inc.md` files) and `tools/reconciliation/inventory-parts.yaml`;
  rerun sync/generate and the review script after merging other branches that touch inventories.

## 6. Open items

- V-12 (S-1) and V-13 need the licensed ISO and CTA texts.
- No validator campaign was run on the new P12-11 statements: they are "not assessed" until the
  next campaign (the Conformance Software and dashcheck evidence is source reading only).
