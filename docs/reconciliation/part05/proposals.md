# Part 5: text that was only in the earlier draft

None of this text is in the published version 5.0.0, and none of it is in the specification text now. The Working Group decides whether it comes back.

Every block is copied word for word from `specs/part05-ad-insertion/05-ad-insertion.inc.md` at commit `637da81`. The line numbers refer to that file. The draft names no agreement for any of this text. Where it names a source, the source is inside the block. Clause numbers are those of the published version.

Not listed: draft sentences that only reword or shorten a published sentence. They are replaced by the published wording. Git keeps them.

## 1. New requirements, or text that contradicts the published version

### P1. IF-6, 5.8.2: DASH Callback Event

The published text describes the callback without `shall`: `value=1`, and the client treats the message payload as a URI. The draft puts the URL into `@value`, which contradicts this. The example has no `value` attribute at all. The timing rules and the rules for copying events are new.

Lines 1457-1513:

~~~~text
A DASH Callback Event is a DASH event mechanism defined in ISO/IEC 23009-1
[[!MPEGDASH]] that instructs a DASH client to issue an HTTP GET request to a
given URL and ignore the HTTP response. It is used in ad-insertion contexts to
trigger impression reporting, quartile tracking, and other measurement callbacks
at defined media timeline positions.

DASH Callback Events are identified by the scheme URI
`urn:mpeg:dash:event:callback:2015`. The event `@value` attribute carries the
callback URL. The DASH client <span class=modal-keyword>shall</span> issue an HTTP GET request to the URL
specified in `@value` when the event presentation time is reached, and
<span class=modal-keyword>shall</span> ignore the HTTP response body.

DASH Callback Events <span class=modal-keyword>may</span> be carried as MPD events (in an <b>EventStream</b>
element at Period level) or as inband events (in `emsg` boxes in Media
Segments). For ad-insertion tracking, MPD events are preferred because they
allow the ad insertion MPD manipulator to embed tracking callbacks directly in
the IF-5 MPD without requiring access to media segments.

When DASH Callback Events are used with inserted ad content:

- the event <span class=modal-keyword>should</span> be associated with the Period or media timeline region to
  which the callback applies;
- the event `@presentationTime` <span class=modal-keyword>shall</span> be set to the media timeline position
  at which the callback should be triggered, relative to the Period start;
- event timing <span class=modal-keyword>shall</span> be aligned with the ad media timeline after any Period
  insertion, splitting, or truncation performed by the MPD proxy;
- callback metadata <span class=modal-keyword>should</span> remain consistent with ad decisioning and tracking
  metadata carried through IF-4 and IF-8; and
- the ad insertion MPD manipulator <span class=modal-keyword>should</span> copy or adapt callback events from
  the ad content MPD (IF-4d) into the IF-5 output MPD, adjusting
  `@presentationTime` values to account for the Period start offset.

<div class="example">

An example DASH Callback Event in an MPD EventStream for ad impression tracking:

```xml
<EventStream schemeIdUri="urn:mpeg:dash:event:callback:2015" timescale="1">
  <Event presentationTime="0" duration="0" id="1">
    https://tracking.example.com/impression?adId=ad123
  </Event>
  <Event presentationTime="15" duration="0" id="2">
    https://tracking.example.com/firstquartile?adId=ad123
  </Event>
  <Event presentationTime="30" duration="0" id="3">
    https://tracking.example.com/midpoint?adId=ad123
  </Event>
</EventStream>
```

</div>

Note: The general DASH event model, including MPD events, inband events, and
the `urn:mpeg:dash:event:callback:2015` scheme, is specified in Part 10 (Events)
of this document set. Part 5 uses DASH Callback Events specifically for ad
tracking and measurement in the context of IF-6. For the general event
processing requirements applicable to all DASH clients, see Part 10.
~~~~

### P2. IF-7c, 5.9.4: Remote Periods

The published clause 5.9 is informational only and says that remote elements must be studied further. The draft adds a workflow and `shall` requirements for HTTPS, for the format of the response and against chained remote references.

Lines 1576-1630:

~~~~text
ISO/IEC 23009-1 [[!MPEGDASH]] defines the XLink mechanism for enabling remote
elements within an MPD. The Remote Period variant of remote elements can be used
in an SGAI architecture to defer ad opportunity resolution until the DASH client
reaches the relevant location in the MPD.

In this model, the [=ad insertion MPD manipulator=] creates an IF-5 MPD in which
ad opportunity locations are represented by <b>Period</b> elements with
`@xlink:href` set to a URL that the DASH client resolves when needed. The
`@xlink:actuate` attribute controls when resolution occurs:

- `@xlink:actuate="onLoad"` — the DASH client resolves the remote Period when
  the MPD is loaded. This is suitable for pre-roll or early-binding scenarios.
- `@xlink:actuate="onRequest"` — the DASH client resolves the remote Period
  when it is about to present the Period. This is the primary mechanism for
  SGAI late binding.

The late-binding SGAI workflow using Remote Periods is:

1. The ad insertion MPD manipulator receives opportunity metadata through IF-3.
2. The manipulator creates an IF-5 MPD containing a <b>Period</b> element with
   `@xlink:href` pointing to the ad resolver URL and `@xlink:actuate="onRequest"`
   at the opportunity location.
