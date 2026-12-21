# Publication architecture (proposal)

Status: direction and layout approved by the project owner on 2026-12-21; details open for DASH-IF review. Not in force on the public site yet.

Settled direction:

- Each part has its own version.
- Every published version keeps its address for good, and each part has a stable address for its latest version.
- Nothing is published without explicit approval.
- Review previews are separate from the public site.

Related: [who can change the public site](safety.md), [rollback](rollback.md), [release checklist](release-checklist.md), [template and style rules](template.md), [migration plan and release automation](migration.md), [repository layout](repository-layout.md), [reconciliation matrix](reconciliation-matrix.md).

## What needs to change

| Today | Proposed |
|---|---|
| A merge to `main` that touches `specs/` is published at once | Merging and publishing are separate. Publishing needs an approval |
| A branch preview replaces the whole public site | Previews never touch the public site |
| `https://dashif.org/IOPv5/` shows a temporary preview notice | It becomes the permanent home page of IOP v5 |
| Links in the documents point to `/Guidelines/iop-v5/...`, which does not exist | Every document links to an address that works |
| Drafts use versions 0.x; published parts use 5.x.y | A draft carries the version it will become |
| Three sets of status names | One set |

## Addresses

Base: `https://dashif.org/IOPv5/`. This is the GitHub Pages address of this repository, so no DNS or hosting change is needed.

| Address | Content | Changes? |
|---|---|---|
| `/IOPv5/` | Home page with all parts | With every release |
| `/IOPv5/part-7/` | Latest published version. If there is none, forwards to the draft | With every release of the part |
| `/IOPv5/part-7/5.1.0/` | That version, as HTML where available, and PDF | Never |
| `/IOPv5/part-7/versions/` | All versions of the part with date and status | With every release of the part |
| `/IOPv5/feature-inventory/draft/` | Candidate companion document, outside the 12 parts | With every approved draft update |
| `/IOPv5/part-7/draft/` | Current draft from `main`, marked as a draft | With every approved draft update |

- The page of an older version stays, with a notice that links to the latest one.
- A specification or MPD that cites IOP v5 uses the address with the version.
- Published PDFs are stored at the versioned address. Two of them (Parts 6 and 7) exist today only as GitHub issue attachments, which is not a dependable home.
- `https://dashif.org/guidelines/iop-v5/` remains the page on the DASH-IF website and links to the addresses above.

### Try it

`assemble_site.py` builds this complete address tree on a local disk and checks every internal link. It publishes nothing.

```bash
python publication/tools/build_all.py --template --out dist
python publication/tools/assemble_site.py dist SITE --pdfs FOLDER_WITH_PUBLISHED_PDFS
```

Result on 2026-12-21: 78 pages, 10 published PDFs in seven parts, no broken links. Forwarding, including the `#clause` part, was tested in Chrome.

### Redirects

GitHub Pages cannot send HTTP redirects. Old addresses get a small page that forwards the browser and keeps the `#clause` part of the link.

| Old address | Forwards to | Where the page is made |
|---|---|---|
| `/IOPv5/previews/tstockhammer-rag-workflow/part07-video.html` | `/IOPv5/part-7/draft/` | This repository |
| `/IOPv5/part07-video.html` | `/IOPv5/part-7/` | This repository |
| `/Guidelines/iop-v5/part07-video.html` | `/IOPv5/part-7/` | DASH-IF website repository |

## Status and version

| Status shown to readers | Meaning | Name in the current lifecycle guide |
|---|---|---|
| Working Draft | Being written; can change at any time | Skeleton, Draft |
| Unconfirmed Web Edition | Web edition of a published version. The editor has not confirmed yet that it matches; the PDF counts | – |
| WG Review | Complete for this version; under review in the Working Group | WG Review |
| Community Review | Stable; open for public comment | Community Review |
| Published | Approved by DASH-IF | Approved |
| Superseded | Replaced by a newer version | Deprecated |
| Withdrawn | No longer maintained or recommended | Withdrawn |

"Published" and "Community Review" are the words the DASH-IF website already uses.

**Version** is `MAJOR.MINOR.PATCH`, separately for each part, as in the versions published so far:

- A draft is named after the version it will become, with a counter: `5.2.0-draft.3`. The counter keeps rising through all review stages. The status is a separate field.
- PATCH: editorial corrections. MINOR: technical changes. MAJOR stays 5 for IOP v5.
- Git tag for a published version: `part-7/v5.2.0`. Tag for a review version: `part-7/v5.2.0-draft.3`.

