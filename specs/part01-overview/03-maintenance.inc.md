<!--
  Annexes Y and Z: how the document set is maintained.
  New since the published version 5.0.0 and informative. They come after the published
  annexes, so that published clause numbers and annex letters do not move.
  Statements with requirements are in docs/reconciliation/part01/proposals.md.
  Other parts link to the anchors document-status, contributing and contributing-pr.
-->

<h2 class="no-num" id="registries">Annex Y (informative): DASH-IF Registries</h2>

Note: This annex, with all its clauses, is new since v5.0.0 and informative. It is not part of the published version 5.0.0.

<h3 class="no-num" id="registries-overview">Y.1 Overview</h3>

DASH-IF maintains two publicly accessible registries that serve as authoritative
references for identifiers and codecs used in DASH-IF compliant services. These
registries are living documents, continuously updated as new values are registered
and existing entries are refined.

- <b>[DASH-IF Identifier Registry](https://dashif.org/identifiers/introduction/)</b>
    [[DASHIF-IDENTIFIERS]] — the authoritative registry of `@schemeIdUri` values,
    profile URIs, and other string identifiers used in DASH MPDs and media.
- <b>[DASH-IF Codec Registry](https://dashif.org/codecs/introduction/)</b>
    [[DASHIF-CODECS]] — the authoritative registry of `@codecs` strings and CMAF
    profiles for video and audio codecs supported in DASH-IF compliant services.

A proposal on how services and clients use the registries is with the Working Group.

<h3 class="no-num" id="identifier-registry">Y.2 DASH-IF Identifier Registry</h3>

<h4 class="no-num" id="identifier-registry-general">Y.2.1 General</h4>

The DASH-IF Identifier Registry at
[https://dashif.org/identifiers/introduction/](https://dashif.org/identifiers/introduction/)
provides the canonical `@schemeIdUri` values and other string identifiers used
across DASH MPD elements. The registry covers:

- <code><b>AudioChannelConfiguration</b>@schemeIdUri</code> — schemes for signalling audio
    channel layout (e.g. MPEG channel configuration, Dolby, DTS).
- <code><b>Role</b>@schemeIdUri</code> — schemes for Adaptation Set role descriptors
    (e.g. `urn:mpeg:dash:role:2011` for main, alternate, subtitle, etc.).
- <code><b>Accessibility</b>@schemeIdUri</code> — schemes for accessibility descriptors
    (e.g. closed captions, audio description, sign language).
- <code><b>EventStream</b>@schemeIdUri</code> — schemes for MPD and inband event streams
    (e.g. `urn:mpeg:dash:event:2012` for MPD validity expiry).
- <code><b>ContentProtection</b>@schemeIdUri</code> — DRM system identifiers
    (e.g. Common Encryption, Widevine, PlayReady, FairPlay).
- <b>Profile URIs</b> — URIs identifying DASH profiles and interoperability points
    (e.g. `http://dashif.org/guidelines/dash-if-ondemand`).
- <b>Supplemental and Essential Property descriptors</b> — `@schemeIdUri` values
    for MPD property descriptors.

The registry source data is maintained at
[https://github.com/Dash-Industry-Forum/Identifiers](https://github.com/Dash-Industry-Forum/Identifiers).

<h4 class="no-num" id="identifier-types-23009">Y.2.2 Identifier Types in ISO/IEC 23009-1</h4>

ISO/IEC 23009-1 [[!MPEGDASH]] defines several mechanisms for extensible
identification in DASH MPDs. The following identifier types are used throughout
the IOP v5 document set:

<table class="data">
  <caption>Key identifier types in ISO/IEC 23009-1 and their use in IOP v5.</caption>
  <thead>
    <tr><th>Identifier type<th>MPD attribute/element<th>Purpose<th>IOP v5 part(s)
  <tbody>
    <tr>
      <td>`@schemeIdUri` + `@value`
      <td><code><b>Role</b></code>, <code><b>Accessibility</b></code>, <code><b>AudioChannelConfiguration</b></code>, <code><b>EventStream</b></code>, <code><b>ContentProtection</b></code>, <code><b>SupplementalProperty</b></code>, <code><b>EssentialProperty</b></code>
      <td>Extensible scheme identification for descriptors and event streams
      <td>Parts 2, 6, 7, 8, 9, 10
    <tr>
      <td>`@codecs`
      <td><code><b>Representation</b></code>, <code><b>AdaptationSet</b></code>
      <td>Codec and profile identification string (RFC 6381 format)
      <td>Parts 7, 8, 9
    <tr>
      <td>`@mimeType`
      <td><code><b>Representation</b></code>, <code><b>AdaptationSet</b></code>
      <td>MIME type of the media container
      <td>Parts 7, 8, 9, 10
    <tr>
      <td>Profile URI
      <td><code><b>MPD</b>@profiles</code>, <code><b>AdaptationSet</b>@profiles</code>, <code><b>Representation</b>@profiles</code>
      <td>URI identifying a DASH profile or interoperability point
      <td>Parts 2, 3, 4
    <tr>
      <td>`@id`
      <td><code><b>Period</b></code>, <code><b>AdaptationSet</b></code>, <code><b>Representation</b></code>, <code><b>Event</b></code>
      <td>Local identifier within the MPD for cross-referencing
      <td>Parts 2, 4, 5
</table>

<h4 class="no-num" id="identifier-usage">Y.2.3 Using Identifiers in IOP v5</h4>

A proposal on the use of identifiers in the parts, in services and in clients is with the Working Group.

<h3 class="no-num" id="codec-registry">Y.3 DASH-IF Codec Registry</h3>

<h4 class="no-num" id="codec-registry-general">Y.3.1 General</h4>

The DASH-IF Codec Registry at
[https://dashif.org/codecs/introduction/](https://dashif.org/codecs/introduction/)
provides the canonical `@codecs` strings and CMAF profiles for video and audio
codecs supported in DASH-IF compliant services. The registry source data is
maintained at
[https://github.com/Dash-Industry-Forum/Codecs](https://github.com/Dash-Industry-Forum/Codecs).

<h3 class="no-num" id="registry-registration">Y.4 Registering New Identifiers and Codecs</h3>

<h4 class="no-num" id="registry-registration-general">Y.4.1 General</h4>

DASH-IF welcomes proposals for new identifiers and codec registrations from the
community. The registration process ensures that new values are reviewed for
technical correctness, uniqueness, and alignment with the DASH-IF IOP v5
framework.

<h4 class="no-num" id="register-identifier">Y.4.2 Registering a New Identifier</h4>

To propose a new `@schemeIdUri` value or other identifier for the DASH-IF
Identifier Registry:

1. <b>Submit a registration request</b> using the DASH-IF Identifier Registration
    Form at
    [https://docs.google.com/forms/d/e/1FAIpQLSfoMH4BL-1VwEpnVrYSnlvzwdO_7VAFeP1OfifxKW7nXVeWjg/viewform](https://docs.google.com/forms/d/e/1FAIpQLSfoMH4BL-1VwEpnVrYSnlvzwdO_7VAFeP1OfifxKW7nXVeWjg/viewform).
2. <b>Alternatively</b>, file an issue at the Identifiers repository:
    [https://github.com/Dash-Industry-Forum/Identifiers/issues](https://github.com/Dash-Industry-Forum/Identifiers/issues).
3. The DASH-IF Technical Working Group reviews the proposal and, if approved,
    adds the identifier to the registry.

Note: The Google Forms submission workflow is the current recommended entry
point. A more streamlined GitHub-based workflow is planned for a future update.

<h4 class="no-num" id="register-codec">Y.4.3 Registering a New Codec</h4>

To propose a new codec for the DASH-IF Codec Registry:

1. File an issue or pull request at the Codecs repository:
    [https://github.com/Dash-Industry-Forum/Codecs](https://github.com/Dash-Industry-Forum/Codecs).

A proposal on the conditions for a codec registration is with the Working Group.

<h2 class="no-num" id="document-status">Annex Z (informative): Document Status</h2>

Note: This annex, with all its clauses, is new since v5.0.0 and informative. It is not part of the published version 5.0.0.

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

<h3 class="no-num" id="issue-reporting">Z.4 Issue Reporting</h3>

A proposal on where issues are submitted is with the Working Group.

To associate an issue with a specific part, use one of the following conventions:

- <code><b>Label</b></code>: Apply the GitHub label `Part 1`, `Part 2`, etc. to the issue.
- <b>Title prefix</b>: Begin the issue title with `[Part N]:`, for example
    `[Part 2]: Clarify @timescale requirement for SegmentTemplate`.

<h3 class="no-num" id="contributing">Z.5 Contributing and Reviewing</h3>

<h4 class="no-num" id="contributing-general">Z.5.1 General</h4>

DASH-IF IOP v5 is developed openly on GitHub. Contributions and reviews are
welcome at all stages of the publication workflow. The primary mechanisms are
GitHub issues (for feedback and discussion) and pull requests (for editorial
contributions).

<h4 class="no-num" id="contributing-wd">Z.5.2 During the Working Draft Phase</h4>

While a part is at Working Draft status:

- <b>File an issue</b> at
    [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues)
    to report errors, raise technical questions, or propose new content. Use the
    title prefix `[Part N]:` to identify the relevant part.
- <b>Assign the issue</b> to the appropriate per-part GitHub Project under the
    [Dash-Industry-Forum organization](https://github.com/orgs/Dash-Industry-Forum/projects)
    (e.g. `Part 2: Core Principles and CMAF Mapping`). Each part has a dedicated
    project for tracking its open issues and work items.
- <b>Submit a pull request</b> against the `main` branch to propose editorial
    corrections, add missing content, or improve existing text.
- <b>Discuss</b> open issues in the GitHub issue tracker. The DASH-IF Technical
    Working Group reviews issues and pull requests on a regular basis.

<h4 class="no-num" id="contributing-wg-review">Z.5.3 During WG Review</h4>

When a part reaches WG Review status (release candidate tagged on `main`):

- <b>WG members</b> review the release candidate and file issues or pull requests
    for any remaining technical or editorial concerns.
- <b>Substantive changes</b> require a new release candidate; editorial corrections
    <span class=modal-keyword>may</span> be applied directly.
- The WG chair coordinates the review schedule and announces the review period
    via the DASH-IF mailing list and GitHub.

<h4 class="no-num" id="contributing-community-review">Z.5.4 During Community Review</h4>

When a part reaches Community Review status:

- <b>Anyone</b> <span class=modal-keyword>may</span> submit feedback by filing a GitHub issue at
    [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues).
    Use the label `Community Review` or the title prefix `[CR]:` to identify
    community review comments.
- <b>Pull requests</b> for editorial corrections are also welcome during this phase.
- The review period is announced on the DASH-IF website and mailing list. At the
    end of the review period, the WG resolves all open issues and, if no
    substantive changes are required, approves the document.

<h4 class="no-num" id="contributing-pr">Z.5.5 How to Submit a Pull Request</h4>

1. <b>Fork</b> the IOPv5 repository at
    [https://github.com/Dash-Industry-Forum/IOPv5](https://github.com/Dash-Industry-Forum/IOPv5).
2. <b>Create a branch</b> from `main` with a descriptive name (e.g.
    `fix-part2-timescale-clarification`).
3. <b>Make your changes</b> to the relevant `.inc.md` or `.bs` files in the
    `specs/` directory.
4. <b>Build locally</b> (optional but recommended) using
    `python publication/tools/build_all.py --out dist` to verify the changes
    compile without errors.
5. <b>Submit a pull request</b> against the `main` branch of the IOPv5 repository.
    Reference the issue(s) the PR addresses in the PR description.
6. <b>Assign the related issue(s)</b> to the appropriate per-part GitHub Project
    under the [Dash-Industry-Forum organization](https://github.com/orgs/Dash-Industry-Forum/projects).
7. The DASH-IF Technical Working Group reviews and merges approved pull requests.
