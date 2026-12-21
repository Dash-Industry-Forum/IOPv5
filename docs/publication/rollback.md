# Putting back the site of 2026-08-13

The procedure for the case that a release has to be undone, or the first release of the new site fails. Tested on 2026-12-21 without deploying anything.

## What is kept

| Item | Where |
|---|---|
| List of the 42 files of `https://dashif.org/IOPv5/` with their SHA-256 checksums, taken on 2026-12-21 | `publication/rollback/site-2026-08-13.sha256` |
| Archive of these files, `site-2026-08-13.tar.gz` | Kept by the project owner, outside the repository |

The list covers every file that can be reached from the home page. GitHub no longer has the deployment of August itself: its files have expired. Files that no page links to cannot be recovered and are not needed.

The archive is not in the repository. Putting it back shows the drafts of August again, as they were then. Check before a restore whether that is still acceptable.

## Steps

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
- `tests/test_release_gate.py`: the gate accepts only names of the form `site-YYYY-MM-DD`.
- On 2026-12-21, in a Linux container: the archive was unpacked as the workflow does it and served under `/IOPv5/`; all 42 addresses gave files identical to the list. A changed file, a renamed folder and a name outside the site were refused, and nothing was unpacked.

Not tested: the run on GitHub, because the workflow can run only from `main`.
