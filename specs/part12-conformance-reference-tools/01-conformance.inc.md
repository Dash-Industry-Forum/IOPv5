<!--
  Part 12: Conformance and Reference Tools.
  Migrated from DASH-IF-IOPv5.0-Part12-DRAFT.docx.
  Provenance: dashif-iop-v5-part12-draft #3,#9..#17.
  Reference-implementation facts updated (2024-2025) from:
    - dash.js:  https://github.com/Dash-Industry-Forum/dash.js
    - livesim2: https://github.com/Dash-Industry-Forum/livesim2  (2nd-gen simulator)
  Editorial: the draft's "live source simulator" (livesim1) section is updated to
  livesim2; issue-tracker guidance points at active repositories.
-->

# Scope # {#scope}

The present document provides an overview of the DASH-IF reference and conformance
tools. In particular, it introduces the conformance software used to verify
service offerings, the [=dash.js=] reference client, the [=livesim2=] live source
simulator, and the DASH-IF test assets. It also describes how conformance
keywords used across the IOP parts are interpreted by these tools.

Any identified bugs or missing features <span class=modal-keyword>may</span> be submitted through the DASH-IF
IOPv5 issue tracker at
[https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues).
Use the label `Part 12` or the title prefix `[Part 12]:` to associate the issue
with this part. For issues related to other parts, use the corresponding label
or prefix (e.g. `[Part 2]:`, `[Part 4]:`).

# Terms and Definitions # {#terms}

: <dfn>DASH-IF Conformance Validator</dfn>
:: The DASH-IF open-source software that validates DASH Media Presentations
    (MPD, MPD updates, and Segment formats) against the requirements and
    recommendations of a DASH profile.
: <dfn>dash.js</dfn>
:: The DASH-IF JavaScript reference client for MPEG-DASH playback in browser
    environments supporting Media Source Extensions (MSE) and Encrypted Media
    Extensions (EME).
: <dfn>livesim2</dfn>
:: The second-generation DASH-IF live source simulator, which generates a
    wall-clock-synchronized, effectively infinite live stream by looping VoD DASH
    assets and rewriting timestamps.

# Conformance Interpretations # {#conformance-interpretations}

## Introduction ## {#conformance-intro}

This clause provides guidance on the contextual interpretation of the conformance
terms <span class=modal-keyword>shall</span>, <span class=modal-keyword>shall not</span>,
<span class=modal-keyword>should</span>, <span class=modal-keyword>should not</span>,
and <span class=modal-keyword>may</span>, beyond what is described in the ETSI
Drafting Rules, in terms of how the DASH-IF tools treat each keyword.

## Content Authoring ## {#conformance-authoring}

Where an IOP document associates a conformance keyword with a content-authoring
statement, the following applies:

- <span class=modal-keyword>shall</span> / <span class=modal-keyword>shall not</span>:
    the [=DASH-IF Conformance Validator=] provides a check and issues an <b>error</b>
    if the requirement is not fulfilled.
- <span class=modal-keyword>should</span> / <span class=modal-keyword>should not</span>:
    the validator provides a check and issues a <b>warning</b> if the recommendation
    is not fulfilled.
- <span class=modal-keyword>should</span> / <span class=modal-keyword>may</span>:
    where present, the validator's feature check <b>documents</b> the feature of the
    content (informational).

## Client Processing ## {#conformance-client}

Where an IOP document associates a conformance keyword with DASH client behaviour,
the following applies:

- <span class=modal-keyword>shall</span>: test content is provided for the rule
    and the reference client ([=dash.js=]) implements the feature.
- <span class=modal-keyword>shall not</span>: the reference client does not
    implement the feature.
- <span class=modal-keyword>should</span>: test content is provided and the
    reference client implements the feature unless there is a justification for
    not doing so.
- <span class=modal-keyword>should not</span>: the reference client does not
    implement the feature unless there is a justification for doing so.
- <span class=modal-keyword>may</span>: test content is provided and the reference
    client implements the feature where justified.

## Check classes and agreement status ## {#conformance-check-classes}

