# Release checklist and runbook

What has to be true before `release-site.yml` deploys the public site, and what follows. Nothing here is done by the workflow alone; each item names who does it. See [safety](safety.md) for the settings and [rollback](rollback.md) for the way back.

## Roles

| Role | Does | Must not |
|---|---|---|
| Release starter | Starts "Release the public site" on `main`, with the commit and `publish` | Approve the same deployment |
| Release approver | A required reviewer of the environment `github-pages`. Checks the run's summary and `checksums` artifact, then approves | Be the person who started the run |
| Editor of a part | Confirms that the web edition of a published version matches its PDF | |
| Owner of the shared items | Approves `specs/_boilerplate` (legal text) and `publication/parts.yaml` (versions and statuses) | |

Starter and approver are two different people; GitHub enforces this with "Prevent self-review". With one reviewer only, that reviewer can never start a release, and nobody else can approve one.

## Once, before the first release

The exact settings, as read on 2026-12-25, and the steps: [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md). Legal and licence confirmations: [legal-and-licences.md](legal-and-licences.md).

1. Environment `github-pages`, on the settings page (the organisation hides it from the API):
   - deployment branches: selected, `main` only;
   - "Allow administrators to bypass configured protection rules": off;
   - at least two required reviewers.
2. Agree on the release starter and approvers, and record them in the decision log.
3. The working branch is merged into `main` through a pull request, with the approval of someone other than the last pusher and a passing `build` check.

## For every release

1. **Selection.** Decide which documents the release contains. A document need not wait for the others: each published part, and each working draft that DASH-IF agrees to show, is released on its own.
2. **Approvals.** For each selected document, add an entry to `publication/approvals.yaml` with the id from `python publication/tools/check_approvals.py --list`, the approver, the date and a link to the decision. The shared items `specs/_boilerplate` and `publication/parts.yaml` need entries too.
3. **Check.** `python publication/tools/check_approvals.py` shows what the release contains. A published part without approval keeps only its PDF pages; a draft without approval is not shown.
4. **Merge** the approvals into `main` through a pull request.
5. **Run.** The starter starts the workflow on the head of `main`. The gate stops if the environment settings are wrong or an approval is stale; the build stops if the deployed site does not match the newest rollback point (`check_deployed.py`, see [rollback](rollback.md)). With no approved document the release is PDF-only (the summary says so): each published version gets its folder with its PDF only, and its version page says "PDF only; no HTML edition".
6. **Approve.** The approver reads the summary, downloads `checksums`, and approves the deployment.
7. **Compare** the live site with `checksums`.
8. **Rollback point.** Make `site-<date>` as described in [rollback](rollback.md). The release is finished when this exists.

## Rehearsal (dry run)

Run before step 4 of every release, on the commit that will be released, with a clean working tree. It builds, assembles and checks the release on the local disk exactly as the release job does, makes the checksum list and a rollback point, and unpacks that again. It publishes nothing and does not read or change `publication/approvals.yaml`: the documents named with `--approve` are treated as approved with their present content.

```bash
python publication/tools/fetch_published.py published          # or a local copy of the published PDFs
python publication/tools/release_dry_run.py REHEARSAL --approve part07-video --approve part02-core-cmaf --pdfs published
```

From the second release on, add `--releases DIR`, where DIR holds the archive of the last rollback point as `DIR/site-<date>/site-<date>.tar.gz` (downloaded from its GitHub release). The rehearsal then does what the release job does: it takes the latest rollback point of `publication/rollback/`, unpacks it only if every file matches its list, and carries every version folder over unchanged; it stops if the release would change one (architecture, "Version archives"). `--previous SITE` takes an unpacked site directly instead. `--name site-<date>` names the rollback point that the rehearsal makes, and keeps its list next to the archive.

It fails if a document other than the approved ones has a web edition on the site, if a version folder of the previous site would change, if a PDF does not show the version, status and date of its page (`check_pdf.py`), if the home page shows data of an unreleased draft, if a link is broken, if a page shows a path of the authoring workspace (`rag/...`), if a published PDF differs from its checksum in `parts.yaml`, or if the rollback point does not give back the same files. `build.yml` runs it on every pull request for Parts 7 and 2, without PDFs.

`python publication/tools/check_approvals.py` then shows what the real approvals give; it must name the same documents.

## What an approval in `publication/approvals.yaml` means

Each entry: `item` (a `specs/` folder, `specs/_boilerplate` or `publication/parts.yaml`), `id` (from `check_approvals.py --list`), `by`, `date`, `reference` (link to the decision). The id is Git's fingerprint of the folder or file, so any later change invalidates the approval and stops the release; the approval must then be renewed.

| Item | The approver confirms | Who |
|---|---|---|
| Web edition of a published part | It matches the published PDF in substance; differences are listed in the [reconciliation matrix](reconciliation-matrix.md) | Editor of the part |
| Working draft | DASH-IF agrees to show this draft publicly, marked as a draft | Working Group, recorded by the editor |
| Draft in Community Review | The review was decided; `review_ends` is set in `parts.yaml` | Working Group |
| `specs/_boilerplate` | The shared legal text (IPR, disclaimer, foreword, modal verbs) | DASH-IF, for any change of wording |
| `publication/parts.yaml` | Titles, statuses, versions, dates, addresses and checksums of the published PDFs | Release manager |

