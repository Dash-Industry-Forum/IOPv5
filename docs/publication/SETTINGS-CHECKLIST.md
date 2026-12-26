# Repository settings checklist for publication (editor decision D4)

Read on 2026-12-25 with read-only `gh api` calls (REST and GraphQL) by an account with administrator rights on the repository. **No setting was changed.** The environment endpoints of the REST API answer "Not Found" (HTTP 404, also for administrators), and Settings → Environments is absent (cause: see "Environments and the organisation plan" below), so the environment was read through GraphQL, as `safety.md` and the release gate do. What GraphQL cannot show (administrator bypass, the names in the branch rule of the environment) is marked "unreadable".

Related: [safety](safety.md), [release checklist](release-checklist.md), [first release sequence](FIRST-RELEASE-SEQUENCE.md), [legal notices and bundled software](legal-and-licences.md).

## 1. Current state, exactly as read

### Repository and Pages

| Item | Value |
|---|---|
| Visibility, default branch | public; `main`, head `286e98f` (as in the campaign baseline) |
| Auto-merge | off |
| Pages | build type `workflow` (only a workflow can deploy, no branch build); public; address `http://dashif.org/IOPv5/`; HTTPS certificate approved for `dashif.org` and `www.dashif.org`; **"Enforce HTTPS" off** (`https_enforced: false`) |
| Last Pages deployment | 2026-08-13, environment `github-pages`, ref `tstockhammer-rag-workflow`, commit `b576c78`. No deployment since |
| Deployed site now | No `site-manifest.sha256`, home page identical to the recovery archive `site-2026-08-13`, no version folder of the catalogue (checked with `check_deployed.py`, GET requests only). This is the expected state before the first release |

### Rulesets and branch protection

| Ruleset (all "active", source: repository) | Target | Rules | Bypass |
|---|---|---|---|
| Protect main (30157851) | default branch (`main`) | no deletion; no force push; pull request with 1 approving review, stale reviews dismissed on push, **approval of the last push required** (the last pusher cannot be the approver), no code-owner review, thread resolution not required, extra approval for unattributed changes; required status check `build` from GitHub Actions (integration 15368), **not strict** (the branch need not be up to date with `main`) | nobody (`bypass_actors: []`, "never" for the reading administrator) |
| Keep the working branch (30157855) | `tstockhammer-rag-workflow` | no deletion; no force push | nobody |
| Protect publication candidate tags (30310607) | tags `publication-candidate-*` | no deletion; no update; no force push | nobody |

- Classic branch protection on `main`: none ("Branch not protected"); the ruleset applies instead.
- The integration branch `integration/editor-candidate-p2-p3-p4-p12` has no rule.
- No rule protects the tags a release will create: `part-N/v<version>` (published PDFs) and `site-<date>` (rollback archives).

### Actions

