# Migration plan and release automation (proposal)

Goal: replace the temporary preview at `https://dashif.org/IOPv5/` with the permanent site described in [architecture.md](architecture.md).

Each step ends with a decision. Steps 1 to 4 do not change the public site.

| Step | Work | Done when | Needs |
|---|---|---|---|
| 0. Approve the prototype | Review Parts 1 and 4 and the home page | Layout and the four decisions in architecture.md are settled | Project owner, Working Group |
| 1. Make publishing safe | Protect `main`; add a required reviewer to `github-pages`; publish only from tags or by hand; strict build in the publish workflow | A test merge to `main` publishes nothing | Repository administrator |
| 2. Roll out the template | Two or three parts per pull request; set versions and addresses | All 13 documents use the template, and the text check shows only clause numbers changed | Editors |
| 2b. Reconcile | Work through the [reconciliation matrix](reconciliation-matrix.md). Can run in parallel with the other steps | A part is shown as an edition of its published version only after its check | Part editors |
| 3. Collect published versions | Copy the published PDFs to GitHub Releases, with checksums | Every published version has a permanent address | Approval by DASH-IF |
| 4. Rehearse | Build the complete site with `assemble_site.py` and check every old and new address in it. A first local run passed on 2026-12-21 | No broken link | Editors |
| 5. Switch over | Save a copy of the current site, then deploy | The address list passes on the live site | Publication approval |
| 6. Clean up | Update links on the DASH-IF website and add its redirects; retire the preview workflow | Website links go to `/IOPv5/part-N/` | Website maintainers |

**Before step 2:** correct typed clause numbers, because unnumbered front matter lowers clause numbers by one. In Parts 1 and 4 none of the typed numbers refers to a clause of the same document, apart from one entry in Part 4's change history. The other parts still have to be checked.

**Before a part is called Published in HTML:** compare it with the published PDF. Part 7 passes. Part 6 is close. Parts 1, 5, 8, 9 and 10 differ in substance; see the [reconciliation matrix](reconciliation-matrix.md). Until then the PDF remains the published version, and the HTML is a draft.

**Going back:** deploy the copy saved in step 5. It must be saved beforehand, because GitHub keeps Pages build files only for a short time.

## Release automation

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
