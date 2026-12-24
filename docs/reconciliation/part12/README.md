# Part 12 statement catalogue, test vectors and validator crosswalk

Data of the Part 12 conformance framework (editor direction H, `docs/editor-candidate/EDITOR-DIRECTIONS.md`).
The framework itself is specified in Part 12, clause "Conformance framework"
(`specs/part12-conformance-reference-tools/01-conformance.inc.md`).

| File | Kind | Content |
|---|---|---|
| `check-catalogue.csv` | curated, with derived columns | the statement registry: one row per statement and requirement ID (471 statements, 473 rows) |
| `editions.csv` | curated | the specification editions a statement can refer to, and the editions each tool applies |
| `upstream-issues.csv` | curated | issues filed against the DASH-IF Conformance Software and dashcheck, with the defects, requirements or statements they concern |
| `campaign8/` | snapshot | the campaign 8 validator comparison (coverage, comparison rows, vectors with SHA-256, provenance), imported from the owner's assets |
| `crosswalk.csv` | generated | per statement: class, severity, Conformance Software and dashcheck mapping, execution, verification, agreement, issues |
| `vectors.csv` | generated | test vector registry: stable vector ID, SHA-256, expected result, statements it is negative or positive for |
| `feature-coverage.csv` | generated | the 182 Part 13 features with their active and retired statements |
| `../../../specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md` | generated | Annex A of Part 12 (counts and the crosswalk table) |

Generator: `tools/conformance/part12_catalogue.py`.

```
python tools/conformance/part12_catalogue.py sync       # follow the requirement inventories
python tools/conformance/part12_catalogue.py generate   # write the generated files
python tools/conformance/part12_catalogue.py check      # CI-style: fails if anything is stale or a rule is broken
python tools/conformance/part12_catalogue.py import-campaign8 <assets>/campaign8/validator-comparison
python tools/conformance/part12_catalogue.py import-campaign <assets>/campaign9/validator-comparison --campaign 9 --commit c8ea0a8
```

`check` also runs in `tests/test_conformance_poc.py` and as its own CI step in `.github/workflows/build.yml`.
`check` and `generate` read only repository files; only the import commands read the assets folder (and verify
the source files against its `SHA256SUMS`). `import-campaign` expects the campaign 8 file layout
(`SHA256SUMS`, `coverage-both.csv`, `comparison-results.csv`, optional `tools/vectors*.tsv`) and writes
`campaign<N>/`; repository vectors are hashed from the git blob at `--commit`. It stops with a list of the missing
files if the folder has another layout.

## Catalogue columns

Curated (edited by hand, kept across `sync`):

| Column | Content |
|---|---|
| `proposed_statement_id` | the statement ID `P12-<part>-<kind>-<nn>`. Stable: never reused, never deleted; a retired statement stays listed. The column name is kept for the Part 13 generator (`docs/editor-candidate/feature-inventory-review.py`) |
| `part`, `requirement_id` | IOP v5 part and requirement ID; empty for a statement without requirement (always experimental) |
| `iopv5_source` | source of the rule (IOP v4.3 clause, CR r8 item, Timing Model row, editor direction) |
| `check_class` | kind of check: `mpd`, `segment`, `cross` (MPD against Segments, or successive MPDs), `client`, `manual` |
| `validator_code` | finding codes of the repository validators (`tools/validation/`); `sync` adds the codes named by the requirement's `tests` |
| `coverage`, `conf_*` | DASH-IF Conformance Software mapping (campaign 5 code reading at 59d220b): covered, partial, missing, out-of-scope, or `not-assessed` for statements added later |
| `mapping_note` | gating, defects, disagreements, changes |
| `statement_state` | `active` or `retired` (`sync` retires the statements of retired requirements) |
| `class_override` | empty, or `experimental` to downgrade a check whose method is exploratory (never upgrades) |
| `replaced_by`, `retired_because` | for retired statements |
| `feature_ids` | Part 13 feature IDs (`#feature-<id>`) traced explicitly, in addition to the Part 13 requirement mapping |
| `title` | short title, for statements without a requirement |

Derived (recomputed by `sync`; `check` fails if they are stale):

| Column | Rule |
|---|---|
| `agreement_status` | the conformance class: `agreed`, `editor-resolved` or `experimental`, from the requirement's `agreement` (see `classify()`); `class_override` applies |
| `direction` | for editor-resolved statements: the direction (A to H) and the register IDs (for example `D D-P2-01`) |
| `severity` | from the keywords of the requirement: shall/shall not `error`, should/should not `warning`, may `permission`, none `info` |
| `requirement_state`, `requirement_fingerprint` | from the inventory; a changed fingerprint raises `statement_rev` by one |
| `statement_rev`, `revision_note` | the revision of the statement (the rule it tests changed in substance; 2 for the 26 statements whose requirement changed in the editor's candidates) |
| `part_revision` | the revision of the part the statement refers to (from the part's `.bs`) |
| `iopv5_clause`, `iopv5_anchor` | from the inventory |

## Data updates

New or retired requirement IDs of a part (for example the Part 3 revision, see `docs/editor-candidate/handoff-p12.md`)
need no code change:

1. update `docs/reconciliation/part0N/requirements.yaml` (done by the part);
2. `part12_catalogue.py sync`: new active requirements get the next free statement ID of their kind; retired requirements
   retire their statements; classes, severities and revisions follow the inventory;
3. review the new rows (kind, codes, feature IDs, replacement of retired statements);
4. `part12_catalogue.py generate`, then `check`.

A new `agreement` value that `classify()` does not know stops `sync` with an error, so that no requirement is classified
silently. A part without an inventory (Parts 5, 7, 8 and 9 today) has only experimental, feature-level statements.

## Campaign 8 data

The snapshot in `campaign8/` is the input of the crosswalk. A later snapshot (`campaign9/`) is imported next to
it and replaces it as the crosswalk input only after review (a one-line change of `C8` in the generator). Its mappings describe the statements as they were at campaign 8
(statement revision 1). For statements at revision 2 the crosswalk column `campaign8_basis` says that the verdict needs
re-evaluation. A mapping is a claim from reading the tool source and is never counted as executed; see
`campaign8/provenance.csv` for the source files and `COVERAGE-BOTH-VALIDATORS.md` in the owner's assets for the method.
