# Part 1 Annex Z: proposed wording for the permanent publication

Campaign 11 closure, stream "content". Base: integration head dc8c258.

**What this is.** A proposed change to Part 1 Annex Z ("Document Status") for the **next version of
Part 1**, as a development candidate (`5.1.0-draft.1`). It is **not an erratum** of the published
version 5.0.0, and it is **not approved**: Annex Z is specification text, so the change needs
**Working Group agreement** (as `docs/publication/architecture.md`, "Status and version", already
says). The web edition of 5.0.0 on the integration branch is not changed by this proposal.

**Where it is applied.** Branch `campaign11/part01-next` (from dc8c258), kept separate from
`campaign11/content` and from the integration branch. It changes only the Part 1 sources, the
Part 1 entry of `publication/parts.yaml` (status Working Draft, `version: 5.1.0-draft.1`; the
`published` 5.0.0 entry with its PDF address and SHA-256 is unchanged) and adds a change history
row. Its build shows "Development candidate — not a DASH-IF publication" on the cover, in the
banner and in the foot of every PDF page.

**What it does not do.** It reopens no decision. It follows the settled architecture: the base
address `https://dashif.org/IOPv5/` and independent versioning per part (editor decision of
2026-12-25), immutable version archives, stable clause links, separate development candidates and
one source for HTML and PDF. Open publication decisions (who approves a release, which drafts may be
public, series name, titles, legal notices) are not decided by the wording: it says "approved by
DASH-IF" and describes where a candidate is shown, not whether a given candidate is shown.

## 1. Why Annex Z must change

Annex Z.1 to Z.3 describe a scheme that the publication architecture replaced:

| Current statement | Settled architecture | Source |
|---|---|---|
| Versions `0.x` (Working Draft), `0.8.x-wgr`, `0.9.x-pr`, `1.x` (Approved) (Z.1, Z.3) | Each part has its own `5.x.y`; candidates `5.x.y-draft.N` | `architecture.md`, "Status and version"; editor decision 2026-12-25 |
| "Living Document ... does not represent a final, approved specification" (Z.1) | A published version is fixed at `/part-N/<version>/` and never changes | `architecture.md`, "Version archives" |
| Status names Working Draft, WG Review, Community Review, Approved (Z.1, Z.2) | One status set: Working Draft, Unconfirmed Web Edition, WG Review, Community Review, Published, Superseded, Withdrawn | `architecture.md`, "Status and version" |
| `stable` branch, `v2-dev` branch, tags `v1.0-rc1`, `v1.0` (Z.2, Z.3) | `main` holds the drafts; tags `part-7/v5.2.0` and `part-7/v5.2.0-draft.3`; no `stable` branch ("never created and is not needed") | `architecture.md`, "Status and version", "Branches" |
| Preview at `https://dashif.org/IOPv5/previews/`; official publication at `https://dashif.org/Guidelines/iop-v5/` (Z.3) | Base `https://dashif.org/IOPv5/`; `https://dashif.org/guidelines/iop-v5/` is only the DASH-IF website page about IOP v5; previews never touch the public site | `architecture.md`, "Addresses", "Previews"; `parts.yaml` `site` and `website` |
| "release candidate" (Z.5.3) | Review versions are development candidates with a draft counter | `architecture.md`, "Status and version" |

Z.4 (issue reporting) and Z.5.1, Z.5.2, Z.5.4 and Z.5.5 do not contradict the architecture and are
unchanged. Z.5.5 step 4 (`build_all.py --out dist`) is still a valid build command.

## 2. Current wording

### 2.1 Source at 87e50e9

Quoted exactly from `specs/part01-overview/03-maintenance.inc.md` at commit 87e50e9 (the file is
identical at dc8c258). Clauses Z.1 to Z.3:

````html
<h3 class="no-num" id="living-document">Z.1 Living Document</h3>

This document is published as a <b>Living Document</b> (LD). A Living Document is
continuously updated as new content is added, issues are resolved, and the
technical community provides feedback. It does not represent a final, approved
specification.

