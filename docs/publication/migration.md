# Migration plan and release automation

Status on 2026-12-21: step 0 is done. Step 1 is prepared but not in effect, because the old workflows are still on `main`; see [safety.md](safety.md). Steps 2 and 2b are in progress on branches.

Status on 2026-12-25 (campaign 10, branch `campaign10/publication`, not on `main`): all 13 documents build with the template (`template: true` for every entry of `parts.yaml`); their PDFs print at full size; the text in the documents is unchanged from 04e76b2 (only link targets and the cover). Step 4 has a tool: `release_dry_run.py` rehearses a release including its rollback point, and `build.yml` runs it on every pull request. The Timing Model forwarding is prepared (architecture.md, "Redirects"), not in effect.

Goal: replace the temporary preview at `https://dashif.org/IOPv5/` with the permanent site described in [architecture.md](architecture.md).

Each step ends with a decision. Steps 1 to 4 do not change the public site.

| Step | Work | Done when | Needs |
|---|---|---|---|
| 0. Approve the prototype | Review Parts 1 and 4 and the home page | Layout and the four decisions in architecture.md are settled | Project owner, Working Group |
| 1. Make publishing safe | Remove the two old publishing workflows from `main`; protect `main`; add a required reviewer to `github-pages`; publish only by hand from a named commit | A test merge to `main` publishes nothing | Repository administrator |
| 2. Roll out the template | Two or three parts per pull request; set versions and addresses | All 13 documents use the template, and the text check shows only clause numbers changed | Editors |
| 2b. Reconcile | Work through the [reconciliation matrix](reconciliation-matrix.md). Can run in parallel with the other steps | A part is shown as an edition of its published version only after its check | Part editors |
| 3. Collect published versions | Copy the published PDFs to GitHub Releases, with checksums | Every published version has a permanent address | Approval by DASH-IF |
| 4. Rehearse | Build the complete site with `assemble_site.py` and check every old and new address in it; rehearse the release with `release_dry_run.py` and the documents that will be approved. Local runs passed on 2026-12-21 and 2026-12-25 | No broken link; the rehearsal passes for the approved documents | Editors |
| 5. Switch over | Save a copy of the current site, then deploy | The address list passes on the live site | Publication approval |
| 6. Clean up | Update links on the DASH-IF website and add its redirects | Website links go to `/IOPv5/part-N/` | Website maintainers |

**Before step 2:** correct typed clause numbers, because unnumbered front matter lowers clause numbers by one. In Parts 1 and 4 none of the typed numbers refers to a clause of the same document, apart from one entry in Part 4's change history. The other parts still have to be checked.

**Before a part is called Published in HTML:** compare it with the published PDF. The results are in the [reconciliation matrix](reconciliation-matrix.md). Until the part's editor confirms the HTML, it is shown as "Unconfirmed Web Edition" and the PDF counts.

**Going back:** deploy the copy saved in step 5. It must be saved beforehand, because GitHub keeps Pages build files only for a short time.

## Release automation (goal)

The first version is `release-site.yml`: started by hand on `main`, for a named commit, with approval. The full process below is not built yet.

A tag such as `part-7/v5.2.0` starts the release:

1. **Check:** the tagged commit is on `main`; version and status in the catalogue match the tag; the version does not exist yet.
2. **Test:** links, strict build, MPD examples.
3. **Build:** HTML and PDF.
4. **Store:** a draft GitHub Release with HTML, PDF and SHA-256 checksums.
5. **Wait for approval:** the reviewer sees the finished files, not just the source.
6. **Assemble the site:** all released versions from GitHub Releases, the current drafts, the home page and the redirect pages. A deployment always replaces the whole site, so it must be complete.
7. **Deploy and check:** request every address in the list. If one fails, the job fails and names it.

Gates and safeguards:

- Only release managers can create `part-*` tags. Existing tags cannot be moved or deleted.
- The person who starts a release cannot approve it.
- A published version is never overwritten. A correction gets a new PATCH version.
- One shared queue for all jobs that deploy, so that two cannot overlap.
- Actions are pinned to commit ids. Only the deploy job may write to Pages.

Updating a public draft uses steps 2, 3, 6 and 7, started by hand.
