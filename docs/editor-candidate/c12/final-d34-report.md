# Campaign 12 final decisions, stream d34: D3 (Part 1 Annexes Y and Z) and D4 (supplementary HTML)

Editor decisions D3 and D4 of the Campaign 12 supplement to ED-12 (2026-12-26), verbatim in the coordinator's instruction file. Nothing was pushed, merged into another branch outside this stream, published or deployed. No published baseline was changed: the published PDFs, their checksums and the version catalogue entries are unchanged. The live site was not touched.

## 1. Branches and commits

| Branch | Base | Commits | Head before this report |
|---|---|---|---|
| `campaign12/final-d34` (working-branch follow-up) | 04fab03 | 47cd617 D4 tooling and tests; f421544 D3 sources, cross-references, regenerated records; e9f2251 documents | e9f2251 (this report is the next commit) |
| `maintenance/part01-5.0.1-candidate` (PR #132) | d27ed56 | ccc8bec candidate 5.0.1-draft.3 | ccc8bec |
| `campaign12/part01-next` | baef0f6 | a848f51 merge of final-d34 (e9f2251); 9f52c69 candidate 5.1.0-draft.3 | 9f52c69 |

Requirement IDs added, retired or changed: none. Part 12 checks whose class changed: none (the Part 12 sync/generate cycle left the catalogue, ledger, crosswalk and editions unchanged). V rows added: none; D3 and D4 rest on no ISO/IEC text, so V-60 to V-64 are not used.

## 2. D3: what was removed or moved

**Working branch (web edition of the published Part 1 5.0.0).**

- Removed: `specs/part01-overview/03-maintenance.inc.md` (Annex Y, DASH-IF Registries, Y.1 to Y.4.3; Annex Z, Document Status, Z.1 to Z.5.5) and its include; the bibliography entries DASHIF-IDENTIFIERS and DASHIF-CODECS, cited only by Annex Y.
- Part 1 Document Status and Contributing lines (old layout only): no longer point to an Annex Z of this edition.
- `publication/anchors/part01-overview.txt` regenerated with `check_anchors.py --update` from the web edition: the 22 counted anchors of Annexes Y and Z were never anchors of 5.0.0; 68 remain. `check_anchors.py` on the full template build: 566 anchors of the 7 published parts, all kept. No `moved.yaml` entry: there is no 5.0.0 clause to forward to.
- `docs/reconciliation/part01/additions.csv` regenerated with `compare_published.py`: 0 rows (was 6, all sentences of Annexes Y and Z).

**#132 (5.0.1 candidate).** The same removal; Revision 5.0.1-draft.3; Document Status and Contributing lines; change-history row in Annex X; source and catalogue comments; D3 section in `docs/editor-candidate/c10/errata-part01-changes.md`. The 19 editorial rows are unchanged. `compare_published.py` against the PDF: 41 of 41 clauses with the published numbers; 46 modal sentences, 44 identical, 2 changed by the approved errata rows; no sentence that the published version lacks; no "Annex Y", "Annex Z", "Registries" or "Document Status" in the PDF text or the HTML. The branch stays Part 1 only: the other parts' old-layout lines are corrected on the working branch.

Candidate files rebuilt from ccc8bec into `_assets/iopv5/campaign12/fidelity/candidates/`: `part01-overview-5.0.1-draft.3.html` (SHA-256 4adfd539…) and `.pdf` (c91e7926…, 20 pages, all with the draft mark, cover "DASH-IF IOP-1 V5.0.1-draft.3 (2026-12-26)", Working Draft). The draft.2 files are kept as history. The FR-09 rerun outputs are in `fidelity/fr09/rerun-d3-part01/`. `fidelity/SHA256SUMS` regenerated: 60 files, all OK; the only change against the previous list is the 8 added files.

**part01-next (next technical edition, 5.1.0-draft.3).** All material of Annexes Y and Z stays, including the updated Annex Z.3 publication architecture (Z.3.1 to Z.3.9 of 5.1.0-draft.2). The merge of final-d34 kept this branch's Part 1 sources and catalogue entry (conflicts in `03-maintenance.inc.md`, `part01-overview.bs` and `parts.yaml` resolved in favour of this branch; after the merge, `specs/part01-overview` and `parts.yaml` are identical to baef0f6). Then: Annex Z.3.2 has the D4 sentence (confirmed HTML representation of a PDF-only version at `part-N/<version>-html.<k>/`, no new version, no change to published files); the source comment says that Y and Z are kept only here; version 5.1.0-draft.3 (catalogue, Document Status line, change-history row); Part 13 tables regenerated for this branch, where the generator finds the Annex Y anchors of the candidate again.

## 3. D3: cross-references checked and fixed

Searched: every `part01-overview.html#<anchor>` and `P1#<anchor>` with an anchor of Annex Y or Z, and every "Annex Y", "Annex Z" and "Annexes Y and Z", in `specs/`, `publication/`, `tests/`, `tools/`, `mcp-server/`, `README.md` and `docs/` (living documents).

| Where | Before | Now |
|---|---|---|
| `.bs` of Parts 2 to 13, Document Status line (old layout only; not in the template build) | "See Part 1, Annex Z: Document Status", link to the address of the published Part 1 | "Versioning and workflow: see Annex Z (Document Status) of the next technical edition of Part 1, a development candidate; Annex Z is not part of the published Part 1 version 5.0.0" |
| `.bs` of Parts 2 to 13, Contributing line | "Part 1, Z.5", link to the published Part 1 | Issues and pull requests in the repository; Annex Z.5 of the development candidate, not part of 5.0.0 |
| Part 11, 11-additional-technologies.inc.md (identifier registry) | `#identifier-registry-general` (Annex Y.2.1) | `#dash-if-identifiers`, published clause 7 |
| Part 13 (generated), 19 links | `P1#identifier-types-23009` (9), `#identifier-registry-general` (8), `#codec-registry-general`, `#registries-overview` | Records `mpd-profiles` and `mpd-descriptors` refer to `P1#dash-if-identifiers`; the home of `mime-codecs` moves to `P7#content-requirements` (the constraints are in the media parts); three "stale" findings record it; the automatically found Annex Y anchors are gone. Part 13 revision 0.6 with a change-history row |
| `publication/parts.yaml`, Part 1 summary | "registries" | "DASH-IF identifiers" (clause 7 of 5.0.0) |
| `README.md` | "See Part 1, Annex Y", "Part 1, Annex Z.5" | Published clause 7; Annexes Y and Z.5 of the development candidate, not part of 5.0.0 |
| `docs/publication/` (architecture, readiness, first-release sequence, reconciliation matrix, supplementary-HTML design), `docs/reconciliation/part01/` (README, differences rows 13 and 14), `c12/historical-web-edition-fidelity.md` | Annexes Y and Z presented as in the web edition of 5.0.0 | D3 recorded; the annexes belong to the development candidate |

Left as they are, as records: `tools/archive/update_bs_metadata.py` (archived tool), `rag/reports/` (derived), the Campaign 10 to 12 stream reports and `docs/reconciliation/part01/proposals.md` (describe the earlier draft). The full template site (`assemble_site.py`, preview of all 13 documents) has 0 broken links and 0 missing anchors, so no page links to a removed anchor.

Effect on Parts 5 to 10: their template web editions are identical to those of 04fab03 apart from the `revision` meta and the "last changed" date, which moves to 2026-12-26 because their `.bs` files changed (old-layout lines only). No approval exists yet, so no approval id is invalidated.

## 4. D3: Part 1 FR-09 fidelity result

Rerun with `tools/reconciliation/compare_published.py` (system Python with PyMuPDF) and `fidelity/fr09/scripts/worddiff.py` on the template build of f421544, against `DASH-IF-IOP-Part1-v5.0.0.pdf` (checksum as in `parts.yaml`):

- clauses 41 of 41, same numbers; modal sentences 46 of 46 identical; `additions.csv` 0 rows; no clause that the PDF lacks (heading list checked: front matter, clauses 1 to 7, Annex A, Annex X, generated index and reference lists);
- word diff: the same 6 places as the Campaign 12 FR-09 run, all presentation-only (IPR disclaimer sub-heading, figure labels of 5.1 and 5.3, captions of 5.2 and Annex X, typed table number of Annex A);
- no drafting words in the visible text (only the published "issue tracker" sentences and the template feedback row);
- cover: series "DASH-IF Interoperability Points;", identity "DASH-IF IOP-1 V5.0.0 (2022-06)", designation "TECHNICAL SPECIFICATION" (H-1 done); PDF of the page 20 pages, `check_pdf.py` OK.

**Result: the HTML of Part 1 now matches the published PDF; its editor can confirm it.** As D3 allows, the first release stays PDF-only for Part 1 unless the editor decides otherwise; confirming it before the first release is now a possibility (after the first release, a confirmation needs a new PATCH version or the D4 mechanism).

## 5. D4: the supplementary-HTML mechanism

**What it does.** Option C of `docs/publication/supplementary-html-design.md`, implemented opt-in and off by default:

- Catalogue: `html: {k, date, reference}` in a version entry of `parts.yaml` lists the confirmed HTML representation k of that version (`template.html_entry`, `template.supplement_folders`).
- `template.kind()` gives `supplement` for a Published part whose latest published version has an `html` entry; folder `part-N/<version>-html.<k>/` (outside `SEMVER`). Its cover keeps the identity, series and title of the PDF and says that the published PDF (with its SHA-256) is the specification; no "not a DASH-IF publication" mark.
- `assemble_site.py --supplements` writes the page with `supplement.json` and no PDF of its own (link to `../<version>/<file>.pdf`); the version folder stays the PDF-only folder, byte for byte with `--previous`; `versions/` names the representation, `latest.js` carries `window.IOP_HTML`, `/part-N/#clause` forwards to it.
- Protection: a supplement needs its version folder on the deployed site (so a first release cannot carry one); deployed supplement folders are copied unchanged, other sources for the same k are refused, a dropped catalogue entry is refused; a correction is the next k. `check_deployed.py` probes the supplement folders. Without `--supplements`, an `html` entry stops the assembly.
- `release-site.yml` and `release_dry_run.py` are not changed and do not pass `--supplements`. Enabling the mechanism in the release path, a PDF check for the supplement kind and the version-page hook are left for a separately reviewed change (design, section 8).

**Proof that the first release is not affected.**

1. `tests/test_publication.py`, class `Supplements` (11 tests, in `build.yml`; 61 of 61 tests pass): no catalogue entry and no part of kind supplement; with the option on and off, the first release, a PDF-only release and a preview give byte-identical sites, with and without `--previous`; the deployed site is only read and every version folder is byte for byte the same when a supplement is added; the refusals above; the corrected representation; the cover; `check_deployed.py`. A mutation check (copy of deployed supplements and the first-release refusal disabled) made 2 tests fail.
2. At commit f421544, on one day, the D4 tools against the tools of 04fab03 (`template.py`, `assemble_site.py`, `check_deployed.py` swapped in the working tree, then restored): the first release (Part 1 PDF-only, Parts 5 to 10 with web editions, the published PDFs, `--only`) gives 99 files and a PDF-only release 77 files; `diff -r` finds no difference in either site, nor in the template builds.

## 6. Gates

| Branch, commit | Result |
|---|---|
| final-d34, e9f2251 | gates.sh 15 of 15 rc=0; the other `build.yml` steps also pass: `test_publication.py` (61 tests), `check_anchors.py` (566 kept), `check_independence.py`, `test_feature_inventory.py`, `assemble_site.py` preview (78 pages, 0 broken links), `test_redirects.py`, `release_dry_run.py` (2 documents, rollback point verified); `make_pdf.py` and `check_pdf.py` for Parts 1, 11 and 13 OK (all 13 PDFs not made). Baseline at 04fab03: 15 of 15 |
| #132, ccc8bec | The 11 gates that exist on this base pass (workflows, release gate, restore, links, inventory check and tests, build, template build, MPD tests, schema, MCP). `test_conformance_poc.py`, the Part 2 inventory, Part 12 and Part 13 checks do not exist on this base (87e50e9); the same at d27ed56 before the change |
| part01-next, 9f52c69 | gates.sh 15 of 15 rc=0; the same seven other `build.yml` steps pass (`check_anchors.py` 566 kept; preview site 78 pages, 0 broken links, so the Annex Y and Z anchors of the candidate resolve); the built candidate has Annexes Y and Z and the Z.3.2 sentence |

The disk had 28.7 GiB free at the start (safeguard 20 GiB); `Desktop\DISK-SPACE-WARNING.txt` exists (written 2026-12-25 at 32.5 GiB free). No worktree was created and no Docker image built; builds went to the scratchpad.

## 7. Open items

1. Editor: confirm, or not, the Part 1 5.0.0 web edition for the first release (FR-09 now finds it faithful); by default it stays PDF-only.
2. Editor, before the first release: whether the PDF-only version pages get the hook that announces a later supplement (it changes their bytes; not done).
3. Separately reviewed change, after the first release: pass `--supplements` in `release-site.yml` and `release_dry_run.py`, name the supplement in the release summary, add the `supplement` kind to `make_pdf.py`/`check_pdf.py`.
4. Coordinator: the editor decision register, checkpoint, RESUME-HERE.md, maintenance PR status (#132 at ccc8bec, 5.0.1-draft.3) and owner action list are not updated by this stream. Push of #132 is the coordinator's.
5. Integration with d12 and d5: Part 11 (one link) and Part 13 (revision 0.6, regenerated) are also touched by other streams; regenerate Part 13 and rerun the Part 12 cycle after the merges. Part 11's revision was not bumped here (d12 bumps it).
6. #132 still has the old-layout lines of the other parts that name "Part 1, Annex Z"; the working branch corrects them.

## Coordinator correction (merge into campaign12/final-decisions)

The regenerated anchor baseline was undone. `publication/anchors/part01-overview.txt` is back at its 04fab03 state.

All 22 removed ids are on the public preview page of Part 1 on the live site (`https://dashif.org/IOPv5/previews/tstockhammer-rag-workflow/part01-overview.html`, checked 2026-12-26). Links to them can therefore exist, and `moved.yaml` says never to drop such an entry. They are recorded instead as moves in `publication/anchors/moved.yaml`:
- the registry ids lead to `dash-if-identifiers` (published clause 7);
- the Document Status, workflow and contributing ids lead to `change-history`.

This is the same treatment as Part 7 FR-05. #132 received the same entries.

