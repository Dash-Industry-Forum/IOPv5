# Release and archive simulation (campaign 11 closure, stream "release")

Branch `campaign11/release-archive`, from integration head dc8c258. Nothing was pushed, published or deployed; `release-site.yml` was never started on GitHub. All releases below are **simulations** on the local disk, with made-up dates (2027-02-01, 2027-03-01, 2027-04-01) and approvals marked "SIMULATION". Evidence: `_assets/iopv5/campaign11/release-simulation/` (outside the repository, with `SHA256SUMS`).

## 1. What changed in the repository

| Commit | Change |
|---|---|
| 446e1cd | `release-site.yml` takes the site as deployed now before it assembles: `restore_site.py --latest` names the latest rollback point of an approved release (the newest list in `publication/rollback/` other than the recovery archive `site-2026-08-13`); the step downloads `<name>.tar.gz` from the GitHub release `<name>`, unpacks it only if every file matches its list, and the build passes it to `assemble_site.py --previous`. First release: no such point, no `--previous`. If a point is listed but the folder was not taken, the build stops. `release_dry_run.py --releases DIR` rehearses the same step, `--name` names its rollback point and keeps the list, and it runs `check_anchors.py` as the release job does. Tests in `test_workflows.py` and `test_release_gate.py` |
| 8ceafe6 | **Defect found by the simulation:** a release (status `Published`) showed the publication date on its cover but gave the date of the last source change as `iop-date`; `check_pdf.py` refused every such PDF, so the first release of a confirmed web edition would have stopped in the release job. The date of a release is now its publication date. Test added |
| f5bcabc | **Defect found by the simulation:** the version folder of a release held two PDFs, the approved one (checksum in `parts.yaml`) and a print made by the release job (other build date and commit), and the page linked to the unapproved print. Now the folder holds the published PDF only and the page links to it. Test added |
| 6f93e3f | **Defect found by the simulation:** the web edition in a version folder linked to other parts at `../../part-N/draft/`. When a draft was withdrawn (or a part got its first release at a version folder) these links broke, and since the folder may not change, every later release was refused. Release pages now link to `/part-N/#clause`, as the PDFs do; every document keeps `/part-N/` (an unreleased draft forwards to its row on the home page); the link check follows forwarding pages for `#clause` links. Tests added |
| 70732fa and the following commit | Documentation: `PUBLICATION-READINESS.md` (item 6, open items, steps 11 and 13), `architecture.md` (version archives, stable links), `rollback.md`, `release-checklist.md` (rehearsal with `--releases`; runbook step 2 order; "confirmation only" variant), new `FIRST-RELEASE-SEQUENCE.md`, this report |

## 2. How the simulation was run

A throwaway checkout on a throwaway branch `sim/release-sim` (from 6f93e3f), removed afterwards. A folder `github-releases/` stood in for the GitHub releases. Each release did what `release-site.yml` does, with the repository's tools:

1. `check_approvals.py --released` on a real `approvals.yaml` (entries written with the ids of `check_approvals.py --list`);
2. the workflow step "Take the site as deployed now", **extracted from `release-site.yml` and run in bash**, with `gh release download` served from `github-releases/`;
3. `release_dry_run.py --releases github-releases --pdfs <published PDFs> --name site-<date>`: build, anchor check, PDFs with `check_pdf.py`, assembly with `--previous`, link and content checks, checksum list, rollback point packed and unpacked;
4. the steps after a release (`rollback.md`): list committed to `publication/rollback/`, archive placed in `github-releases/site-<date>/`, anchor baselines updated.

Rollbacks ran the workflow's own restore step ("Take the earlier site ..."), extracted and run in bash the same way.