3. Decisioning and/or conditioning parameters from IF-7a and IF-7b are embedded
   in the URL as query parameters.
4. When playback approaches the opportunity, the DASH client issues an HTTP GET
   request to the URL in `@xlink:href`.
5. The [=DASH ad resolver=] uses IF-4 to retrieve or condition the selected ad
   content and returns an MPD fragment containing one or more concrete <b>Period</b>
   elements suitable for insertion.
6. The DASH client replaces the remote <b>Period</b> element with the resolved
   <b>Period</b> elements and continues playback.

The URL in `@xlink:href` <span class=modal-keyword>should</span> include sufficient context for the ad resolver
to perform decisioning and conditioning, including the parameters described by
IF-7a and IF-7b. The URL <span class=modal-keyword>shall</span> be HTTPS when the content is served over HTTPS.

The resolved MPD fragment <span class=modal-keyword>shall</span> conform to the DASH-IF ad content format
described by IF-4d, with the following additional constraints for Remote Period
resolution:

- The resolved fragment <span class=modal-keyword>shall</span> contain one or more complete <b>Period</b> elements.
- Each resolved <b>Period</b> <span class=modal-keyword>shall</span> have `@start` set to the appropriate
  position on the MPD timeline.
- The resolved <b>Period</b> elements <span class=modal-keyword>shall not</span> themselves contain `@xlink:href`
  attributes (no chained remote resolution).

Late binding is especially useful when ad decisions depend on the playback
context at the time the opportunity is reached, such as current device
capabilities, client state, or session attributes.

Note: The XLink remote entity mechanism is defined in ISO/IEC 23009-1
[[!MPEGDASH]] clause 5.6. The DASH client processing model for remote elements,
including the `onRequest` resolution trigger and the HTTP GET request behaviour,
is specified there. Part 5 uses this mechanism specifically for SGAI ad
opportunity resolution; the general remote entity model applies.
~~~~

### P3. IF-7a, 5.9.2: parameters in URLs

The published text gives no parameter list and no security or privacy sentence.

Lines 1536-1552:

~~~~text
Decisioning parameters may be passed from the DASH client to the ad insertion MPD
manipulator using URL parameters. The ad insertion MPD manipulator can then use
these values when forming IF-4a requests to the ad decisioning server.

Examples of URL-carried decisioning parameters include:

- content identifier,
- opportunity identifier,
- device type,
- device capabilities,
- service provider,
- user or session attributes where permitted by policy, and
- other values needed by the ad decision service.

The use of URL parameters is deployment-specific. Services should take care that
client-provided parameters are authenticated, authorized, privacy-preserving, and
not trusted beyond their appropriate security context.
~~~~

### P4. IF-7b, 5.9.3: conditioning parameters in URLs

The published text says only: "This aspect is for further study."

Lines 1556-1572:

~~~~text
Content conditioning parameters may be passed from the DASH client to the ad
insertion MPD manipulator using URL parameters. The ad insertion MPD manipulator
can then use these values when forming IF-4b requests to the ad content server.

Examples of URL-carried conditioning parameters include:

- selected video and audio codecs,
- selected resolutions or display constraints,
- encryption modes and key-system constraints,
- splice robustness capabilities,
- buffer or latency constraints,
- current Representation or Adaptation Set information, and
- CMAF header or initialization compatibility information.

The ad content server is expected to use the supplied conditioning information on
a best-effort basis to return ad content suitable for the current playback
context.
~~~~

### P5. IF-7, 5.9.1: introduction

The draft leaves out that this interface is informational only.

Lines 1520-1532:

~~~~text
IF-7 provides mechanisms for communication between the DASH client and the
[=ad insertion MPD manipulator=] when ad decisioning or content conditioning is
deferred until playback time.

IF-7 supports the SGAI architecture by enabling a DASH client to provide
decisioning or conditioning parameters when it reaches an ad opportunity, rather
than requiring all ad choices to be finalized before the MPD is delivered.

Three IF-7 sub-interfaces are identified:

- IF-7a: decisioning parameters via URL parameters;
- IF-7b: content conditioning via URL parameters; and
- IF-7c: late binding via Remote Periods.
~~~~

### P6. Summary clause "Requirements and Recommendations"

The published version has no such clause. The IF-6 and IF-7c entries repeat P1 and P2. The first three entries are listed under IF-2 but belong to IF-3 and IF-4d.

Lines 1681-1702:

~~~~text
The following is a summary of the key normative requirements in this part,
organized by interface. For the complete requirements, see the interface clauses
above. For conformance mapping to validators and test assets, see Part 12.

