# First release of the permanent IOPv5 site: step by step

The order of work for the first release at `https://dashif.org/IOPv5/`, and for the releases after it. It follows [PUBLICATION-READINESS.md](PUBLICATION-READINESS.md), the settled [architecture](architecture.md), the [release checklist](release-checklist.md), [safety](safety.md) and [rollback](rollback.md). It reopens no decision: the base address `https://dashif.org/IOPv5/`, versioning per part, immutable version folders and approval of each document are settled, and so are the editor decisions of Campaign 12, block D: series name and historical titles (D1), the content of the first release (D2), PDF-only publication of an unverified web edition (D3), the governance rules (D4) and the Timing Model (D5).

**Content of the first release (D2):** Part 1 5.0.0, Part 5 5.0.0, Part 6 5.1.0, Part 7 5.1.0, Part 8 5.1.0, Part 9 5.0.0, Part 10 5.0.0. Part 1 is released PDF-only (D3; since Annexes Y and Z left its web edition, the FR-09 rerun finds the web edition faithful, so the editor may still decide to confirm it before the first release); Parts 5 to 10 with their web editions once their editors confirm them. The supplementary-HTML mechanism (D4) is prepared but not used by the first release. Parts 2, 3, 4, 11 and 12 stay development candidates, Part 13 an informative companion; their open questions do not hold up the first release. Afterwards: maintenance releases (for example Part 7 5.1.1) and new parts (for example Part 2 5.0.0), each on its own, as in section F.

Every step names who acts and which approval it needs. Nothing becomes public before step 11. The steps were rehearsed on the local disk, without publishing anything, in the [release simulation](../editor-candidate/c11/release-simulation-report.md) and again, with the scope of D2, in the [Campaign 12 rehearsal](../editor-candidate/c12/release-rehearsal-report.md).

Roles: **editor** (the IOP v5 editor), **part editor** (the editor of one part), **DASH-IF** (Working Group or board, as DASH-IF decides), **release starter** and **release approver** (two different people, required reviewers of the `github-pages` environment), **reviewer** of a pull request (not its last pusher).

## A. Decisions before any merge

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 1 | Series name and titles are settled (D1, implemented in `parts.yaml`). Still open: retiring the old layout (P-08), and whether the version pages of the first release get the hook for a later supplementary HTML edition ([design](supplementary-html-design.md), option C) | Editor | Editor decision, recorded in the decision log |
| 2 | Answer the legal questions: IPR policy address (P-06), designation and notice on web editions and new versions (P-07), licence notice of the Mermaid bundle ([legal-and-licences.md](legal-and-licences.md)). If DASH-IF chooses the other variant, only `legal` in `parts.yaml` changes | DASH-IF | DASH-IF decision (B1, qualification 3) |
| 3 | Name the release starter and at least two release approvers, and the DASH-IF authority that approves publication (D4: the part editor approves content, DASH-IF publication, a different authorised person deployment). Today the environment has one reviewer: identify at least one more | DASH-IF, proposed by the editor | DASH-IF decision, recorded in the decision log |
| 4 | Make the repository settings of [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md), section 4: `github-pages` accepts `main` only, no administrator bypass, two or more required reviewers, "Prevent self-review"; recommended: tag ruleset for release tags, "Enforce HTTPS", pinned actions. Two reviewers do not mean two approvals: GitHub needs one (procedural rule P-2 of the checklist if DASH-IF wants two) | Repository administrator (the editor) | None beyond step 3; the release gate checks what the API shows |
| 5 | Content settled by D2 (above). DASH-IF still decides whether drafts are shown at `/draft/` (architecture decision 4); none is needed | DASH-IF, proposed by the editor | DASH-IF decision per document |
| 6 | Each part editor confirms, or not, that the web edition of the latest published version matches its PDF. **Confirm in the first release whatever can be confirmed:** after it, the version folder of every published version is on the site with its PDF, and a web edition can no longer be added to it; a later confirmation needs a new PATCH version (release simulation, check "confirmation after the first release") | Part editors of Parts 5, 6, 7, 8, 9, 10 (Part 1: PDF-only) | Part editor's confirmation, recorded with a link. An edition not confirmed in time is released PDF-only (D3) |

## B. Preparation on `main` (pull requests)

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 7 | Merge the integration branch into `main` through a pull request whose `build` check passed on its final head. Do not merge old branches (`safety.md`) | Editor opens; reviewer approves | Editor's approval to merge; pull request review; `build` green on the final head |
| 8 | Check that no part to be released shows a `rag/` path in its visible text (none does since Campaign 11 removed them from Parts 4, 12 and 13; `assemble_site.py` stops a release that shows one) | Part editors | Pull request review |
| 9 | Set the statuses in `parts.yaml` (`Published` for confirmed web editions, `Unconfirmed Web Edition` otherwise, `Working Draft` for drafts). Then add the entries of `approvals.yaml` with the ids from `check_approvals.py --list` on that commit, for each released document and for `specs/_boilerplate` and `publication/parts.yaml`. `check_approvals.py` must name exactly the documents of step 5 | Release manager | Pull request review; each entry names the decision of steps 2, 5 or 6 |

