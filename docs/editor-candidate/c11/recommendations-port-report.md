# Campaign 11: port of the recommendations onto integration 63acb09

Branch `campaign11/recommendations-on-63acb09`, based on integration head `63acb09`. It contains one
merge commit of `campaign11/recommendations` (`41c542b`, based on `d672e08`) and this report. The
editor accepts the 38 category 2 recommendations (`EDITOR-DECISIONS-FINAL.md` section 3,
`RECOMMENDATIONS-TABLE.md`) by merging this branch into `integration/editor-candidate-p2-p3-p4-p12`
in one step. `campaign11/recommendations` itself is unchanged and stays as the historical branch.

## 1. Conflicts and their resolution

The merge `git merge --no-ff campaign11/recommendations` on `63acb09` gave 5 conflicts. Every other
file merged automatically.

| File | Kind | Resolution |
|---|---|---|
| `specs/part12-conformance-reference-tools/03-change-history.inc.md` | source | Both rows kept: the integration row 0.11 (campaign 11 import, Part 11 vectors), then the branch row, renumbered (section 2) |
| `docs/reconciliation/part12/crosswalk.csv` | generated (`part12_catalogue.py generate`) | Integration side taken, then regenerated |
| `specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md` | generated (`part12_catalogue.py generate`) | Integration side taken, then regenerated |
| `docs/editor-candidate/feature-inventory-review.csv` | generated (`feature-inventory-review.py`) | Integration side taken, then regenerated |
| `specs/part13-feature-inventory/02-inventory-tables.inc.md` | generated (`feature-inventory-review.py`) | Integration side taken, then regenerated |

The generators were run in this order, three rounds, until the working tree no longer changed
(rounds 2 and 3 identical): `tools/reconciliation/requirements_inventory.py all check`,
`tools/reconciliation/part02_baseline.py baseline`, `tools/conformance/part12_catalogue.py sync`,
`tools/conformance/part12_catalogue.py generate`, `docs/editor-candidate/feature-inventory-review.py`.
After that `part12_catalogue.py check` reports 0 problems and `feature-inventory-review.py --check`
passes. `check-catalogue.csv`, `id-ledger.csv` and `editions.csv` were not changed by the sync: the
auto-merged ledger and catalogue were already consistent. Integration added no Part 12 statement
after `d672e08`, so no identifier collides with the branch's new statements.

The regenerated files hold both sides:

- `crosswalk.csv` and the Part 12 include: the campaign 11 assessment results of integration (for
  example "campaign 11, revision 1") for the existing statements, and the branch's new statements
  (assessed as not assessed, since they were added after the campaign 11 import) and
  P12-2-MPD-86 at revision 2.
- `feature-inventory-review.csv` and the Part 13 table: the `thumbnails` row has integration's
  campaign 11 coverage ("missing 6, out-of-scope 2, partial 3") and the branch's P2-R216 and
  P12-2-MPD-91, so "not-assessed 2" instead of 1. The Part 13 inconsistency summary says "42 of the
  records are resolved ... and 8 records have an open inconsistency", as on the branch (integration
  had 41 and 10 because it lacks the recommendations).

## 2. Renumbering of the Part 12 change history row

Integration has the row **0.11** (Revision 0.11 in the `.bs` file). The branch row "0.10.1 (campaign
11)" is renumbered **0.11.1 (campaign 11)** and placed after the 0.11 row. Its text is unchanged.

The Revision in `part12-conformance-reference-tools.bs` stays **0.11**, so the template version stays
`5.0.0-draft.11`. Reasons:

- `publication/tools/template.py` `version()` derives `5.0.0-draft.N` only from a Revision `0.N`
  (`DRAFT_REVISION = 0\.(\d+)`, full match). Nothing in the template requires the change history to
  match the Revision, and no test checks it.
- The recommendation rows of the other parts do not change their Revision either: Part 2 "0.5
  (campaign 11)" with Revision 0.5, Part 4 "0.7.1 (campaign 11)" with Revision 0.7. The Part 4 row
  states that "the revision number changes when the candidate goes to WG review". A sub-revision
  0.11.1 follows that pattern; 0.12 would imply a Revision 0.12 and `5.0.0-draft.12`, which changes
  the published draft version, an item of the release stream.
- If the editor prefers 0.12, the change is the row label plus `Revision: 0.12` in the `.bs`
  file; the template then gives `5.0.0-draft.12` without further change.

## 3. Substance check

For each of the 48 files that the branch changes (`git diff d672e08 41c542b`), the added and
removed lines were compared with those of the merge (`git diff 63acb09 HEAD`):

- **43 files identical**: the branch's change is present unchanged, including the 7 files that
  integration had also changed (`OPEN-QUESTIONS.md`, `feature-inventory-review.py`,
  `check-catalogue.csv`, `vectors.csv`, Part 4 `02-low-latency.inc.md` and
  `03-change-history.inc.md`, Part 12 `01-conformance.inc.md`), which merged automatically.
