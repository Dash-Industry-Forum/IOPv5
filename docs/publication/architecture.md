# Publication architecture

Status: direction and layout approved by the project owner on 2026-12-21. **Editor decision of 2026-12-25: the permanent base address is `https://dashif.org/IOPv5/`, and each part is versioned on its own** (settles decision P-01, and P-02 as far as independent versioning goes). **Editor decisions of Campaign 12 (block D):** series name "DASH-IF Interoperability Guidelines, Version 5", abbreviated IOPv5, with historical series names and titles kept on reproductions (D1); first release of Parts 1, 5, 6, 7, 8, 9 and 10 in their published versions, Parts 2, 3, 4, 11 and 12 as development candidates, Part 13 as an informative companion (D2); PDF-only publication of a version whose web edition is not verified, archive immutability unchanged (D3); governance (D4, [SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md)); Timing Model forwarding prepared but not active (D5). Prepared in the template and tools; not in force on the public site yet. What is ready, what is tested and what still waits for a decision: [PUBLICATION-READINESS.md](PUBLICATION-READINESS.md).

Settled direction:

- Base address `https://dashif.org/IOPv5/` (editor decision 2026-12-25).
- Each part has its own version (editor decision 2026-12-25).
- Every published version keeps its address for good, and each part has a stable address for its latest version.
- Nothing is published without explicit approval.
- Review previews are separate from the public site.

Related: [release checklist and runbook](release-checklist.md), [who can change the public site](safety.md), [rollback](rollback.md), [release checklist](release-checklist.md), [template and style rules](template.md), [migration plan and release automation](migration.md), [repository layout](repository-layout.md), [reconciliation matrix](reconciliation-matrix.md).

## Target architecture

The permanent publication has four pieces. None of them reads `rag/` or the knowledge base.

| Piece | What it is | Where |
|---|---|---|
| Sources | One folder per document in `specs/`, the shared front matter in `specs/_boilerplate/`, the catalogue `publication/parts.yaml` | This repository, branch `main` |
| Tools | `publication/tools/`: build, PDF, site assembly, link check, approvals, rehearsal, rollback | This repository |
| Checks and previews | `build.yml` on every pull request: all checks, both layouts, PDFs, the complete site and a release rehearsal, attached as downloads | GitHub Actions, no right to publish |
| Public site | `release-site.yml`, started by hand, deploys the approved documents with their versions, PDFs and forwarding pages | GitHub Pages of this repository, `https://dashif.org/IOPv5/` |

`https://dashif.org/guidelines/iop-v5/` stays the page of the DASH-IF website. It describes IOP v5 and links to the addresses below; it is maintained in the website repository, not here.

### From the RAG preview to the permanent site

| | Today (2026-12-25) | Permanent |
|---|---|---|
| What `https://dashif.org/IOPv5/` shows | The preview of the branch `tstockhammer-rag-workflow` of 2026-08-13: a home page and the drafts under `/IOPv5/previews/tstockhammer-rag-workflow/` (42 files, listed in `publication/rollback/site-2026-08-13.sha256`) | The home page and one folder per document, as in "Addresses" |
| How it got there | A preview workflow of the RAG branch, removed since (see [safety](safety.md)) | `release-site.yml`, with approvals and a second person |
| Content | Unapproved drafts of August 2026 | Only documents approved in `publication/approvals.yaml`, each with exactly its approved content |
| Links between parts | `https://dashif.org/Guidelines/iop-v5/<folder>.html`, which does not exist | Relative links on the site; permanent addresses in PDFs |
| Old preview addresses | – | Forwarding pages, so links that were shared keep working |

The switch is step 5 of the [migration plan](migration.md). It replaces the whole site in one deployment. Before it: the settings of [safety](safety.md), the approvals, and a rehearsal with `release_dry_run.py` (see [release checklist](release-checklist.md)).

## What needs to change

| Today | Proposed |
|---|---|
| A merge to `main` that touches `specs/` is published at once | Merging and publishing are separate. Publishing needs an approval |
| A branch preview replaces the whole public site | Previews never touch the public site |
| `https://dashif.org/IOPv5/` shows a temporary preview notice | It becomes the permanent home page of IOP v5 |
| Links in the documents point to `/Guidelines/iop-v5/...`, which does not exist | Every document links to an address that works. Done in the template build: the sources keep the old form, the build rewrites it (see [template](template.md)) |
| Drafts use versions 0.x; published parts use 5.x.y | A draft carries the version it will become |
| Three sets of status names | One set |