## C. Rehearsal

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 10 | On the head of `main`, with a clean working tree: `fetch_published.py published`, then `release_dry_run.py REHEARSAL --approve <folder> ... --pdfs published --releases RELEASES --deployed https://dashif.org/IOPv5/` (`RELEASES` empty for the first release; `--pdf-only` in place of `--approve` if no web edition is released). `--deployed` runs the check of the release job on the live site (GET requests only). It builds, checks anchors, makes and checks the PDFs, assembles the site, checks every link, refuses unreleased content and workspace paths, writes `SHA256SUMS` and proves the rollback point. Reviewers open `REHEARSAL/site/` locally (see the report for serving it under `/IOPv5/`) | Release manager; release approver reviews | None (nothing is published) |

## D. Release

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 11 | Start "Release the public site" on `main` with the full commit id and `publish`. The gate checks branch, commit, confirmation and environment protection; the build takes the site as deployed now (none for the first release), builds only the approved documents and attaches the site and `checksums` | Release starter | Steps 3, 4 and 9 complete |
| 12 | Read the run summary and `released.txt`; compare `checksums` with `REHEARSAL/SHA256SUMS` (same files; covers differ in build date and source commit only); for a later release, check that the summary names the expected rollback point; approve the deployment | Release approver (not the starter) | The approver's approval in GitHub is the deployment approval |

## E. After the release

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 13 | Compare the live site with `checksums` (read-only GET loop, release checklist step 10). Open `/IOPv5/`, `/IOPv5/part-7/`, a version folder, `/IOPv5/part-7/versions/`, a draft, `/IOPv5/part07-video.html#scope` and an old preview address | Release approver | None |
| 14 | Make the rollback point: add the `checksums` list as `publication/rollback/site-<date>.sha256` in a pull request, pack the archive with `restore_site.py --pack`, attach it to the GitHub release `site-<date>`. **The release is finished only now:** the next release builds on this rollback point, and without it cannot protect the version folders added by this release | Release manager; reviewer | Pull request review. Creating the GitHub release publishes nothing new (the content is already public) |
| 15 | Write the anchor baselines of released versions (`check_anchors.py --update`) in a pull request | Release manager | Pull request review |
| 16 | If the live site differs from `checksums`, shows an unapproved document, lacks a version page or PDF, or loses the `#clause` of a forwarding page: start the workflow with `restore` set to the preceding rollback point (for the first release: `site-2026-08-13`, the recovery archive; check first that showing the August drafts again is acceptable). Then correct and release again; a published version is never changed in place | Release starter and release approver | As steps 11 and 12 |

## F. Every later release (example: Part 7 5.1.1)

| # | Step | Who acts | Approval needed |
|---|---|---|---|
| 17 | One pull request with the corrected text **and** the catalogue entry of the new version (status `Published`, `published` 5.1.1 with its future address, the former version moved to `earlier`). Without the catalogue entry, the final document would be a development candidate of 5.1.1, marked "not a DASH-IF publication" (shown in the simulation) | Part editor | Pull request review |
| 18 | From the head of that pull request: build the final document and its PDF, `check_anchors.py` must pass; record the SHA-256 of the PDF | Part editor | None |
| 19 | Approve exactly that PDF | DASH-IF | DASH-IF approval of the version |
| 20 | Create the GitHub release `part-7/v5.1.1` with the approved PDF; add its `sha256` to the pull request of step 17; merge | Release manager; reviewer | Step 19; pull request review |
| 21 | Renew the approvals of the changed items (`specs/part07-video`, `publication/parts.yaml`; the others keep theirs); merge | Release manager | Pull request review |
| 22 | Steps 10 to 15 again, with `--releases` holding the last rollback point. The run carries every version folder of that point over byte for byte, refuses to change one, and the folder of 5.1.1 holds the approved PDF | As above | As above |

## What the simulation showed for this sequence

- Step 6 matters: in the simulation, confirming Part 6 after the first release was refused ("part-6/5.1.0/ is published already as PDF; it cannot be replaced by a new web edition").
- Step 14 matters: the next run builds on the newest rollback point of `publication/rollback/`. Since Campaign 12 a missing point stops the next release (`check_deployed.py`); before, the next release built silently on an older point (shown in the Campaign 12 rehearsal, refusal 01 and its contrast run).
- Campaign 12: a re-release of a version whose text is unchanged, with only the catalogue or template changed, keeps its folder and is no longer refused (found in the rehearsal and fixed).
- Step 17 changes the order of the runbook (release checklist, steps 1, 2 and 5): the catalogue entry must exist before the final document is built.