- **5 files differ**: the 5 conflicted files. The change history differs only by the row label
  (section 2). The 4 generated files differ only where integration's own content differs (section
  1); every line the branch added is present, or is present with integration's
  campaign 11 values in the other columns.

Every row of `recommendations-commits.md` (2.1 to 2.38 and the fix commits) is therefore present.
Spot checks on the merge:

| Item | Result |
|---|---|
| P2-R216, P3-R041, P4-R276 to P4-R282 | In `docs/reconciliation/part0{2,3,4}/requirements.yaml`; `requirements_inventory.py all check`: 0 problems |
| P12-2-MPD-91 | P2-R216, mpd, agreed, permission |
| P12-3-MPD-23 | P3-R041, mpd, editor-resolved (F OQ-05 D-P3-02), error |
| P12-4-MPD-86 | P4-R276, mpd, agreed, error |
| P12-4-MPD-87 | P4-R279, mpd, experimental (E OQ-08), warning |
| P12-4-CLI-76 to P12-4-CLI-79 | P4-R277, R278, R281, R282; client, experimental |
| P12-4-XV-48 | P4-R280, cross, experimental (E OQ-13), warning |
| P12-2-MPD-86 | revision 2, P2-R212, agreed, error |
| `P2_TIMELINE_WITH_DURATION` | `add("ERROR", ...)` in `validate_part2_core_cmaf_mpd.py`; expected as an error for `timeline-with-duration.mpd` |
| `P3_MIXED_IDENTIFIER_MISSING` | error; per-rule example `mixed-identifier-missing.mpd` with expectation |
| `P4_FIRST_PERIOD_START_MISSING` | error; per-rule example `first-period-start-missing.mpd` with expectation |
| `P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS` | warning; per-rule example `ll-service-description-ambiguous.mpd` with expectation |

The new error codes were also run against the MPDs that integration added after `d672e08` (the Part
11 examples and the campaign 11 media vectors) by the `mpd` gate: no unexpected finding.

## 4. Issue boxes named by the final review (FR-11)

`final-review-report.md` FR-11 notes that three Issue boxes are replaced by T-07, T-12 and T-10. The
recommendations branch already resolves all three, as recorded in `RECOMMENDATIONS-TABLE.md`; this
branch adds nothing:

| Issue | Recommendation | State after the merge |
|---|---|---|
| Part 2 `#explicit-addressing` | 2.6, T-07 (OQ-03) | Issue replaced by a Note ("Clients that meet it use the SegmentTimeline"); the rule is "shall not" |
| Part 4 `#presentation-delay` | 2.10, T-12 (OQ-09) | Issue replaced by the client "should" of P4-R277 and a Note |
| Part 4 `#ll-prft-linkage` | 2.8, T-10 (OQ-07) | The Issue remains, narrowed as decided: flags 0 for `encoder` and 24 for `captured` as in r8; the open point is the correspondence in the ISO/IEC standards, in particular for `application` |

The Part 2 "Open Issues and Work Items" table lists none of the three. After the merge the remaining
Issue boxes of Parts 2 and 4 are those of the open questions OQ-01, OQ-02, OQ-07 (narrowed) and
OQ-10 (narrowed).

## 5. Gates

`gates.sh` on the merge `bbebf74`: all 15 gates rc=0 (workflows, release_gate, restore, links,
inventory_check, inventory_tests, part02_inventory, build, build_template, mpd, poc, schema, mcp,
part12_catalogue, part13_inventory). They were run again on `857baf1` (the merge and this
report) in a fresh throwaway worktree of that commit: all 15 rc=0, and the worktree stayed clean
(`git status --ignored --short` in the working worktree shows only `__pycache__/` folders).

## 6. Clean merge into the integration branch

- `git merge-tree --write-tree 63acb09 HEAD`: exit code 0, tree written, **0 conflicts**. The branch
  descends from `63acb09`, so the merge into an unchanged integration branch is a plain merge.
- The branch changes no file under `publication/`, `.github/`, `docs/publication/`, nor
  `tests/test_workflows.py` or `tests/test_release_gate.py`. It changes no file outside `specs/`,
  `tools/`, `tests/` and `docs/`.
- Against the current head of the release stream, `campaign11/release-archive` (`6f93e3f`, based on
  `dc8c258`): `git merge-tree --write-tree` exit code 0, and the two branches change no file in
  common. When integration takes the release stream's publication and tooling changes, this branch
  still merges without conflict.

## 7. Observations, not changed here

- Part 12 `.bs` "Document Status" says "Editor's candidate 0.10" while its Revision is 0.11. This is
  already so at `63acb09` (the 0.11 row came from the validation stream) and is not part of the
  recommendations; it is left for the integration branch.
- `tools/reconciliation/part04_annotations.tsv`, P4-R258: the rationale records the revision 0.7
  rule ("0 or 1 for encoder"). It is a historical note and feeds no check, but it has no campaign 11
  line for 2.8 (T-10), unlike P2-R212 for 2.6. Adding one is editorial and was left out to keep the
  port identical to the reviewed branch.
- The editor's acceptance of the category 2 recommendations is still pending; the change history
  rows say "to apply on the editor's acceptance".
