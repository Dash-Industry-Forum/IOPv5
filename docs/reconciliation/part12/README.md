# Part 12 statement catalogue, test vectors and validator crosswalk

Data of the Part 12 conformance framework (editor direction H, `docs/editor-candidate/EDITOR-DIRECTIONS.md`).
The framework itself is specified in Part 12, clause "Conformance framework"
(`specs/part12-conformance-reference-tools/01-conformance.inc.md`).

| File | Kind | Content |
|---|---|---|
| `check-catalogue.csv` | curated, with derived columns | the statement registry: one row per statement and requirement ID (counts: Annex A.1 of Part 12) |
| `id-ledger.csv` | append-only, written by `sync` | every statement ID ever issued with its kind, requirement set and state; `check` fails when an ID is deleted, repointed, changes kind or goes from retired back to active (R12-01) |
| `code-links.csv` | curated | explicit links and unlinks of validator finding codes, with mapping quality and check severity (R12-04, R12-11, R12-14) |
| `editions.csv` | curated, IOP v5 rows generated | the specification editions a statement can refer to, and the editions each tool applies; the revisions of the IOP v5 parts are taken from their `.bs` files (R12-18) |
| `upstream-issues.csv` | curated | issues filed against the DASH-IF Conformance Software and dashcheck, with the defects, requirements or statements they concern |
| `campaigns.csv` | written by the import commands | one row per campaign snapshot: folder, vector prefix, commit, tool versions, statement revisions and the SHA-256 of the snapshot files (verified by `check`) |
| `campaign8/` to `campaign11/` | snapshot | the validator comparison of each campaign (coverage, comparison rows, vectors with SHA-256, provenance), imported from the owner's assets; `campaign8-p12-ids.csv` (statement IDs with the abbreviations of the campaign 8 rows expanded, R12-12) and `campaign8-lf-sha256.csv` (LF hash basis, R12-20) belong to `campaign8/` |
| `checks.csv` | generated | one row per (validator, finding code, statement): severities, mapping (full, part, related), method (exact, approximate) and the outcome Part 12 gives to a finding and to no finding |
| `crosswalk.csv` | generated | per statement: class, severity, Conformance Software and dashcheck mapping, execution, verification, agreement, issues |
| `vectors.csv` | generated | test vector registry: stable vector ID, SHA-256 (LF basis; the served hash and line endings are kept for campaign vectors), expected result, statements it is negative or positive for, same content as another vector |
| `feature-coverage.csv` | generated | the Part 13 features with their active and retired statements |
| `../../../specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md` | generated | Annex A of Part 12 (counts and the crosswalk table) |

Generator: `tools/conformance/part12_catalogue.py`.

```
python tools/conformance/part12_catalogue.py sync       # follow the requirement inventories
python tools/conformance/part12_catalogue.py generate   # write the generated files
python tools/conformance/part12_catalogue.py check      # CI-style: fails if anything is stale or a rule is broken
python tools/conformance/part12_catalogue.py import-campaign8 <assets>/campaign8/validator-comparison
python tools/conformance/part12_catalogue.py import-campaign <assets>/campaign9/validator-comparison --campaign 9 --commit c8ea0a8
python tools/conformance/part12_catalogue.py import-campaign <assets>/campaign10/validator-comparison --campaign 10 --commit 4ff3942
python tools/conformance/part12_catalogue.py import-campaign <assets>/campaign11/validation/validator-comparison --campaign 11 --commit 0aa71d4
```

`check` also runs in `tests/test_conformance_poc.py` and as its own CI step in `.github/workflows/build.yml`.
`check` and `generate` read only repository files; only the import commands read the assets folder (and verify
the source files against its `SHA256SUMS`). `import-campaign` needs `--campaign N` (9 or later) and `--commit`
(the commit whose files the campaign served); it expects the campaign 8 file layout (`SHA256SUMS`,
`coverage-both.csv`, `comparison-results.csv`, `tools/vectors.tsv`), writes `campaign<N>/` with vector IDs
`c<N>:...`, hashes repository vectors from the git blob at `--commit`, takes the statement revisions from the
catalogue at `--commit` and registers the snapshot in `campaigns.csv`. Earlier snapshots are not changed. Real-media vectors (campaign 10 and later) are read from `tools/vectors-media.tsv` (port 9010); their MPD SHA-256 is checked against the file and the `SHA256SUMS` of the sibling `vectors/` folder, and `media_sha256` is the SHA-256 of that folder's `SHA256SUMS` lines for the vector; their `assets:` path is relative to the owner's assets root from the `campaign<N>` folder (campaign 11 keeps each stream in its own subfolder). It stops
with a list of the missing files if the folder has another layout.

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
| `revision_basis` | for an agreed statement above revision 1: `editorial: ...` (wording only) or `source: ...` (the change is in the agreed source); a substantive change by an editor direction makes the statement editor-resolved instead (R12-03) |
| `severity_keywords`, `severity_basis` | for a statement that mixes shall and should: the keywords of the requirement it tests, and why (R12-04 split) |

Derived (recomputed by `sync`; `check` fails if they are stale):

| Column | Rule |
|---|---|
| `agreement_status` | the conformance class: `agreed`, `editor-resolved` or `experimental`, from the requirement's `agreement` (see `classify()`); `class_override` applies |
| `direction` | for editor-resolved statements: the direction (A to H) and the register IDs (for example `D D-P2-01`) |
| `severity` | from the keywords of the requirement: shall/shall not `error`, should/should not `warning`, may `permission`, none `info` |
| `requirement_state`, `requirement_fingerprint` | from the inventory; a changed fingerprint raises `statement_rev` by one |
| `statement_rev`, `revision_note` | the revision of the statement: raised by one when the requirement it tests changes (fingerprint) |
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

## Campaign data

The crosswalk uses the latest snapshot of `campaigns.csv` (today campaign 11, run on commit 0aa71d4: 242 repository MPDs at the MPD level and 52 real-media vectors with Segment checks, generator revision 3 of commit a7d9f2b; every active statement is assessed at its current revision). Its evidence
counts only for a statement whose revision is the one the campaign assessed (the catalogue at the campaign's commit);
a statement added or revised since then is "not assessed at the current revision" (crosswalk column
`campaign_basis`, R12-19). A mapping is a claim from reading the tool source and is never counted as executed; see
`campaign<N>/provenance.csv` for the source files and `COVERAGE-BOTH-VALIDATORS.md` in the owner's assets for the
method. The campaign 8 snapshot stays as it was imported (byte-identical re-import).