| Item | Value |
|---|---|
| Actions | enabled; allowed actions: all; SHA pinning required: **no** (the repository's own test `tests/test_workflows.py` requires pins in its workflows) |
| Default workflow token | read only; workflows cannot approve pull requests |
| Workflows on `main` | only `build-pr.yml`, an old build: it runs on pull requests that touch `rag-authoring-starter/specs/**`, uses unpinned actions, and its job is named `build` |
| Workflows on the working branch | `build.yml` (job `build`) and `release-site.yml`. `release-site.yml` is not on `main`, so no release can be started today |

### Environment `github-pages` (GraphQL)

| Rule | Value |
|---|---|
| Deployment branches | a branch rule exists (`BRANCH_POLICY`); **its branch names are unreadable**. The deployments of August 2026 came from `tstockhammer-rag-workflow`, so that branch was allowed then |
| Required reviewers | **1** reviewer, a user (the editor's account) |
| Prevent self-review | on |
| Wait timer | 0 |
| Allow administrators to bypass | **unreadable** |
| Administrators of the repository | 6 accounts with admin, 6 with write (12 collaborators) |

A second environment `copilot` exists without rules; no workflow of this repository uses it.

### Environments and the organisation plan (diagnosis 2026-12-26)

Read-only checks: the 404 occurs on every public repository of the organisation (also dash.js and DASH-IF-IOP) and not on a public repository of a personal account with the same token; the organisation's plan, as the API reports it, is the legacy plan `bronze`. GitHub's REST documentation for deployment environments says that environments, environment secrets and deployment protection rules "are not available on legacy plans, such as Bronze, Silver, or Gold". Permissions, token scope and repository state are ruled out; a GitHub service fault is unlikely.

The environments and their rules still exist (GraphQL, table above), but they cannot be viewed or changed, and whether GitHub **enforces** them while the plan is unchanged is not documented. Until the organisation owner changes the plan or GitHub Support confirms enforcement, rows G-1 to G-5 are not counted as working safeguards; the gate of `release-site.yml` (run on `main`, commit at the head of `main`) is the only verified check. A Support request is drafted with the owner's papers; it has not been sent.

## 2. Target state

| # | Requirement (D4) | Setting | Current | Target | Enforced by the platform? |
|---|---|---|---|---|---|
| G-1 | `github-pages` deployment environment | Environment | exists | exists, used only by `release-site.yml` | Yes. `tests/test_workflows.py` fails if another workflow names it or uses `deploy-pages` |
| G-2 | Deployment from `main` only | Environment → Deployment branches and tags | rule exists, names unreadable | "Selected branches and tags", exactly one rule: `main` | Yes, once set. The gate of `release-site.yml` also stops unless the run is on `main` and the named commit is the head of `main` |
| G-3 | Prevention of self-review | Environment → Required reviewers → "Prevent self-review" | on | on | Yes: the person who started the run cannot approve its deployment |
| G-4 | No administrator bypass | Environment → "Allow administrators to bypass configured protection rules" | unreadable | **off** | Yes, once off. Until then any of the 6 administrators can deploy without a reviewer. The gate cannot read it (GraphQL fallback) and warns: the approver must check it before approving |
| G-5 | At least two eligible reviewers | Environment → Required reviewers | 1 | **2 or more** named people | Partly: GitHub lets each listed reviewer approve, but **one approval is enough** — two reviewers mean that a release does not depend on one person, not that two people approve |
| G-6 | Separate initiator and approver | G-3 plus the people | 1 reviewer | 2 reviewers; the one who starts a run is never its approver | Yes for "starter ≠ approver" (G-3). With one reviewer only, that reviewer can never start a release |
| G-7 | Main branch protections and required CI | Ruleset "Protect main" | as in section 1 | unchanged; after the working branch is merged, `main` must carry `build.yml` (job `build`) and `release-site.yml`, and no longer `build-pr.yml` | Yes for review and the check. The check is matched **by name**: any GitHub Actions job named `build` satisfies it (see P-4) |
| G-8 | No automatic deployment on merge | Workflows; Pages build type | Pages "workflow"; no deploying workflow on `main` | `release-site.yml` starts only by hand (`workflow_dispatch`); no other workflow can deploy | Yes, by the workflow files, guarded by `tests/test_workflows.py` in every CI run |
| G-9 | Release tags cannot be moved | Tag ruleset | none for `part-*/v*`, `site-*` | Recommended: a ruleset "no deletion, no update, no force push" for `refs/tags/part-*` and `refs/tags/site-*` | Yes, once set. Without it, the checks still catch a changed archive (the release stops), but not a changed published PDF asset before it is checked into `parts.yaml` |
| G-10 | Pages over HTTPS | Pages → "Enforce HTTPS" | off | on (if the organisation domain allows it) | Yes |
| G-11 | Only pinned actions | Actions → "Require actions to be pinned to a full-length commit SHA" | off | Recommended on | Yes, once set (today by the repository test only) |

## 3. What the platform does not enforce (procedural rules)

| # | Rule | Who | How it is recorded |
|---|---|---|---|
| P-1 | The editor of a part approves its **content**; the applicable DASH-IF authority approves its **publication**; a **different** authorised person approves the **deployment** | Editor, DASH-IF, release approver | An entry in `publication/approvals.yaml` per document (with `by`, `date`, `reference` = link to the DASH-IF decision); the GitHub deployment approval |
| P-2 | Two approvals of a deployment, if DASH-IF wants them: GitHub records only one. The second person records concurrence in the release issue or pull request before the reviewer approves | Release approver, second reviewer | Comment with the run id and the `checksums` digest |
| P-3 | The approver checks, before approving each run, that G-2 and G-4 are still set (the gate cannot read them) and that the run summary names the expected rollback point and released documents | Release approver | Run summary; settings page |
| P-4 | Merge only on a passing `build` from `build.yml` on the **final** head of the pull request (the check is matched by name and is not strict) | Reviewer of the pull request | The pull request's checks list |
| P-5 | The rollback point of every release is added before the next release (`rollback.md`). `check_deployed.py` now stops a release that would build on a missing or stale point, so forgetting it blocks the next release instead of weakening it | Release manager | `publication/rollback/site-<date>.sha256` on `main`, archive in the GitHub release `site-<date>` |
| P-6 | Never merge old branches that still carry `publish-bikeshed.yml` or `preview-bikeshed.yml` (`safety.md`) | Everybody with write access | — |

## 4. Steps for the editor (manual administrator actions)

1. **Identify at least one more release reviewer**, a person with write or admin access to the repository who is authorised by DASH-IF to approve deployments and is not normally the release starter. Record the names of the reviewers and of the usual release starter in the decision register. (The repository has 6 administrators and 6 writers; the choice is a DASH-IF matter.)
2. Settings → Environments → `github-pages`:
   1. Required reviewers: add the person of step 1 (and optionally a third). Keep "Prevent self-review" checked.
   2. Uncheck "Allow administrators to bypass configured protection rules".
   3. Deployment branches and tags: "Selected branches and tags"; delete every rule except one branch rule `main`.
   4. Save.
3. Settings → Rules → Rulesets → New tag ruleset "Protect release tags": target `refs/tags/part-*` and `refs/tags/site-*`; restrict deletions, updates, force pushes; no bypass. (Recommended.)
4. Settings → Pages: check "Enforce HTTPS" if offered. (Recommended.)
5. Settings → Actions → General: "Require actions to be pinned to a full-length commit SHA". (Recommended.)
6. After the working branch is merged into `main` (separately approved): confirm that `main` has `build.yml` and `release-site.yml` and no `build-pr.yml`.
7. Read the result back (read-only) and add it to the decision register:

   ```bash
   gh api graphql -f query='query{repository(owner:"Dash-Industry-Forum",name:"IOPv5"){environments(first:10){nodes{name protectionRules(first:10){nodes{type preventSelfReview reviewers(first:10){totalCount}}}}}}}'
   gh api repos/Dash-Industry-Forum/IOPv5/rulesets
   gh api repos/Dash-Industry-Forum/IOPv5/pages --jq '{build_type,https_enforced}'
   python publication/tools/check_deployed.py          # GET requests only; before the first release it prints nothing and exits 0
   ```

   Expected: `REQUIRED_REVIEWERS` with `totalCount` ≥ 2 and `preventSelfReview: true`; a `BRANCH_POLICY` rule; the tag ruleset; `https_enforced: true`. The bypass setting and the branch name stay unreadable through the API: confirm them on the settings page and say so in the register.
