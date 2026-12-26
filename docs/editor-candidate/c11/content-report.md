# Campaign 11 closure: stream "content" report

Base dc8c258. Branches: `campaign11/content` (this report) and `campaign11/part01-next` (69c0860, kept separate, not merged).

## Task A: `rag/` references in Parts 4, 12 and 13 (PR-08)

Commit 3b7b180.

| Count | dc8c258 | Now |
|---|---|---|
| `rag/` in `specs/part04-*`, `specs/part12-*`, `specs/part13-*` (comments and generated `.inc.md` included) | 2 lines in 2 files (`02-low-latency.inc.md` comment; `Images/dashif-iop-v5-part4-draft-r1-images.md`), plus "local RAG index" in the same comment | 0 |
| `rag/` in the built HTML of Parts 4, 12, 13 | 0 | 0 |

- Provenance (source document, chunk ids `dashif-iop-v5-part4-draft-r1#102..#147`, editorial notes, the comment as it read) now lives in `docs/reconciliation/part04/provenance.md`; the image manifest moved to `docs/reconciliation/part04/dashif-iop-v5-part4-draft-r1-images.md`. Both are listed in `docs/reconciliation/part04/README.md`. The build does not read the manifest (audit hook of `check_independence.py`, Part 4: no `.md` of `Images/` opened; `build_all.py` skips `.md` in image folders).
- Reader-visible paths in the built HTML, after the change:

| Path | Part | Clause | Kept or changed | Why |
|---|---|---|---|---|
| `Images/dashif-iop-v5-part4-draft-r1-images.md` | 4 | `#ll-introduction`, `#ll-fast-switching` | Changed | Internal triage note; neutral wording |
| `docs/editor-candidate/part04-resolution-log.md`, `p2-p4-consistency.md`, `review-fixes-p4.md` | 4 | `#change-history` | Changed (removed) | Internal working notes |
| `docs/editor-candidate/handoff-p13.md`, `docs/editor-candidate/c10/feature-coverage-report.md` | 13 | `#introduction`, `#open-editorial-issues`, `#cross-part-inconsistencies` (generator) | Changed | Internal hand-off and campaign report; replaced by a reference to `#cross-part-inconsistencies` or by "resolved in the owning part" |
| `docs/reconciliation/part04/requirements.yaml` | 4 | `#live-sources` | Kept | Requirement inventory: the data source of the requirement identifiers that Parts 12 and 13 cite |
| `tests/ll_dash_smoketest.bat` | 4 | `#ll-ffmpeg-config` | Kept | Example encoder script in the repository, offered to readers as a tool |
| `docs/reconciliation/part12/*.csv` (catalogue, ledger, checks, editions, vectors, crosswalk, campaigns, code links, upstream issues, feature coverage), `docs/reconciliation/part12/campaign11/` | 12 | `#framework-principles` to `#annex-crosswalk-features` | Kept | Machine-readable data of the Part 12 check catalogue that the part describes and Annex A is generated from |
| `docs/reconciliation/part02/requirements.yaml`, `docs/reconciliation/part04/requirements.yaml` | 12 | `#tools-part2-timing-conformance`, `#tools-part4-live-conformance` | Kept | Requirement inventories the checks trace to |
| `tools/validation/*`, `tools/conformance/*`, `tests/*`, `specs/partNN-*/examples/` | 12 | several | Kept | Reference tools, tests and example MPDs described by Part 12 |
| `docs/editor-candidate/feature-inventory-review.py`, `feature-inventory-review.csv`, `feature-coverage-check.md`, `c10/feature-coverage-matrix.csv` | 13 | `#feature-inventory`, `#coverage-matrix`, `#maintenance-workflow`, `#open-editorial-issues` | Kept | The generator and the data and check report it writes, described by the maintenance workflow of Part 13. Their location under `docs/editor-candidate/` is a repository-layout question, not a wording one |
| `tools/conformance/part12_catalogue.py`, `tests/test_feature_inventory.py`, `tests/executable-examples.yaml`, `tools/validation/check_executable_examples.py`, `tools/reconciliation/check_dash_editions.py` | 13 | `#maintenance-workflow`, `#executable-examples` | Kept | Tools of the maintenance workflow |
| `specs/cmcd`, `specs/l3d`, ... | 13 | `#dash-if-iop-extensions`, coverage tables | Kept | Folders of the external DASH-IF-IOP repository, linked there |

- `PUBLICATION-READINESS.md`: the PR-08 row is removed from the blocking items and recorded as resolved. `c11/publication-report.md`: dated update under the Part 4/12/13 hand-off; the evidence rows of 4cc4d6a are unchanged.
- Generators: `feature-inventory-review.py` (regenerated `02-inventory-tables.inc.md`, then `--check` rc=0), `part12_catalogue.py check` 0 problems, `requirements_inventory.py all check` 0 problems (Part 4: 254 active identifiers, unchanged).
- Parts 4, 12, 13 rebuilt with `build_all.py --template --die-on warning`: 3 of 3.

## Task B: Part 1 Annex Z.3

Commit 34dbd83 (proposal) on this branch; commit 69c0860 on `campaign11/part01-next`.

- `docs/editor-candidate/c11/part01-annex-z-proposal.md`: current wording (source at 87e50e9, identical at dc8c258), proposed wording, the architecture source of each statement, version rationale, build evidence. Annex Z is not in the published 5.0.0 PDF (17 pages; annexes A and X only), so the change is for the next version and needs Working Group agreement; it is not an erratum.
- Z.1, Z.2, Z.3 and Z.5.3 rewritten; Z.4, Z.5.1, Z.5.2, Z.5.4, Z.5.5 unchanged. Anchors kept; five new ones in Z.3.
- `campaign11/part01-next`: `parts.yaml` Part 1 status Working Draft, `version: 5.1.0-draft.1`, `published` 5.0.0 unchanged; change history row; `!Document Status`. Build: cover, banner and every PDF page show "Development candidate — not a DASH-IF publication"; `check_pdf.py` 0 differences; `check_anchors.py` 90 of 90 kept; `tests/test_publication.py` 36 tests OK.
- Template limitation: one catalogue entry gives one build per part, so the unconfirmed web edition of 5.0.0 and the 5.1.0 candidate cannot be built from the same branch (same arrangement as the errata candidates). The 5.0.0 entry, PDF archive and version history stay intact.

## Gates

`gates.sh` on the head of `campaign11/content` (05b4b77, the commit before this line was added; this commit changes only this report): all 15 gates rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory). `campaign11/part01-next`: `tests/test_publication.py` OK, Part 1 template build and PDF as above.

## Hand-offs

- `rag/tools/extract_images.py` still writes manifests to `specs/<part>/Images/`; a rerun for the Part 4 draft would put the manifest back (noted in `provenance.md`).
- Part 6 (published) names `rag/reports/reconcile-part06-content-protection.md` twice in its source, in Issue blocks (`10-general.inc.md`, `80-misc.inc.md`). They are not in the built HTML (template build checked: 0 `rag/` paths). Out of scope here; for its errata or next version.

## Open

- WG agreement of the Annex Z wording; the version number of the next Part 1 is the WG's choice.
