# Publication readiness

State of the permanent IOPv5 publication at `https://dashif.org/IOPv5/`, updated in Campaign 12 (branch `campaign12/publication`, from ca01af5) for the editor decisions of block D. Nothing here is deployed: no workflow was started, nothing was pushed, no setting was changed. Evidence: `docs/editor-candidate/c12/publication-report.md` and `docs/editor-candidate/c12/release-rehearsal-report.md` (Campaign 11: `docs/editor-candidate/c11/publication-report.md`).

## Campaign 12: scope of the first release (D2) and its state

| Document | Version in the first release | Form | State on 2026-12-25 |
|---|---|---|---|
| Part 1 | 5.0.0 | **PDF only**; the version page says "PDF only; no HTML edition" | D3 (Campaign 12 supplement): Annexes Y and Z, which are not in 5.0.0, are removed from the web edition and kept in the development candidate. The FR-09 rerun finds the web edition faithful (46 of 46 modal sentences, no added text), so the editor could confirm it; unless the editor decides so, Part 1 stays PDF-only. A later HTML edition needs a new version or the supplementary mechanism (D4: [prepared](supplementary-html-design.md), opt-in, off by default, not used by the first release) |
| Parts 5, 7, 8, 9, 10 | 5.0.0, 5.1.0, 5.1.0, 5.0.0, 5.0.0 | PDF and confirmed web edition | Confirmable after the historical series and titles (H-1), done in `parts.yaml`; each part editor confirms |
| Part 6 | 5.1.0 | PDF and confirmed web edition | Confirmable after H-1 and the date 2025-12-08 (H-2), both done |
| Parts 2, 3, 4, 11, 12 | — | Development candidates (`/draft/`, if DASH-IF agrees to show them) | Not part of the first release; their open technical questions do not block it (D2) |
| Part 13 | — | Informative companion | Not a specification |

Any part editor who cannot confirm in time leaves the version PDF-only; the tooling supports a release with any subset of web editions, including none (`check_approvals.py` "PDF-only release", `release_dry_run.py --pdf-only`). Rehearsed: PDF-only first release, the first release with the FR-09 verdicts (Part 1 PDF-only, Parts 5 to 10 with web editions), a maintenance release (Part 7 5.1.1) and a new part (Part 2 5.0.0), all local ([rehearsal report](../editor-candidate/c12/release-rehearsal-report.md)).

New in Campaign 12: covers and pages carry the series and title of the version they show (D1); the release job checks that the deployed site matches the newest rollback point before it builds (`check_deployed.py`, [rollback](rollback.md)); the mobile table of contents and the Part 4 sequence-diagram lifelines are fixed in the template CSS (D6).

Editor decision of 2026-12-25, recorded in [architecture](architecture.md): the permanent base address is `https://dashif.org/IOPv5/`, and each part is versioned on its own (P-01; P-02 as far as independent versioning goes).

Status words: **done, tested** (implemented, and a test or check in CI fails if it breaks); **prepared** (implemented and rehearsed locally, but it takes effect only with a release); **blocked by** (waits for the named decision; no text was invented).

## Checklist

