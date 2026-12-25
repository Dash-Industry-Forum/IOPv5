# Putting back an earlier site

The procedure for the case that a release has to be undone, or the first release of the new site fails. Tested on 2026-12-21 without deploying anything.

## Two kinds of rollback point

| | Recovery archive `site-2026-08-13` | Rollback point of an approved release `site-<date>` |
|---|---|---|
| What it is | A copy of the live site, taken on 2026-12-21, of the deployment of 2026-08-13 | The site that a run of `release-site.yml` deployed |
| Content | The drafts of August as they were then, including the preview of Part 13. Nobody approved them under the present rules | Only documents approved in `publication/approvals.yaml` with the id of their content |
| Use | Last resort, if the first release of the new site fails and no approved release exists | The normal way back: put back the previous approved release |
| Check before use | Whether showing the August drafts again is still acceptable | Nothing more: its content was approved |

After the first approved release, the recovery archive is no longer the normal rollback point. Keep it, but use it only if no approved release can be put back.

## Making a rollback point after a release

For every approved release, after the deployment:

1. Download the `checksums` artifact of the run. Its lines name the files as `./path`; the checker accepts that.
2. In a pull request, add it as `publication/rollback/site-<date>.sha256`, where `<date>` is the date of the deployment. The reviewer of the pull request compares it with the live site.
3. Make the archive from the live site or from the run's Pages artifact, with the names of the list:
   `python publication/tools/restore_site.py --pack FOLDER site-<date> site-<date>.tar.gz`.
4. Create a GitHub release with the tag `site-<date>` and attach the archive. The content is already public, so this publishes nothing new.

The steps are manual. Making them part of the release workflow is planned; until then, a release is not finished before its rollback point exists.

The next release builds on it. Before it assembles the site, `release-site.yml` takes the newest list in `publication/rollback/` other than the recovery archive (`restore_site.py --latest`), downloads `<name>.tar.gz` from the GitHub release `<name>`, unpacks it only if it holds exactly the listed files with their checksums, and passes it to `assemble_site.py --previous`: every version folder of it is carried over byte for byte, and the release stops if it would change one. So the list of step 2 must be on `main`, and the archive of step 4 attached, before the next release starts; otherwise that release builds on an older rollback point and cannot protect the version folders added since. A missing archive or a file that does not match stops the release. The first release has no rollback point of an approved release and builds without it.

## What is kept

| Item | Where |
|---|---|
| List of the 42 files of `https://dashif.org/IOPv5/` with their SHA-256 checksums, taken on 2026-12-21 | `publication/rollback/site-2026-08-13.sha256` |
| Archive of these files, `site-2026-08-13.tar.gz` | Kept by the project owner, outside the repository |

The list covers every file that can be reached from the home page. GitHub no longer has the deployment of August itself: its files have expired. Files that no page links to cannot be recovered and are not needed.

The archive is not in the repository. Putting it back shows the drafts of August again, as they were then. Check before a restore whether that is still acceptable.

## Steps to put back the recovery archive

For a rollback point of a release, use its name in place of `site-2026-08-13`; steps 1 and 2 are already done.

Two people: one starts the run, the other approves the deployment, as for a release.

1. Make the archive from the saved copy, with exactly the names of the list:
   `python publication/tools/restore_site.py --pack FOLDER site-2026-08-13 site-2026-08-13.tar.gz`.
   The site has two folders whose names differ only in case, `Images/` and `images/`. A copy on Windows merges them; packing by the list keeps them apart.
2. Create a GitHub release with the tag `site-2026-08-13` and attach the archive. This makes the archive public.
3. Start "Release the public site" on `main`: commit = the head of `main`, confirm = `publish`, restore = `site-2026-08-13`.
4. The run builds nothing. It downloads the archive and stops unless it holds exactly the 42 listed files with their checksums.
5. The reviewer downloads the `checksums` artifact, checks it, and approves the deployment.
6. Afterwards, compare the live site with the list.

## Tests

- `tests/test_restore.py` (in every CI run): an exact copy passes; a changed file, an extra file, a missing file, folders merged as on Windows, a link and a name outside the site are refused.
- `tests/test_restore.py` also accepts a list in the format of the `checksums` artifact (`./path`).
- `tests/test_release_gate.py`: the gate accepts only names of the form `site-YYYY-MM-DD`. It also runs the step that takes the site as deployed now, with a made-up repository and releases: the first release takes nothing (not the recovery archive), the newest rollback point is taken and checked, and a changed, missing or extra file or a missing archive stops the release.
- Release simulation of the campaign 11 closure (`docs/editor-candidate/c11/release-simulation-report.md`): three successive releases and rollbacks to each earlier one, restored byte for byte by the workflow's own restore step.
- `publication/tools/release_dry_run.py` (in every CI run, for Parts 7 and 2): makes the checksum list of a rehearsed release in the format of the `checksums` artifact, makes a rollback point from it with `restore_site.py --pack`, unpacks it again with the same checks as the workflow and compares every file. This rehearses "Making a rollback point after a release" without deploying. Passed locally on 2026-12-25 (Parts 2 and 7 with the published PDFs: 93 files).
- On 2026-12-21, in a Linux container: the archive was unpacked as the workflow does it and served under `/IOPv5/`; all 42 addresses gave files identical to the list. A changed file, a renamed folder and a name outside the site were refused, and nothing was unpacked.

Not tested: the run on GitHub, because the workflow can run only from `main`.
