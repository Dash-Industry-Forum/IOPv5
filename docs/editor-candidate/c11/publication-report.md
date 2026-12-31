# Campaign 11, stream "publication": report

- **Branch:** `campaign11/publication`, from c76865f.
- **State:** local commits only. Nothing was pushed, published or deployed; no workflow was started.
- **Editor decision applied:** permanent base address `https://dashif.org/IOPv5/`, independent versioning per part (P-01; P-02 as far as independent versioning goes). Recorded in `docs/publication/architecture.md` and `publication/parts.yaml`.
- **Readiness:** `docs/publication/PUBLICATION-READINESS.md` (checklist per requirement and the first-release plan).

## What changed

| Commit | Content |
|---|---|
| c6750d3 | Template, tools, tests, CI steps and documents of the publication architecture (below) |
| 4cc4d6a | Published notice on page 2 (as in the published PDFs), robust scale measure in `make_pdf.py` |
| (this commit) | This report |

### 1. Base address

- `site: https://dashif.org/IOPv5/` in `parts.yaml` is the only place. Canonical addresses (`/part-N/draft/`, or `/part-N/<version>/` for a release), links between parts in the PDFs, links from the cover of a PDF to the published PDFs (now `/part-N/<version>/`, before: GitHub attachments and `dash-industry-forum.github.io`), and the version pages derive from it.
- The reference lists of Part 1 showed `https://dashif.org/Guidelines/iop-v5/<folder>.html` as text (3 entries); the build now shows the permanent address.
- Search of the campaign 11 build (HTML of all 13 documents, the assembled site, and the link annotations of all 13 PDFs):
  - links to this site use only `https://dashif.org/IOPv5/` (in the PDFs: 3,725 links to `/part-N/`, 14 to `/part-N/<version>/`; no link to a GitHub attachment or `dash-industry-forum.github.io` remains in the site or in the PDFs);
  - one occurrence of the old base `https://dashif.org/Guidelines/iop-v5/` remains, in the text of Part 1 Annex Z.3 (with `https://dashif.org/IOPv5/previews/`), which describes the old publication workflow — a source change that needs WG agreement (handoff);
  - other `dashif.org` addresses are content, not a base of this site: the DASH-IF website (`/guidelines/…`, `/codecs/`, `/identifiers/`), identifier URIs (`http://dashif.org/guidelines/…`), the IPR policy, the Timing Model, live2vod. The `!Biblio` entries of Parts 4, 6, 7 and 9 link other parts through the website listing `https://dashif.org/guidelines/iop-v5#…` (handoff).

### 2. Independent versioning

- Development candidates are `5.x.y-draft.N`. A part never published with `Revision: 0.N` is `5.0.0-draft.N` (Parts 2, 3, 4, 11, 12: draft.5, .4, .7, .2, .10); an errata candidate sets `version` in `parts.yaml` (for example `5.1.1-draft.1`). The `.bs` files are unchanged, so the part streams keep raising `Revision`.
- Kinds: `release` (status Published, version of the latest published version), `web-edition`, `candidate`. A release goes to `/part-N/<version>/`, everything else to `/part-N/draft/`.
- Version archive: `/part-N/versions/` from the catalogue (`published`, `earlier`); `/part-N/latest.js` is the only file that names the latest version, so version pages never change.

### 3. Document identity

- Cover: unchanged elements, plus the designation of the published PDF on web editions.
- Typography: one font stack (`Arial, Helvetica, "Liberation Sans", sans-serif`) for page, PDF, home and version pages; code `Consolas, "Liberation Mono", Menlo, monospace`; heading sizes 1.5/1.25/1.1/1 em on screen and 14/12/11/10 pt in print.
- Legal notices: only from `specs/_boilerplate/` (`ipr.inc.md`; new `cover-notice.html`, word for word from page 2 of the 10 published PDFs, checked by text extraction). `legal` in `parts.yaml` switches both open questions (P-06 address of the IPR policy, P-07 designation and notice); default the wording of the published PDFs:
  - IPR policy address: the address printed in each published PDF (`http://dashif.org/` for Parts 1, 5, 7, 8, 9, 10; `https://www.dashif.org/` for Part 6, both versions); drafts keep the shared address. This changes one URL in the IPR text of six web editions compared with campaign 10 (which used the harmonised address); `harmonised` restores that.
  - Designation "TECHNICAL SPECIFICATION" on the cover of web editions (not found in the text of the Part 10 PDF, so not shown for Part 10 — verification task: check the Part 10 PDF visually); postal address and "Important notice" after the cover, on page 2 in print.