Issue: Proposed change PC-P12-01 (editors' proposal, not agreed). The interpretations above
assume that every content-authoring "shall" becomes a validator check. In the candidate check
list for Parts 2, 3 and 4 (304 checks), only part of the rules can be checked from an MPD.
Others need the media Segments, a comparison of MPD and Segments, a client, or a person. The
proposal below classifies each check. It also records the agreement status of its source, so
that a report does not present a draft rule as a conformance failure.

Each check of the [[#conformance-catalogue|check catalogue]] has one of the following classes:

- <b>MPD</b>: decided from the MPD (and its schema) alone.
- <b>Segment</b>: decided from the media Segments alone (for example the `sidx` box of an
    Indexed Self-Initializing Media Segment).
- <b>Cross-validation</b>: decided by comparing the MPD with the Segments, or successive MPDs
    of a dynamic presentation with each other and with time.
- <b>Client</b>: decided by observing a client with test content; not a validator check.
- <b>Manual</b>: decided by a person (operational practice, authoring choices); not automated.

Each check also carries the agreement status of the rule it tests:

- <b>agreed-published</b>: the rule comes from a published DASH-IF guideline and the IOP v5 text
    keeps its meaning;
- <b>agreed-cr</b>: the rule comes from an agreed DASH-IF change request that is not a published
    guideline (CR "Low-latency Modes for DASH" r8). This status stays separate from
    agreed-published until the approval of that change request is confirmed;
- <b>proposed</b>: the rule is editors' draft text;
- <b>provisional</b>: the rule depends on an open Working Group decision.

A validator reports a failed check as an error (for "shall") or a warning (for "should") only
for agreed-published checks, and for agreed-cr checks where the user asks for them. Failed
checks with any other status are reported as draft findings, together with their status and
the open decision.

## Check catalogue and identifiers ## {#conformance-catalogue}

Issue: Proposed change PC-P12-02 (editors' proposal, not agreed). The DASH-IF Conformance
Validator identifies its test cases by specification name, version, section and test text;
it has no stable test-case identifier. The proposal gives every check a stable statement
identifier, with these links:

<table class="data">
  <caption>Fields of a check catalogue entry (proposal).</caption>
  <thead>
    <tr><th>Field<th>Content
  <tbody>
    <tr><td>Statement ID<td>`P12-<part>-<class>-<nn>`, for example `P12-3-SEG-01`; never reused for a different rule
    <tr><td>Requirement IDs<td>The IOP v5 requirement identifiers the check tests (for example `P3-R018`), or none if the rule is not (yet) an IOP v5 requirement
    <tr><td>Clause<td>The anchor of the IOP v5 clause that states the rule
    <tr><td>Class<td>MPD, Segment, Cross-validation, Client or Manual
    <tr><td>Agreement status and decision<td>As defined in [[#conformance-check-classes]], with the open decision if any
    <tr><td>Local validator code<td>The finding code of the IOP v5 repository validator, if implemented
    <tr><td>Conformance Validator test case<td>Module, specification name and version, section and test text of the matching test case, with its coverage (covered, partial, missing, outside automated validation)
    <tr><td>Test vectors<td>At least one positive and one negative vector, with the expected result
</table>

A proof of concept of the identifiers, the agreement-aware report and the on-demand Segment
and cross-validation checks is in the IOP v5 repository under `tools/conformance/`.

# Conformance and Reference Tools # {#tools}

## Overview ## {#tools-overview}

DASH-IF leads the development of testing tools that support the development and
deployment of interoperable DASH-based streaming. These tools are publicly
available for community use and contribution, and are hosted under
[https://github.com/Dash-Industry-Forum](https://github.com/Dash-Industry-Forum).

An implementor or service provider for DASH Media Presentations is encouraged to
use the [=DASH-IF Conformance Validator=] to verify that a service conforms to
the requirements indicated by the Media Presentation, and to check playback with
the [=dash.js=] reference player. An implementor of a DASH client is encouraged
to use the relevant test assets for testing. As a necessary condition, test
assets must pass DASH-IF conformance validation.

Note: The relationships between the tools are shown in Figure 1.

<figure class="diagram" style="max-width:100%;overflow-x:auto;">
<pre class=mermaid>
%%{init: {'theme':'neutral','themeVariables':{'fontSize':'15px','fontFamily':'system-ui, Segoe UI, Arial, sans-serif','lineColor':'#333'},'flowchart':{'curve':'linear','nodeSpacing':55,'rankSpacing':80,'padding':14,'htmlLabels':true,'useMaxWidth':true,'wrappingWidth':200}}}%%
flowchart LR
    CA["Content author / service provider"] --> V["DASH-IF Conformance Validator"]
    V -->|errors / warnings| CA
    TA[Test assets] --> V
    TA --> P[dash.js reference player]
    LS[livesim2 live source simulator] --> P
    LS --> V
    P -->|playback verification| DEV["Client / player developer"]
    classDef box fill:#eef3f8,stroke:#33475b,stroke-width:1.4px,color:#1a2733;
    class CA,V,TA,P,LS,DEV box;
</pre>
<figcaption>DASH-IF conformance and reference tools and their relationships.</figcaption>
</figure>

## Conformance Validator ## {#tools-validator}

The [=DASH-IF Conformance Validator=] validates DASH Media Presentations against
the requirements and recommendations of a DASH profile. It covers the MPD (and
MPD updates) as well as the Segment formats, reporting expected and unexpected
behaviour observed in a Media Presentation that claims conformance to one or more
profiles. It therefore provides a test and validation environment for content
providers, service providers, and player developers.

Development of the validator began after the first edition of MPEG-DASH
[[!MPEGDASH]] and has been continuously updated for new features and newer
editions of the supported standards. It is open-source software, available on
GitHub at
[https://github.com/Dash-Industry-Forum/DASH-IF-Conformance](https://github.com/Dash-Industry-Forum/DASH-IF-Conformance),
and is hosted by DASH-IF at
[https://conformance.dashif.org](https://conformance.dashif.org).

Issue: Proposed change PC-P12-04 (editors' proposal, not agreed): describe the validator as it is.
A source review of the `development` branch at commit 59d220bc (2026-10-23) found:
- The validator is organised in modules (Global, DVB, HbbTV, Low Latency, IOP, CMAF, CTA WAVE,
    Dolby, WAVE HLS Interop). The user selects the modules; the profiles signalled in the MPD
    do not select them.
- Each test case is reported under a specification name, version and section, with a free-text
    description, and the result is PASS, FAIL, WARN or SKIP. Reports are JSON, from the web
    service or from the command line (`php artisan app:analyze-manifest`).
- The DASH-IF IOP module cites IOP v4.3. The Low Latency module cites the change request
    clause numbering. There is no IOP v5 context and no stable test-case identifier.
- Segment checks analyse only the first Segments of each Representation.

Issue: Defects found by running the validator were reported in the validator's repository
(issues 786, 787 and 788). Until the IOP v5 parts are agreed, Part 12 describes the validator
coverage of IOP v5 rules in the [[#conformance-catalogue|check catalogue]]. Part 12 does not
assume coverage that the validator does not have.

## Reference Player: dash.js ## {#tools-dashjs}

[=dash.js=] is a free, open-source MPEG-DASH player that serves as the JavaScript
reference client for implementing production-grade DASH players. It relies on
HTML5 media, Media Source Extensions (MSE) with the ISO BMFF byte-stream format,
and Encrypted Media Extensions (EME) as defined by the W3C.

It is available on GitHub at
[https://github.com/Dash-Industry-Forum/dash.js](https://github.com/Dash-Industry-Forum/dash.js)
and as an npm module (`dashjs`). Current entry points include:

- Documentation and quick-start:
    [https://dashif.org/dash.js/](https://dashif.org/dash.js/)
- Hosted reference player:
    [https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html](https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html)
- Samples:
    [https://reference.dashif.org/dash.js/latest/samples/](https://reference.dashif.org/dash.js/latest/samples/)

dash.js is released under the BSD licence, and issues are raised on GitHub.
Sample streams are included in a drop-down menu in the sample reference UI and
serve as inputs for implementing and verifying features.

## Live Source Simulator: livesim2 ## {#tools-livesim2}

[=livesim2=] is the second-generation DASH-IF live source simulator (superseding
the original `livesim`). It produces a wall-clock (UTC) synchronized, effectively
infinite linear stream of segments by looping input VoD DASH assets and rewriting
timestamps, so that an asset of duration *D* restarts every *D* relative to the
epoch. It is written in Go and compiles to a single binary that serves content
over a built-in HTTP/2 server, with optional automatic HTTPS via Let's Encrypt.

It is available on GitHub at
[https://github.com/Dash-Industry-Forum/livesim2](https://github.com/Dash-Industry-Forum/livesim2)
and hosted by DASH-IF at
[https://livesim2.dashif.org](https://livesim2.dashif.org).

Notable characteristics relevant to conformance testing:

- <b>Stateless, URL-parameterized generation.</b> Configuration is carried in the
    URL (in both MPD and segment requests), so the server can generate a large
    number of parameter variations without server-side state. Examples include
    `/segtimeline_1` (SegmentTimeline with `$Time$`), `/segtimelinenr_1`
    (SegmentTimeline with `$Number$`), and generated subtitles via
    `/timesubsstpp_en,sv` (`stpp`) or `/timesubswvtt_en,sv` (`wvtt`).
- <b>Deterministic time testing.</b> The `?nowMS=...` query parameter sets the
    reference wall-clock time for any request, enabling deterministic testing of
    time-dependent behaviour (segment availability, clock skew, early/late
    requests). A request that is too early or too late receives an HTTP 404 whose
    body reports by how much.
- <b>CMAF Ingest (v1.1).</b> livesim2 can act as a CMAF ingest source, pushing live
    segments to a destination via HTTP PUT, useful for testing ingest receivers.
- <b>Server-Guided Ad Insertion (SGAI).</b> livesim2 can signal SGAI using
    DASH 6th-edition *Alternative-MPD Replace* events.
- <b>Tooling.</b> A companion `dashfetcher` tool downloads DASH VoD assets (MPD and
    segments) for use as simulator input.

Note: Input VoD assets must be in the `isoff-live` profile (individual segment
files) using either SegmentTimeline with `$Time$` or SegmentTemplate with
`$Number$`, with additional constraints on segment-duration regularity.

## Test Assets and Test Cases ## {#tools-test-assets}

Test assets are essential to ensure large-scale interoperability. DASH-IF
maintains a Test Assets Database of test vectors covering a wide variety of
features — static and dynamic Media Presentations, on-demand and live services,
different media components and codecs, DRM protection, single- and multi-period
presentations, text tracks, captions and subtitles, and ad insertion.

The Test Assets Database is open source, split into a user-interface project and
a backend dataset:

- UI:
    [https://github.com/Dash-Industry-Forum/Test-Assets-UI-public](https://github.com/Dash-Industry-Forum/Test-Assets-UI-public)
- Dataset:
    [https://github.com/Dash-Industry-Forum/Test-Assets-Dataset-Public](https://github.com/Dash-Industry-Forum/Test-Assets-Dataset-Public)

It is hosted by DASH-IF at
[https://testassets.dashif.org](https://testassets.dashif.org). As a necessary
condition, test assets must pass DASH-IF conformance validation.

Note: CTA-WAVE test content is a common companion asset set and can be fetched
with `dashfetcher`; see [=livesim2=].

## Active local validator-start coverage ## {#tools-validator-start-coverage}

The following local MPD-level validator-start tools and fixtures are maintained
as implementation scaffolding for the current IOP v5 migration. These tools do
not replace the DASH-IF Conformance Validator; they provide deterministic local
checks and fixtures that can be promoted into the formal validator and test-asset
workflow.

<table class="data">
  <caption>Local validator-start coverage for active migration parts.</caption>
  <thead>
    <tr><th>Part<th>Validator-start tool<th>Fixture root<th>Planning/report reference<th>Runtime dependency
  <tbody>
    <tr>
      <td>Part 2 Core CMAF
      <td>`tools/validation/validate_part2_core_cmaf_mpd.py`
      <td>`specs/part02-core-cmaf/examples/`
      <td>`rag/reports/part02-core-cmaf-conformance-plan.md`
      <td>Segment parser for CMAF brands, chunks, and switching constraints.
    <tr>
      <td>Part 3 On-Demand
      <td>`tools/validation/validate_part3_on_demand_mpd.py`
      <td>`specs/part03-on-demand/examples/`
      <td>`rag/reports/part03-on-demand-conformance-plan.md`
      <td>dash.js seek and random-access playback checks.
    <tr>
      <td>Part 4 Live and Low-Latency
      <td>`tools/validation/validate_part4_live_mpd.py`
      <td>`specs/part04-live-low-latency/examples/`
      <td>`rag/reports/part04-live-low-latency-conformance-plan.md`
      <td>livesim2 deterministic live streams and dash.js live-edge behavior checks.
    <tr>
      <td>Part 5 Ad Insertion
      <td>`tools/validation/validate_part5_scte35_events.py`; `tools/validation/validate_part5_ad_content_mpd.py`; `tools/validation/validate_part5_if5_spliced_mpd.py`
      <td>`specs/part05-ad-insertion/examples/`
      <td>`rag/reports/part05-f0010-test-vector-inventory.md`; `rag/reports/part05-f0010-next-implementation-batch.md`
      <td>dash.js playback, livesim2 SGAI, and Part 6 EME/DRM coverage.
    <tr>
      <td>Part 9 Text
      <td>`tools/validation/validate_part9_text_mpd.py`
      <td>`specs/part09-text/examples/`
      <td>`rag/reports/part09-f0009-test-vector-inventory.md`
      <td>Segment parser and dash.js rendering/selection behavior checks.
</table>

Schema validity and IOP results are recorded separately for each example. `tests/mpd-schema-expectations.yaml` records whether an example is valid against the MPD schema of ISO/IEC 23009-1 (5th edition as baseline, 6th edition as an additional check), and `tests/mpd-expectations.yaml` records what its IOP v5 validator reports. A schema-valid MPD is not thereby IOP-conformant. An example that is rejected by its validator is not thereby schema-invalid. The `valid-*` examples of Parts 2, 3 and 4 are schema-valid in both editions and are accepted by their validators. The `invalid-*` examples break IOP rules on purpose. Where one of them is also schema-invalid, the schema errors are recorded as a defect of the example, not as part of the IOP result.

The roll-up dashboard for this local validator-start coverage is maintained in
`rag/reports/conformance-validator-start-dashboard.md`.

## Issue Tracking and Coordination ## {#tools-github}

DASH-IF maintains public issue trackers on GitHub for the IOP and the individual
tools; new work for IOP v5 is tracked at
[https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues),
and each reference tool uses the issue tracker of its own repository.

DASH-IF coordinates with other organizations and open-source projects to support
interoperable DASH deployment, including DVB, CTA WAVE, MPEG, ATSC, W3C, and
3GPP, as well as projects such as FFmpeg and GPAC.

## The Desired Approach for Interoperability ## {#tools-approach}

Effective interoperability balances good specifications, test and conformance
tools, reference implementations, open-source software, and lessons learned from
deployments. As a general model, a new feature is first added to a draft IOP
document (possibly by reference to or collaboration with the organization owning
a referenced specification, e.g. MPEG), then supported by test content, the
conformance validator, and the reference player, and finally — once all pieces
are complete — promoted to a fully supported feature. Intermediate steps <span class=modal-keyword>may</span>
involve one or more community-review rounds.

# Change History # {#change-history}

<table class="data">
  <caption>Part 12 change history.</caption>
  <thead>
    <tr><th>Version<th>Date<th>Change
  <tbody>
    <tr>
      <td>0.1
      <td>Initial
      <td>Migrated from the Part 12 draft; reference-tool sections updated to current dash.js and the second-generation livesim2 (CMAF Ingest, SGAI, stateless URL parameters).
    <tr>
      <td>0.2
      <td>Reconciliation
      <td>Added initial Part 9 text-track conformance mapping for CMAF text profiles, text/video Adaptation Set signalling, CTA 608/708, IMSC1, chunks/gaps, and client selection.
    <tr>
      <td>0.3
      <td>Reconciliation
      <td>Added initial Part 5 ad-insertion conformance mapping covering IF-3 through IF-9 validator, dash.js, livesim2, and test-asset expectations.
    <tr>
      <td>0.4
      <td>Reconciliation
      <td>Added initial Part 2 core CMAF and timing model conformance mapping (10 features: Period timing, segment addressing, clock sync, availability window, MPD updates, period connectivity, timing constraints, forbidden techniques, segment loss, stand-alone text). Added initial Part 4 live service conformance mapping (5 features: dynamic service requirements, MPD snapshot validity, segment-based updates, UTCTiming, live client joining).
    <tr>
      <td>0.5
      <td>Reconciliation
      <td>Added initial Part 3 on-demand service conformance mapping (6 features: static presentation requirements, determinable duration, full period coverage, on-demand profile, wall-clock-independent availability, multi-Period on-demand).
    <tr>
      <td>0.6
      <td>Reconciliation
      <td>Added initial Part 7 video conformance mapping (6 features: adaptation set signalling, color space, H.264/AVC, H.265/HEVC, Codec Registry compliance, scan type). Added initial Part 8 audio conformance mapping (5 features: adaptation set signalling, HE-AACv2, E-AC-3/AC-4 AudioChannelConfiguration, MPEG-H 3D Audio, Codec Registry compliance).
    <tr>
      <td>0.7
      <td>Proposal (not agreed)
      <td>Editors' proposals PC-P12-01 to PC-P12-04: check classes and agreement status; check catalogue and statement identifiers; coverage of the Part 2, 3 and 4 candidate checks by the Conformance Validator (59d220bc), by agreement status, with candidate mappings separated from executed checks; description of the validator as reviewed. Proof of concept in `tools/conformance/`.
    <tr>
      <td>0.7.1
      <td>Editorial (example fix)
      <td>The <code>valid-*</code> example MPDs of Parts 2, 3 and 4 made schema-valid (5th and 6th edition): integer <code>AdaptationSet@id</code> and <code>ServiceDescription@id</code>, <code>UTCTiming</code> after <code>Period</code>, <code>MPD@publishTime</code> added to the live example. Validator outcomes unchanged. Note on schema validity versus IOP results added.
</table>

# Conformance Mapping # {#conformance-mapping}

## Overview ## {#conformance-mapping-overview}

This clause provides initial conformance mapping tables for each IOP v5 part, identifying test and validation expectations for the DASH-IF Conformance Validator, dash.js reference player, and DASH-IF Test Assets Database. These tables are starting points for issue creation and test-asset planning.

Issue: Proposed change PC-P12-03 (editors' proposal, not agreed). The tables below describe the
<b>expected</b> checks. Where a row says "the validator checks", read "the validator is expected to
check". A comparison of the 304 candidate checks of Parts 2, 3 and 4 with the DASH-IF Conformance
Validator (commit 59d220bc) gives the following coverage. A check is "partial" if a related check
exists but is narrower, broader, gated on IOP v4.3 identifiers, or defective. It is "outside" if it
needs a client or a person.

<table class="data">
  <caption>Coverage of the Part 2, 3 and 4 candidate checks by the DASH-IF Conformance Validator (59d220bc).</caption>
  <thead>
    <tr><th>Part<th>Checks<th>Covered<th>Partial<th>Missing<th>Outside automated validation
  <tbody>
    <tr><td>Part 2<td>106<td>3<td>36<td>40<td>27
    <tr><td>Part 3<td>29<td>3<td>12<td>8<td>6
    <tr><td>Part 4<td>169<td>25<td>20<td>44<td>80
</table>

Of the 92 missing checks, 32 are permissions ("may"). They need a vector that shows no false
failure, not a positive check. The full mapping, with agreement status and the matching
validator test cases, is in `docs/reconciliation/part12/check-catalogue.csv`.

The same checks by agreement status of the requirement. Checks derived from the change request r8
stay separate from published ones until its status is confirmed. Part 3 identifiers are provisional
until registered; their basis is shown in brackets.

<table class="data">
  <caption>Coverage by agreement status (candidate mappings, from reading the validator source at 59d220bc).</caption>
  <thead>
    <tr><th>Agreement status<th>Checks<th>Covered<th>Partial<th>Missing<th>Outside automated validation
  <tbody>
    <tr><td>Published (IOP v4.3, Timing Model)<td>94<td>2<td>19<td>41<td>32
    <tr><td>Change request r8 (status pending)<td>74<td>16<td>9<td>8<td>41
    <tr><td>Proposed (editors' draft text)<td>107<td>10<td>28<td>35<td>34
    <tr><td>Provisional (Part 3; basis published)<td>11<td>1<td>3<td>4<td>3
    <tr><td>Provisional (Part 3; basis proposed)<td>18<td>2<td>9<td>4<td>3
</table>

A candidate mapping is not an executed check. The next table counts the checks for which a check
actually ran on a test vector: a validator test case that produced PASS, FAIL or WARN (not SKIP), a
finding code of the IOP v5 repository validators produced by a negative example in the test suite, or
the proof of concept in `tools/conformance/`. Executed does not mean the result was correct: some
executed validator test cases are affected by defects found in local runs.

<table class="data">
  <caption>Checks executed on test vectors (validator 59d220bc, IOP v5 repository validators, proof of concept), 2026-12-23.</caption>
  <thead>
    <tr><th>Agreement status<th>Checks<th>Mapped covered or partial<th>Validator executed<th>Repository validator executed<th>Proof of concept executed<th>Any executed
  <tbody>
    <tr><td>Published<td>94<td>21<td>16<td>24<td>0<td>31
    <tr><td>Change request r8<td>74<td>25<td>25<td>8<td>0<td>26
    <tr><td>Proposed<td>107<td>38<td>30<td>27<td>1<td>40
    <tr><td>Provisional<td>29<td>15<td>5<td>13<td>6<td>18
</table>

Schematron assertions of the validator report a result only when they fail, so a passing assertion
is not visible in a report; such rows count as executed only where a vector made them fail. The
repository validator counts for Parts 3 and 4 use the negative examples of the Part 3 and Part 4
drafts (pull requests 128 and 127).

## Initial Part 2 core CMAF and timing model conformance mapping ## {#tools-part2-timing-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 2 core CMAF and timing model requirements. This table is a
starting point for issue creation and test-asset planning; it does not by itself
define new Part 2 requirements.

<table class="data">
  <caption>Initial Part 2 core CMAF and timing model conformance mapping.</caption>
  <thead>
    <tr><th>Part 2 feature<th>Candidate check<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>Period timing (zero-duration, first/last period rules)
      <td>No Period has zero duration; in a static presentation the first Period starts at 0, the last Period has <code><b>Period</b>@duration</code> and <code><b>MPD</b>@mediaPresentationDuration</code>, if present, matches the end of the last Period; in a dynamic presentation the first Period does not start before the zero point.
      <td>Test assets should include static and dynamic presentations with correct Period timing, plus negative cases for zero-duration Periods and missing <code><b>Period</b>@duration</code> on the last static Period.
    <tr>
      <td>Segment addressing modes (indexed, explicit, simple)
      <td>Only the addressing modes of Part 2 are used, all Representations in an Adaptation Set use the same mode, and `@timescale` is present. Indexed addressing has a BaseURL and `SegmentBase@indexRange` and no `Initialization@sourceURL`. Explicit addressing has no `S@n`, no `SegmentTemplate@eptDelta` and a negative `S@r` only on the last `S` element. In a static presentation the SegmentTimeline covers the whole Period.
      <td>Test assets should cover all three addressing modes with correct and incorrect `@timescale` values, mixed-mode Adaptation Sets (negative), and negative cases with gaps or overlaps in the SegmentTimeline.
    <tr>
      <td>Clock synchronization (<b>UTCTiming</b>)
      <td>Dynamic presentations include at least one <b>UTCTiming</b> element using a scheme permitted by Part 2 (`http-xsdate`, `http-iso`, `http-head`, `direct`; also `http-ntp` in low-latency services).
      <td>Test assets should include dynamic presentations with each permitted <b>UTCTiming</b> scheme and a negative case with no <b>UTCTiming</b> element.
    <tr>
      <td>Availability window and time shift buffer
      <td><code><b>MPD</b>@suggestedPresentationDelay</code> is smaller than <code><b>MPD</b>@timeShiftBufferDepth</code>, and `@availabilityTimeOffset` values are consistent with the time shift buffer.
      <td>Test assets should include dynamic presentations with various `timeShiftBufferDepth` and `suggestedPresentationDelay` combinations, including boundary cases.
    <tr>
      <td>MPD updates (`minimumUpdatePeriod`, `publishTime`)
      <td><code><b>MPD</b>@publishTime</code> is present in dynamic presentations, <code><b>MPD</b>@minimumUpdatePeriod</code> is absent in static presentations, and successive MPD updates change SegmentTimeline and Period information only in the ways Part 2 permits. Checking updates needs a sequence of MPDs.
      <td>Test assets (via [=livesim2=]) should include MPD-controlled live services with regular MPD updates, end-of-live signalling (removal of `minimumUpdatePeriod`), and live-to-VoD conversion.
    <tr>
      <td>Period connectivity and continuity signalling
      <td>Period connectivity and period continuity (`urn:mpeg:dash:period-connectivity:2015`, `urn:mpeg:dash:period-continuity:2015`) are not both signalled for one Adaptation Set; the descriptor `@value` is the `Period@id` of an earlier Period, which contains an Adaptation Set with the same `@id` and the same set of `Representation@id` values; and the Representations use the same addressing mode in both Periods.
      <td>Test assets should include multi-Period presentations with period-connected and period-continuous Adaptation Sets, including negative cases for conflicting signalling.
    <tr>
      <td>Timing constraints (timescale, xs:duration)
      <td>No timescale or time value in the MPD exceeds 2<sup>53</sup> − 1, and no `xs:duration` value uses year or month units.
      <td>Test assets should include presentations with 90 kHz and other common timescales, plus negative cases with oversized timescale values and year/month duration units.
    <tr>
      <td>Forbidden techniques (`@presentationDuration`, `@availabilityTimeComplete`)
      <td>`@presentationDuration` is absent, and `@availabilityTimeComplete` is absent except with the value `false` on a SegmentTemplate or BaseURL that applies to a Low-Latency Chunked Adaptation Set of Part 4.
      <td>Test assets should include negative cases with these attributes present.
    <tr>
      <td>Segment loss handling (no missing content segments)
      <td>No Period signals "missing content segments" per [[!MPEGDASH]] clause 6.2.6; the segment references of a Representation leave no gaps and do not overlap (checkable from the MPD); and consecutive Media Segments contain consecutive media samples (needs the Media Segments).
      <td>Test assets should include multi-Period presentations that correctly handle representation gaps via Period splitting, and negative cases with missing segment signalling.
    <tr>
      <td>Stand-alone text track timing (`@presentationTimeOffset` absent)
      <td>Stand-alone IMSC1/WebVTT Representations do not carry `@presentationTimeOffset`.
      <td>Test assets should include stand-alone text track Representations with and without `@presentationTimeOffset` (negative case).
</table>

Issue: This Part 2 mapping is an initial source-level conformance inventory. The
checks it lists are candidates: most are not implemented in the
[=DASH-IF Conformance Validator=] (reviewed at commit 59d220b of its
`development` branch, December 2026). The local validator-start tool
`tools/validation/validate_part2_core_cmaf_mpd.py` implements the checks that can
be decided from a single MPD, and maps its findings to the Part 2 requirement
identifiers of `docs/reconciliation/part02/requirements.yaml` where Part 2 states the
rule; findings that check ISO/IEC 23009-1 rules directly have no identifier. Its
positive and per-rule negative examples are in
`specs/part02-core-cmaf/examples/`. The mapping should be reconciled with dash.js
sample coverage and the DASH-IF Test Assets Database before being treated as a
complete conformance plan.

## Initial Part 3 on-demand service conformance mapping ## {#tools-part3-ondemand-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 3 on-demand service requirements. This table is a starting
point for issue creation and test-asset planning; it does not by itself define
new Part 3 requirements.

<table class="data">
  <caption>Initial Part 3 on-demand service conformance mapping.</caption>
  <thead>
    <tr><th>Part 3 feature<th>Primary validation target<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>Static presentation requirements (`MPD@type="static"`, no `minimumUpdatePeriod`)
      <td>The [=DASH-IF Conformance Validator=] checks that `MPD@type="static"` presentations do not carry <code><b>MPD</b>@minimumUpdatePeriod</code>, <code><b>MPD</b>@timeShiftBufferDepth</code>, or <code><b>MPD</b>@suggestedPresentationDelay</code>.
      <td>Test assets should include static presentations with and without the forbidden dynamic attributes (negative cases).
    <tr>
      <td>Determinable presentation duration
      <td>The validator checks that the total presentation duration is determinable from <code><b>MPD</b>@mediaPresentationDuration</code> or from the sum of Period durations (last Period must have <code><b>Period</b>@duration</code>).
      <td>Test assets should include static presentations with explicit `mediaPresentationDuration`, with implicit duration from Period structure, and a negative case where the last Period lacks <code><b>Period</b>@duration</code>.
    <tr>
      <td>Full period coverage with media segments
      <td>The validator checks that every Representation in a static presentation provides enough Media Segments to cover the entire time span of its Period.
      <td>Test assets should include presentations where all Representations fully cover their Periods, plus negative cases with gaps or under-coverage.
    <tr>
      <td>On-demand profile (`@indexRange`, single `sidx`)
      <td>The validator checks that Representations using the DASH-IF On-Demand profile carry <code><b>SegmentBase</b>@indexRange</code> and that only a single `sidx` box is present.
      <td>Test assets should include on-demand profile Representations with correct `indexRange` signalling and negative cases with missing `indexRange` or multiple `sidx` boxes.
    <tr>
      <td>Segment availability independent of wall clock
      <td>The validator checks that static presentations do not use `@availabilityStartTime`-dependent segment availability (i.e., all segments are immediately available).
      <td>Test assets should include static presentations served from standard HTTP origins without time-gated availability.
    <tr>
      <td>Multi-Period on-demand (mixed profile)
      <td>The validator checks that multi-Period static presentations have explicit Period timing and that period-connected Adaptation Sets are correctly signalled per Part 2.
      <td>Test assets should include multi-Period on-demand presentations with period-connected and period-disconnected transitions, covering chapter-based and ad-insertion scenarios.
</table>

Issue: This Part 3 mapping is an initial source-level conformance inventory. It
should be reconciled with actual DASH-IF Conformance Validator coverage, dash.js
seek/random-access sample coverage, and the DASH-IF Test Assets Database before
being treated as a complete conformance plan. The corresponding local
validator-start tool is `tools/validation/validate_part3_on_demand_mpd.py`.

## Initial Part 4 live service conformance mapping ## {#tools-part4-live-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 4 live and low-latency service requirements. This table is a
starting point for issue creation and test-asset planning; it does not by itself
define new Part 4 requirements. The requirement identifiers are those of
`docs/reconciliation/part04/requirements.yaml`.

<table class="data">
  <caption>Initial Part 4 live service conformance mapping.</caption>
  <thead>
    <tr><th>Part 4 feature<th>Candidate check<th>Requirements<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>Dynamic service requirements (<code><b>MPD</b>@type</code>, `availabilityStartTime`, `publishTime`, `minimumUpdatePeriod`)
      <td><code><b>MPD</b>@type</code> is `dynamic`; <code><b>MPD</b>@availabilityStartTime</code> and <code><b>MPD</b>@publishTime</code> are present; <code><b>MPD</b>@minimumUpdatePeriod</code> is present when the end of the presentation is not known; the first Period does not start before the zero point. Checkable from one MPD.
      <td>P4-R004, P4-R014 to P4-R017
      <td>Test assets (via [=livesim2=]) should include dynamic presentations with all mandatory attributes, and negative cases with each attribute missing.
    <tr>
      <td>MPD snapshot validity and content add/remove rules
      <td>Successive MPD updates add Segment references only to the last Period, do not remove references before the `EarliestRemovalPoint`, remove expired references and Periods, and update <code><b>MPD</b>@publishTime</code>. Checking updates needs a sequence of MPDs.
      <td>P4-R033, P4-R034, P4-R039 to P4-R049
      <td>[=livesim2=] test streams should exercise MPD update cycles including content addition, expiry removal, and end-of-live signalling.
    <tr>
      <td>Segment-based MPD update signalling (<b>InbandEventStream</b>)
      <td><b>InbandEventStream</b> with `urn:mpeg:dash:event:2012` is signalled for the Adaptation Sets or Representations that carry MPD validity expiration events; in a low-latency service such streams should be present and `@value` is `1`. Whether events are carried needs the Media Segments.
      <td>P4-R057, P4-R058, P4-R087, P4-R088
      <td>Test assets should include segment-based MPD update streams with `urn:mpeg:dash:event:2012` events and corresponding <b>InbandEventStream</b> signalling.
    <tr>
      <td>Clock synchronization (<b>UTCTiming</b>)
      <td>A dynamic presentation should contain at least one <b>UTCTiming</b> element using a scheme of ISO/IEC 23009-1 (the live clause lists six schemes); a low-latency service shall contain one with a millisecond-accurate `http-xsdate`, `http-iso` or `http-ntp` scheme. The presence level and the set of schemes depend on the open Part 2 decision on clock synchronization; the check is not settled.
      <td>P4-R063, P4-R064, P4-R083
      <td>Test assets should cover each permitted scheme and a negative case with no <b>UTCTiming</b> element.
    <tr>
      <td>Low-latency service description
      <td>When <code><b>MPD</b>@profiles</code> contains the low-latency profile: a <b>ServiceDescription</b> with a <b>Latency</b>@target is present; a <b>PlaybackRate</b> element has `@min` or `@max`; a <b>LeapSecondInformation</b> element should be present.
      <td>P4-R075, P4-R077, P4-R081, P4-R084
      <td>Test assets should include low-latency services with and without each element.
    <tr>
      <td>Low-latency Adaptation Sets and producer reference time
      <td>Each media type has a Low-Latency Adaptation Set with a <b>ProducerReferenceTime</b> whose `@type` is `encoder` or `captured`, which contains a <b>UTCTiming</b> identical to one in the MPD, has `@wallClockTime`, and has `@presentationTime` equal to `@presentationTimeOffset` (or 0); the <b>UTCTiming</b> in the producer reference times is the same for all Low-Latency Adaptation Sets; the addressing uses `SegmentTemplate@duration` with `$Number$` or a SegmentTimeline. Whether the `prft` boxes match needs the Media Segments.
      <td>P4-R089, P4-R091, P4-R094 to P4-R098, P4-R101
      <td>Test assets should include low-latency services with Segment and Chunked Adaptation Sets, with `prft` boxes in the Segments.
    <tr>
      <td>Segment duration and resynchronization in low-latency services
      <td>In a Low-Latency Segment Adaptation Set the Segment duration does not exceed 50% (should not exceed 30%) of the target latency. In a Low-Latency Chunked Adaptation Set with more than one Representation the maximum Segment duration is smaller than the target latency, unless the lowest-bandwidth Representation has a <b>Resync</b> element with `@type` 1 or 2, `@marker` true and `@dT` at most the target latency; a <b>Resync</b> element should be assigned to each Representation.
      <td>P4-R107, P4-R112, P4-R117, P4-R118
      <td>Test assets should include chunked streams with and without <b>Resync</b> signalling, and with Segment durations around the limits.
    <tr>
      <td>Availability time offset and completeness in low-latency services
      <td>Not settled: the rules for `@availabilityTimeOffset` and `@availabilityTimeComplete` in Low-Latency Segment and Chunked Adaptation Sets depend on open decisions (Part 2 decision on `@availabilityTimeComplete`; Part 4 question on attributes at Representation level). Only the value of `@availabilityTimeOffset` is checked (a number or `INF`).
      <td>P4-R020, P4-R106, P4-R142, P4-R143
      <td>Test assets should include chunked streams with `@availabilityTimeOffset` on SegmentTemplate and BaseURL.
    <tr>
      <td>Live client joining and presentation delay
      <td>Client behaviour, not checkable from an MPD: [=dash.js=] exercises live-edge detection, `suggestedPresentationDelay` usage, and initial buffer fill before playout.
      <td>P4-R029 to P4-R031, P4-R069, P4-R144 to P4-R146
      <td>[=livesim2=] test streams should include presentations with and without `suggestedPresentationDelay`, covering normal join, late join, and seek-to-live-edge scenarios.
</table>

Issue: This Part 4 mapping is an initial source-level conformance inventory. The
checks it lists are candidates: whether the [=DASH-IF Conformance Validator=]
implements them has not been verified. The local validator-start tool
`tools/validation/validate_part4_live_mpd.py` implements the checks that can be
decided from a single MPD and names the requirement identifiers in each finding;
it leaves the rules that depend on open decisions unchecked. Its examples, including
one schema-valid negative example per rule, are in
`specs/part04-live-low-latency/examples/`.

## Initial Part 7 video conformance mapping ## {#tools-part7-video-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 7 video requirements. This table is a starting point for
issue creation and test-asset planning; it does not by itself define new Part 7
requirements.

<table class="data">
  <caption>Initial Part 7 video conformance mapping.</caption>
  <thead>
    <tr><th>Part 7 feature<th>Primary validation target<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>Video adaptation set signalling (`@par`, `@sar`, `@width`, `@height`, `@frameRate`)
      <td>The [=DASH-IF Conformance Validator=] checks that <code><b>AdaptationSet</b>@par</code>, <code><b>Representation</b>@sar</code>, and either `@width`/`@height`/`@frameRate` at adaptation set or Representation level (but not both) are present in video adaptation sets.
      <td>Test assets should include video adaptation sets with correct and incorrect signalling of `@par`, `@sar`, `@width`, `@height`, and `@frameRate`.
    <tr>
      <td>Color space signalling (Color Primaries, Transfer Characteristics, Matrix Coefficients)
      <td>The validator checks that Representations in the same video adaptation set do not differ in Color Primaries, Transfer Characteristics, or Matrix Coefficients, and that CICP descriptors are present when different adaptation sets use different color spaces.
      <td>Test assets should include SDR and HDR video adaptation sets with correct CICP descriptor signalling.
    <tr>
      <td>H.264/AVC codec signalling (`avc1`/`avc3`, `@codecs`, SPS/PPS storage)
      <td>The validator checks that H.264 Representations use permitted `@codecs` strings, that all Initialization Segments in the same adaptation set use the same sample description, and that bitstream-switching adaptation sets use `avc3`.
      <td>Test assets should include H.264 Representations with `avc1` and `avc3` sample descriptions, correct `@codecs` strings, and bitstream-switching adaptation sets.
    <tr>
      <td>H.265/HEVC codec signalling (`hvc1`/`hev1`, `@codecs`, VPS/SPS/PPS storage)
      <td>The validator checks that H.265 Representations use permitted `@codecs` strings, that all Initialization Segments in the same adaptation set use the same sample description, and that bitstream-switching adaptation sets use `hev1`.
      <td>Test assets should include H.265 Representations with `hvc1` and `hev1` sample descriptions, correct `@codecs` strings, and bitstream-switching adaptation sets.
    <tr>
      <td>DASH-IF Codec Registry compliance
      <td>The validator checks that `@codecs` strings for video Representations are registered in the DASH-IF Codec Registry (https://dashif.org/codecs/).
      <td>Test assets should include Representations with registered and unregistered `@codecs` strings (negative cases).
    <tr>
      <td>Scan type (`@scanType="progressive"`)
      <td>The validator checks that `@scanType` is absent or has the value `progressive`.
      <td>Test assets should include a negative case with `@scanType="interlaced"`.
</table>

Issue: This Part 7 mapping is an initial source-level conformance inventory. It
should be reconciled with actual DASH-IF Conformance Validator coverage, dash.js
sample coverage, and the DASH-IF Test Assets Database before being treated as a
complete conformance plan.

## Initial Part 8 audio conformance mapping ## {#tools-part8-audio-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 8 audio requirements. This table is a starting point for
issue creation and test-asset planning; it does not by itself define new Part 8
requirements.

<table class="data">
  <caption>Initial Part 8 audio conformance mapping.</caption>
  <thead>
    <tr><th>Part 8 feature<th>Primary validation target<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>Audio adaptation set signalling (`@lang`, `@audioSamplingRate`, <b>AudioChannelConfiguration</b>)
      <td>The [=DASH-IF Conformance Validator=] checks that <code><b>AdaptationSet</b>@lang</code> is present on every audio adaptation set, that `@audioSamplingRate` is present at adaptation set or Representation level (but not both), and that <b>AudioChannelConfiguration</b> is present with a valid `@schemeIdUri`.
      <td>Test assets should include audio adaptation sets with correct and incorrect signalling of `@lang`, `@audioSamplingRate`, and `AudioChannelConfiguration`.
    <tr>
      <td>HE-AACv2 codec signalling (`mp4a.40.2`, `mp4a.40.5`, `mp4a.40.29`)
      <td>The validator checks that HE-AACv2 Representations use permitted `@codecs` strings and SAP type 1.
      <td>Test assets should include HE-AACv2 stereo and multichannel Representations with correct `@codecs` strings.
    <tr>
      <td>Enhanced AC-3 / AC-4 <b>AudioChannelConfiguration</b> scheme
      <td>The validator checks that E-AC-3 and AC-4 Representations use `@schemeIdUri="tag:dolby.com,2014:dash:audio_channel_configuration:2011"` for `AudioChannelConfiguration`.
      <td>Test assets should include E-AC-3 and AC-4 Representations with correct and incorrect <b>AudioChannelConfiguration</b> signalling.
    <tr>
      <td>MPEG-H 3D Audio constraints (`mhm1.*`, `MHADecoderConfigurationRecord`)
      <td>The validator checks that MPEG-H Representations use permitted `@codecs` strings and that each Media Segment starts with a SAP of type 1.
      <td>Test assets should include MPEG-H 3D Audio Representations at LC Profile Levels 1, 2, and 3.
    <tr>
      <td>DASH-IF Codec Registry compliance
      <td>The validator checks that `@codecs` strings for audio Representations are registered in the DASH-IF Codec Registry (https://dashif.org/codecs/).
      <td>Test assets should include Representations with registered and unregistered `@codecs` strings (negative cases).
</table>

Issue: This Part 8 mapping is an initial source-level conformance inventory. It
should be reconciled with actual DASH-IF Conformance Validator coverage, dash.js
sample coverage, and the DASH-IF Test Assets Database before being treated as a
complete conformance plan.

## Initial Part 9 text-track conformance mapping ## {#tools-part9-text-conformance}

The following initial mapping identifies test and validation expectations for
DASH-IF IOP v5 Part 9 text, caption, and subtitle requirements. This table is a
starting point for issue creation and test-asset planning; it does not by itself
define new Part 9 requirements.

<table class="data">
  <caption>Initial Part 9 conformance mapping.</caption>
  <thead>
    <tr><th>Part 9 feature<th>Primary validation target<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>CMAF text media profiles
      <td>The [=DASH-IF Conformance Validator=] checks MPD `@mimeType`, `@codecs`, and CMAF brand/profile consistency where the required information is available.
      <td>Test assets should include IMSC1 Text (`im1t` / `stpp.ttml.im1t`), IMSC1 Image (`im1i` / `stpp.ttml.im1i`), WebVTT (`cwvt` / `wvtt`), and CTA 608/708 carried in video.
    <tr>
      <td>Text-track Adaptation Set signalling
      <td>The validator checks `@mimeType`, `@codecs`, `@lang`, <b>Accessibility</b>, and <b>Role</b> usage for text Adaptation Sets.
      <td>Test assets should cover subtitle, caption, and easy-reader signalling, including multiple alternative text Adaptation Sets that differ by language, role, accessibility, or codec.
    <tr>
      <td>CTA 608/708 in video tracks
      <td>The validator checks the presence and syntax of the video Adaptation Set <b>Accessibility</b> descriptor used for CTA 608/708 closed-caption signalling.
      <td>Test assets should include CEA-608 channel/language signalling such as `CC1=eng;CC3=spa`, single-language shorthand, and multi-channel cases where the language-only shorthand is not used.
    <tr>
      <td>IMSC1 storage and signalling
      <td>The validator checks MPD signalling for IMSC1 text tracks and the segment/package form where applicable.
      <td>Test assets should include ISO BMFF encapsulated IMSC1 and, where retained for compatibility, stand-alone XML file delivery.
    <tr>
      <td>Chunks and gaps
      <td>The validator checks that text tracks are not chunked in conflict with Part 9 guidance and that periods without text content still provide continuous segments with empty documents where required.
      <td>Test assets should include empty-document gaps and short-duration text segments that still conform to the IMSC1 Hypothetical Render Model.
    <tr>
      <td>Client text-track selection
      <td>[=dash.js=] and other reference clients exercise language, codec, <b>EssentialProperty</b>, <b>Role</b>, <b>Accessibility</b>, and `@selectionPriority` based text-track selection.
      <td>Test assets should include multiple selectable text tracks and negative-selection cases for unsupported descriptors, codecs, or languages.
</table>

Issue: This Part 9 mapping is an initial source-level conformance inventory. It
should be reconciled with actual DASH-IF Conformance Validator coverage, dash.js
sample coverage, and the DASH-IF Test Assets Database before being treated as a
complete conformance plan. The corresponding issue-ready coverage index is
maintained in `rag/reports/part09-f0009-issue-index.md`.

## Initial Part 5 ad-insertion conformance mapping ## {#tools-part5-ad-insertion-conformance}

The following initial mapping identifies validator, reference-client, livesim2,
and test-asset expectations for DASH-IF IOP v5 Part 5 ad insertion. This table
is a starting point for F-0010 issue creation and does not by itself define new
Part 5 requirements.

<table class="data">
  <caption>Initial Part 5 ad-insertion conformance mapping.</caption>
  <thead>
    <tr><th>Part 5 feature<th>Primary validation target<th>Reference/test asset expectation
  <tbody>
    <tr>
      <td>IF-3 opportunity metadata and SCTE-35 MPD Events
      <td>The [=DASH-IF Conformance Validator=] checks DASH EventStream syntax, event timing, `@presentationTime`, `@duration`, duplicate-event `@id` handling where feasible, and SCTE-35 event scheme usage.
      <td>Test assets should include SCTE-35 MPD Event examples for `time_signal()` plus `segmentation_descriptor()`, legacy `splice_insert()`, early termination, expected-duration correction, and duplicate-event filtering.
    <tr>
      <td>IF-4 DASH-IF ad content storage and Table 4 requirements
      <td>The validator checks ad-content MPD constraints including one static Period, <code><b>MPD</b>@profiles</code>, absent forbidden timing attributes, Period BaseURL usage, AssetIdentifier, EventStream/InbandEventStream presence, and CMAF profile compatibility.
      <td>Test assets should include DASH-IF ad content MPDs with multiple codecs/resolutions, Ad-ID and DASH-IF asset identifiers, slate content, and negative cases for forbidden attributes.
    <tr>
      <td>IF-5 MPD and segments with ad placements
      <td>The validator checks multi-Period MPD structure, Period start/duration rules, continuity/connectivity signalling, EventStream splitting/copying, UTCTiming expectations, and ad-content Period insertion constraints where mechanically testable.
      <td>Test assets should include SSAI multi-Period presentations for exact duration match, ad overrun/truncation, ad underrun/slate insertion, overlapping segment boundaries, and mixed main/ad Periods.
    <tr>
      <td>IF-6 ad metadata and DASH Callback Events
      <td>The validator checks event signalling syntax once the callback event scheme and payload rules are finalized; dash.js samples exercise event dispatch and callback timing.
      <td>Test assets should include inserted ad Periods with callback metadata aligned to Period and media timelines, including split/truncated ad cases.
    <tr>
      <td>IF-7 remote resolution and URL parameter decisioning
      <td>[=livesim2=] and [=dash.js=] exercise Server-Guided Ad Insertion and remote entity / Remote Period resolution; validator checks MPD syntax and remote-reference structure where applicable.
      <td>Test assets should include SGAI late-binding examples, URL-parameter decisioning, content-conditioning parameters, remote Period resolution, and re-decisioning after seek/rewind.
    <tr>
      <td>IF-8 ad tracking and measurement
      <td>Reference applications and dash.js samples exercise VAST tracking callbacks, Open Measurement SDK integration points, and alternative measurement metadata association.
      <td>Test assets should include VAST tracking events for impression/start/quartiles/complete and metadata mapping to inserted Periods after splitting or truncation.
    <tr>
      <td>IF-9 reference playback and decryption
      <td>dash.js validates playback behaviour across main/ad transitions using MSE and EME where encrypted assets are provided; validator checks MPD/content-protection signalling.
      <td>Test assets should include clear and encrypted multi-Period ad insertion cases, key changes at boundaries, compatible CMAF headers, and Part 6-aligned protection signalling.
</table>

Issue: This Part 5 mapping is an initial source-level conformance inventory. It
should be reconciled with actual DASH-IF Conformance Validator coverage, dash.js
SGAI/sample coverage, livesim2 SGAI support, and the DASH-IF Test Assets
Database before being treated as a complete conformance plan.

M1 synchronization note: execution has started for the Part 5 / F-0010 visual
review and validator-start work package. The current M1 checklist is tracked in
`rag/reports/part05-f0010-m1-visual-validator-start.md`.

Initial local validator tools, fixtures, and the explicit fixture inventory are
now available for the first three Part 5 validator buckets. The inventory is
maintained at `rag/reports/part05-f0010-test-vector-inventory.md`:

<table class="data">
  <caption>Initial Part 5 validator tool and fixture inventory.</caption>
  <thead>
    <tr><th>Bucket<th>Validator tool<th>Fixture directory<th>Status
  <tbody>
    <tr>
      <td>F-0010-A IF-3 SCTE-35 MPD Events
      <td>`tools/validation/validate_part5_scte35_events.py`
      <td>`specs/part05-ad-insertion/examples/scte35/`
      <td>MPD-level checks and initial SCTE-35 command-type parsing implemented.
    <tr>
      <td>F-0010-B IF-4 DASH-IF ad content MPD / Table 4
      <td>`tools/validation/validate_part5_ad_content_mpd.py`
      <td>`specs/part05-ad-insertion/examples/table4/`
      <td>Initial structural checks implemented.
    <tr>
      <td>F-0010-C IF-5 spliced-output MPD / Table 5
      <td>`tools/validation/validate_part5_if5_spliced_mpd.py`
      <td>`specs/part05-ad-insertion/examples/table5/`
      <td>Initial IF-5 multi-Period structural checks implemented.
</table>

Remaining Part 5 conformance synchronization items include:

- expand IF-3 SCTE-35 payload-aware checks and test vectors,
- expand IF-4 and IF-5 fixture coverage from aggregate negative fixtures to
  per-rule vectors,
- add IF-5 SSAI scenario/reference-client checks,
- add IF-7 SGAI/livesim2/dash.js checks,
- add IF-8 tracking sample checks,
- add IF-9 clear/encrypted playback checks.