| Release | Content | Rollback point |
|---|---|---|
| r1 (first release) | Web editions of the published Parts 1, 5, 6, 8, 9, 10 (unconfirmed, at `draft/`); Part 7 5.1.0 web edition confirmed (status `Published`, at `part-7/5.1.0/`); Part 2 as development candidate | `site-2027-02-01`, 135 files |
| r2 (one part changes) | Part 7 **5.1.1**, built from the Part 7 errata candidate: `specs/part07-video` staged from `maintenance/part07-5.1.1-candidate` (57239b1) into the throwaway checkout only, `Revision` 5.1.1; catalogue: `published` 5.1.1, 5.1.0 moved to `earlier`. Approvals renewed for Part 7 and `parts.yaml` only | `site-2027-03-01`, 139 files |
| r3a (refused) | Part 6 web edition of 5.1.0 confirmed after the first release | — |
| r3 | Part 2 development candidate 0.5 to 0.6 (`5.0.0-draft.6`); approval renewed for Part 2 only | `site-2027-04-01`, 139 files |

No maintenance branch was merged; the `sim/*` commits were deleted with the branch (their list is in the evidence folder, `runs/sim-branch-log.txt`).

## 3. Results per check and release

### 3.1 Previously published version folders are byte-identical

| Release | Version folders taken from the deployed site | Files compared (SHA-256) | Different | Notes |
|---|---|---|---|---|
| r1 | none (first release, no rollback point of an approved release; the recovery archive is not used) | — | — | workflow step: "None: this is the first release" |
| r2 | 10 (`site-2027-02-01`, verified against its list) | 22 | 0 | `part-7/5.1.0/` would have been rebuilt as a PDF page; the deployed web edition was kept |
| r3 | 11 (`site-2027-03-01`) | 26 | 0 | `part-7/5.1.0/` and `part-7/5.1.1/` kept |
| r3 against r1 | 10 | 22 | 0 | two releases later, still identical |

### 3.2 Existing document and section links still resolve

Sample taken from the earlier site: `/part-N/`, `/part-N/versions/`, every `/part-N/<version>/`, `/part-N/draft/`, 12 heading anchors of every web edition as `/part-N/<folder>/#id` and `/part-N/#id`, the old addresses `<folder>.html#id` and `previews/tstockhammer-rag-workflow/<folder>.html#id`, and the stable address of every unreleased document. Forwarding pages are followed as a browser does (`location.replace`, keeping `#id`).

| Check | r1 | r2 | r3 |
|---|---|---|---|
| Sample from the previous site, resolved in this site | 340 of r1 in r1: 0 broken | 341 of r1 in r2: 0 broken | 348 of r2 in r3: 0 broken; 341 of r1 in r3: 0 broken |
| `assemble_site.py` link check (every relative link and `#anchor`, through forwarding pages) | 0 broken | 0 broken | 0 broken |
| `check_anchors.py` (anchors of the latest published versions) | 7 parts, 588 anchors kept | 588 kept (Part 7 5.1.1 also checked as final document: 61 kept) | 588 kept |
| `check_links.py` (sources) | — | — | 50 files, no issues |

Examples (r2): `/part-7/#scope` and `/part07-video.html#scope` and `/previews/tstockhammer-rag-workflow/part07-video.html#scope` lead to `/part-7/5.1.1/#scope`; `/part-7/5.1.0/#scope` stays at 5.1.0; `/part-2/` leads to `/part-2/draft/`.

### 3.3 HTML and PDF metadata agree (`check_pdf.py`)

| Check | r1 | r2 | r3 |
|---|---|---|---|
| Every PDF made by the release against its page (`make_pdf.py`, then `check_pdf.py dist`) | 8 of 8 | 8 of 8 | 8 of 8 |
| On the assembled site, every web edition against the PDF it offers | 7 of 7, plus 1 not applicable | 8 of 8, plus 1 not applicable | 8 of 8, plus 1 not applicable |
| Approved Part 7 5.1.1 PDF (SHA-256 7d50903a…, in `parts.yaml`) in `part-7/5.1.1/`, against the released page | — | agrees; the same file is in the folder | unchanged |

"Not applicable": the confirmed web edition `part-7/5.1.0/` offers the published PDF of 2026-11-24, which was not made with the template; its checksum is checked against `parts.yaml` instead.

### 3.4 Version histories and latest-version links