**IF-2 (Content Preparation):**
- Opportunity metadata <span class=modal-keyword>shall</span> be carried through DASH MPD Events (see [[#ad-if3-ad-avail-signalling-general]]).
- DASH-IF ad content <span class=modal-keyword>shall</span> conform to the DASH Core Profile for CMAF content (see [[#ad-if4d-ad-content-storage]]).
- DASH-IF ad content <span class=modal-keyword>shall</span> contain exactly one Period with `MPD@type="static"` (see [[#ad-if4d-ad-content-storage]]).

**IF-5 (MPD and Segments with Ad Placements):**
- IF-5 content <span class=modal-keyword>shall</span> conform to the DASH Extended Profile for CMAF content (see [[#ad-if5-media-presentation-requirements]]).
- DASH clients <span class=modal-keyword>shall</span> support playback of a single Period of content according to the DASH profile for CMAF content (see [[#ad-if5-client-playback-guidelines]]).

**IF-6 (DASH Callback Event):**
- DASH clients <span class=modal-keyword>shall</span> issue an HTTP GET request to the URL in `@value` when the event presentation time is reached (see [[#ad-if6-dash-callback-event]]).
- DASH clients <span class=modal-keyword>shall</span> ignore the HTTP response body (see [[#ad-if6-dash-callback-event]]).

**IF-7c (Remote Period late binding):**
- The URL in `@xlink:href` <span class=modal-keyword>shall</span> be HTTPS when the content is served over HTTPS (see [[#ad-if7c-remote-periods]]).
- Resolved <b>Period</b> elements <span class=modal-keyword>shall not</span> themselves contain `@xlink:href` attributes (see [[#ad-if7c-remote-periods]]).

[GROUNDED_BY=rag/corpus/published/DASH-IF-IOP-Part5-v5.0.0.docx.extracted.txt]
~~~~

## 2. New recommendations and statements

### P7. Use cases, 4.1.1 to 4.1.7

Other statements than the published use cases. For obfuscation (4.1.6), the published text says that the use case is not in scope.

Lines 239-247:

~~~~text
Ad insertion allows a service provider to replace or augment portions of a main
DASH presentation with advertising or slate content. The published Part 5 use
cases cover live, VoD, recorded live, pre-roll into live, ad obfuscation, and
transition handling between main content and inserted ads.

In all cases, the key problem is to create a Media Presentation that remains
playable by DASH clients while allowing ad opportunities to be resolved,
conditioned, inserted, tracked, and measured by the entities described in the
Part 5 architecture.
~~~~

Lines 251-258:

~~~~text
In a VoD workflow, the full content timeline is available before presentation.
Ad opportunities may be known from content metadata, manual authoring, or a
previously prepared set of placement opportunities.

VoD ad insertion can be performed before the MPD is served or dynamically when a
client requests the MPD. Since the content timeline is known, opportunity
duration, splice points, and placement boundaries can typically be determined
before playback begins.
~~~~

Lines 262-269:

~~~~text
In a live workflow, placement opportunities can be signalled as the live service
progresses. The exact end time of an opportunity may not be known when the start
of the opportunity is encountered.

Live ad insertion therefore depends on timely opportunity metadata, the ability
to estimate or later correct opportunity duration, and MPD update behaviour that
allows the DASH client to continue playback while ad Periods or remote
resolution points are introduced.
~~~~

Lines 273-280:

~~~~text
Recorded live content combines properties of live and VoD workflows. The content
may originate from a live service and retain opportunity metadata and splice
points from the live event, but it is consumed later as on-demand or time-shifted
content.

Ad insertion for recorded live content may reuse the original live opportunity
metadata, replace previously inserted ads, or re-decision placements for the
later playback context.
~~~~

Lines 284-290:

~~~~text
A pre-roll into live workflow inserts ad content before joining an ongoing live
presentation. The inserted ad content must lead the client into the live
presentation without disrupting playback timing or media compatibility.

This use case requires careful handling of join time, live edge, buffer
requirements, and any transition from inserted ad Periods to the current live
Period.
~~~~

Lines 294-300:

~~~~text
Some deployments may need to obfuscate the identity, boundaries, or source of
inserted ad content. Obfuscation can be relevant for business rules,
measurement, or attempts to reduce ad blocking.

Obfuscation needs to be balanced with interoperability. DASH signalling,
Period boundaries, metadata, and segment URLs still need to provide enough
information for correct playback, tracking, and conformance validation.
~~~~

Lines 304-318:

~~~~text
Transitions between main content and inserted ads can introduce changes in
media properties and presentation structure. Examples include changes in:

- available Adaptation Sets,
- codecs and codec profiles,
- resolutions and bitrates,
- audio layouts,
- encryption or key information,
- CMAF headers and initialization information,
- timing, Period boundaries, and presentation time offsets,
- event streams and ad metadata.

Part 5 therefore relies on conditioning, Period continuity/connectivity
signalling, CMAF-compatible ad content, and client playback behaviour to support
seamless transitions.
~~~~

### P8. Architectures, 4.2

New description of the two architectures and a list of functional entities.

Lines 324-348:

~~~~text
The Part 5 architecture is organized around functional entities and interfaces
rather than a single deployment topology. The same interfaces can be instantiated
in different ways for SSAI and SGAI deployments.

In an SSAI architecture, the service-side entities resolve ad opportunities and
produce a DASH MPD in which main content and ad content are already interleaved.
The DASH client plays the resulting presentation using ordinary DASH playback
procedures, while ad tracking and measurement are driven by metadata and
application behaviour.

In an SGAI architecture, the service-side entities signal ad opportunities and
provide enough information for the DASH client to resolve some ad placements
during playback. This allows ad decisions to depend on client or session context
available at the time the opportunity is reached.

The common functional entities are:

- ABR encoder and CMAF packager for preparing source media,
- DASH packager / MPD generator for producing DASH presentations,
- ad avail processor for interpreting opportunity metadata,
- ad insertion MPD manipulator for MPD generation or proxying,
- ad decision service and ad content server for ad selection and content access,
- DASH ad resolver for remote entities or remote Periods,
- DASH access client and reference playback platform,
- ad reporting server and measurement components.
~~~~

### P9. Interface table, 4.3

The draft table names other examples and references than the published Table 1.

Lines 417-431:

~~~~text
<table class="data">
  <caption>Interfaces identified in the ad insertion architecture, example instantiations, and migration targets.</caption>
  <thead><tr><th>Interface<th>Function<th>Example instantiations / related references<th>Migration target
  <tbody>
    <tr><td>IF-0<td>ABR Stream Source<td>Mezzanine delivery, CableLabs VoD [[CABLELABS-VOD]], MPEG-2 TS [[MPEG2-SYSTEMS]], RIST [[RIST]], SCTE-35 [[SCTE35]], SCTE-104 [[SCTE104]]<td>`#ad-if0-abr-stream-source`
    <tr><td>IF-1<td>Packager Ingest<td>CMAF tracks and switching sets [[!MPEGCMAF]], DASH-IF Live Media Ingest [[DASHIF-INGEST]]<td>`#ad-if1-packager-ingest`
    <tr><td>IF-2<td>Content Preparation<td>DASH presentation generation, CMAF-aligned content conditioning, device capability constraints [[CTA5003]]<td>`#ad-if2-content-preparation`
    <tr><td>IF-3<td>Ad Avail Signalling<td>SCTE-35 opportunity signalling [[SCTE35]], SCTE 214 DASH event carriage [[SCTE214-1]]<td>`#ad-if3-ad-avail-signalling`
    <tr><td>IF-4<td>Ad Decisioning and Exchange Interfaces<td>Ad decision requests, content conditioning requests, VAST [[VAST]], SCTE-130 [[SCTE130-3]], EIDR [[EIDR-FORMAT]], Ad-ID [[SMPTE-RP2092-1]]<td>`#ad-if4-decisioning-exchange`
    <tr><td>IF-5<td>MPD and Segments with Ad Placements<td>DASH MPD/segments [[!MPEGDASH]], CMAF [[!MPEGCMAF]], MPD proxy operations, playback guidelines<td>`#ad-if5-mpd-segments`
    <tr><td>IF-6<td>Ad Metadata Signalling<td>DASH callback events and metadata for tracking/measurement<td>`#ad-if6-ad-metadata`
    <tr><td>IF-7<td>Ad Decisioning Parameters and Remote Resolution<td>URL parameters, content-conditioning parameters, Remote Period late binding<td>`#ad-if7-remote-resolution`
    <tr><td>IF-8<td>Ad Tracking and Measurement<td>VAST view tracking [[VAST]], Open Measurement SDK [[OPENMEASUREMENT]], alternative tracking methods<td>`#ad-if8-tracking-measurement`
    <tr><td>IF-9<td>Reference Media Playback and Decryption<td>HTML5 MSE [[MSE]], EME [[EME]], reference playback platform, content protection alignment<td>`#ad-if9-reference-playback-decryption`
</table>
~~~~

### P10. IF-0, 5.1

New `should` for timed metadata, new wording of the preparation options, and "Option 1 is preferred".

Lines 446-506:

~~~~text
IF-0 describes the stream source input to the ad-insertion workflow. The source
may be live, VoD, or recorded live content. It provides media and descriptive
metadata that are later used for packaging, opportunity signalling, and ad
decisioning.

For live workflows, IF-0 may carry descriptive metadata from the live production
or automation environment, including cueing information that can be translated
into ad opportunities. SCTE-104 [[SCTE104]] and SCTE-35 [[SCTE35]] are common
sources of such cueing information.

For VoD workflows, descriptive metadata may be provided as side metadata
associated with the content asset. It can identify candidate placement
opportunities, content identifiers, genre, language, ratings, or other
information useful for ad decisioning.

The abstracted IF-0 model provides:

- media essence or a prepared media source,
- opportunity or cue metadata,
- descriptive metadata used for decisioning,
- timing information needed to map opportunities to media time.

The IF-0 abstracted model assumes that media is produced on a continuous media
timeline. Splice points identify media times at which the main content may later
transition to another content item, for example an ad or slate. A splice point is
identified by media time `tsplice`.

For live workflows, splice-point information can be generated by production
automation, SCTE-104 messages, SCTE-35 messages, or other cueing systems. For
VoD workflows, splice-point information can be generated from asset metadata or
authoring systems.

When source media is prepared for ad insertion, timed metadata associated with
each splice point should preserve at least:

- the splice point media time `tsplice`;
- the relationship between the splice point and the source media timeline;
- any known or expected opportunity duration;
- identifiers that allow opportunity start and end metadata to be correlated;
- descriptive metadata needed by downstream ad decisioning; and
- any information needed by the DASH packager / MPD generator to create Period
  boundaries or equivalent MPD Event signalling.

The published Part 5 model identifies three preparation options for CMAF-based
live content:

1. <b>Splice-Conditioned Packaging.</b> CMAF Fragment boundaries are generated at
   splice points. This allows the DASH packager / MPD generator to create Period
   boundaries aligned with fragment boundaries.
2. <b>Splice-Conditioned Encoding.</b> The encoder conditions media so that splice
   points are suitable for later packaging. For video, the splice point should
   correspond to a suitable random access point, such as SAP type 1 or SAP type
   2, so that packaging can later generate compatible fragments.
3. <b>Splice Point Signalling.</b> The media is not necessarily fragmented at
   splice points, but metadata signals the splice points and their properties so
   that downstream components can generate or infer Period boundaries.

Option 1 is preferred when downstream MPD-level manipulation is expected,
because the DASH packager can generate Period boundaries without media segment
splitting. Options 2 and 3 require more downstream processing and may require
the MPD manipulator or packaging function to access media segment details.
~~~~

### P11. IF-1, 5.2

New `should` statements, a list of information the packager needs, and another reading of IF-1b and IF-1c than in Figure 1 and Table 1.

Lines 544-580:

~~~~text
IF-1 describes ingest from the ABR stream source or CMAF packager into the DASH
packager / MPD generator. The ingest interface provides well-conditioned CMAF
tracks and associated metadata to the DASH packaging function.

The interface is expected to align with CMAF-based ingest and DASH-IF Live Media
Ingest [[DASHIF-INGEST]] where applicable. The ingest output should preserve
timing and opportunity metadata required to generate IF-2 DASH content and IF-3
ad avail signalling.

The packager ingest process should ensure that media is conditioned so that
future ad insertion can be performed using Period boundaries, compatible CMAF
headers, and appropriate timeline information.

The published architecture references IF-1 sub-interfaces in Figure 1:

- IF-1a, associated with CMAF ingest from the CMAF packager to the DASH
  packager / MPD generator;
- IF-1b, associated with content preparation information needed to generate the
  MPD and segments; and
- IF-1c, associated with opportunity metadata that is later carried through IF-3.

These labels need visual confirmation against Figure 1 before becoming stable
anchors in the source.

For splice-conditioned ingest, the DASH packager / MPD generator should receive
or infer enough information to:

- identify CMAF Switching Sets and CMAF Tracks;
- determine CMAF Fragment boundaries;
- determine whether Fragment boundaries align with splice points;
- determine whether video fragments start with suitable random access points;
- preserve timed metadata for each splice point;
- generate Period boundaries at splice points when using
  Splice-Conditioned Packaging;
- generate MPD Event signalling when Period boundaries are not already created;
  and
- generate the IF-2 MPD and IF-3 opportunity metadata consistently.
~~~~

### P12. IF-9, 5.3

New: alignment with Part 6 and a list of playback behaviour.

Lines 614-629:

~~~~text
IF-9 identifies the reference media playback and decryption environment used to
evaluate whether the combined main-content and ad-content presentation can be
played seamlessly.

The reference playback platform includes DASH playback with HTML5 Media Source
Extensions [[MSE]] and, when encrypted content is used, Encrypted Media
Extensions [[EME]]. Content protection aspects need to remain aligned with Part 6.

The purpose of IF-9 is to constrain the generated presentation to behaviour that
a DASH access client and reference playback platform can perform, including:

- multi-Period playback,
- Period continuity and connectivity handling,
- CMAF header switching where needed,
- decryption and key availability,
- transition handling between main content and ads.
~~~~

### P13. IF-5, 5.7.2

New: the exception at the end of the last sentence ("except through signalled metadata or client/application policy").

Lines 1255-1259:

~~~~text
When used in the context of ad insertion, this part provides additional
requirements for multi-Period content created from inserted ads. In general, the
client should not be able to differentiate between main-content Periods and
ad-content Periods except through signalled metadata or client/application
policy.
~~~~

### P14. IF-5, 5.7.3: proxy operation

New: the exception in step 2 ("unless an ad-operation constraint requires otherwise"). The published flow passes the value on unchanged.

Lines 1347-1353:

~~~~text
1. Pass through DASH content from IF-2 for Periods that are not ad Periods.
2. Preserve <code><b>MPD</b>@minimumUpdatePeriod</code> as received from the main server unless an ad-operation constraint requires otherwise.
3. Prepare for content replacement when opportunity metadata is provided through IF-3.
4. Determine or estimate the opportunity duration and request suitable ad content through IF-4a and IF-4b.
5. Insert one or more selected ad-content Periods into the MPD at `tsplice-out`.
6. Remove all main-content Periods that span the opportunity.
7. Continue updating from the main content server while clients continue following the MPD update behaviour.
~~~~

### P15. IF-6, 5.8.1

New list of uses, and the statement that the callback event is the primary mechanism.

Lines 1439-1453:

~~~~text
IF-6 carries ad metadata associated with ad creatives and ad placements in the
DASH presentation generated by the [=ad insertion MPD manipulator=].

The metadata may be used by the DASH client or an application associated with
the DASH client for functions such as:

- associating inserted Periods with ad decision results,
- identifying ad creatives and ad slots,
- enabling reporting and tracking events,
- triggering callback URLs or other measurement operations, and
- supporting business rules that depend on ad metadata.

The exact metadata format is workflow-dependent. In the published Part 5 model,
the DASH Callback Event is identified as the primary metadata signalling
mechanism to migrate for this interface.
~~~~

### P16. IF-8, 5.10: tracking and measurement

New: event list, who sends the tracking requests, timing after Period changes, and rules for other methods.

Lines 1637-1644:

~~~~text
IF-8 covers ad tracking and measurement operations associated with inserted ad
content. These operations allow an application, DASH client, or associated
measurement component to report ad playback progress, impressions, completion,
viewability, and other measurement events.

The tracking and measurement interface is driven by metadata supplied by IF-4,
metadata inserted into the MPD or media via IF-6, and playback events observed by
the DASH client or application.
~~~~

Lines 1648-1658:

~~~~text
VAST [[VAST]] defines tracking events associated with an ad creative. Examples
include impression, start, first quartile, midpoint, third quartile, complete,
pause, resume, mute, unmute, skip, and other events.

When VAST tracking metadata is present, the client application or associated ad
measurement component should emit the corresponding tracking requests when the
specified playback condition is reached.

For dynamic ad insertion, the timing of VAST tracking events should be evaluated
against the inserted ad media timeline after any Period insertion, Period
splitting, truncation, or slate insertion performed by the MPD proxy.
~~~~

Lines 1662-1666:

~~~~text
The Open Measurement SDK [[OPENMEASUREMENT]] provides a common framework for ad
viewability and verification measurement. When used with DASH ad insertion, Open
Measurement integration is expected to operate at the application or player
integration layer while using metadata from IF-4 and IF-6 to associate
measurement sessions with the inserted ad creative.
~~~~

Lines 1670-1672:

~~~~text
Other tracking and measurement mechanisms may be used by deployments. Alternative
methods should preserve the same basic mapping between ad decision metadata,
inserted media Periods, playback timeline, and emitted measurement events.
~~~~

### P17. Terms, 3.1: inherited terms

New: terms are inherited from other documents, among them Part 2.

Lines 84-85:

~~~~text
Terms and definitions are inherited from ISO/IEC 23009-1, ISO/IEC 23000-19, and
Part 2 unless defined in this part.
~~~~

### P18. References to Parts 2 and 12

The published reference list has neither.

Lines 60-61:

~~~~text
- DASH-IF IOP v5 Part 2, *Core Principles and CMAF Mapping*.
- DASH-IF IOP v5 Part 12, *Conformance and Reference Tools*.
~~~~

### P19. Abbreviations, 3.3

The draft corrects some published errors (see defects.md) and adds capitals and hyphens.

Lines 202-231:

~~~~text
<table class="data">
  <caption>Part 5 abbreviations identified from the published source.</caption>
  <thead><tr><th>Abbreviation<th>Meaning
  <tbody>
    <tr><td>ABR<td>Adaptive Bit Rate
    <tr><td>ADS<td>Ad Decision Service
    <tr><td>CSAI<td>Client Side Ad Insertion
    <tr><td>CDN<td>Content Delivery Network
    <tr><td>CMAF<td>Common Media Application Format
    <tr><td>CTA<td>Consumer Technology Association
    <tr><td>DASH<td>Dynamic Adaptive Streaming over HTTP
    <tr><td>DASH-IF<td>DASH Industry Forum
    <tr><td>EIDR<td>Entertainment ID Registry
    <tr><td>HTTP<td>HyperText Transport Protocol
    <tr><td>IAB<td>Interactive Advertising Bureau
    <tr><td>IF<td>Interface
    <tr><td>IOP<td>Interoperability Point
    <tr><td>ISO<td>International Organization for Standardization
    <tr><td>MPD<td>Media Presentation Description
    <tr><td>MPEG<td>Moving Picture Experts Group
    <tr><td>RIST<td>Reliable Internet Stream Transport
    <tr><td>SCTE<td>Society of Cable Telecommunications Engineers
    <tr><td>SGAI<td>Server-Guided Ad Insertion
    <tr><td>SMPTE<td>Society of Motion Picture and Television Engineers
    <tr><td>SSAI<td>Server-Side Ad Insertion
    <tr><td>TS<td>Transport Stream
    <tr><td>VAST<td>Video Ad Serving Template
    <tr><td>VOD<td>Video On-Demand
    <tr><td>WAVE<td>Web Application Video Ecosystem
</table>
~~~~

### P20. Statements with another strength than the published text

5.4: the draft says that continuity `should` be signalled; the published text says "is signaled". 5.7.2, Table 5: `ServiceDescription` has no description in the published table. 5.7.3: the draft says that unnecessary Adaptation Sets `may` be removed; the published text says "are removed".

Lines 715-716:

~~~~text
Period continuity should be signalled across Adaptation Sets that continue across
the Period boundary. Preferably the same signalling and track structure is used.
~~~~

Lines 1269-1269:

~~~~text
    <tr><td><b>MPD</b><td><b>ServiceDescription</b><td>—<td>Service description information may be present.
~~~~

Lines 1361-1361:

~~~~text
- Adaptation Sets unnecessary for client operation may be removed when the MPD proxy knows the client only needs a subset.
~~~~

## 3. Open points of the draft

### O1. Issues and editor's notes

All visible `Issue:` blocks and notes about missing checks. Most are settled by this reconciliation. Still open: the SCTE-130 review (line 1062) and the alignment of the signalling for SGAI with Parts 10 and 11 (line 1377).

Lines 21-24:

~~~~text
Issue: This section is a structured skeleton migrated from the published DASH-IF
IOP v5.0.0 Part 5 heading model. Clause text still needs clause-by-clause
migration from the published source. See
`rag/reports/reconcile-part05-ad-insertion.md`.
~~~~

Lines 75-75:

~~~~text
Issue: Published Part 5 references have been listed as migration placeholders.
~~~~

Lines 388-391:

~~~~text
Note: This diagram is a Mermaid redraw of the published Part 5 Figure 1. The
original figure is a richer block diagram; this version captures the interface
flow between functional entities. A visual check against the published DOCX/PDF
is recommended.
~~~~

Lines 433-435:

~~~~text
Issue: This table is a source-level reconstruction from the published Part 5
interface overview. It should be checked against the original DOCX/PDF table
layout and any architecture figure labels before being marked fully reconciled.
~~~~

Lines 565-566:

~~~~text
These labels need visual confirmation against Figure 1 before becoming stable
anchors in the source.
~~~~

Lines 608-610:

~~~~text
Issue: IF-1 has been hardened from the extracted Figure 1 / Figure 4 context,
but the actual published figures still need extraction or redrawing before the
IF-1a/IF-1b/IF-1c labels are finalized.
~~~~

Lines 799-804:

~~~~text
Issue: This Table 2 reconstruction was rebuilt from the published DOCX table
structure (extracted via python-docx table parsing rather than plain-text
extraction, which had lost the row layout). The row content and hierarchy have
been verified against the DOCX table cells; a final visual check against the
rendered PDF is still recommended before this table is treated as fully
reconciled.
~~~~

Lines 1062-1063:

~~~~text
Issue: The SCTE-130 mapping is based on the published Part 5 explanatory text
and should be reviewed by an SCTE-130 expert before being treated as final.
~~~~

Lines 1180-1185:

~~~~text
Issue: This Table 4 reconstruction has been restructured against the DOCX table
structure extracted from `DASH-IF-IOP-Part5-v5.0.0.docx`. The extraction
confirmed 36 rows, the published caption "DASH-IF Ad content MPD", the top-level
<b>MPD</b> description row, the AdaptationSet `@xlink:href` and `@xlink:actuate`
rows, and the `CommonAttributesElements` row. A rendered visual DOCX/PDF review
is still recommended to confirm typography and final row hierarchy.
~~~~

Lines 1246-1248:

~~~~text
Issue: This is the first IF-5 migration pass from published Part 5 clause 5.7.
The detailed Table 5 MPD element/attribute requirements still need to be
reconstructed from the published source.
~~~~

Lines 1310-1315:

~~~~text
Issue: This Table 5 reconstruction has been restructured against the DOCX table
structure extracted from `DASH-IF-IOP-Part5-v5.0.0.docx`. The extraction
confirmed 37 rows and the published row groups for <b>MPD</b>,
`Period (Main content)`, `Period (Ad Content)`, `Period (Slate Content)`, and
return `Period (Main Content)`. A rendered visual DOCX/PDF review is still
recommended to confirm typography and final row hierarchy.
~~~~

Lines 1329-1332:

~~~~text
Note: The case where the manipulator receives a content MPD without Period
boundaries at desired insertion points is not covered by this migration pass.
Such a manipulator would need to split content Periods, which may require access
to media segments as well as to the MPD.
~~~~

Lines 1377-1379:

~~~~text
Issue: Published Part 5 states that DASH mechanisms for SGAI signalling were
under active study. Keep this section aligned with current Part 10/Part 11 event
and remote-resolution work before turning it into final normative text.
~~~~

Lines 1674-1677:

~~~~text
Issue: This IF-8 migration is an initial source-level baseline from the
published heading structure and extracted tracking references. Exact event lists,
callback rules, and any examples should be visually checked against the published
DOCX/PDF and aligned with current DASH-IF tracking/test-asset plans.
~~~~

### O2. Table "Open Issues and Work Items"

The published version has no such clause.

Lines 1706-1724:

~~~~text
<table class="data">
  <caption>Part 5 open issues and topics to progress.</caption>
  <thead><tr><th>Topic<th>Status<th>Next action
  <tbody>
    <tr><td>Published v5.0.0 migration<td>Structured skeleton added<td>Migrate clause text section-by-section from the published Part 5 source.
    <tr><td>References and bibliography<td>Open<td>Add/normalize published Part 5 references in `part05-ad-insertion.bs`.
    <tr><td>Terms and abbreviations<td>Terms migrated; abbreviations identified<td>Published term definitions migrated; review exact wording and shared terminology, then normalize abbreviations against shared glossary policy.
    <tr><td>Use cases and architecture<td>Initial migration<td>Use cases and architecture prose migrated; extract/redraw published figures and verify wording against DOCX/PDF.
    <tr><td>Architecture figures and tables<td>Tables 1, 2, 4, 5 reconstructed<td>Review reconstructed tables against published DOCX/PDF layout; extract or redraw Figures 1–7.
    <tr><td>IF-0/IF-1/IF-9/IF-2 early interfaces<td>IF-0/IF-1/IF-2 hardened; Table 2 reconstructed<td>IF-0/IF-1 source hardened with splice-point media time, CMAF preparation options, SAP assumptions, timed metadata, and IF-1 sub-interface tracking; IF-2 source hardened with Period-boundary, EventStream, InitializationSet, AssetIdentifier, Period start, continuity, presentationTimeOffset, and eptDelta rules; Table 2 (DASH-IF Main live content MPD) reconstructed directly from the DOCX table structure via python-docx; extract/redraw Figures 1, 3, 4, and 5 next.
    <tr><td>IF-3 Ad Avail Signalling<td>Initial migration<td>Published clause 5.5 opportunity metadata carriage, SCTE-35 MPD Event signalling, and example migrated; review Table 3 formatting against DOCX/PDF.
    <tr><td>IF-4 Ad Decisioning and Exchange<td>Initial migration complete<td>Published clause 5.6 initial migration now covers IF-4 introduction, IF-4a, IF-4b, IF-4e, IF-4d, Table 4, IF-4f, and IF-4c; review exact table layout and modal wording against DOCX/PDF.
    <tr><td>IF-5 MPD and segment requirements<td>Table 5 reconstructed<td>Initial published clause 5.7 overview, MPD proxy operation, playback guidance, and Table 5 MPD element/attribute requirements migrated; visually review against published DOCX/PDF.
    <tr><td>IF-6 Ad Metadata Signalling<td>Initial migration<td>DASH Callback Event baseline migrated; verify exact scheme/payload/examples against published DOCX/PDF and Part 10 event guidance.
    <tr><td>IF-7 Decisioning Parameters and Remote Resolution<td>Initial migration<td>URL-parameter decisioning, conditioning, and Remote Period late-binding baseline migrated; align with current remote entity model.
    <tr><td>IF-8 Ad Tracking and Measurement<td>Initial migration<td>VAST tracking, Open Measurement SDK, and alternative tracking baseline migrated; verify detailed event/callback rules.
    <tr><td>Cross-part alignment<td>Open<td>Align terminology and references with Parts 1, 2, 6, and 12.
    <tr><td>Conformance mapping<td>Open<td>Identify validator/test-asset/reference-player expectations and link them to Part 12 after requirements stabilize.
</table>
~~~~

### O3. Change history of the draft

Versions 0.1 to 0.13 are steps of the earlier conversion. The published Annex A has only version 5.0.0.

Lines 1728-1745:

~~~~text
<table class="data">
  <caption>Part 5 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 5.
    <tr><td>0.2<td>Reconciliation<td>Replaced shell with a structured skeleton matching the published DASH-IF IOP v5.0.0 Part 5 heading model and migration map.
    <tr><td>0.3<td>Reconciliation<td>Migrated published Part 5 term definitions into Bikeshed definition-list form.
    <tr><td>0.4<td>Reconciliation<td>Added published Part 5 bibliography aliases and reconstructed the interface overview table.
    <tr><td>0.5<td>Reconciliation<td>Migrated initial IF-5 MPD and Segments with Ad Placements overview, MPD proxy operation guidelines, and DASH client playback guidance.
    <tr><td>0.6<td>Reconciliation<td>Reconstructed published Part 5 Table 5 MPD element/attribute requirements for main content and ad insertion content.
    <tr><td>0.7<td>Reconciliation<td>Migrated IF-3 Ad Avail Signalling and initial IF-4 Ad Decisioning and Exchange Interfaces material.
    <tr><td>0.8<td>Reconciliation<td>Completed initial IF-4 migration with DASH-IF ad content storage, Table 4, slate content, and dynamic ad content response guidance.
    <tr><td>0.9<td>Reconciliation<td>Migrated initial IF-6 ad metadata, IF-7 remote resolution, and IF-8 tracking/measurement sections.
    <tr><td>0.10<td>Reconciliation<td>Migrated initial use cases, architecture overview, and IF-0/IF-1/IF-9/IF-2 baseline sections.
    <tr><td>0.11<td>Reconciliation<td>Hardened IF-2 content preparation using published Period-boundary, EventStream, InitializationSet, AssetIdentifier, Period start, continuity, presentationTimeOffset, and eptDelta rules.
    <tr><td>0.12<td>Reconciliation<td>Hardened IF-0 and IF-1 with splice-point media time, CMAF preparation options, SAP assumptions, timed metadata, and IF-1 sub-interface figure tracking.
    <tr><td>0.13<td>Reconciliation<td>Normalized bibliography (added missing href fields to 9 entries); aligned IF-6 DASH Callback Event with ISO/IEC 23009-1 scheme URI and Part 10 event guidance; aligned IF-7c Remote Period late binding with ISO/IEC 23009-1 XLink mechanism; replaced #requirements placeholder with normative summary; added Mermaid diagrams for Figures 1, 3, 4, 7.
    <tr><td>5.0.0<td>2021-11<td>Version published as Part 5 v5.0.0.
~~~~

## 4. Diagrams

The draft had seven Mermaid diagrams for Figures 1 to 7. They did not show the same content as the published figures and are replaced by the originals. They are not proposed as new text. Lines 350-386 (Figure 1), 508-523 (Figure 3), 525-540 (Figure 4), 582-606 (Figure 2), 742-765 (Figure 5), 1105-1129 (Figure 6), 1381-1410 (Figure 7).