## Addresses

Base: `https://dashif.org/IOPv5/`. This is the GitHub Pages address of this repository, so no DNS or hosting change is needed.

| Address | Content | Changes? |
|---|---|---|
| `/IOPv5/` | Home page with all parts | With every release |
| `/IOPv5/part-7/` | Latest published version. If there is none, forwards to the draft | With every release of the part |
| `/IOPv5/part-7/5.1.0/` | That version: the PDF, and the HTML once a release of status Published is made from the sources (then with `release.json`, the Git ids it was made from) | Never (see "Version archives") |
| `/IOPv5/part-7/versions/` | The version archive of the part: all versions with date and status, from the catalogue in `parts.yaml` | With every release of the part |
| `/IOPv5/part-7/latest.js` | The one file that names the latest version of the part; older version pages read it to show that they are superseded | With every release of the part |
| `/IOPv5/feature-inventory/draft/` | Candidate companion document, outside the 12 parts | With every approved draft update |
| `/IOPv5/part-7/draft/` | The development candidate (draft, errata candidate) or the unconfirmed web edition, marked as not being a DASH-IF publication | With every approved draft update |

- The page of an older version stays, with a notice that links to the latest one. The notice is drawn from `latest.js`, so the page itself never changes.
- A specification or MPD that cites IOP v5 uses the address with the version.
- Published PDFs are stored at the versioned address. Two of them (Parts 6 and 7) exist today only as GitHub issue attachments, which is not a dependable home.
- `https://dashif.org/guidelines/iop-v5/` remains the page on the DASH-IF website and links to the addresses above.
- The canonical address of a draft page is `/IOPv5/part-7/draft/`. The PDF of a draft lies next to it, `/IOPv5/part-7/draft/part07-video.pdf`; it is replaced with the draft.
- Links from a PDF to another part go to `/IOPv5/part-N/#clause`. That address never changes, and it forwards with the `#clause` to the current web edition. The web edition of a release links the same way, because its version folder never changes while the `draft/` folders of other parts come and go; drafts and unconfirmed web editions link to the present web edition of the other part. `/IOPv5/part-N/` exists for every document, also for a draft that is not released (it then leads to the row of the part on the home page).
- The base address is written once, as `site` in `publication/parts.yaml`. Everything else (canonical addresses, links in PDFs, version pages) is derived from it. `tests/test_publication.py` checks the value and the derived part addresses; the campaign 11 build was searched for any other base (`docs/editor-candidate/c11/publication-report.md`).
- `https://dashif.org/guidelines/iop-v5/` (the `website` value) is the DASH-IF website page about IOP v5, not a base of this site. It is named only in the home page footer.

### Version archives

Each published version of a part has one folder, `/IOPv5/part-N/<version>/`, and it never changes once it is on the site:

- `assemble_site.py --previous OLD` (and `release_dry_run.py --previous OLD`) copies every version folder of the site as deployed (`OLD`, for example the unpacked rollback point of the last release) unchanged into the new site.
- It stops the release if the release would put other content into such a folder: a published PDF with other bytes, a web edition of a version that so far had only its PDF, or a release of the same version from other sources (compared through `release.json`). A correction is a new PATCH version.
- It also stops if `parts.yaml` no longer lists a version that is on the site.
- Pages of a version name no later version; `latest.js` does. So a new release never has to touch an old folder.
- `tests/test_publication.py` (class `Archive`) tests all four refusals and that an unchanged release keeps the archive byte for byte.
- "Other sources" means the text of the part (the `specs/` entries of `release.json`). A later release that changes only the catalogue or the template keeps the folder as it is and is not refused (found in the campaign 12 rehearsal).
- A version released without its web edition (PDF-only, D3) has a folder with its PDF only; its version page and the archive index say "PDF only; no HTML edition". A web edition can be added later with a new version, or as a supplementary HTML representation in its own immutable folder `/IOPv5/part-N/<version>-html.<k>/` beside the version folder, which stays unchanged ([supplementary-html-design.md](supplementary-html-design.md); editor decision D4: prepared in `assemble_site.py --supplements`, opt-in and off by default, not used by the release workflow).