Examples: Part 7 is published as 5.1.0, so its next technical draft is `5.2.0-draft.1`. Part 2 has never been published, so its draft is `5.0.0-draft.1`.

This replaces the version rules in `docs/governance/status-lifecycle.md` and in Part 1, Annex Z.3. That annex is part of a specification, so changing it needs Working Group agreement.

**Branches:** `main` holds the drafts, and tags mark the releases. The `stable` branch described in Part 1 was never created and is not needed, because each part is released separately.

## Metadata

One entry per document in `publication/parts.yaml`. The cover, navigation and home page are generated from it.

| Field | Required | Example | Remark |
|---|---|---|---|
| `number` | For the 12 parts | `7` | Companion documents have none |
| `folder` | Yes | `part07-video` | |
| `title`, `summary` | Yes | `Video` | |
| `status` | Yes | `Working Draft` | From the table above; the build rejects other values |
| `version` | Yes, after rollout | `5.2.0-draft.1` | The prototype still reads `Revision` from the `.bs` file |
| `published` | If a version exists | version, date, address | |
| `related` | No | label, address | For example a predecessor document |
| `review_ends` | During Community Review, after rollout | `2027-03-31` | Shown on the cover |

The `.bs` file then keeps only what belongs to that document: title, short name, editors, abstract. The other lines, which are now copied into 13 files, come from the catalogue: issue links, document status, contributing notice, status code, group and address.

## Previews

1. **Default:** the pull request check builds all parts and attaches the HTML. Reviewers download and open it. This exists today.
2. **If a link is needed:** publish previews to a separate repository, for example `IOPv5-previews`, with a "do not cite" banner and `noindex`. They are deleted when the pull request closes. Preview pages are public.
3. The current preview workflow is retired, because it overwrites the public site.

Pull requests from forks can contain any code. They are built without secrets or write access. A separate job, started by a maintainer, publishes the result.

A preview repository needs only a Pages site and one workflow. It holds one folder per open pull request, such as `/IOPv5-previews/pr-123/`, and no other content. The public site and the previews then cannot overwrite each other, because they are deployed from different repositories.

## Approval

| Step | Who | Enforced by |
|---|---|---|
| Change a draft | One reviewer, and all checks pass | Branch protection on `main` |
| Update the public draft | An editor starts it | Manual workflow |
| Start WG or Community Review | Working Group decision | Tag; the issue with the decision is linked in the release |
| Publish a version | DASH-IF approval, then a second person confirms the deployment | Protected tags, and a required reviewer on the `github-pages` environment |

### Each document is released on its own

A release contains only the documents listed in `publication/approvals.yaml` with their present content. Unfinished parts need no approval, so they do not hold up the others.

| Document | Approved with its present content | Not approved |
|---|---|---|
| Published part (1, 5 to 10) | Web edition, PDFs, list of versions | PDFs and list of versions; links to it go to the latest PDF |
| Draft without a published version | Web edition, marked as a draft | Not on the site; the home page lists it as "Not released yet" |
| `specs/_boilerplate`, `publication/parts.yaml` | Needed for every release, because every page uses them | The release stops |

The release also stops if an approval no longer matches the content it was given for, or if no document is approved. `check_approvals.py` shows what a release would contain; the release workflow writes the list to its summary and attaches it for the reviewer.

```bash
python publication/tools/check_approvals.py --released released.txt
python publication/tools/build_all.py --template --only released.txt --out dist
python publication/tools/assemble_site.py dist SITE --pdfs FOLDER --only released.txt
```

## Separation from the RAG corpus

Publishing does not need the RAG data: all 13 documents build without the `rag/` folder. To keep it that way:

- The licensed documents and everything derived from them (text, chunks, index) live outside the repository. The tools find them through an environment variable, `IOP_CORPUS_DIR`.
- Publication workflows use only `specs/`, `publication/` and `publication/tools/`.
- Specification text does not mention `rag/` paths or the authoring workspace. Today, Parts 4, 5, 6, 9, 12 and 13 have such mentions in their source folders. Some are only comments; the visible ones, for example in Part 4 clauses 1 and 3, must go before a review starts.
- Proposed check: the build fails if a built page contains `rag/`.

## Decisions needed

Settled: independent versions, stable and historical addresses, explicit approval, separate previews. Open:

1. Is `https://dashif.org/IOPv5/` the permanent base address?
2. Are drafts named after their target version (`5.2.0-draft.1`)?
3. Who approves a publication, and who confirms the deployment?
4. Which drafts may be public at `/draft/`? Each one needs its own approval.
