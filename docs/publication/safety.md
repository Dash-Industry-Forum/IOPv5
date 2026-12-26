# Who can change the public site

Checked on 2026-12-21. The public site is `https://dashif.org/IOPv5/`, deployed through GitHub Pages. The last deployment was on 2026-08-13.

## Status on 2026-12-25 (campaign 12)

The settings were read again, read-only, on 2026-12-25; nothing was changed. The exact current state, the target state for each requirement of editor decision D4, what GitHub enforces and what stays a procedural rule, and the manual steps for the editor are in [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md). In short: the environment still has **one** required reviewer, self-review is prevented, the bypass and the branch rule of the environment are still unreadable through the API, `main` is protected by a ruleset without bypass, and "Enforce HTTPS" is off for Pages. The release job now also checks that the deployed site matches the newest rollback point before it builds ([rollback](rollback.md)).

## Status on 2026-12-21, after pull request #118

- `publish-bikeshed.yml` and `preview-bikeshed.yml` were disabled, then removed from `main` (merge 286e98f, before that 7798ef4). No run was queued or in progress, and the merge started none.
- The public site is the same as before: all 42 files have the same checksum. It still comes from deployment 5883328795 of 2026-08-13 (b576c78, branch `tstockhammer-rag-workflow`).
- No branch has a workflow that publishes by itself. On the old branches the two workflows react to a push to `main` only, or need a manual start, which GitHub offers only for files on `main`.
- The runs of August are more than 30 days old, so GitHub no longer lets anyone repeat them.
- #119 was merged into `tstockhammer-rag-workflow` (9cf4623), then `main` (#120, 2e56fbc). The branch now has only `build.yml` and `release-site.yml`.
- **Never merge another old branch into `main`.** `maintenance/iopv5-toolchain`, `mcp-bootstrap` and `workflow-bootstrap` still contain the old publishing workflows. `maintenance/iopv5-toolchain` would bring `publish-bikeshed.yml` back without a conflict, and the push would publish at once.

## Findings before the change

| Finding | Evidence |
|---|---|
| A merge to `main` that touches the specifications publishes at once | `publish-bikeshed.yml` on `main` starts on push |
| Any branch can replace the public site | The preview workflow of `tstockhammer-rag-workflow` did so on 2026-08-11 to 2026-08-13, and that preview is what the site shows today |
| Four more branches carry the same two workflows | `mcp-bootstrap`, `workflow-bootstrap`, `maintenance/iopv5-toolchain`, `tstockhammer-rag-workflow` |
| `main` is not protected, and there are no rulesets | GitHub API |
| Workflows may write to the repository by default | Repository setting "Workflow permissions" |
| The rules of the `github-pages` environment cannot be read | GitHub answers "not found", even to an administrator |

GitHub lets a person start a workflow by hand only if a file of that name exists on the default branch. It then runs the version on the chosen branch. So as long as `main` contains `publish-bikeshed.yml` and `preview-bikeshed.yml`, the versions on old branches can be started as well.

## What changes in the repository

- `publish-bikeshed.yml`, `preview-bikeshed.yml` and `build-part6.yml` are removed. Once `main` no longer contains the first two, they cannot be started on any branch.
- `build.yml` builds, tests and attaches the results to the run. It has no right to publish. Previews are downloads: `preview` (the documents), `site` (the complete site).
- `release-site.yml` is the only workflow that deploys. It starts by hand and stops unless all of these are true:
  - It runs on `main`, for the named commit, which is still the head of `main`, and it is not a repeated run.
  - The `github-pages` environment has a required reviewer who is not the person who starts the release, cannot be bypassed by administrators, and accepts `main` only. If the rules cannot be read, the release stops.
  - Only documents approved in `publication/approvals.yaml` are released, each tied to its exact content. A later change to the text makes the approval invalid and stops the release. Unapproved documents are left out. With no approved document, the release is PDF-only: every published version gets its folder with its PDF and no web edition (campaign 12).
  - After the build, the reviewer approves the finished site.
- `tests/test_release_gate.py` checks this with two correct and 18 wrong cases, without contacting GitHub, and tests which documents a release contains.
- `tests/test_workflows.py` fails if another workflow gets the right to publish, starts the release automatically, or uses an action that is not pinned to a commit.

## Settings

Changed on 2026-12-21:

| Setting | Value |
|---|---|
| Ruleset "Protect main" | Pull request with one approval by someone other than the last pusher; stale approvals dismissed; check `build` from GitHub Actions must pass; no force push, no deletion; nobody may bypass |
| Ruleset "Keep the working branch" | `tstockhammer-rag-workflow`: no force push, no deletion |
| Workflow permissions | Read only; workflows cannot approve pull requests |
| Environment `github-pages` | Required reviewer; the person who starts a deployment cannot approve it |

Still to do on the settings page, because the organisation hides the environment settings from the API ("Not Found", for every repository of the organisation):

1. Environment `github-pages`, "Deployment branches and tags": selected branches, `main` only. Today's rule is unknown; the deployments of August came from `tstockhammer-rag-workflow`.
2. Same page: "Allow administrators to bypass configured protection rules" off. Until then an administrator can deploy without the reviewer.
3. Add a second reviewer, so that releases do not depend on one person. GitHub still accepts one approval: two reviewers give continuity, not two votes ([SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md)).
4. Delete `mcp-bootstrap` and `workflow-bootstrap` after checking that nothing in them is needed.

The release gate reads these settings through the REST API. If the API hides them, it reads the reviewers and the self-review rule through GraphQL instead, and reports that the bypass and the branch list must be checked by hand before approving.

## Rollback

`release-site.yml` can also put back an earlier site, with the same gate and reviewer: the recovery archive of 2026-08-13, or the rollback point of an approved release. It checks every file against `publication/rollback/<name>.sha256`. See [rollback](rollback.md) and the [release checklist](release-checklist.md).

## Not tested

`release-site.yml` has not run on GitHub, because that needs the file on `main`. Whether its token may read the environment rules is open. If it can read them neither through REST nor through GraphQL, the release stops instead of publishing.