The first release has no earlier version folders of this site, so `--previous` is needed from the second release on. Before it takes the point, the release job checks with `check_deployed.py` that the deployed site matches it ([rollback](rollback.md)). `release-site.yml` passes it: before it assembles the site, it takes the latest rollback point of an approved release (`restore_site.py --latest`; the recovery archive of 2026-08-13 is never used for this), downloads its archive from the GitHub release of the same name, and goes on only if the archive holds exactly the listed files with their checksums. With no such rollback point (the first release) it builds without `--previous` (see [PUBLICATION-READINESS.md](PUBLICATION-READINESS.md), item 6, and the [release simulation](../editor-candidate/c11/release-simulation-report.md)).

The published PDFs keep their present addresses too (`dash-industry-forum.github.io/docs/IOP-Guidelines/…`, GitHub attachments). They are not moved or deleted; the version folders hold copies checked against the SHA-256 in `parts.yaml`, and the pages link to the copies.

### Stable clause links

An address with a clause, such as `https://dashif.org/IOPv5/part-7/5.1.0/#scope` or `https://dashif.org/IOPv5/part-7/#scope`, must keep working in every later version.

- The anchors that count are the ids of headings, definitions, figures and tables. Anchors that Bikeshed numbers by itself (`ref-for-…`, `example-…`) do not.
- `publication/anchors/<folder>.txt` holds the anchors of the latest published version of each published part (today: the web edition of that version, which follows the clause structure of the PDF). `check_anchors.py --update` writes it at a release.
- `python publication/tools/check_anchors.py BUILD` lists every anchor of a baseline that the candidate lost. Each needs the old id kept in the source, or an entry in `publication/anchors/moved.yaml` (old id: new id). The template writes these entries into the page, and the page then sends a link with the old `#id` to the new clause. `--compare OLD.html NEW.html` compares two pages directly, for example a candidate with the page of the latest version on the site.
- `build.yml` and `release-site.yml` run the check on every build; `tests/test_publication.py` tests the rules.
- Parts that were never published have no baseline: their anchors become a promise with their first version.

### Try it

`assemble_site.py` builds this complete address tree on a local disk and checks every internal link. It publishes nothing.

```bash
python publication/tools/build_all.py --template --out dist
python publication/tools/assemble_site.py dist SITE --pdfs FOLDER_WITH_PUBLISHED_PDFS
```

Result on 2026-12-21: 78 pages, 10 published PDFs in seven parts, no broken links. Forwarding, including the `#clause` part, was tested in Chrome. The result of campaign 10 is in `docs/editor-candidate/c10/publication-report.md`.

### Redirects

GitHub Pages cannot send HTTP redirects. Old addresses get a small page that forwards the browser and keeps the `#clause` part of the link.

| Old address | Forwards to | Where the page is made |
|---|---|---|
| `/IOPv5/previews/tstockhammer-rag-workflow/part07-video.html` | `/IOPv5/part-7/draft/` | This repository |
| `/IOPv5/part07-video.html` | `/IOPv5/part-7/` | This repository |
| `/Guidelines/iop-v5/part07-video.html` | `/IOPv5/part-7/` | DASH-IF website repository |
| `/Guidelines-TimingModel/#clause` | The clause of Part 2 or Part 4 that took it over, through `/IOPv5/part-2/#clause` | `Guidelines-TimingModel` repository. **Prepared, not in effect** |

#### Timing Model (prepared, not in effect)

Editor decision D5 (Campaign 12): the Timing Model stays available until Parts 2 and 4 are published; the notice follows their publication; the forwarding map is activated only by a later, separate approval. Neither was done in Campaign 12. Checked on 2026-12-25: no workflow or publication tool uses `make_redirect.py` or `publication/redirects/`, and the live Timing Model page carries no notice and no forwarding.

The DASH Timing Model is superseded by Parts 2 and 4 (`docs/editor-candidate/timing-model-migration.md`). Its deprecation has two stages, each with its own approval:

1. **Notice.** After DASH-IF approves a release with Part 2 and Part 4, the notice prepared in the migration record is added at the top of the Timing Model page. Its address and anchors stay. This is the step the migration record describes.
2. **Forwarding.** Later, if DASH-IF decides so, the Timing Model page is replaced by a forwarding page. `publication/redirects/timing-model.yaml` maps each of its 59 anchors to the IOP v5 clause; anchors without a counterpart (purpose, interpretation, legal) go to Part 2, "Differences from the DASH-IF Timing Model". The page is made with

   ```bash
   python publication/tools/make_redirect.py publication/redirects/timing-model.yaml OUT --check dist
   ```

   and deployed by the `Guidelines-TimingModel` repository. It carries `noindex` and a visible link for readers without JavaScript. The old content stays available as a tagged release of that repository.