- Generated reference list titled "Informative References" (PR-12, title only).

### 4. HTML and PDF from one source

- `make_pdf.py` prints the built page itself. New `check_pdf.py` compares PDF and page: title, identity line, version, status, date, and the "not a DASH-IF publication" mark. `make_pdf.py` runs it after each PDF; `build.yml` runs it over the build.
- `make_pdf.py` measured the scale on the most frequent cover text; with the published notice on the cover, that was the smaller notice text, and the cover overflowed (Part 1 printed at 89 %). The notice moved to page 2, as in the published PDFs, and the scale is now measured on the document data.

### 5. Development candidates and releases

- Not a release: banner "Development candidate — not a DASH-IF publication" (or "Unconfirmed web edition — not a DASH-IF publication; the published PDF is the specification"), the same in the cover status box, in the foot of every PDF page, and `noindex, nofollow`. A release has none of these (tested).
- Home page: "Drafts" became "Development candidates", with the 5.0.0-draft.N explanation.

### 6. Stable clause links and archives

- `check_anchors.py`: baselines `publication/anchors/<folder>.txt` for the 7 published parts (602 lines including headers; 588 anchors), `moved.yaml` for renamed anchors (empty), which the page follows in the browser. Runs in `build.yml` and `release-site.yml`.
- `assemble_site.py --previous`: version folders are copied unchanged from the deployed site; refused: a different published PDF, a web edition over a PDF-only version, a release of an existing version from other sources (`release.json`), a version dropped from the catalogue. `release_dry_run.py --previous` likewise.

### 7. Separation

- `check_independence.py`: an audit hook in every Python process of the build records each opened file; anything in the repository outside `specs/`, `publication/`, `.git`, `.venv`, or in `_assets` or the corpus, fails. It also fails if Bikeshed's reads were not seen.
- `tests/test_publication.py` `Separation`: no tool names a `rag/`, `archive/`, `research/`, `dist-validation/`, `_assets` path; no source includes from `rag/`; no code from another server.
- PR #130's `test_build_independence.py` is not on this branch; no file overlap with it.

### 8. Blockers of `c10/publication-review.md`

- PR-18 (Mermaid from a CDN): fixed. Mermaid 10.9.3 browser build stored in `publication/template/vendor/` (MIT, npm integrity checked, SHA-256 list tested); copied next to pages with diagrams (Parts 4 and 12). The licences of the libraries bundled in the browser build need DASH-IF confirmation.
- PR-12: title fixed; duplication of the reference list remains.
- `release-site.yml` never run: dry run only (below). It does not pass `--previous` yet; needed from the second release (readiness item 13). **Update (closure):** done by the release stream (`campaign11/release-archive`, 446e1cd): the workflow takes the newest rollback point, checks it and passes it as `--previous`; see `release-simulation-report.md`.
- Open by decision: PR-05 (P-03), PR-06/PR-23 (P-04), PR-14 (P-07), PR-15 (P-06), PR-16/PR-17 (P-08). Open by source change: PR-07, PR-08, PR-09, PR-10, PR-22.

## Build, assembly, dry run (scratchpad `c11/publication/`)

All steps one at a time; evidence copied to `_assets/iopv5/campaign11/publication/` (preview, site, build log; `SHA256SUMS`, 307 files).

