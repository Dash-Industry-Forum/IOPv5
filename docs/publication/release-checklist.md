# Release checklist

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
5. **Run.** The starter starts the workflow on the head of `main`. The gate stops if the environment settings are wrong, if an approval is stale, or if nothing is approved.
6. **Approve.** The approver reads the summary, downloads `checksums`, and approves the deployment.
7. **Compare** the live site with `checksums`.
8. **Rollback point.** Make `site-<date>` as described in [rollback](rollback.md). The release is finished when this exists.

## What the first release changes

The live site still shows the drafts of August 2026, including the preview of Part 13. The first release replaces the whole site: everything that is not approved disappears from the web pages, and published parts without approval keep only their PDF pages. The August site can be put back from the recovery archive.
