# Scope # {#scope}

This document is an informative companion to DASH-IF IOP v5. It lists the DASH features
that IOP v5 addresses, gives for each feature its support status, the part or external
specification that is authoritative for it and the related requirements and conformance
statements, and records the inconsistencies found between the parts. It specifies no
requirement.

# References # {#doc-references}

This document specifies no requirement and therefore has no normative references. It
cites for information:

- ISO/IEC 23009-1, *Dynamic adaptive streaming over HTTP (DASH) — Part 1: Media
    presentation description and segment formats*, and the MPD schemas of its editions
    ([[#dash-core-feature-timeline]]).
- DASH-IF IOP v5 Parts 1 to 12 ([[#iopv5-parts]]).
- The DASH-IF-IOP extension specifications listed in [[#dash-if-iop-extensions]] and the
    external specifications named in the assignments ([[#feature-assignments]]).
- The DASH-IF reference tools listed in [[#reference-tools]].

# Terms and Definitions # {#terms}

- **Feature**: a named interoperability capability, as described in [[#feature-model]].
- **Owning part** (home): the clause of an IOP v5 part that is authoritative for a feature
    ([[#record-fields]]).
- **Assignment**: part, external specification, not supported or future enhancement
    ([[#feature-assignments]]).
- **Coverage verdict**: the strength of the coverage of a feature by requirements and
    Part 12 statements ([[#coverage-matrix]]).
- **Pn#anchor**: the clause with the anchor *anchor* in IOP v5 Part *n*.

# Introduction # {#introduction}

This part is informative. It answers one question that no other part answers: which
DASH feature is supported by DASH-IF IOP v5, with which constraints and exceptions, and
where the text that states them is. The requirements themselves are stated only in the
owning parts; this part points to them by anchor and does not restate them.

This part is also the living feature coverage and traceability document of IOP v5
(editor direction A of 2026-12-24: "Review the Part 13 feature inventory comprehensively.
Use it to reconcile supported DASH features, interoperability constraints, exceptions and
coverage across the twelve parts"). Revision 0.4 reviews the sources of Parts 1 to 12 at
commit `34c82df`, which contains Part 2 revision 0.5, Part 3 revision 0.4, Part 4 revision
0.7, Part 11 revision 0.2 and Part 12 revision 0.9. It assigns every feature to an
authoritative part, an external specification, the category "not supported" or a future
enhancement ([[#feature-assignments]]), traces each feature to requirement identifiers and
Part 12 statements with a coverage verdict ([[#coverage-matrix]]), and records the
consistency review of all records ([[#consistency-review]]). The procedure that keeps the
inventory current is in [[#maintenance-workflow]]. Changes that the parts still have to make
are listed in [[#cross-part-inconsistencies]] and are resolved in the owning parts.

The inventory uses the feature structure of the MPD schema of ISO/IEC 23009-1 (6th
edition, 2026) as its backbone, and adds addressing modes, profiles, descriptor and event
schemes, timing and low-latency features, CMAF media profiles, content protection and
delivery features. No text of ISO/IEC 23009-1 is reproduced; clause numbers of ISO/IEC
23009-1 are not given because they have not been checked against the 2026 edition.

# Feature model # {#feature-model}

A feature is a named interoperability capability that can be described by one or more of:

- MPD signalling;
- inband signalling;
- HTTP signalling;
- content offering requirements and recommendations;
- client requirements and recommendations;
- reference-tool support;
- executable examples;
- conformance or validation coverage.

Features are not examples. Examples instantiate one or more features.

## Granularity ## {#feature-granularity}

The inventory distinguishes three levels.

<dl>
  <dt>Feature</dt>
  <dd>A recognizable interoperability capability, such as low-latency live services, Period connectivity, content protection or inband events.</dd>

  <dt>Sub-feature</dt>
  <dd>A feature component with independent signalling or client behavior, such as a <b>UTCTiming</b> scheme, ProducerReferenceTime, the Resync element, a CMAF media profile or W3C Clear Key. Sub-features that a part constrains separately have their own record.</dd>

  <dt>Option</dt>
  <dd>A parameterization of a feature or sub-feature, such as a target latency, chunk duration, codec, language or role. Options have no record.</dd>
</dl>

## Record fields ## {#record-fields}

Each record of [[#feature-inventory]] has these fields:

<dl>
  <dt>Feature ID</dt>
  <dd>A stable identifier. Identifiers of the earlier seed are kept where the feature is the same (for example <code>dynamic-mpd-live</code>, <code>utc-timing</code>, <code>cmaf-chunked-delivery</code>); the earlier seed inventory uses the record identifiers and lists replaced seed identifiers as <code>previous_ids</code>. Each record has the anchor <code>feature-</code> followed by its identifier.</dd>

  <dt>Status</dt>
  <dd>The IOP v5 support status, see [[#support-status]].</dd>

  <dt>Home</dt>
  <dd>The owning part and the anchor of the clause that states the main constraints. For a feature assigned to an external specification, the IOP v5 clause that points to it; "none" if no part has text.</dd>

  <dt>Assignment</dt>
  <dd>Exactly one of: an IOP v5 part (the home clause is authoritative), an external specification (named with its edition, or "edition to be verified"), not supported in IOP v5 (with a one-line rationale; this is not a prohibition: MPEG-DASH permits the feature, content can use it outside the IOP v5 claim, and IOP v5 clients need not support it), or future enhancement (with the target part and work item). See [[#coverage-matrix]].</dd>

  <dt>Constraints and exceptions</dt>
  <dd>A short summary with the anchors of the clauses that state the constraints, and any CMAF exception or exclusion of Part 2.</dd>

  <dt>Also in</dt>
  <dd>Other clauses that mention or constrain the feature. They are found by a search of the built sources, so they show where a change of the feature has to be checked, not that the clause adds a requirement.</dd>

  <dt>Part 12 statements</dt>
  <dd>The number of active statements of the Part 12 check catalogue (proposed statement identifiers) that test a requirement of the feature in Parts 2 to 4, or that name the feature in their <code>feature_ids</code>, with their coverage by the DASH-IF Conformance Software. Retired statements and statements of retired requirements are not counted. The identifiers are in the review table.</dd>
</dl>

## Support status ## {#support-status}

<table class="data" id="table-support-status">
  <caption>Support status values.</caption>
  <thead><tr><th>Status<th>Meaning
  <tbody>
    <tr><td>supported<td>IOP v5 uses the feature as ISO/IEC 23009-1 or the referenced specification defines it, with no or only general constraints.
    <tr><td>constrained<td>IOP v5 permits the feature with restrictions or additions beyond ISO/IEC 23009-1.
    <tr><td>excluded<td>IOP v5 forbids the feature, explicitly or by allowing only other options.
    <tr><td>not addressed<td>No IOP v5 part has text on the feature. A client or service that uses it relies on ISO/IEC 23009-1 alone; interoperability is not described by DASH-IF. Each such feature is assigned as not supported or as a future enhancement ([[#feature-assignments]]).
</table>

A requirement stated by an IOP v5 part, including a recommendation ("should"), is a
restriction or addition in the sense of "constrained". A feature that an IOP v5 part only
points to, without a requirement of its own or with a requirement that only delegates to the
referenced specification ("as specified in"), is "supported".

## CMAF assumption ## {#cmaf-assumption}

CMAF is the assumed media format of IOP v5, but it is not universally mandatory. CMAF
container compliance is generally sufficient; media-specific constraints and explicitly
identified media profile requirements still apply. Part 2 lists the permitted exceptions
(features used without CMAF, or with CMAF only in part) and the exclusions (non-CMAF
features that IOP v5 does not use) in its clause on CMAF exceptions; each of them is
listed in [[#cmaf-exceptions]] and marked in its record.

# Feature sources # {#feature-sources}

## IOP v5 parts ## {#iopv5-parts}

Features are defined, constrained or referenced by the following parts. The scope column
reflects the text of each part at the reviewed commit.

<table class="data">
  <thead>
    <tr>
      <th>Part</th>
      <th>Scope in the reviewed text</th>
      <th>Homes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part01-overview.html">Part 1 — Overview, Architecture and Interfaces</a></td>
      <td>Architecture, HTTP protocol requirements, interoperability points, DASH-IF identifiers.</td>
      <td>HTTP byte ranges and status handling, legacy interoperability points.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html">Part 2 — Core Principles and CMAF Mapping</a></td>
      <td>CMAF mapping and exceptions, the DASH-IF Timing Model, addressing modes, segment availability, gaps, Period connectivity and splitting, static and dynamic services, clock synchronization, forbidden techniques.</td>
      <td>The common technical reference: timing, addressing, availability, clock synchronization and CMAF exceptions.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part03-on-demand.html">Part 3 — On-demand Services</a></td>
      <td>Static MPDs, on-demand profiles, mixed on-demand content, seeking and trick modes, conversion of live MPDs to on-demand MPDs.</td>
      <td>On-demand profiles; DASH-IF On-Demand and Mixed On-Demand identifiers.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html">Part 4 — Live and Low-Latency Services</a></td>
      <td>Dynamic MPDs, availability window, MPD updates and their constraints, end of live, robustness, conversion of live services to VoD, low-latency service offering and client.</td>
      <td>Live-specific and low-latency provisions.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part05-ad-insertion.html">Part 5 — Ad Insertion and Content Replacement</a></td>
      <td>Ad insertion architecture and interfaces, ad content format, MPD proxy operation.</td>
      <td>Server-side ad insertion, ad content profile, AssetIdentifier.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part06-content-protection.html">Part 6 — Content Protection and Security</a></td>
      <td>Common Encryption in CMAF, MPD signalling of DRM systems, Clear Key, key rotation, HTTPS, ECCP.</td>
      <td>All content protection features.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part07-video.html">Part 7 — Video</a></td>
      <td>Video tracks and switching sets, video signalling, HDR metadata, LCEVC.</td>
      <td>Video media profiles and descriptors.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part08-audio.html">Part 8 — Audio</a></td>
      <td>Audio CMAF media profiles, audio signalling, NGA Preselections.</td>
      <td>Audio media profiles, Preselections.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part09-text.html">Part 9 — Text</a></td>
      <td>Text CMAF media profiles, captions in video.</td>
      <td>IMSC1, WebVTT, CTA-608/708.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part10-events.html">Part 10 — Events</a></td>
      <td>MPD and inband events, timed metadata, client processing.</td>
      <td>Event features and DASH event schemes.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html">Part 11 — Additional Functionalities</a></td>
      <td>Trick modes and thumbnail tracks; the boundary with Part 10 for metadata tracks; MPD Patch, CMCD, Content Steering, URL query and header parameters, MPD anchors and restart by reference.</td>
      <td>Trick modes, thumbnail tracks; IOP v5 pointers to the external specifications of the functionalities by reference.</td>
    </tr>
    <tr>
      <td><a href="https://dashif.org/Guidelines/iop-v5/part12-conformance-reference-tools.html">Part 12 — Conformance and Reference Tools</a></td>
      <td>Conformance interpretation, check classes and catalogue, reference tools.</td>
      <td>No feature; checks for the features of Parts 2 to 5, 7, 8 and 9.</td>
    </tr>
  </tbody>
</table>

## DASH-IF-IOP extension specifications ## {#dash-if-iop-extensions}

Some features are defined as standalone extension specifications in
[Dash-Industry-Forum/DASH-IF-IOP](https://github.com/Dash-Industry-Forum/DASH-IF-IOP). The
table gives their status in IOP v5.

<table class="data">
  <thead>
    <tr>
      <th>DASH-IF-IOP folder</th>
      <th>Feature</th>
      <th>Inventory record</th>
      <th>IOP v5 status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/cmcd"><code>specs/cmcd</code></a></td>
      <td>Common Media Client Data (CMCD).</td>
      <td><a href="#feature-cmcd"><code>cmcd</code></a></td>
      <td>By reference to CTA-5004 (<a href="https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#cmcd">Part 11</a>).</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/content-steering"><code>specs/content-steering</code></a></td>
      <td>Content Steering.</td>
      <td><a href="#feature-content-steering"><code>content-steering</code></a></td>
      <td>By reference to ETSI TS 103 998 (<a href="https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#content-steering">Part 11</a>).</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/l3d"><code>specs/l3d</code></a></td>
      <td>Fast tune-in for low-latency services (L3D).</td>
      <td><a href="#feature-fast-switching"><code>fast-switching</code></a></td>
      <td>Placeholder in Part 4.</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/lc-evc"><code>specs/lc-evc</code></a></td>
      <td>MPEG-5 Part 2 LCEVC carriage.</td>
      <td><a href="#feature-lcevc"><code>lcevc</code></a></td>
      <td>Incorporated in Part 7.</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/live2vod"><code>specs/live2vod</code></a></td>
      <td>Conversion of live services to VoD (pre-published).</td>
      <td><a href="#feature-live-to-vod"><code>live-to-vod</code></a></td>
      <td>Incorporated in Parts 2, 3 and 4 (direction C).</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/mpd-patch"><code>specs/mpd-patch</code></a></td>
      <td>MPD Patching.</td>
      <td><a href="#feature-mpd-patching"><code>mpd-patching</code></a></td>
      <td>Not profiled; by reference to ISO/IEC 23009-1 with one requirement (<a href="https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#mpd-patch">Part 11</a>).</td>
    </tr>
    <tr>
      <td><a href="https://github.com/Dash-Industry-Forum/DASH-IF-IOP/tree/master/specs/varsub"><code>specs/varsub</code></a></td>
      <td>MPD Variable Substitution.</td>
      <td><a href="#feature-varsub"><code>varsub</code></a></td>
      <td>By reference to the ISO/IEC 23009-1 flexible insertion of URL parameters (<a href="https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#url-parameters">Part 11</a>).</td>
    </tr>
  </tbody>
</table>

## Reference tools ## {#reference-tools}

The [dash.js sample catalog](https://reference.dashif.org/dash.js/latest/samples/) and the
[livesim2](https://github.com/Dash-Industry-Forum/livesim2) live source simulator are used
as support lenses, not as feature definitions. The lens of the seed records is kept
below; it has not been checked against the current tool versions. The seed now uses the
record identifiers; the earlier seed identifiers are given in brackets.

<table class="data" id="table-tool-lens">
  <caption>Reference-tool lens of the seed records.</caption>
  <thead><tr><th>Inventory record<th>dash.js and livesim2 lens
  <tbody>
    <tr><td><a href="#feature-dynamic-mpd-live"><code>dynamic-mpd-live</code></a><td>dash.js Live samples; livesim2 dynamic live streams.
    <tr><td><a href="#feature-simple-addressing"><code>simple-addressing</code></a> (seed <code>segmenttemplate-number</code>)<td>livesim2 default addressing mode.
    <tr><td><a href="#feature-explicit-addressing"><code>explicit-addressing</code></a> (seed <code>segmenttimeline-time</code>)<td>livesim2 <code>segtimeline_1</code>; executable Part 4 example.
    <tr><td><a href="#feature-utc-timing"><code>utc-timing</code></a><td>livesim2 <code>utc_direct</code>; executable Part 4 example.
    <tr><td><a href="#feature-availability-time-offset"><code>availability-time-offset</code></a><td>dash.js Live sample; livesim2 <code>ato</code>; executable Part 4 examples.
    <tr><td><a href="#feature-low-latency-live"><code>low-latency-live</code></a><td>dash.js low-latency test player; livesim2 <code>chunkdur</code>, <code>ato</code>, <code>ltgt</code>.
    <tr><td><a href="#feature-service-description-latency"><code>service-description-latency</code></a><td>dash.js ServiceDescription settings; livesim2 <code>ltgt</code>.
    <tr><td><a href="#feature-cmaf-chunked-delivery"><code>cmaf-chunked-delivery</code></a><td>dash.js low-latency playback; livesim2 <code>chunkdur</code>.
    <tr><td><a href="#feature-mpd-patching"><code>mpd-patching</code></a><td>dash.js MPD patching sample.
    <tr><td><a href="#feature-cmcd"><code>cmcd</code></a><td>dash.js CMCD samples; HTTP request observability.
    <tr><td><a href="#feature-content-steering"><code>content-steering</code></a><td>dash.js Content Steering support.
    <tr><td><a href="#feature-content-protection"><code>content-protection</code></a><td>dash.js DRM samples; browser and CDM dependent.
    <tr><td><a href="#feature-text-imsc1"><code>text-imsc1</code></a>, <a href="#feature-text-webvtt"><code>text-webvtt</code></a> (seed <code>text-tracks</code>)<td>dash.js subtitle and caption samples; livesim2 generated time subtitles.
    <tr><td><a href="#feature-multi-audio"><code>multi-audio</code></a><td>dash.js multi-audio samples; source asset dependent in livesim2.
    <tr><td><a href="#feature-inband-emsg-events"><code>inband-emsg-events</code></a><td>dash.js SCTE and emsg sample; usually requires application event handling.
    <tr><td><a href="#feature-lcevc"><code>lcevc</code></a><td>dash.js LCEVC sample; requires an LCEVC-capable pipeline.
</table>