`tests/test_redirects.py` (in every CI run) fails if a target anchor disappears from Part 2 or Part 4, so a renamed clause is noticed before the forwarding is used. Nothing of this is deployed by this repository.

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

**Version** is `MAJOR.MINOR.PATCH`, separately for each part, as in the versions published so far. Independent versioning per part is an editor decision (2026-12-25); the scheme below is the one this document proposed and the template now applies:

- A draft is named after the version it will become, with a counter: `5.2.0-draft.3`. The counter keeps rising through all review stages. The status is a separate field.
- PATCH: editorial corrections. MINOR: technical changes. MAJOR stays 5 for IOP v5.
- Git tag for a published version: `part-7/v5.2.0`. Tag for a review version: `part-7/v5.2.0-draft.3`.

Examples: Part 7 is published as 5.1.0, so its next technical draft is `5.2.0-draft.1`. Part 2 has never been published, so its draft is `5.0.0-draft.1`.

**How the template finds the version** (`template.version`), in this order:

1. `version` in the catalogue entry, for example `5.1.1-draft.1` on the maintenance branch of an errata candidate;
2. a part that was never published, with `Revision: 0.N` in its `.bs` file: `5.0.0-draft.N`. The counter continues the present one, so the streams that edit a part keep raising `Revision` as before, and the cover shows `DASH-IF IOP-2 V5.0.0-draft.5`;
3. otherwise `Revision` as written: `5.1.0` for the web edition of a published version.

**Development candidate or publication** (`template.kind`):

| Kind | When | Cover and every page | Indexed by search engines | Folder |
|---|---|---|---|---|
| release | Status Published, version = the latest published version | No mark | Yes | `/part-N/<version>/` |
| web edition | Unconfirmed Web Edition of the latest published version | "Unconfirmed web edition — not a DASH-IF publication; the published PDF is the specification" | No (`noindex`) | `/part-N/draft/` |
| candidate | Everything else: drafts, errata candidates, WG and Community Review | "Development candidate — not a DASH-IF publication" | No (`noindex`) | `/part-N/draft/` |

The mark is a banner at the top of the page and a line in the cover status box; in the PDF it is in the cover and in the foot of every page. A release carries none of them. `tests/test_publication.py` (class `Identity`) and `check_pdf.py` test this for the HTML and for each PDF.

**State on 2026-12-25.** The template shows one status set (the table above) and the versions above. Still not consistent:

| Item | Today | Proposal |
|---|---|---|
| Draft versions | Done in the template: Part 2 `5.0.0-draft.5`, Part 3 `5.0.0-draft.4`, Part 4 `5.0.0-draft.7`, Part 11 `5.0.0-draft.2`, Part 12 `5.0.0-draft.10`, from their `Revision` 0.N. The `.bs` files still say 0.N | Keep `Revision` 0.N until the old layout is retired (P-08); an errata candidate sets `version` in `parts.yaml`: `5.0.1-draft.1` (Part 1), `5.1.1-draft.1` (Part 7). The companion (Part 13) keeps `0.4` until its status is decided (P-10) |
| Web editions of published parts | `Revision` is the published version (5.0.0, 5.1.0); status Unconfirmed Web Edition | Unchanged. The cover and running header show the identity of the published PDF, for example `DASH-IF IOP-7 V5.1.0 (2026-11)`; the date of the last edit is shown separately |
| `!Document Status` lines of the `.bs` files | Eight different wordings, for example Part 1 "Working Draft 0.3" with `Revision` 5.0.0, Part 12 "Editor's candidate 0.9", Parts 6 and 9 without a number. Since editor decision D3 they name Annex Z of the next technical edition of Part 1 (a development candidate) and say that it is not part of the published 5.0.0. Only the old layout shows them | Remove them together with the other copied lines when the old layout is retired; the catalogue is the only source of status and version |
| `URL` lines of the `.bs` files | `https://dashif.org/Guidelines/iop-v5/<folder>.html`, which does not exist | The template build already replaces it with the permanent address. Change the lines when the old layout is retired |
| Document identity | Published PDFs: `DASH-IF IOP-7 V5.1.0 (2026-11)`. Template: the same form; drafts carry the day (`DASH-IF IOP-2 V0.5 (2026-12-24)`) | A published version carries year and month, as the published PDFs |

