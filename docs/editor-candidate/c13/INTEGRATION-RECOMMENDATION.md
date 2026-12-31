# Campaign 13 integration recommendation

Status 2026-12-31. Base: working baseline `tstockhammer-rag-workflow` at 0835a44 (PR #138 merged; head of draft PR #124).
**Nothing merged.** `infra/clean-browser` is pushed as PR #139 (owner direction 2026-12-31); `campaign13/consolidation` is local. Recommendation for the editor's decision.

## Branches

| Branch | Head | Content | Files |
|---|---|---|---|
| `campaign13/iso-verification` | f386550 | ISO report section 11 (access granted; register metadata only; nothing verified); status lines in the decision register, MPEG package and `OPEN-QUESTIONS.md` | docs only |
| `campaign13/publication-brand` | 277e007 | DASH-IF brand blue `#0165FF`, brand-blue cover panel and home-page band, accessible darker variant `#0047b8` | `publication/template/iop.css`, `publication/tools/template.py`, `publication/tools/assemble_site.py` |
| `campaign13/github-environments` | 42a0218 | Settings checklist: cause of the missing environment settings (legacy Bronze plan); G-1 to G-5 not counted as working safeguards until settled | docs only |
| `campaign13/ci-boilerplate-retry` | 6302bf1 | Bounded retry of transient errors when fetching the pinned DASH-IF boilerplate (failure of PR #124, run 51960355300); new test in `build.yml` | `tools/env/install_dashif_boilerplate.py`, `tests/test_install_boilerplate.py`, `.github/workflows/build.yml` |
| `infra/clean-browser` | 11edfd0 | `make_pdf.py` on Playwright's pinned Chromium (build 1248, Playwright 1.64.1) only, isolated profile deleted in every case; CI and release workflow install the same build; new test. Independent of the specification and branding branches | `publication/tools/make_pdf.py`, `.github/workflows/build.yml`, `release-site.yml`, `tests/test_make_pdf_browser.py`, `docs/publication/pdf-browser.md` |
| **`campaign13/consolidation`** | see `git log` | merges of the four branches (no conflicts) + ED-13 register section, ISO report 11.5 and the `c13/` documents | — |

## Gates run on `campaign13/consolidation` (Windows, local `.venv`, the commands of `build.yml`)

| Gate | Result |
|---|---|
| `build_all.py --out … --die-on warning` (old layout) | pass |
| `build_all.py --template --out … --die-on warning` | pass, 13 specifications |
| `check_anchors.py` | pass: 7 documents, 588 anchors of the latest published versions kept |
| `check_independence.py independence` | pass |
| `make_pdf.py` for every template part, then `check_pdf.py` | stopped on this branch when the browser migration was approved (the old `make_pdf.py` starts the installed Chrome); passed for all 13 parts with the migrated `make_pdf.py` on `infra/clean-browser` (0 differences); the brand PDFs of Parts 2, 5 and 7 were printed from this branch's build with it |
| `assemble_site.py` | pass: 78 pages, 0 broken links, 0 pages with workspace paths |
| Release-only build and assembly (`--only released.txt`, Part 7) | pass |
| `release_dry_run.py … --approve part07-video --approve part02-core-cmaf --no-pdf` | pass |
| `check_links.py` | pass, 46 files |
| `run_mpd_tests.py` | 336 of 336 as expected |
| `test_availability_offset`, `test_conformance_poc`, `test_feature_inventory`, `feature-inventory-review.py --check`, `test_install_boilerplate` (new), `test_mcp_server`, `test_mpd_schema`, `test_part02_inventory`, `test_publication`, `test_redirects`, `test_release_gate` (4 skipped as in CI), `test_requirements_inventory`, `test_restore`, `test_workflows`, `part12_catalogue.py check`, `requirements_inventory.py all check` | all pass |

## Published baselines preserved

- No file under `specs/`, and neither `publication/parts.yaml`, `approvals.yaml` nor `publication/anchors/`, differs from 0835a44.
- The colour change affects only the template stylesheet and the generated home, version and archive pages. Version folders
  already on the site are copied unchanged by `assemble_site.py --previous` (immutability), so a deployed published version
  keeps its present look; the new colours apply to new releases and to the home page.
- No release gate was changed: `release-site.yml` is untouched; `build.yml` gains one test step; the boilerplate is still
  verified by SHA-256 from a pinned commit.

## Integration order (recommended, checked 2026-12-31)

| Step | Pull request | State | Check |
|---|---|---|---|
| 1 | **PR #139** `infra/clean-browser` → `tstockhammer-rag-workflow` | open; CI `build` passed on Linux (run 52942326103) | merges into 0835a44 without conflict |
| 2 | `campaign13/consolidation` → `tstockhammer-rag-workflow`, opened **after #139 is merged** | local, ready | `git merge-tree` of 0835a44 + #139 + consolidation: no conflict (`build.yml` merges automatically: the boilerplate test and the Chromium install step are both kept). On that combined tree, all non-build gates pass locally: 19 test and check commands, including `test_make_pdf_browser`, `test_install_boilerplate`, `test_release_gate`, `test_workflows`, `test_restore`, and `run_mpd_tests` 336/336. The builds, PDFs and release rehearsal of the combined tree run in the PR's CI (no local builds while the disk-space warning is active) |
| 3 | Draft PR #124 (working branch → `main`) | stays a draft; its `build` check re-runs on the new head after steps 1 and 2 | first-release sequence, not Campaign 13 |

The consolidation branch needs no rebase. Its base is still the head of the working branch, and PR #139 adds no commit that conflicts with it.

## Recommendation

1. Open one pull request **`campaign13/consolidation` → `tstockhammer-rag-workflow`** (the head branch of draft PR #124), after
   the editor's visual approval of the brand previews. It brings the CI fix into PR #124, whose `build` check then re-runs on
   the new head.
2. Merge order if the editor prefers separate PRs: `ci-boilerplate-retry` first (unblocks CI), then `publication-brand`
   (visual approval), then the two documentation branches. They do not conflict.
3. `infra/clean-browser` as its **own** pull request into the working branch, before the consolidation PR: now PR #139, verified on Linux. It touches `build.yml`, as
   `ci-boilerplate-retry` does; the two edits are in different places of the file and merge without conflict.
4. Do not merge into `main` from Campaign 13; `main` is reached only through PR #124 under the first-release sequence.
5. After the merge: remove the worktree used for the ISO branch (`IOPv5-verify`, now on `campaign13/iso-verification`) once its
   branch is merged, per the development-environment policy; branches stay.

## Not in this integration

- Any ISO-dependent change: none is verified (worksheet pending).
- Any change of GitHub settings or plan (owner decision C2).
- The Part 1 and Part 7 maintenance lines and the Part 10 technical correction (their own branches and draft PRs).