| Check | r1 | r2 | r3 |
|---|---|---|---|
| `part-N/latest.js` names the newest version of the catalogue (8 parts with a version page) | 8 of 8 | 8 of 8 (`part-7`: 5.1.0 to 5.1.1) | 8 of 8 |
| `/part-N/` forwards to the latest version, or to `draft/` without one | 8 of 8 | 8 of 8 (`/part-7/` to 5.1.1) | 8 of 8 |
| `/part-N/versions/` lists every catalogue version, newest first, the first "Published", the others "Superseded" | 8 of 8 | 8 of 8 (Part 7: 5.1.1, 5.1.0, 5.0.0) | 8 of 8 (Part 2: draft row 5.0.0-draft.6) |
| Notice on older version pages, run in headless Chrome over HTTP | `part-7/5.0.0/`, `part-6/5.0.0/`: "Superseded. The latest published version is V5.1.0."; `part-7/5.1.0/`: none | `part-7/5.1.0/` and `part-7/5.0.0/`: "… is V5.1.1."; `part-7/5.1.1/`: none | as r2 |
| Old version page unchanged while its notice changed | — | `part-7/5.1.0/index.html` byte-identical to r1; only `part-7/latest.js` changed | identical to r1 |

Files outside version folders that changed: r2 added the 4 files of `part-7/5.1.1/` and changed 20 (home page, Part 7 forwarding, `latest.js` and versions page, and the `draft/` pages and PDFs of the other parts, which show the new source commit); r3 changed 16 (home, Part 2 pages and versions page, the other `draft/` pages and PDFs), added none, removed none.

### 3.5 Unapproved documents cannot be published

| Attempt | Result |
|---|---|
| r2 with the approvals of r1 (Part 7 and `parts.yaml` changed since) | refused: "specs/part07-video: changed since its approval"; "publication/parts.yaml: changed since its approval" |
| Part 2 missing from `approvals.yaml` | left out: not in `released.txt`; the assembled site has no `part-2/draft/`; the kept version folders still have no broken link |
| `publication/parts.yaml` missing from `approvals.yaml` | refused: "not approved; every release needs it" |
| Archive of the deployed site with one changed file (`part-7/5.1.0/index.html`), through the workflow step | refused, nothing unpacked: "changed: part-7/5.1.0/index.html" |
| Part 7 changed again without a new version number (same 5.1.1) | refused: "part-7/5.1.1/ is published already; changed sources need a new version number" |
| A published PDF with other bytes (Part 7 5.0.0) | refused: "Published PDFs missing or changed" |
| r3a: Part 6 web edition confirmed after the first release | refused: "part-6/5.1.0/ is published already as PDF; it cannot be replaced by a new web edition" (see section 4) |
| In every release: `released.txt` of the rehearsal against the decision of the real `approvals.yaml` | identical (r1, r2, r3) |

### 3.6 Rollback to the preceding approved state

| Restore (workflow step, `restore` input) | Files | Result |
|---|---|---|
| `site-2027-03-01` (from r3 back to r2) | 139 | every file identical to the r2 site; no other file; the run's `checksums` list equals the `SHA256SUMS` of r2 |
| `site-2027-02-01` (back to r1) | 135 | every file identical to the r1 site; no other file; `checksums` equals r1 |
| Each rehearsal's own rollback point, packed and unpacked (`release_dry_run.py`) | 135 / 139 / 139 | same files |

### 3.7 Production build independent of RAG and research material

| Check | Result |
|---|---|
| `check_independence.py` on the 8 released documents of r3 | 731 files opened, 101 in the repository, **0 outside `specs/` and `publication/`** |
| Workspace paths (`rag/...`) on released pages (`assemble_site.py`) | 0 pages, in r1, r2 and r3 |
| Note | Parts 3, 4, 11, 12, 13 were not released; Parts 4, 12, 13 still show `rag/` paths (readiness, open items) |

## 4. Findings for the editor

