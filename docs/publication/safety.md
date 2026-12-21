# Who can change the public site

Checked on 2026-12-21. The public site is `https://dashif.org/IOPv5/`, deployed through GitHub Pages. The last deployment was on 2026-08-13.

## Status on 2026-12-21, after pull request #118

- `publish-bikeshed.yml` and `preview-bikeshed.yml` were disabled, then removed from `main` (merge 286e98f, before that 7798ef4). No run was queued or in progress, and the merge started none.
- The public site is the same as before: all 42 files have the same checksum. It still comes from deployment 5883328795 of 2026-08-13 (b576c78, branch `tstockhammer-rag-workflow`).
- No branch has a workflow that publishes by itself. On the old branches the two workflows react to a push to `main` only, or need a manual start, which GitHub offers only for files on `main`.
- The runs of August are more than 30 days old, so GitHub no longer lets anyone repeat them.
- **Keep the order:** pull request #119 goes into `tstockhammer-rag-workflow` before that branch goes into `main`. A test merge showed that the branch without #119 brings `publish-bikeshed.yml` back to `main` without a conflict, and the push would publish at once. The same holds for the other old branches. With #119 the test merge has only `build.yml`, `release-site.yml` and the old `build-pr.yml`, which should be deleted in that merge.
- **Still open:** the settings below. Until they are changed, a person with write access can still publish on purpose, by adding a new workflow.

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
  - `publication/approvals.yaml` has an approval for every document, tied to its exact content. A later change to the text makes the approval invalid. The list is empty now, so nothing can be released.
  - After the build, the reviewer approves the finished site.
- `tests/test_release_gate.py` checks this with one correct and 13 wrong cases, without contacting GitHub.
- `tests/test_workflows.py` fails if another workflow gets the right to publish, starts the release automatically, or uses an action that is not pinned to a commit.

## Order

1. Merge the small pull request that only removes the two workflows from `main`. It cannot publish: a push runs the workflow version it contains, and there is none.
2. Change the settings below.
3. Only then bring other changes to `main`.

## Settings to change

For a repository administrator. These have not been changed.

1. Environment `github-pages`: required reviewers; "Prevent self-review" on; "Allow administrators to bypass" off; deployment branches: selected, `main` only. This needs at least two people: one starts the release, another approves it.
2. Ruleset for `main`: pull request with one approval, the check "Build and test" must pass, no force push.
3. Actions, workflow permissions: read only.
4. Delete `mcp-bootstrap` and `workflow-bootstrap` after checking that nothing in them is needed.

What remains without step 1 of the settings: anyone with write access can push a new workflow that deploys from a branch. The repository files alone cannot prevent that.

## Not tested

`release-site.yml` has not run on GitHub, because that needs the file on `main`. Whether the environment rules become readable for it after they are set is open. If not, the release stops instead of publishing.
