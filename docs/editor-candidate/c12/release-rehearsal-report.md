# Campaign 12: first-release rehearsal (WP5, D2, D3)

Rehearsed on 2026-12-25, on the local disk only. **Nothing was pushed, deployed or published; no workflow ran on GitHub; no setting was changed.** The releases were made with `publication/tools/release_dry_run.py`, which builds, assembles and checks a release exactly as the release job of `release-site.yml` does; the rollbacks with the workflow's own restore step, run in a shell with a stand-in for `gh`. Simulated catalogue changes (statuses, Part 7 5.1.1, Part 2 5.0.0, rollback lists) were committed on local simulation branches only (`sim/c12-rehearsal`, `sim/c12-r1c`, kept as a Git bundle in the evidence) and are **not decisions**. The evidence (logs, sites, archives, comparison tools, `SHA256SUMS`) is in the Campaign 12 package, folder `release-rehearsal/`.

Publication code: `campaign12/publication` (deployed-site check 1836b25, PDF-only 97ed7a6, D1 series and titles 9f1fe89 / 31bb063, rehearsal fixes 24f446e).

## 1. Starting point (r0)

The live site, as deployed on 2026-08-13, was taken from the recovery archive `site-2026-08-13` (checksum verified, 42 files) and used as "the deployed site". `check_deployed.py` against the real live site (GET requests only) gives the same verdict: no manifest, home page equal to the recovery list, no version folder, so "the site before the first release".

## 2. Releases

| Run | Release | Result |
|---|---|---|
| r1 | **First release, PDF-only** (`--pdf-only`): the seven published versions of D2 with their PDFs, no web edition, no draft | Passed: 0 documents, 59 pages, 77 files, 0 broken links; rollback point `site-2027-02-01` restores the same files. Every archive page says "PDF only; no HTML edition" |
| r1w | First release with the web edition of Part 7 5.1.0 | Passed: 79 files; `part-7/5.1.0/` holds HTML, PDF and `release.json`; no "not a DASH-IF publication" mark. Simulation commit reverted |
| r1c | **First release with the FR-09 verdicts**: Parts 5, 6, 7, 8, 9, 10 with web editions (status Published, simulated), Part 1 PDF-only | Passed: 6 documents, 498 anchors kept, 59 pages, 99 files, 0 broken links. Part 1 "PDF only; no HTML edition", the others "PDF and HTML". Covers: "DASH-IF Interoperability Points;", Part 5 "Ad Insertion in DASH", Part 6 "Content Protection" dated 2025-12-08, no designation for Parts 8 and 10 |
| r2 | **Maintenance release Part 7 5.1.1** (sources of the Part 7 errata candidate, simulation only; catalogue entry with the new series) on top of r1 | Final document built first (22-page PDF, 61 anchors kept, checked with `check_pdf.py`), then the release: 1 document, 60 pages, 81 files; rollback point `site-2027-03-01`. Compared with r1: all 10 version folders (20 files) identical; 4 files added, 6 changed (home, latest pages, archive) |
| r3 | **New part: Part 2 5.0.0** on top of r2 (Part 7 5.1.1 re-approved with it) | Passed after a fix (section 4): 2 documents, 62 pages, 108 files; "part-7/5.1.1/ kept as it is on the site"; rollback point `site-2027-04-01`. Compared with r2: 11 version folders (24 files) identical; with r1: 10 folders (20 files) identical |

The rollback point of each release was added to the simulated `publication/rollback/` and its archive placed as a stand-in GitHub release before the next run (`--releases`, `--deployed`), as the runbook requires.

## 3. Refusals (all exit with an error; nothing was published or unpacked)

| # | Case | Message (abridged) |
|---|---|---|
| 01 | Rollback point of the last release not added | "matches no list … missing or stale" |
| 01-contrast | Same case without the deployed-site check (the behaviour before Campaign 12) | Passed silently as if it were the first release: the defect WP5 closes |
| 02 | Web edition of Part 6 into a folder released PDF-only | "published already as PDF" |
| 03 | Changed sources, same version | "changed sources need a new version number" |
| 04 | Changed published PDF | "Published PDFs missing or changed" |
| 05 | Version dropped from the catalogue | "no longer lists version 5.0.0" |
| 06 | Deployed site rolled back to an older point | "the site was rolled back … Put back site-… first, or retire it" |
| 07 | A deployed file changed | "differs on the deployed site: part-7/5.1.0/index.html" |
| 08 | Rollback archive changed | "changed: part-7/5.1.0/index.html", nothing unpacked |
| 09 | Rollback archive missing | Traceback before the fix, now a clean refusal (section 4) |
| 10 | Invalid rollback names (`../x`), unknown list, wrong archive | All refused |
| 11 | Unauthorised publication | Part 7 changed after its approval: "changed since its approval"; `parts.yaml` not approved: "every release needs it"; `tests/test_workflows.py` refuses a push trigger, a missing environment and `deploy-pages` in `build.yml`. (The first section of this log, headed "### 1", only writes the valid approvals and passes the check; the refusals follow it.) |
| 12 | Version folder on the deployed site that is not in the rollback point | Refused |

## 4. Findings, fixed on `campaign12/publication` (24f446e)

1. **Re-release of an unchanged version was refused.** In r3, Part 7 5.1.1 was approved again because `parts.yaml` had changed; `assemble_site.keep_versions` compared the whole `release.json` and refused. It now compares only the text of the part (`specs/` entries); the folder is kept unchanged. Test extended (`Archive.test_release_goes_to_its_version_folder`). Log of the refusal before the fix kept.
2. **Missing rollback archive gave a traceback** in `restore_site.py`; now a clean refusal message.

## 5. Rollback tests

| Test | Result |
|---|---|
| Restore `site-2027-03-01` after r3 | Site equal to r2, 0 differences, 81 files; the manifest equals the list |
| Restore `site-2027-02-01` | Site equal to r1, 77 files |
| Release after the rollback to r2 | Refused: "the site was rolled back" |
| Put back `site-2027-04-01` (newest) | 108 files; `check_deployed.py` passes again ("every file checked") |

The checksum lists of the restored sites equal those of the releases as sets (the Windows `sha256sum` writes a binary marker, so they differ byte-wise only in that marker).

## 6. What was not rehearsed

The run on GitHub (it needs `release-site.yml` on `main`), the reading of the environment rules by the workflow token, the deployment approval, and the CI-made PDFs on Ubuntu (fonts). These are covered by the runbook steps 11 to 13 of [FIRST-RELEASE-SEQUENCE.md](../../publication/FIRST-RELEASE-SEQUENCE.md).