| Step | Result |
|---|---|
| Template build, 13 documents (`--die-on warning --jobs 1`) | 13 of 13 |
| PDFs, one at a time | 13 of 13, 491 pages, all at 100 % (Part 1 26, 2 57, 3 13, 4 55, 5 48, 6 34, 7 21, 8 30, 9 12, 10 21, 11 17, 12 70, 13 87). Mermaid drawn from the local file (Parts 4 and 12) |
| `check_pdf.py` over the build | 13 PDFs, 0 with differences |
| `check_anchors.py` | 7 documents, 588 anchors of the latest published versions, all kept |
| `assemble_site.py` with the 10 published PDFs | 78 pages, 0 broken links; 3 pages with workspace paths (Parts 4, 12, 13; PR-08, unchanged) |
| `release_dry_run.py`, Parts 7 and 2, with PDFs and published PDFs | passed: 101 files, rollback point restores the same files |
| The same again with `--previous` = the first site (no PDFs of the drafts) | passed: 99 files; all 10 version folders byte for byte the same as in the first site |
| The same with a previous site whose Part 7 5.1.0 PDF was changed by one byte | refused: "part-7/5.1.0/DASH-IF-IOP-Part-7-v5.1.0-Video.pdf differs from the published file" |
| `check_independence.py`, all 13 documents | 781 files opened, 146 in the repository, 0 outside `specs/` and `publication/` |
| `tests/test_publication.py` | 33 tests, OK |

The preview PDFs were built from the working tree just before commit 4cc4d6a (same content); their covers name the source c6750d3.

## Gates

`gates.sh` on 4cc4d6a: all 15 gates rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory).

The new `build.yml` steps, run by hand on the same commit: `tests/test_publication.py` OK (33 tests); `check_anchors.py` on the gate's template build: 588 anchors kept; `check_independence.py` (above); `check_pdf.py` (above); `tests/test_redirects.py` and `tests/test_workflows.py` OK.

## Handoffs

**Part 1 owner (and WG):** Annex Z.3 (`03-maintenance.inc.md`) still describes the `stable` branch, versions `0.x`/`1.x` and the address `https://dashif.org/Guidelines/iop-v5/`. It is superseded by the editor decision (independent versions `5.x.y`, base `https://dashif.org/IOPv5/`); a change of the annex needs WG agreement. It is the last visible occurrence of the old base in the build.

**Part 4, 6, 7, 9 owners:** `!Biblio` entries and Part 6 clause 2 link the other parts through the DASH-IF website listing (`https://dashif.org/guidelines/iop-v5#part-2-…`, `…/iop-v5/`). After the first release they should name `https://dashif.org/IOPv5/part-N/` (or the dated version address). Not changed here (source files of the part streams).

**Part 4, 12, 13 owners:** visible `rag/` paths (PR-08) still stop their release.

Update, Campaign 11 closure (`campaign11/content`, from dc8c258): PR-08 is resolved. At dc8c258 the built HTML of Parts 4, 12 and 13 already showed no `rag/` path; the last source mentions (a comment in Part 4 clause "Low-Latency Live Services" and the image manifest in `specs/part04-live-low-latency/Images/`) were moved to `docs/reconciliation/part04/provenance.md`. The rows above record the state of 4cc4d6a.

**Coordinator:**
- `build.yml` gets four steps (publication tests, anchors, independence, `check_pdf.py`) and one changed check (home page shows no `5.x.y-draft` of an unreleased draft). Run `tests/test_workflows.py` after merging with #130.
- `parts.yaml` now holds `legal` and, per published version, `ipr` and `designation`; streams that edit `parts.yaml` (errata branches) must keep them.
- An errata branch sets `version: 5.x.y-draft.N` in `parts.yaml`; its build is then marked as a development candidate.

## Open items

- P-03, P-04, P-06, P-07, P-08, P-11 and architecture decisions 3, 4 (see readiness).
- `release-site.yml`: download the latest rollback point and pass `--previous` (before the second release). Done in 446e1cd (closure).
- DASH-IF confirmation of the third-party licences bundled in Mermaid's browser build.
- Visual check of the Part 10 PDF cover for the designation.