The current status of each part is indicated by its version number in the Change
History table:

- <b>Working Draft (0.x)</b>: Content is being drafted and reviewed by the DASH-IF
    Technical Working Group. The document is open for community feedback but has
    not yet been formally approved.
- <b>WG Review (0.8.x-wgr)</b>: The Working Group has completed its internal review
    and the document is open for broader community review.
- <b>Community Review (0.9.x-pr)</b>: The document is open for public comment before
    final approval (public review).
- <b>Approved (1.x)</b>: The document has been formally approved by DASH-IF and
    represents a stable, normative specification. Only approved versions use
    version numbers 1.0 and above.


<h3 class="no-num" id="document-workflow">Z.2 Document Workflow</h3>

The DASH-IF IOP v5 document set follows this publication workflow:

1. <b>Working Draft</b>: Editors draft content in the `main` development branch.
    Issues and pull requests are tracked at
    [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues).
    Use the label or title prefix `[Part N]` (e.g. `[Part 2]`) to associate an
    issue with a specific part.
2. <b>WG Review</b>: The Working Group reviews the draft and resolves open issues.
    A release candidate is tagged on the `main` branch.
3. <b>Community Review</b>: The release candidate is published for public comment.
    A `stable` branch is created to maintain the approved version independently
    of ongoing development.
4. <b>Approved</b>: After community review, the document is formally approved and
    published as a stable release. The `stable` branch is updated; the `main`
    branch continues development of the next version.

<h3 class="no-num" id="stable-dev-branches">Z.3 Stable and Development Versions</h3>

DASH-IF IOP v5 uses a <b>two-branch model</b> to allow simultaneous maintenance of
a stable approved version and ongoing development of the next version:

- <b>`main` branch</b> — the development branch. All Working Draft content is
    authored here. The preview publication at
    [https://dashif.org/IOPv5/previews/](https://dashif.org/IOPv5/previews/)
    is built from `main`. Version numbers are `0.x` (Working Draft).
- <b>`stable` branch</b> — the approved/stable branch. When a version is formally
    approved, it is tagged (e.g. `v1.0`) and the `stable` branch is updated to
    that tag. The official publication at
    [https://dashif.org/Guidelines/iop-v5/](https://dashif.org/Guidelines/iop-v5/)
    is built from `stable`. Version numbers are `1.x` or higher.

<b>Typical workflow for a new version:</b>

1. Development continues on `main` (Working Draft, version `0.x`).
2. When ready for WG Review, a release candidate is tagged on `main`
    (e.g. `v1.0-rc1`).
3. After WG and Community Review, the approved version is tagged (e.g. `v1.0`)
    and the `stable` branch is fast-forwarded to that tag.
4. The official publication is updated from `stable`.
5. Development of the next version (`0.x` → `2.0-wip`) continues on `main`.

<b>Working on a new major version while maintaining a stable one:</b>

If a new major version (e.g. v2) needs to be developed while v1 remains stable:

1. Create a `v2-dev` branch from `main` for the new major version.
2. The `stable` branch continues to track the approved v1 content.
3. When v2 is approved, `stable` is updated to the v2 tag.

This model ensures that the official publication always reflects the latest
approved content, while editors can freely develop the next version without
affecting the stable publication.
````

Clause Z.5.3:

````html
<h4 class="no-num" id="contributing-wg-review">Z.5.3 During WG Review</h4>

When a part reaches WG Review status (release candidate tagged on `main`):

- <b>WG members</b> review the release candidate and file issues or pull requests
    for any remaining technical or editorial concerns.
- <b>Substantive changes</b> require a new release candidate; editorial corrections
    <span class=modal-keyword>may</span> be applied directly.
- The WG chair coordinates the review schedule and announces the review period
    via the DASH-IF mailing list and GitHub.
````

### 2.2 Published PDF

The published PDF `DASH-IF-IOP-Part1-v5.0.0.pdf` (SHA-256
`624e4b8c2fbf20096ba152aeca52062440e24d3a19ddd5e597c4dada2cca3bc4`, the value in `parts.yaml`) was
searched with PyMuPDF. It has 17 pages and two annexes only: "Annex A: DASH-IF Interoperability
Points" and "Annex X (informative): Change History". It contains no Annex Y or Z and none of the
strings "Annex Z", "Living Document", "stable", "two-branch", "0.x", "previews",
"Guidelines/iop-v5" or "Document Status". This agrees with the note at the head of Annex Z in the
source: "This annex, with all its clauses, is new since v5.0.0 and informative. It is not part of
the published version 5.0.0." There is therefore no published wording to quote, and the change
cannot be an erratum of 5.0.0: it belongs to the next version.

## 3. Proposed wording

As applied on `campaign11/part01-next` (commit 69c0860). The anchors `living-document`,
`document-workflow` and `stable-dev-branches` are kept, because other pages and the `!Document Status`
lines link to Annex Z; five anchors are new (`publication-addresses`, `publication-editions`,
`publication-links`, `publication-candidates`, `publication-source`). `check_anchors.py`: all 90
anchors of the latest published version of Part 1 kept. The note at the head of Annex Z is unchanged.

Clauses Z.1 to Z.3:

````html
<h3 class="no-num" id="living-document">Z.1 Versions and Status</h3>

Each part of DASH-IF IOP v5 is a separate document with its own version. The parts are
developed openly and are updated as content is added, issues are resolved and the
technical community provides feedback. A published version of a part, however, is fixed:
once published, it is not changed. Corrections and new content are published as a new
version of the part.

Each part carries a version number of the form `MAJOR.MINOR.PATCH`, independently of the
other parts. `MAJOR` is 5 for IOP v5. A new `MINOR` version contains technical changes; a
new `PATCH` version contains editorial corrections only.

- <b>Published versions</b> are numbered `5.x.y`, for example `5.1.0`.
- <b>Development candidates</b> carry the number of the version they are intended to
    become, followed by a counter: `5.x.y-draft.N`, for example `5.2.0-draft.3`. The
    counter increases with each candidate, through all review stages.

The status of a document is stated on its cover, separately from its version:

- <b>Working Draft</b>: being written; it can change at any time.
- <b>WG Review</b>: complete for this version and under review in the DASH-IF Technical
    Working Group.
- <b>Community Review</b>: stable and open for public comment.
- <b>Published</b>: approved by DASH-IF.
- <b>Unconfirmed Web Edition</b>: the web edition of a published version that its
    editors have not yet confirmed to match the published PDF. The published PDF is
    the specification.
- <b>Superseded</b>: replaced by a newer version and kept for reference.
- <b>Withdrawn</b>: no longer maintained or recommended.

Only a version with the status Published is a DASH-IF publication. Every other document is
marked "Development candidate — not a DASH-IF publication" (an unconfirmed web edition:
"Unconfirmed web edition — not a DASH-IF publication; the published PDF is the
specification") on its cover, in a banner on every web page and in the foot of every PDF
page.

<h3 class="no-num" id="document-workflow">Z.2 Document Workflow</h3>

Each part follows this publication workflow, independently of the other parts:

1. <b>Working Draft</b>: Editors draft content in the `main` development branch.
    Issues and pull requests are tracked at
    [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues).
    Use the label or title prefix `[Part N]` (e.g. `[Part 2]`) to associate an
    issue with a specific part.
2. <b>WG Review</b>: The Working Group reviews the draft and resolves open issues.
    The review version is tagged in the repository, for example `part-7/v5.2.0-draft.3`.
3. <b>Community Review</b>: The review version is made available for public comment as
    a development candidate.
4. <b>Published</b>: After community review, the version is formally approved by
    DASH-IF, tagged (for example `part-7/v5.2.0`) and published at its own address
    (see [[#stable-dev-branches]]). Development of the next version of the part
    continues on `main`.

<h3 class="no-num" id="stable-dev-branches">Z.3 Published Editions and Development Candidates</h3>

<h4 class="no-num" id="publication-addresses">Z.3.1 Addresses</h4>

All parts are published under the permanent base address
[https://dashif.org/IOPv5/](https://dashif.org/IOPv5/). Each part has its own addresses,
where `N` is the number of the part:

<table class="data">
  <caption>Addresses of the IOP v5 publication.</caption>
  <thead>
    <tr><th>Address<th>Content<th>Changes
  <tbody>
    <tr><td>`https://dashif.org/IOPv5/`<td>Home page with all parts, their latest published versions and their development candidates<td>With every release
    <tr><td>`https://dashif.org/IOPv5/part-N/`<td>The latest published version of Part N; for a part without a published version, the development candidate<td>When a new version of Part N is published
    <tr><td>`https://dashif.org/IOPv5/part-N/<version>/`, for example `https://dashif.org/IOPv5/part-7/5.1.0/`<td>One published version of Part N: its PDF and, where one exists, its HTML edition<td>Never
    <tr><td>`https://dashif.org/IOPv5/part-N/versions/`<td>The version history of Part N: every published version with its date, status and address<td>When a new version of Part N is published
    <tr><td>`https://dashif.org/IOPv5/part-N/draft/`<td>The current development candidate of Part N<td>With every update of the candidate
</table>

The page [https://dashif.org/guidelines/iop-v5/](https://dashif.org/guidelines/iop-v5/) of the
DASH-IF website describes IOP v5 and links to these addresses.

<h4 class="no-num" id="publication-editions">Z.3.2 Published Editions</h4>

A published version keeps its address permanently, and its content at that address is never
changed. A correction is published as a new version at a new address. The page of an earlier
version stays available and shows a notice that links to the latest version.

Versions that were published before the permanent site keep their original addresses; the
address of the version holds a copy of the same PDF.

<h4 class="no-num" id="publication-links">Z.3.3 Stable Document and Clause Links</h4>

Links to a part and to its clauses remain valid in later versions:

- `https://dashif.org/IOPv5/part-N/` always leads to the latest published version of the part.
- A link to a clause, such as `https://dashif.org/IOPv5/part-7/#scope` or
    `https://dashif.org/IOPv5/part-7/5.1.0/#scope`, keeps working: the identifier of a
    clause is kept in later versions or, where a clause is moved or renamed, the link is
    forwarded to the clause that replaces it.
- A citation that needs a fixed text uses the address of the version, for example
    `https://dashif.org/IOPv5/part-7/5.1.0/`.

<h4 class="no-num" id="publication-candidates">Z.3.4 Development Candidates</h4>

The development candidate of a part is shown at `https://dashif.org/IOPv5/part-N/draft/`,
marked as not being a DASH-IF publication (see [[#living-document]]), and is not indexed by
search engines. It is kept separate from the published editions: a development candidate is
never placed at the address of a published version, and development of the next version
does not change a published version.

<h4 class="no-num" id="publication-source">Z.3.5 Source and Formats</h4>

The HTML and the PDF edition of a version are generated from the same authoritative Bikeshed
source in the [IOPv5 repository](https://github.com/Dash-Industry-Forum/IOPv5). The PDF is
printed from the HTML edition and carries the same title, version, status and date.

Development takes place on the `main` branch. Each published version is identified by a tag
of the form `part-N/v<version>`, for example `part-7/v5.1.0`, and each review version by a
tag of the form `part-N/v<version>-draft.M`. Because each part is versioned and released on
its own, no separate stable branch is used. A part can be corrected while its next version is
developed: the correction is prepared on a maintenance branch and published as a new `PATCH`
version at its own address.
````

Clause Z.5.3:

````html
<h4 class="no-num" id="contributing-wg-review">Z.5.3 During WG Review</h4>

When a part reaches WG Review status (review version tagged in the repository, see [[#document-workflow]]):

- <b>WG members</b> review this version and file issues or pull requests
    for any remaining technical or editorial concerns.
- <b>Substantive changes</b> require a new review version (the draft counter increases); editorial corrections
    <span class=modal-keyword>may</span> be applied directly.
- The WG chair coordinates the review schedule and announces the review period
    via the DASH-IF mailing list and GitHub.
````

## 4. Rationale and source of each statement

| Clause | Proposed statement | Architecture source |
|---|---|---|
| Z.1 | Each part is a separate document with its own version | Editor decision 2026-12-25 (independent versioning); `architecture.md` "Status and version": "separately for each part" |
| Z.1 | A published version is fixed; corrections and new content are a new version | `architecture.md` "Version archives": "never changes once it is on the site"; "A correction is a new PATCH version" |
| Z.1 | `MAJOR.MINOR.PATCH`, MAJOR 5, MINOR technical, PATCH editorial | `architecture.md` "Status and version": "PATCH: editorial corrections. MINOR: technical changes. MAJOR stays 5 for IOP v5" |
| Z.1 | Published `5.x.y`; candidates `5.x.y-draft.N`, counter rising through all review stages | `architecture.md` "Status and version": "A draft is named after the version it will become, with a counter: `5.2.0-draft.3`. The counter keeps rising through all review stages"; `PUBLICATION-READINESS.md` item 2 |
| Z.1 | Status on the cover, separate from the version; the seven status names and meanings | `architecture.md` "Status and version", status table ("The status is a separate field") |
| Z.1 | Only Published is a DASH-IF publication; the two marks, on cover, banner and PDF page foot | `architecture.md` "Development candidate or publication" (kind table and "The mark is a banner ..."); `PUBLICATION-READINESS.md` item 5 |
| Z.2 | Workflow per part, independently | Editor decision 2026-12-25; `architecture.md` "Each document is released on its own" |
| Z.2 | Review version tagged `part-7/v5.2.0-draft.3`; published version tagged `part-7/v5.2.0` | `architecture.md` "Status and version": "Git tag for a published version ... Tag for a review version" |
| Z.2 | Published after community review, formally approved by DASH-IF, at its own address | Current Z.2 item 4 (kept); `architecture.md` "Approval": "Publish a version: DASH-IF approval" |
| Z.3.1 | Base `https://dashif.org/IOPv5/` | Editor decision 2026-12-25 (P-01); `parts.yaml` `site`; `PUBLICATION-READINESS.md` item 1 |
| Z.3.1 | Address table (`/`, `/part-N/`, `/part-N/<version>/`, `/part-N/versions/`, `/part-N/draft/`) with what changes | `architecture.md` "Addresses" table |
| Z.3.1 | `/part-N/` of a part without a published version leads to the candidate | `architecture.md` "Addresses": "If there is none, forwards to the draft" |
| Z.3.1 | `/part-N/<version>/` holds the PDF and, where one exists, the HTML | `architecture.md` "Addresses": "the PDF, and the HTML once a release of status Published is made from the sources" |
| Z.3.1 | `https://dashif.org/guidelines/iop-v5/` describes IOP v5 and links to the addresses | `architecture.md` "Target architecture" and "Addresses"; `parts.yaml` `website` |
| Z.3.2 | A version keeps its address and content permanently; correction = new version; old page shows a notice to the latest | `architecture.md` "Addresses" (bullets on older versions and `latest.js`), "Version archives" |
| Z.3.2 | Versions published before the permanent site keep their addresses; the version address holds a copy | `architecture.md` "Version archives": "The published PDFs keep their present addresses too ... the version folders hold copies checked against the SHA-256" |
| Z.3.3 | `/part-N/` always leads to the latest published version | `architecture.md` "Addresses"; settled direction "each part has a stable address for its latest version" |
| Z.3.3 | Clause links keep working: id kept, or forwarded when moved or renamed | `architecture.md` "Stable clause links" (`check_anchors.py`, `publication/anchors/moved.yaml`); `PUBLICATION-READINESS.md` item 6 |
| Z.3.3 | A citation that needs a fixed text uses the version address | `architecture.md` "Addresses": "A specification or MPD that cites IOP v5 uses the address with the version" |
| Z.3.4 | Candidate at `/part-N/draft/`, marked, not indexed, never at a version address | `architecture.md` "Addresses" and kind table (`noindex`, folder `/part-N/draft/`); `PUBLICATION-READINESS.md` item 5 |
| Z.3.5 | HTML and PDF from the same Bikeshed source; PDF printed from the HTML, same title, version, status and date | `architecture.md` "Target architecture" (sources in `specs/`); `PUBLICATION-READINESS.md` item 4 (`make_pdf.py`, `check_pdf.py`) |
| Z.3.5 | Development on `main`; tags; no `stable` branch, because each part is released on its own | `architecture.md` "Branches": "The `stable` branch described in Part 1 was never created and is not needed, because each part is released separately" |
| Z.3.5 | A correction is prepared on a maintenance branch and published as a new PATCH version | `architecture.md` "How the template finds the version", item 1 ("on the maintenance branch of an errata candidate"); "A correction is a new PATCH version" |
| Z.5.3 | "review version" instead of "release candidate"; a substantive change gives a new draft counter | `architecture.md` "Status and version" |

The wording uses no modal keyword of its own: Annex Z is informative. The one existing `may` in
Z.5.3 is unchanged.

## 5. Version of the candidate

`5.1.0-draft.1`. Annex Y and Annex Z are new content since 5.0.0, and the rewrite of Z.1 to Z.3 is
more than an editorial correction, so the next version is a MINOR version (`architecture.md`:
"MINOR: technical changes"). The errata candidate of Part 1 (`5.0.1-draft.1`, branch
`maintenance/part01-5.0.1-candidate`, not approved) is independent of it: if both are approved,
5.0.1 is published first and 5.1.0 includes its corrections. The Working Group may choose another
number when it takes up the candidate; only `parts.yaml` and the change history row change.

## 6. Build evidence on `campaign11/part01-next` (69c0860)

| Check | Result |
|---|---|
| `build_all.py --part part01-overview --template --die-on warning` | Built, 0 warnings |
| Cover | `DASH-IF IOP-1 V5.1.0-draft.1 (2026-12-25)`, "DEVELOPMENT CANDIDATE — NOT A DASH-IF PUBLICATION", status Working Draft, "To implement this part, use the published version V5.0.0 (PDF), 23 June 2022", "All versions of this document" |
| HTML | Banner "Development candidate — not a DASH-IF publication"; canonical `https://dashif.org/IOPv5/part-1/draft/`; `noindex` |
| `make_pdf.py` | 26 pages; the mark in the foot of every page |
| `check_pdf.py` | 1 PDF, 0 differences from the HTML |
| `check_anchors.py` | 90 anchors of the latest published version, all kept |
| `tests/test_publication.py` | 36 tests, OK |
| `check_links.py` | 48 files, no issues |

### Limitation of the template

The catalogue has one entry per part, and that entry describes one build. With the candidate entry,
the build of Part 1 is the development candidate `5.1.0-draft.1` at `/part-1/draft/`; the published
5.0.0 stays in the version catalogue (`published`, its PDF at `/part-1/5.0.0/`, the version history),
but the **unconfirmed web edition of 5.0.0 is not built from the same branch**. This is the same
arrangement as the errata candidates, which is why the candidate lives on its own branch: the
integration branch keeps the web edition of 5.0.0 unchanged. Showing a web edition of a published
version and a development candidate of the same part in one release would need a second build per
part in the template; that is not proposed here.

## 7. Next steps (not done)

- Working Group review and agreement of the wording (the decision is the WG's, not an editor
  erratum).
- After agreement: merge `campaign11/part01-next` through the normal pull request, or carry the
  three source changes into whichever branch prepares the next Part 1 version.
- With the next Part 1 version, the `!Document Status` and `!Contributing` lines of
  `part01-overview.bs` still link to `https://dashif.org/Guidelines/iop-v5/...`. Only the old layout
  shows them; they go when the old layout is retired (`architecture.md`, "State on 2026-12-25",
  P-08).