| # | Requirement | Status | How it is met | Test or check |
|---|---|---|---|---|
| 1 | Base address `https://dashif.org/IOPv5/` everywhere | Done, tested | `site` in `parts.yaml` is the only place; canonical addresses (`/part-N/draft/` or `/part-N/<version>/`), links between parts in the PDFs, links from PDFs to versions and to the published PDFs (`/part-N/<version>/`), and the version pages derive from it. The built HTML and PDFs contain no other base of this site and no `Guidelines/iop-v5` address (searched in the campaign 11 build). `https://dashif.org/guidelines/iop-v5/` remains, as the DASH-IF website page, in the home page footer only | `tests/test_publication.py` `Versions.test_base_address`; search of the build (report) |
| 2 | Independent versioning per part | Done, tested | Each part has its own version line. Published: `5.x.y`. Development candidates: `5.x.y-draft.N`; Parts 2, 3, 4, 11 and 12 show `5.0.0-draft.N` with N from their `Revision` 0.N; an errata candidate sets `version` in `parts.yaml`. Addresses: `/IOPv5/part-N/` (latest published), `/IOPv5/part-N/<version>/` (immutable archive), `/IOPv5/part-N/draft/` (development candidate), `/IOPv5/part-N/versions/` (archive index). The catalogue (`published`, `earlier`) drives the cover, the home page, the version pages and the archive index. Earlier published PDFs keep their present addresses; the old site addresses forward with the `#clause` | `test_publication.py` `Versions`, `Archive`; `release_dry_run.py` |
| 3 | Consistent document identity | Done, tested; series name and titles settled by D1 (Campaign 12) and implemented per version in `parts.yaml`; the legal text of new editions needs the DASH-IF confirmation (B1, qualification 3; P-06, P-07) | Cover: series, part, title, identity line, version, status with its explanation, date, editors, feedback, publisher, source commit. One font stack and one set of heading, table and code sizes for HTML, print, home and version pages. Legal text only from `specs/_boilerplate/` (IPR, foreword, modal verbs; and `cover-notice.html`, the notice of the published PDFs word for word). `legal` in `parts.yaml` switches between the two variants; the default is the wording of the published PDFs | `test_publication.py` `Identity`, `Legal` |
| 4 | HTML and PDF from the same Bikeshed source | Done, tested | `make_pdf.py` prints the built HTML page itself; nothing else is read. `check_pdf.py` (run by `make_pdf.py` after each PDF, and by `build.yml`) compares title, identity line, version, status, date and the "not a DASH-IF publication" mark | `check_pdf.py`: 13 of 13 in the campaign 11 build |
| 5 | Published editions distinct from development candidates | Done, tested | Drafts, errata candidates, versions under review: "Development candidate — not a DASH-IF publication"; unconfirmed web editions: "Unconfirmed web edition — not a DASH-IF publication; the published PDF is the specification". Banner on the page, line in the cover status box, line in the foot of every PDF page, `noindex, nofollow`, status pill. A release (status Published) has none of them; its folder is `/part-N/<version>/`. The home page lists "Published specifications" and "Development candidates" separately | `test_publication.py` `Identity`; `check_pdf.py` |
| 6 | Stable clause links and version archives | Done, tested (the workflow itself has never run, see below) | `check_anchors.py` compares a candidate with the anchors of the latest published version (`publication/anchors/<folder>.txt`, 7 published parts) and lists removed anchors; each needs the old id kept or an entry in `publication/anchors/moved.yaml`, which the page follows. `assemble_site.py --previous` keeps every version folder of the deployed site byte for byte and refuses to change one. `release-site.yml` takes the site as deployed now before it assembles: the latest rollback point of an approved release (`restore_site.py --latest`, the newest list in `publication/rollback/` other than the recovery archive), downloaded from the GitHub release of that name and unpacked only if every file matches its list; it passes it as `--previous`. The first release has no such point and builds without it. Rehearsed in three successive simulated releases ([release simulation](../editor-candidate/c11/release-simulation-report.md)) | `test_publication.py` `Anchors`, `Archive`; `test_workflows.py`; `test_release_gate.py` `LatestRollbackPoint`, `TakeTheDeployedSite`, `WorkflowCarriesOverVersions`; `check_anchors.py` in `build.yml`, `release-site.yml` and `release_dry_run.py` |
| 7 | Separation from RAG and research material | Done, tested | Boundary documented in [architecture](architecture.md): the build reads only `specs/` and `publication/` (and Git). `check_independence.py` records every file opened by the build, Bikeshed included; static checks in `test_publication.py`; `assemble_site.py` stops a release whose pages show a `rag/` path. PR #130's `test_build_independence.py` is not on this branch; it complements these checks | `check_independence.py` (13 of 13 documents in campaign 11; Parts 2 and 7 in `build.yml`); `test_publication.py` `Separation` |
| 9 | Supplementary HTML of a PDF-only version (D4) | Prepared, tested; **not part of the first release** | `assemble_site.py --supplements` adds `/part-N/<version>-html.<k>/` beside the unchanged version folder, from a catalogue `html` entry; off by default, and without the option an `html` entry stops the assembly. `release-site.yml` is unchanged and does not pass the option. The first release and a PDF-only release assemble byte for byte the same with the D4 tools as with the tools before D4 ([design](supplementary-html-design.md), sections 7 and 8) | `test_publication.py` `Supplements` |
| 8 | Remaining blockers of `c10/publication-review.md` | See below | Mermaid is stored in the repository (PR-18, fixed); the generated reference list is titled "Informative References" (PR-12, title fixed; duplication remains). The others need a decision or a change of a part | — |