1. **Confirmations belong in the first release.** After it, the folder of every published version is on the site with its PDF page, and the settled rule "version folders never change" refuses a web edition in it. The runbook variant "confirmation only" therefore works only before the folder exists. A later confirmation can be published as a new PATCH version. No decision is reopened; the documents now say so (`release-checklist.md`, `PUBLICATION-READINESS.md`, `FIRST-RELEASE-SEQUENCE.md` step 6).
2. **Runbook order for a new version.** As written, the final document of step 2 was built before the catalogue named the new version, so it was a development candidate of 5.1.1 with the "not a DASH-IF publication" mark. The catalogue entry has to be in the pull request of the content; its checksum follows after approval. The approved PDF then names the commit it was built from, which is not the merged commit (`release-checklist.md` step 2, sequence steps 17 to 20).
3. **The rollback point is part of the release.** The next run builds on the newest list in `publication/rollback/`. If the rollback point of a release is never made, the next release builds on an older one and cannot protect the folders added since. The workflow cannot see this itself.
4. Every release rebuilds every released draft, so their pages and PDFs change with each release (new source commit, build date), even when the text did not change. This is expected (draft folders are not archives), but reviewers comparing `checksums` should expect it.

## 5. Proposed first-release sequence

The full sequence, numbered, with who acts and which approval each step needs, is in [`docs/publication/FIRST-RELEASE-SEQUENCE.md`](../../publication/FIRST-RELEASE-SEQUENCE.md). In short:

1. Decisions: series name and titles (P-03, P-04, P-08); legal notices (DASH-IF, P-06, P-07); release starter and two approvers; repository settings (P-11); the content of the first release, per document.
2. Part editors confirm the web editions they can confirm, **before** the first release.
3. Merge the integration branch into `main`; remove the `rag/` paths of any part to be released; set statuses and approvals.
4. Rehearse on the head of `main` with `release_dry_run.py`.
5. Release starter starts the run; a different release approver checks `checksums` against the rehearsal and approves.
6. Verify the live site; make the rollback point `site-<date>` (the release is finished only then); update the anchor baselines.
7. Roll back with the preceding rollback point if anything differs (for the first release: the recovery archive).
8. Later releases: content and catalogue entry in one pull request, final PDF, DASH-IF approval, GitHub release with the PDF, checksum, renewed approvals, then steps 4 to 6 with `--releases`.

## 6. Serving the simulated sites

Each state is kept as `site-r1/`, `site-r2/`, `site-r3/` (and the restored states under `runs/rollback-to-r1/site`, `runs/rollback-to-r2/site`) in the evidence folder. The site lies in an `IOPv5/` subfolder, so that both relative links and the absolute `/IOPv5/` links work:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory site-r2
# then open http://127.0.0.1:8000/IOPv5/
```

Pages to look at: `/IOPv5/` (landing page), `/IOPv5/part-7/versions/` (version history), `/IOPv5/part-7/5.1.1/` (published edition, r2 and r3), `/IOPv5/part-7/5.1.0/` (older version with its notice, r2), `/IOPv5/part-2/draft/` (development candidate), `/IOPv5/part-6/draft/` (unconfirmed web edition). Canonical addresses and links inside the PDFs point to `https://dashif.org/IOPv5/`, which leave the local site. `http.server` does not serve `404.html` for missing pages, as GitHub Pages does.

## 7. Gate and test results

- `gates.sh` (15 gates mirroring `build.yml`) on the head of this branch: all 15 rc=0.
- In a fresh throwaway worktree of the head (removed afterwards): `tests/test_publication.py` (40 tests), `tests/test_workflows.py`, `tests/test_release_gate.py` (21 tests, 4 skipped), `tests/test_restore.py`, `tests/test_redirects.py`, `tests/test_feature_inventory.py`; template build of all 13 documents, `check_anchors.py`, `check_independence.py`, the PDFs of all 13 documents with `check_pdf.py`, the preview site (78 pages, 0 broken links), the one-part release of `build.yml` (only `part-7/draft`), and `release_dry_run.py` for Parts 7 and 2: all passed.
- Skipped: the 4 gate tests of `test_release_gate.py` (class `Gate`) need `jq`, which is not installed on this machine (bash is, from Git for Windows); CI runs them. The new tests of the step that takes the deployed site need bash only and ran.

## 8. Not done

- `release-site.yml` has never run on GitHub (it runs only from `main`); the new step was run in bash with a stand-in for `gh`.
- The gate tests of `test_release_gate.py` skip on this machine because `jq` is not installed (nothing was installed); they run in CI.
- Making the rollback point after a release is still manual (rollback.md).
- The recovery archive `site-2026-08-13` was not restored in this simulation (its archive is kept outside the repository).