`approvals.yaml` itself is not an approved item, so adding entries does not invalidate them.

## Runbook: releasing a new version of a part

Example: the editorial correction of Part 7, from 5.1.0 to 5.1.1. Steps 1 to 6 are pull requests; nothing is public before step 9.

1. **Content.** The corrected text is on `main` through a pull request with a passing `build` check on its final head. The change history of the part has the new version. PATCH for editorial corrections, MINOR for technical changes ([architecture](architecture.md), "Status and version"). Editorial and technical changes go in separate versions.
2. **Final document.** From a commit whose `parts.yaml` already names the new version as in step 5 (status `Published`, `published` 5.1.1 with its address; the checksum is not known yet): without that, the build is a development candidate of 5.1.1 and its PDF carries the "not a DASH-IF publication" mark (shown in the release simulation). So make the catalogue change of step 5 in the pull request of step 1, and add `sha256` to it after step 4. Then: `python publication/tools/build_all.py --template --part part07-video --out final --die-on warning` and `python publication/tools/make_pdf.py final/part07-video.html` (it checks the PDF against the page). `python publication/tools/check_anchors.py final` must pass: every anchor of 5.1.0 is kept or listed in `publication/anchors/moved.yaml`. Record the SHA-256 of the PDF. The version folder of the release holds this PDF; the page links to it, not to the print of the release job.
3. **DASH-IF approval** of exactly that PDF. Keep the link to the decision.
4. **Store the PDF** at a permanent address: a GitHub release with the tag `part-7/v5.1.1` and the PDF attached. Creating a release is public; it needs the approval of step 3.
5. **Catalogue.** In `publication/parts.yaml`: `published` becomes `{version: 5.1.1, date, url of the release asset, sha256}`; the former `published` entry moves to the top of `earlier`, with its address unchanged. Status: `Published` once the editor has confirmed that the web edition matches, else `Unconfirmed Web Edition`. Run `fetch_published.py` to check the checksums.
6. **Approvals.** Entries for `specs/part07-video`, `publication/parts.yaml` and `specs/_boilerplate`, with the ids from `check_approvals.py --list` on the commit of step 5. Merge.
7. **Rehearse** on the merged head of `main` (see above), with `--releases` and the last rollback point, and compare with step 2: the PDF of the part must be the approved one, and the folder `part-7/5.1.0/` must be unchanged.
8. **Run.** The release starter starts "Release the public site" with the head of `main` and `publish`.
9. **Approve.** The release approver reads the summary and `released.txt`, downloads `checksums` and the site, and approves the deployment.
10. **Verify** the live site against the checksum list. Read-only; it sends only GET requests:

    ```bash
    while read -r sum path; do
      p=${path#./}; got=$(curl -fsSL "https://dashif.org/IOPv5/$p" | sha256sum | cut -d' ' -f1)
      [ "$got" = "$sum" ] || echo "DIFFERENT: $p"
    done < SHA256SUMS
    ```

    Then open `/IOPv5/part-7/` (latest version), `/IOPv5/part-7/5.1.1/`, `/IOPv5/part-7/5.1.0/` (kept, with a notice), `/IOPv5/part-7/versions/`, and an old address with a clause, for example `/IOPv5/part07-video.html#scope`.
11. **Rollback point** `site-<date>`, as in [rollback](rollback.md). The release is finished only when it exists.
12. **Anchor baseline.** `python publication/tools/check_anchors.py final --update part07-video`, in a pull request: the anchors of 5.1.1 are now the reference for the next version.

Variants:

| Release | Differences from the steps above |
|---|---|
| Web edition of a published version (confirmation only) | No new version and no PDF: steps 1 (status `Published`), 6 to 11. Possible only while the version folder is not on the site, that is in the first release: afterwards `assemble_site.py` refuses a web edition in a folder that so far had only its PDF (architecture, "Version archives"), and the confirmed text needs a new PATCH version (shown in the release simulation) |
| Public working draft | No PDF release and no tag: status stays `Working Draft`; steps 1, 6 to 11. The draft PDF is made by the release job and lies next to the draft |
| WG or Community Review | Tag `part-N/v5.x.y-draft.N` on the reviewed commit; `review_ends` for Community Review; steps 1, 6 to 11 |
| First published version of a part (for example Part 2 5.0.0) | All steps; there is no `earlier` entry |
| Several documents | One release can carry several; each needs its own entries in step 6 |

**When to roll back.** The live site differs from the checksum list; a document is shown that was not approved; a published version page or PDF is missing or wrong; a forwarding page loses the `#clause`. Put back the previous rollback point as in [rollback](rollback.md), with a starter and an approver, then correct and release again. A published version is never changed in place: a correction is a new PATCH version.

## What the first release changes

The live site still shows the drafts of August 2026, including the preview of Part 13. The first release replaces the whole site: everything that is not approved disappears from the web pages, and published parts without approval keep only their PDF pages. The August site can be put back from the recovery archive.