## Open items that block the first release

| Item | Kind | Blocked by | What is ready |
|---|---|---|---|
| IPR policy address in the legal notice (PR-15) | Legal | P-06, DASH-IF | Both variants; default: the address of each published PDF |
| Designation, postal address and "Important notice" on web editions and new versions (PR-14) | Legal | P-07, DASH-IF | Both variants; default: as in each published PDF, on web editions only. The designation was not found in the text of the Part 10 PDF and is not shown there (to be verified on the PDF itself) |
| Repository protection: environment branch rule `main` only, administrator bypass off, a second required reviewer (Campaign 12 reading: one reviewer; bypass and branch rule unreadable) | Process | Editor as administrator (D4) | [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md), sections 2 and 4; `release-site.yml` gate checks what the API shows |
| Names of the release starter, the approvers and the DASH-IF publication authority (rule settled by D4) | Process | Editor, DASH-IF | `approvals.yaml` and `check_approvals.py` |
| Which drafts may be public at `/draft/` | Process | DASH-IF (architecture decision 4) | Each draft needs its own approval; none is needed for the first release |
| Version-page hook for a later supplementary HTML edition, if wanted (option C). Not a blocker: without it the first release is unchanged and a later supplement is found through `versions/` and `/part-N/#clause` | Architecture | Editor, before the first release (its version pages are final) | [supplementary-html-design.md](supplementary-html-design.md), section 8; the mechanism itself is prepared (D4) |
| Visual approval of the final pages (D6) | Publication | Editor | Previews in the Campaign 12 package (`visual/`) |
| Licence notice of the libraries bundled in Mermaid's browser build | Legal | DASH-IF confirmation | MIT licence of Mermaid and the list in `publication/template/vendor/README.md`; all items in [legal-and-licences.md](legal-and-licences.md) |
| `release-site.yml` has never run (it runs only from `main`) | Process | Merge to `main` (approval) | `release_dry_run.py` rehearses it; `test_release_gate.py` tests its gate |
| Old layout still built in CI (PR-16, PR-17) | Publication | P-08 | Retire it after P-03 and P-04 |
| Which web editions are confirmed in the first release (status `Published`) | Process | Editors of Parts 5, 6, 7, 8, 9, 10 (Part 1 is PDF-only) | After the first release every published version has its folder on the site, with its PDF. `assemble_site.py` then refuses a web edition in that folder (architecture, "Version archives"), so a later confirmation needs a new PATCH version. Found in the release simulation; the runbook variant "confirmation only" works only before the version folder is on the site |

Resolved in the Campaign 11 closure (branch `campaign11/content`, from dc8c258): `rag/` paths in Parts 4, 12 and 13 (PR-08). The built HTML of the three parts shows no `rag/` path (`assemble_site.py` `workspace_mentions`: 0 pages), and their sources (`specs/part04-*`, `specs/part12-*`, `specs/part13-*`, comments included) contain none. The provenance of the Part 4 migration (source document, chunk ids, editorial notes, image manifest) is in `docs/reconciliation/part04/provenance.md`. Pointers of Parts 4 and 13 to internal working notes (`docs/editor-candidate/...` logs and hand-offs, the image manifest) were replaced by neutral wording; paths to reference tools and to the data files of the Part 12 catalogue and the Part 13 inventory stay, because the parts describe them. Part 6 (published) still names `rag/reports/reconcile-part06-content-protection.md` twice in its source; that is a matter for its next version or its errata.

No longer blocking the first release (D2): the clause order of Parts 4 and 12 and the numbered "Open Issues" clauses of Parts 2, 3 and 11 (PR-07, PR-09, PR-10) affect only unreleased parts.