This replaces the version rules in `docs/governance/status-lifecycle.md` and in Annex Z.3 of earlier Part 1 drafts. Annex Z is not part of the published Part 1 5.0.0 (editor decision D3); the development candidate of the next technical edition carries the updated Annex Z.3, which needs Working Group agreement.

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

## Separation from the RAG corpus and research material

**Boundary.** The publication is made from three places only: `specs/` (the sources and `specs/_boilerplate/`, the shared legal text), `publication/` (catalogue, template, vendored Mermaid, anchors, redirects, tools) and the Git history (for dates and the commit). Everything else in the repository is authoring, research or validation material and is never read by a publication build: `rag/` (corpus, chunks, index, reports, knowledge base), `docs/` (including the editor-candidate and campaign reports), `tools/` (reconciliation, conformance), `archive/`, `dist-validation/`, `rag-authoring-starter/`, `mcp-server/`, `authoring/`. Neither are the licensed corpus (`IOP_CORPUS_DIR`) and the asset folders kept outside the repository. Released pages show none of it.

Four checks keep it that way:

| Check | What it catches | Where |
|---|---|---|
| `publication/tools/check_independence.py` | The build (all its Python processes, Bikeshed included) opening any file outside `specs/` and `publication/` in the repository, or in an asset folder or the corpus. An audit hook records every opened file | `build.yml`, for Parts 2 and 7; run for all 13 documents in campaign 11 |
| `tests/test_publication.py` (class `Separation`) | A publication tool that names a path under `rag/`, `archive/`, `research/`, `dist-validation/` or `_assets`; a Bikeshed source that includes such a file; a template that loads code from another server | `build.yml` |
| `tests/test_build_independence.py` | The same static check for `rag/` | Draft pull request #130 (branch `knowledge/verified-findings`), not on this branch |
| `assemble_site.py` | A built page whose visible text names a path under `rag/`. A release stops; a preview lists the pages | `build.yml`, every release |

To keep it that way:

- The licensed documents and everything derived from them (text, chunks, index) live outside the repository. The tools find them through an environment variable, `IOP_CORPUS_DIR`.
- Publication workflows use only `specs/`, `publication/` and `publication/tools/`.
- Specification text does not mention `rag/` paths or the authoring workspace. Some source folders still mention such paths, mostly in comments; the visible ones must go before a release of the part (`assemble_site.py` stops it).

## Decisions needed

Settled: independent versions per part and the base address `https://dashif.org/IOPv5/` (editor decision 2026-12-25), stable and historical addresses, explicit approval, separate previews. Open:

1. ~~Is `https://dashif.org/IOPv5/` the permanent base address?~~ Settled 2026-12-25: yes.
2. ~~Are drafts named after their target version?~~ Settled 2026-12-25 as independent versioning per part; the template applies `5.x.y-draft.N` as described above. The counter of a draft at its first public release is confirmed with the approval of that release.
3. Who approves a publication, and who confirms the deployment? Rule settled by D4: the editor of the part approves the content, the applicable DASH-IF authority the publication, a different authorised person the deployment. The people still have to be named ([SETTINGS-CHECKLIST.md](SETTINGS-CHECKLIST.md)).
4. Which drafts may be public at `/draft/`? Each one needs its own approval.
5. ~~Series name on the covers.~~ Settled by D1 (Campaign 12): "DASH-IF Interoperability Guidelines, Version 5" for new versions; reproductions keep "DASH-IF Interoperability Points;" (`series` per version in `parts.yaml`). The published PDFs say "DASH-IF Interoperability Points; Part N: …"; the template and the home page say "DASH-IF Interoperability Guidelines, Version 5". One of them should be used everywhere.
6. ~~Titles of Parts 5 and 6.~~ Settled by D1: each reproduction carries the title of the version it reproduces (`title` per version in `parts.yaml`). Published: "Ad Insertion in DASH" and "Content Protection". Catalogue, `.bs` files and the published Part 1: "Ad Insertion and Content Replacement" and "Content Protection and Security". A web edition should carry the title of the version it reproduces; the new titles can come with the next version.
7. Should the forwarding of the Timing Model (stage 2 above) follow the notice at all, and when?
8. Legal notices (P-06, P-07): the address of the IPR policy, and whether web editions and new versions carry the designation and notice of the published PDFs. Both variants are prepared (`legal` in `parts.yaml`); the default is the wording of the published PDFs. Campaign 12 (B1, qualification 3): the legal text of new editions needs the DASH-IF publication confirmation ([legal-and-licences.md](legal-and-licences.md)).