Not blocking: PR-13 (reference keys differ between parts), PR-19 (code values may break inside a token in narrow columns), PR-11 (status of the companion, P-10).

## First release: step by step

The first release replaces the August 2026 preview at `https://dashif.org/IOPv5/` with the permanent site. Each step names who does it. Nothing happens without the approvals of steps 1 to 3.

**Approvals (before anything is merged)**

1. Series name and titles are settled (D1). The editor takes P-08 (retiring the old layout), and DASH-IF answers P-06 and P-07. If DASH-IF chooses the other variant, change `legal` in `parts.yaml`; nothing else changes.
2. The repository settings of [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md) are made (D4): environment `github-pages` with two required reviewers, "Prevent self-review", no administrator bypass, deployment from `main` only. Release starter and approvers are named.
3. The first release contains the published versions of Parts 1, 5, 6, 7, 8, 9 and 10 (D2). The part editors of Parts 5 to 10 confirm their web editions; Part 1 is released PDF-only. DASH-IF decides whether drafts are shown.

**Preparation (pull requests to `main`, after the approval to merge)**

4. The integration branch is merged into `main` through a pull request whose `build` check passed on its final head.
5. The confirmed parts get their status in `parts.yaml`. The entries of `approvals.yaml` are added with the ids of `check_approvals.py --list`, for each released document and for `specs/_boilerplate` and `publication/parts.yaml`. Merged.

**Dry run**

6. On the head of `main`, with a clean working tree:

   ```bash
   python publication/tools/fetch_published.py published
   python publication/tools/release_dry_run.py REHEARSAL --approve <folder> [...] --pdfs published --deployed https://dashif.org/IOPv5/ --releases RELEASES
   # or, with no web edition at all: --pdf-only in place of --approve
   python publication/tools/check_approvals.py      # must name the same documents
   ```

   The rehearsal builds the documents and their PDFs, checks each PDF against its page, checks the published PDFs against their checksums, assembles the site, checks every link, refuses unreleased content and workspace paths, writes `SHA256SUMS` and proves the rollback point. Reviewers open `REHEARSAL/site/` locally.

**Release**

7. The release starter starts "Release the public site" on `main` with the full commit id and `publish`. The gate checks branch, commit and environment protection.
8. The release approver (another person) reads the summary and `released.txt`, compares the `checksums` artifact with `REHEARSAL/SHA256SUMS` (same documents; the build date in the covers differs), and approves the deployment.

**Verification**

9. Compare the live site with `SHA256SUMS` (read-only GET requests; the loop is in [release checklist](release-checklist.md), step 10).
10. Open `/IOPv5/`, `/IOPv5/part-7/`, `/IOPv5/part-7/5.1.0/`, `/IOPv5/part-7/versions/`, a draft (banner and "not a DASH-IF publication" visible), an old address with a clause (`/IOPv5/part07-video.html#scope`) and an old preview address (`/IOPv5/previews/tstockhammer-rag-workflow/part07-video.html`).
11. Make the rollback point `site-<date>` from `SHA256SUMS` and the site ([rollback](rollback.md)). The release is finished when it exists: the next release builds on the newest rollback point. Write the anchor baselines of released versions with `check_anchors.py --update`.

**Rollback**

12. If the live site differs from `SHA256SUMS`, shows a document that was not approved, lacks a published version page or PDF, or loses the `#clause` of a forwarding page: start the workflow with `restore` set to the previous rollback point (for the first release: `site-2026-08-13`, the recovery archive of the August preview), with a starter and an approver. Then correct and release again. A published version is never changed in place; a correction is a new PATCH version.

**Second and later releases**

13. Nothing to change: `release-site.yml` takes the latest rollback point of an approved release, checks it against its list and passes it to `assemble_site.py` as `--previous`, so version folders are carried over and protected on the live path too (done in the campaign 11 closure). `release_dry_run.py --releases` rehearses the same step. It relies on step 11: if the rollback point of the last release is missing, `check_deployed.py` now stops the release ("missing or stale") instead of letting it build on an older point (Campaign 12).

The complete sequence, with who acts and which approval each step needs: [FIRST-RELEASE-SEQUENCE.md](FIRST-RELEASE-SEQUENCE.md).
