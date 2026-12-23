<!--
  Part 2: Core principles and CMAF mapping.
  Drafted from:
  - dashif-iop-v5-part2-draft#10..#129 (Part 2 working draft)
  - dashif-iop-v4-3#30..#42 (timing/adaptation-set basics)
  - dashif-iop-v4-3#74..#90 (on-demand/live-profile and multi-period basics)
  - dashif-iop-v4-3#192..#206, #242..#247 (period/adaptation-set carry-over)
  - iso-iec-23009-1-2026 and iso-iec-23000-19-2024 as normative baselines
  This is intentionally a consolidated working draft with Issues marking topics
  that still need editorial or technical closure.
-->

# Scope # {#scope}

This document specifies the core principles for DASH-IF IOP v5 and the mapping of
CMAF content structures to DASH Media Presentations. It defines the shared DASH
and CMAF concepts used by the other parts, including the Media Presentation,
DASH timing model, Segment information, CMAF-to-DASH mappings, multi-Period CMAF
content, bandwidth signalling, static and dynamic services, MPD updates, MPD and
Segment locations, and gap handling.

This part is normative for the common structures used by the other IOP v5 parts.
Media-specific constraints are defined in Parts 7, 8, and 9; live and low-latency
service constraints are defined in Part 4; on-demand-service constraints are
defined in Part 3; content protection constraints are defined in Part 6; ad
insertion and content replacement constraints are defined in Part 5.

Issue: This Part 2 draft is a consolidated migration from the Part 2 working
draft and v4.3. Several tables and precise formulae from the working draft remain
to be reconstructed and reviewed against the current edition of ISO/IEC 23009-1
and ISO/IEC 23000-19. See [[#open-issues]].

# References # {#doc-references}

The following referenced documents are necessary for the application of this
part:

- ISO/IEC 23009-1, *Dynamic adaptive streaming over HTTP (DASH) — Part 1: Media
    presentation description and segment formats* [[!MPEGDASH]].
- ISO/IEC 23000-19, *Common media application format (CMAF) for segmented media*
    [[!MPEGCMAF]].
- ISO/IEC 14496-12, *ISO base media file format* [[!ISOBMFF]].
- DASH-IF IOP v5 Part 1, *Overview, Architecture and Interfaces*.
- DASH-IF IOP v5 Part 12, *Conformance and Reference Tools*.

Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" profile) constrains a subset of
ISO/IEC 23009-1 [[!MPEGDASH]] for DVB IP-based services. Where this part and
DVB-DASH overlap on MPD structure, segment addressing, and CMAF conformance,
alignment notes are provided in the relevant clauses below so that content
authored to this part remains compatible with DVB-DASH-conformant players.

# Terms, Definitions, Symbols and Abbreviations # {#terms}

## Terms and Definitions ## {#terms-definitions}

For the purposes of this document, the terms and definitions in ISO/IEC 23009-1
[[!MPEGDASH]], ISO/IEC 23000-19 [[!MPEGCMAF]], and the following apply.

: <dfn export>DASH-IF Media Presentation</dfn>
:: A DASH Media Presentation that conforms to the requirements and
    recommendations of the applicable DASH-IF IOP v5 parts.
: <dfn export>CMAF Presentation</dfn>
:: A presentation as defined by CMAF, consisting of CMAF Selection Sets and CMAF
    Tracks intended for synchronized playback.
: <dfn export>CMAF Selection Set</dfn>
:: A CMAF grouping of alternative CMAF Switching Sets from which one Switching
    Set can be selected for a media component.
: <dfn export>CMAF Switching Set</dfn>
:: A CMAF set of CMAF Tracks that are alternatives for switching during playback.
: <dfn export>CMAF Track</dfn>
:: A CMAF media track carried in a CMAF Track File or as a sequence of CMAF
    Segments.
: <dfn export>CMAF Header</dfn>
:: CMAF initialization information for a CMAF Track, analogous in DASH to an
    Initialization Segment.
: <dfn export>CMAF Segment</dfn>
:: A CMAF addressable media object, analogous in DASH to a Media Segment.
: <dfn export>CMAF Chunk</dfn>
:: A CMAF sub-segment object that can be made available progressively; relevant
    for low-latency services in Part 4.
: <dfn export>Good Multi-Period CMAF Content</dfn>
:: Multi-Period DASH content whose Period boundaries and CMAF Track structure
    permit continuous playback, switching, and decoder operation across Periods
    under the requirements of this part.

## Terminology Choices in This Document ## {#terminology-choices}

This document is intended to be a set of guidelines easily understood by solution
designers and developers. In the interest of ease of understanding, some important
adjustments in terminology are made compared to the underlying standards.

[[!MPEGDASH]] has the concept of "segment" (URL-addressable media object) and
"subsegment" (byte range of URL-addressable media object), whereas [[!MPEGCMAF]]
does not make such a distinction. This document uses [[!MPEGCMAF]] terminology,
with the term "segment" in this document being equivalent to "CMAF segment". The
term "segment" in this document may be equivalent to either "segment" or
"subsegment" in [[!MPEGDASH]], depending on the addressing mode used.

This document's concept of the MPD timeline is not directly expressed
in [[!MPEGDASH]]. To improve understandability of the timing model, this document
splits the DASH concept of "presentation timeline" ([[!MPEGDASH]] clause 7.2.1)
into two separate concepts: the aggregated component (MPD timeline) and the
Representation-specific component (sample timeline). These concepts are distinct
but mutually connected via metadata in the MPD.

## Terminology Cross-Reference ## {#terminology-cross-reference}

Different documents often use different terms to refer to the same structural
components of DASH Media Presentations. The following table provides a
cross-reference of terms commonly found causing confusion:

<table class="data">
  <caption>Cross-reference of closely related terms in different standards.</caption>
  <thead>
    <tr>
      <th>ISO/IEC 23009-1 (DASH)
      <th>ISO/IEC 23000-19 (CMAF)
      <th>ISO/IEC 14496-12 (ISOBMFF)
  <tbody>
    <tr>
      <td>(media) segment, subsegment
      <td>CMAF segment, CMAF fragment
      <td>
    <tr>
      <td>initialization segment
      <td>CMAF header
      <td>
    <tr>
      <td>index segment, segment index
      <td>
      <td>segment index box (`sidx`)
</table>

## Symbols and Abbreviations ## {#symbols-abbreviations}

<table class="data">
  <caption>Common symbols and abbreviations used in Part 2.</caption>
  <thead><tr><th>Term<th>Meaning
  <tbody>
    <tr><td>AST<td><code><b>MPD</b>@availabilityStartTime</code>
    <tr><td>EPT<td>Earliest presentation time of a Segment
    <tr><td>MPD<td>Media Presentation Description
    <tr><td>PS<td>Period start time on the MPD timeline
    <tr><td>PT<td>Presentation time
    <tr><td>PTO<td>`@presentationTimeOffset`
    <tr><td>SAST<td>Segment Availability Start Time
    <tr><td>SAET<td>Segment Availability End Time
    <tr><td>TSB<td>Time Shift Buffer
</table>

# Overview # {#overview}

Part 2 provides the common model used by the rest of the IOP v5 document set:

- a mapping between CMAF structures and DASH MPD structures;
- the timing model that relates Period time, media presentation time, decode
    time, and wall-clock availability time;
- Segment addressing and segment-list derivation using <b>SegmentTemplate</b>,
    `$Number$`, `$Time$`, `@duration`, and <b>SegmentTimeline</b>;
- common service types (`static`, `dynamic`, MPD updates, locations); and
- interoperability requirements for multi-Period CMAF content and gap handling.

# Introduction to CMAF and DASH Mapping Principles # {#cmaf-dash-principles}

## CMAF Structural Data Model ## {#cmaf-structural-model}

CMAF defines a content model consisting of CMAF Presentations, CMAF Selection
Sets, CMAF Switching Sets, CMAF Tracks, CMAF Headers, CMAF Segments, CMAF
Fragments, and CMAF Chunks [[!MPEGCMAF]]. The relevant addressable CMAF objects
for DASH delivery are:

- <b>CMAF Headers</b>, which map to DASH Initialization Segments;
- <b>CMAF Segments</b>, which map to DASH Media Segments;
- <b>CMAF Chunks</b>, which map to addressable or progressively delivered subparts
    of Segments for low-latency operation; and
- <b>CMAF Track Files</b>, which in practical DASH usage are analogous to
    self-initializing Media Segments or single-file Representations.

A DASH-IF Media Presentation <span class=modal-keyword>shall</span> use CMAF-compliant media tracks when the part
or profile requires CMAF content. The use of CMAF with DASH is defined by the DASH
profile for CMAF content in ISO/IEC 23009-1 [[!MPEGDASH]]; this part adds
interoperability constraints. A DASH client consumes CMAF media through the
DASH MPD, not directly through the CMAF content model; therefore the CMAF model
is mapped into Periods, Adaptation Sets, Representations, Initialization
Segments, Media Segments, and Subsegments.

Issue: Proposed change PC-P2-08, Working Group decision D-P2-08: which parts and
profiles require CMAF, and whether the requirement covers the CMAF container only or
also CMAF media profiles. The DASH-IF Timing Model requires CMAF-compatible
containers and no conformance to CMAF media profiles. The clause of ISO/IEC 23009-1
that defines the DASH profile for CMAF content has not been checked against the 2026
edition. The two sentences on what the mapping preserves (in this clause and in
[[#segment-time-mapping]]) are informative descriptions; the draft stated them with
"shall".

## CMAF to DASH Mapping Considerations ## {#mapping-considerations}

A CMAF Presentation is represented as a DASH Media Presentation. A CMAF Selection
Set is typically represented by one or more DASH Adaptation Sets for a media
component. A CMAF Switching Set is typically represented by one DASH Adaptation
Set containing Representations that are switchable under ISO/IEC 23009-1 and the
media-specific IOP part. A CMAF Track maps to a DASH Representation.

The mapping preserves:

- synchronization between media components;
- random access and switching points required by the relevant media profiles;
- decoder-configuration compatibility within switching sets;
- Segment timing and addressing information sufficient for the client to derive
    the list of available Segments; and
- metadata and content-protection signalling required by the applicable parts.

# DASH Media Presentation — Core Functionalities # {#dash-core}

## DASH-IF Media Presentation ## {#dashif-media-presentation}

A DASH-IF Media Presentation <span class=modal-keyword>shall</span> conform to ISO/IEC 23009-1 [[!MPEGDASH]] and
the applicable DASH-IF IOP v5 parts. Unless otherwise specified, DASH-IF IOP v5
uses CMAF media as the segment format baseline. The MPD <span class=modal-keyword>shall</span> provide sufficient
information for a DASH client to select Adaptation Sets, choose Representations,
derive Segment URLs, map Segment media times to presentation times, and schedule
Segment requests.

## Media Presentation Description ## {#mpd}

The MPD is the entry point for a DASH-IF Media Presentation. It describes the
Media Presentation timeline, Periods, Adaptation Sets, Representations, Segment
information, BaseURL/Location information, and supplemental descriptors. The MPD
<span class=modal-keyword>shall</span> be authored so that each referenced Segment can be resolved using the
reference-resolution rules of ISO/IEC 23009-1.

## DASH Timing Model ## {#timing-model}

### General ### {#timing-model-general}

The DASH timing model relates four domains:

1. <b>MPD timeline</b>: Period start times and Period durations.
2. <b>Media presentation time</b>: sample presentation times inside the media.
3. <b>Segment addressing time</b>: `$Time$`, `$Number$`, and SegmentTimeline values.
4. <b>Wall-clock availability time</b>: used for dynamic services and Segment
    availability.

For each Representation in a Period, the mapping between Segment media time and
presentation time is determined by the Period start time and any
`@presentationTimeOffset`. The client <span class=modal-keyword>shall</span> use the MPD timing information and
media timing information to present samples at the intended Media Presentation
time.

For dynamic services, availability is additionally constrained by
<code><b>MPD</b>@availabilityStartTime</code>, `@availabilityTimeOffset`, Segment duration, and the
rules for Segment Availability Start Time and Segment Availability End Time in
ISO/IEC 23009-1 and Part 4.

Note: For a comprehensive discussion of the DASH timing model, including detailed
explanations of timing concepts and interoperability constraints, refer to the
DASH-IF Guidelines-TimingModel document [[DASHIF-TIMING]].

### MPD Timeline ### {#mpd-timeline}

The MPD defines the <dfn export id="dfn-mpd-timeline">MPD timeline</dfn> of a DASH Media Presentation, which
serves as the baseline for all scheduling decisions made during playback and
establishes the relative timing of Periods and Media Segments. The MPD timeline
informs DASH clients when they can download and present which Media Segments.

Values on the MPD timeline are all ultimately relative to the zero point of the
MPD timeline, though possibly through several layers of indirection (e.g., Period
A is relative to Period B, which is relative to the zero point).

The following MPD elements are most relevant to locating and scheduling media
samples:

1. The MPD describes consecutive Periods which map data onto the MPD timeline.
2. Each Period describes one or more Representations, each of which provides media
   samples inside a sequence of Media Segments. Representations contain
   independent sample timelines that are mapped to the time span on the MPD
   timeline that belongs to the Period.
3. Representations within a Period are grouped into Adaptation Sets, which
   associate related Representations and decorate them with metadata.

<figure>
  <img src="images/BasicMpdElements.png" alt="The primary contents of a Media Presentation, described by an MPD.">
  <figcaption>The primary contents of a Media Presentation, described by an MPD.</figcaption>
</figure>

### Period Timing ### {#period-timing}

#### General #### {#period-timing-general}

An MPD defines an ordered list of one or more consecutive non-overlapping Periods
[[!MPEGDASH]]. A Period is both a time span on the MPD timeline and a definition
of the data to be presented during this time span. Period timing is relative to
the zero point of the MPD timeline, though often indirectly (being relative to the
previous Period).

<figure>
  <img src="images/PeriodsMakeTheMpd.png" alt="An MPD defines a collection of consecutive non-overlapping Periods.">
  <figcaption>An MPD defines a collection of consecutive non-overlapping Periods.</figcaption>
</figure>

The start of a Period is specified either explicitly as an offset from the MPD
timeline zero point (<code><b>Period</b>@start</code>) or implicitly by the end of the previous
Period [[!MPEGDASH]]. The duration of a Period is specified either explicitly with
<code><b>Period</b>@duration</code> or implicitly by the start point of the next Period
[[!MPEGDASH]].

Periods are self-contained: a service <span class=modal-keyword>shall not</span> require a client to know the
contents of another Period in order to correctly present a Period. Knowledge of
the contents of different Periods <span class=modal-keyword>may</span> be used by a client to achieve seamless
Period transitions, especially when working with period-connected Representations
(see Part 5 for multi-Period content requirements).

Common reasons for defining multiple Periods are:

- Assembling a presentation from multiple self-contained pieces of content.
- Inserting ads in the middle of existing content and/or replacing spans of
  existing content with ads (see Part 5).
- Adding/removing certain Representations as the nature of the content changes
  (e.g., a new title starts with a different set of offered languages).
- Updating period-scoped metadata (e.g., codec configuration or DRM signaling).

A Period <span class=modal-keyword>shall not</span> have a duration of zero. MPD generators are expected to remove
any Periods that are, for any reason, assigned a duration of zero. Clients <span class=modal-keyword>shall</span>
ignore Periods with a duration of zero.

#### First and Last Period Timing #### {#first-last-period-timing}

For static presentations (`MPD@type="static"`), the first Period <span class=modal-keyword>shall</span> start at the
zero point of the MPD timeline (with a <code><b>Period</b>@start</code> value of 0 seconds), and the
last Period <span class=modal-keyword>shall</span> have a <code><b>Period</b>@duration</code>. See Part 3 for additional on-demand
service constraints.

For dynamic presentations (`MPD@type="dynamic"`), the first Period <span class=modal-keyword>shall</span> start at or
after the zero point of the MPD timeline (with a <code><b>Period</b>@start</code> value of 0 seconds
or greater). The last Period <span class=modal-keyword>may</span> have a <code><b>Period</b>@duration</code>, in which case it has a
fixed duration. If without <code><b>Period</b>@duration</code>, the last Period in a dynamic
presentation has an unlimited duration that may later be shortened by an MPD
update. See Part 4 for additional live and low-latency service constraints.

<code><b>MPD</b>@mediaPresentationDuration</code> <span class=modal-keyword>may</span> be present in an MPD. If present, it <span class=modal-keyword>shall</span>
accurately match the duration between the zero point on the MPD timeline and the
end of the last Period. Clients <span class=modal-keyword>shall</span> calculate the total duration of a static
presentation by adding up the durations of each Period and <span class=modal-keyword>shall not</span> rely on the
presence of <code><b>MPD</b>@mediaPresentationDuration</code>.

Issue: Carry over additional v4.3 timing-model formulae where they add
interoperability value beyond ISO/IEC 23009-1. Avoid duplicating formulae that are
now fully specified in the current MPEG-DASH edition.

### Representation Timing ### {#representation-timing}

#### General #### {#representation-timing-general}

Representations provide the content for periods. A representation is a sequence of media segments, an initialization segment, an optional index segment and related metadata (see ISO/IEC 23009-1 [[!MPEGDASH]] clauses 5.3.1 and 5.3.5).

The MPD describes each representation using a <b>Representation</b> element. For each representation, the MPD defines a set of <dfn export>segment references</dfn> to the media segments and metadata describing the media samples provided by the representation.

#### Sample Timeline #### {#timing-sampletimeline}

The samples within a representation exist on a linear <dfn export>sample timeline</dfn> defined by the encoder that creates the samples. Sample timelines are mapped onto the MPD timeline by metadata stored in or referenced by the MPD (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 7.3.2).

<figure>
	<img src="images/TimelineAlignment.png" alt="A sample timeline is mapped onto the MPD timeline based on parameters defined in the MPD, relating the media samples provided by a representation to the portion of the MPD timeline covered by the period that references the representation.">
	<figcaption>A sample timeline is mapped onto the MPD timeline based on parameters defined in the MPD, relating the media samples provided by a representation to the portion of the MPD timeline covered by the period that references the representation.</figcaption>
</figure>

The sample timeline does not determine what samples are presented. It merely connects the timing of the representation to the MPD timeline and allows the correct media segments to be identified when a DASH client makes scheduling decisions driven by the MPD timeline.

The same sample timeline <span class=modal-keyword>shall</span> be shared by all representations in the same adaptation set [[!MPEGCMAF]]. Representations in different adaptation sets <span class=modal-keyword>may</span> use different sample timelines.

A sample timeline is measured in <dfn export>timescale units</dfn> defined as a number of units per second. This value (the <dfn export>timescale</dfn>) <span class=modal-keyword>shall</span> be present in the MPD as <code><b>SegmentTemplate</b>@timescale</code> or <code><b>SegmentBase</b>@timescale</code> (depending on the addressing mode).

<figure>
	<img src="images/PresentationTimeOffset.png" alt="@presentationTimeOffset is the key component in establishing the relationship between the MPD timeline and a sample timeline.">
	<figcaption>`@presentationTimeOffset` is the key component in establishing the relationship between the MPD timeline and a sample timeline.</figcaption>
</figure>

The zero point of a sample timeline <span class=modal-keyword>may</span> be at the start of the period or at any earlier point. The point on the sample timeline indicated by `@presentationTimeOffset` is equivalent to the period start point on the MPD timeline (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 5.3.9.2).

Note: To transform a sample timeline position `SampleTime` to an MPD timeline position, use the formula `MpdTime = Period@start + (SampleTime - @presentationTimeOffset) / @timescale`.

See the DASH-IF Guidelines-TimingModel document [[DASHIF-TIMING]] for detailed discussion of sample timeline mechanics.

### Referencing Media Segments ### {#timing-segment-references}

#### General #### {#timing-segment-references-general}

Each segment reference addresses a media segment that corresponds to a specific time span on the sample timeline. The exact mechanism used to define segment references depends on the addressing mode used by the representation.

#### Necessary Segment References in Static Presentations #### {#necessary-references-static}

In a static presentation, a representation <span class=modal-keyword>shall</span> provide enough media segments to cover the entire time span of the period.

<figure>
	<img src="images/StaticMpdMustBeCovered.png" alt="In a static presentation, the entire period must be covered with media segments.">
	<figcaption>In a static presentation, the entire period must be covered with media segments.</figcaption>
</figure>

#### Necessary Segment References in Dynamic Presentations #### {#necessary-references-dynamic}

In a dynamic presentation, a representation <span class=modal-keyword>shall</span> provide enough media segments to cover the time span of the period that intersects with the time shift buffer at any point during the MPD validity duration.

<figure>
	<img src="images/MandatorySegmentReferencesInDynamicMpd.png" alt="In a dynamic presentation, the time shift buffer and MPD validity duration determine the set of required segment references for each representation.">
	<figcaption>In a dynamic presentation, the time shift buffer and MPD validity duration determine the set of required segment references for each representation.</figcaption>
</figure>

Note: It is a valid and common situation that a media segment is required to be referenced but is not yet available. See ISO/IEC 23009-1 [[!MPEGDASH]] for segment availability timing rules.

See the DASH-IF Guidelines-TimingModel document [[DASHIF-TIMING]] for detailed discussion of segment reference requirements.

### Clock Drift ### {#no-clock-drift}

#### General #### {#clock-drift-general}

Some encoders experience clock drift - they do not produce exactly 1 second worth of output per 1 second of input, either stretching or compressing the sample timeline with respect to the MPD timeline.

<figure>
	<img src="images/ClockDrift.png" alt="Comparison of an encoder correctly tracking wall clock time (blue) and an encoder with a clock that runs too slowly (yellow), leading it to produce fewer seconds of content than expected.">
	<figcaption>Comparison of an encoder correctly tracking wall clock time (blue) and an encoder with a clock that runs too slowly (yellow), leading it to produce fewer seconds of content than expected.</figcaption>
</figure>

Clock drift not only causes timing model violations when an insufficient amount of data is produced but also leads to de-synchronization of content in tracks encoded based on different clocks. CMAF [[!MPEGCMAF]] clauses 6.3 and 6.6.8 require tracks to be synchronized.

A DASH service <span class=modal-keyword>shall not</span> publish content that suffers from clock drift.

The solution is to adjust the encoder so that it correctly tracks wall clock time, e.g. by performing regular small adjustments to the encoder clock to counteract any "natural" drift it may be experiencing.

#### Workarounds for Clock Drift #### {#clock-drift-workarounds}

If the encoder cannot be adjusted to not suffer from clock drift, DASH packagers <span class=modal-keyword>should</span> implement workarounds to ensure the presentation conforms to targeted standards. The following are examples of approaches a DASH packager could use:

1. Drop a span of content if input is produced faster than real-time.
2. Insert regular padding content if input is produced slower than real-time (silence, blank picture, repeating frames, or short-duration periods where affected representations are not present).

Such workarounds can be disruptive and only serve as a backstop to prevent complete playback failure caused by timing model violations.

See the DASH-IF Guidelines-TimingModel document [[DASHIF-TIMING]] for detailed discussion of clock drift issues and solutions.

### Clock Synchronization ### {#clock-sync}

During playback of dynamic presentations, a <dfn export>wall clock</dfn> is used as the timing reference for DASH client decisions. This is a synchronized clock shared by the DASH client and service.

It is critical to synchronize the clocks of the DASH client and service when using a dynamic presentation because the MPD timeline of a dynamic presentation is mapped to wall clock time and many playback decisions are clock driven.

Clock synchronization mechanisms are described by <b>UTCTiming</b> elements in the MPD (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 5.8.4.11).

The MPD of a dynamic presentation <span class=modal-keyword>shall</span> include at least one <b>UTCTiming</b> element that defines a clock synchronization mechanism. If several <b>UTCTiming</b> elements are listed, their order is the order of preference [[!MPEGDASH]].

The `@schemeIdUri` of each <b>UTCTiming</b> element of the MPD <span class=modal-keyword>shall</span> be one of the following:

- `urn:mpeg:dash:utc:http-xsdate:2014`
- `urn:mpeg:dash:utc:http-iso:2014`
- `urn:mpeg:dash:utc:http-head:2014`
- `urn:mpeg:dash:utc:direct:2014`

In a low-latency service, `urn:mpeg:dash:utc:http-ntp:2014` <span class=modal-keyword>may</span> also be used. Part 4
restricts low-latency services to `http-xsdate`, `http-iso` and `http-ntp`, which
provide millisecond accuracy.

A client presenting a dynamic presentation <span class=modal-keyword>shall</span> synchronize its local clock according to the <b>UTCTiming</b> elements in the MPD and <span class=modal-keyword>shall</span> emit a warning or error to application developers when clock synchronization fails, no <b>UTCTiming</b> elements are defined, or none of the referenced clock synchronization mechanisms is supported by the client.

A DASH client <span class=modal-keyword>shall not</span> use a synchronization method that is not listed in the MPD unless explicitly instructed to do so by the application developer.

Advisement: The use of a "default time source" by DASH clients is not allowed, because it often hides interoperability problems and introduces inconsistent behaviour due to device clock differences.

Issue: Proposed change PC-P2-02, Working Group decision D-P2-02. The rules follow the DASH-IF Timing Model, including its list of four schemes. `http-ntp` is added for low-latency services only, as in the low-latency change request r8. IOP v4.3 also listed `urn:mpeg:dash:utc:ntp:2014` and `http-ntp`, noting that an NTP client "may be non-trivial, especially in browser-based clients". Part 4 differs: it makes <b>UTCTiming</b> a "should", lists six schemes, and tells clients to use the system clock when the MPD has no <b>UTCTiming</b>. Part 4 needs to follow the decision. The rule covers <b>UTCTiming</b> elements that are children of the MPD element; whether it also applies to <b>UTCTiming</b> in <b>ProducerReferenceTime</b> is open.

See Part 4 for detailed requirements on clock synchronization in live services. See the DASH-IF Guidelines-TimingModel document [[DASHIF-TIMING]] for comprehensive discussion of clock synchronization.

## DASH Representation Structures and Signalling ## {#representation-structures}

### General ### {#representation-general}

Representations in an Adaptation Set are alternatives for the same media
component unless otherwise signalled. Adaptation Sets and Representations <span class=modal-keyword>shall</span>
carry sufficient codec, profile, resolution, language, role, accessibility,
content-protection, and essential/supplemental property signalling for a client
to select and play the content.

Adaptation Set constraints from v4.3 remain applicable unless superseded by the
media-specific parts: Representations in an Adaptation Set <span class=modal-keyword>should</span> be switchable
at defined switching points and <span class=modal-keyword>should</span> use compatible decoder configurations
where switching is expected.

### Segment Information ### {#segment-information}

#### General #### {#segment-information-general}

DASH-IF IOP v5 uses the Segment information mechanisms of ISO/IEC 23009-1. This
part defines three <dfn export>addressing modes</dfn> for referencing Media Segments,
Initialization Segments, and Index Segments in interoperable DASH presentations:

1. <b>Indexed addressing</b> (SegmentBase) - Uses an index segment to reference all
   Media Segments via byte ranges in a CMAF track file
2. <b>Explicit addressing</b> (SegmentTemplate with SegmentTimeline) - Uses a
   segment timeline to explicitly signal each Media Segment's timing
3. <b>Simple addressing</b> (SegmentTemplate with duration) - Uses a nominal
   duration to derive Media Segment timing

Addressing modes not defined in this part <span class=modal-keyword>shall not</span> be used. Clients <span class=modal-keyword>should</span>
support all addressing modes defined in this part.

All Representations in the same Adaptation Set <span class=modal-keyword>shall</span> use the same addressing
mode. Representations in different Adaptation Sets <span class=modal-keyword>may</span> use different addressing
modes. Period-connected Representations <span class=modal-keyword>shall</span> use the same addressing mode in every
Period.

Addressing mode selection <span class=modal-keyword>should</span> be based on the nature of the content:

- <b>Content generated on the fly</b> (e.g., live encoding): Use explicit addressing
- <b>Content generated in advance of publishing</b> (e.g., VOD): Use indexed
  addressing or explicit addressing
- <b>Simple packager implementations</b>: <span class=modal-keyword>May</span> use simple addressing, though this
  comes at a cost of reduced applicability to multi-period scenarios and reduced
  client compatibility

<table class="data">
  <caption>Common SegmentTemplate modes.</caption>
  <thead><tr><th>Mode<th>Addressing<th>Timeline information<th>Typical use
  <tbody>
    <tr><td>Number + Duration<td>`$Number$`<td>`@duration`<td>Regular Segment duration.
    <tr><td>Time + Duration<td>`$Time$`<td>`@duration`<td>Regular Segment duration with media-time addressing; see [[#simple-addressing]] for the value and `@eptDelta`.
    <tr><td>Number + SegmentTimeline<td>`$Number$`<td><b>SegmentTimeline</b><td>Variable Segment durations with sequence-number addressing.
    <tr><td>Time + SegmentTimeline<td>`$Time$`<td><b>SegmentTimeline</b><td>Media-time addressing; accurate timeline signalling.
</table>

A SegmentTemplate-based Representation <span class=modal-keyword>shall</span> include all attributes and elements
required by ISO/IEC 23009-1 for the selected mode. Attributes and elements not
specified by this part are governed by ISO/IEC 23009-1.

Note: DVB-DASH [[DVBDASH]] restricts the addressing modes permitted for its Live
and On-Demand profiles: DVB-DASH Live-profile presentations use explicit or
simple SegmentTemplate addressing (Period.SegmentList and multiplexed
Representations are excluded), while DVB-DASH On-Demand-profile presentations use
Indexed addressing (SegmentBase) exclusively, with a single Segment per
Representation. Content intended to remain compatible with DVB-DASH players
should avoid mixing addressing modes within a Period in ways that are
incompatible with these constraints.

#### Indexed Addressing (SegmentBase) #### {#indexed-addressing}

A Representation that uses indexed addressing consists of a CMAF track file
containing an index segment, an Initialization Segment, and a sequence of Media
Segments.

Note: This addressing mode is sometimes called "SegmentBase" in other documents.

<figure>
  <img src="images/IndexedAddressing.png" alt="Indexed addressing is based on an index segment that references all Media Segments.">
  <figcaption>Indexed addressing is based on an index segment that references all Media Segments.</figcaption>
</figure>

The MPD defines the byte range in the CMAF track file that contains the index
segment. The index segment informs the client of all the Media Segments that
exist, the time spans they cover on the sample timeline, and their byte ranges.

Multiple Representations <span class=modal-keyword>shall not</span> be stored in the same CMAF track file (i.e.,
no multiplexed Representations are to be used).

At least one `Representation/BaseURL` element <span class=modal-keyword>shall</span> be present in the MPD,
containing a URL pointing to the CMAF track file.

The <code><b>SegmentBase</b>@indexRange</code> attribute <span class=modal-keyword>shall</span> be present in the MPD. The value of
this attribute identifies the byte range of the index segment in the CMAF track
file [[!MPEGDASH]]. The value is an `int-range` as defined in [[!RFC9110]] (formerly
`byte-range-spec` in RFC 7233), referencing a single range of bytes.

The <code><b>SegmentBase</b>@timescale</code> attribute <span class=modal-keyword>shall</span> be present and its value <span class=modal-keyword>shall</span> match
the value of the `timescale` field in the index segment (in the [[!ISOBMFF]]
`sidx` box) and the value of the `timescale` field in the Initialization Segment
(in the Media Header Box `mdhd` [[!ISOBMFF]]).

The `SegmentBase/Initialization@range` attribute <span class=modal-keyword>shall</span> identify the byte range of
the Initialization Segment in the CMAF track file. The value is an
`int-range` as defined in [[!RFC9110]], referencing a single range of bytes. The <code><b>Initialization</b>@sourceURL</code> attribute <span class=modal-keyword>shall not</span> be used.

Indexed addressing enables all data associated with a single Representation to be
stored in a single CMAF track file from which byte ranges are served to clients
to supply Media Segments, the Initialization Segment, and the index segment. This
gives it unique advantages:

- A single large file is more efficient to transfer and cache than many small
  files, reducing computational and I/O overhead
- CDNs are aware of the nature of byte-range requests and can preemptively
  read-ahead to fill the cache ahead of playback

#### Explicit Addressing (SegmentTemplate with SegmentTimeline) #### {#explicit-addressing}

A Representation that uses explicit addressing consists of a set of Media
Segments accessed via URLs constructed using a template defined in the MPD, with
the MPD explicitly signaling the start time and duration of each Media Segment.

Note: This addressing mode is sometimes called "SegmentTemplate with
SegmentTimeline" in other documents.

The <code><b>SegmentTemplate</b>@media</code> attribute <span class=modal-keyword>shall</span> contain the URL template for
referencing Media Segments. The <code><b>SegmentTemplate</b>@initialization</code> attribute <span class=modal-keyword>shall</span>
contain the URL template for referencing Initialization Segments.

Either the `$Time$` or `$Number$` template variable <span class=modal-keyword>shall</span> be present in
<code><b>SegmentTemplate</b>@media</code> to uniquely identify Media Segments:

- If using `$Number$` addressing, the number of the first segment reference is
  defined by <code><b>SegmentTemplate</b>@startNumber</code> (default value 1) [[!MPEGDASH]]
- If using `$Time$` addressing, the template value for each segment reference is
  the segment start point on the sample timeline [[!MPEGDASH]]

The <b>SegmentTimeline</b> element <span class=modal-keyword>shall</span> be present and <span class=modal-keyword>shall</span> contain one or more `S`
elements that define the sequence of Media Segments. Each `S` element defines:

- `@t` - Start time of the first Media Segment in this sequence (in timescale
  units). If omitted, the start time is derived from the previous `S` element
- `@d` - Duration of each Media Segment in this sequence (in timescale units)
- `@r` - Number of times to repeat this Media Segment duration (optional, default
  0)

The value of `S@r` is nonnegative, except for the last `S` element, which <span class=modal-keyword>may</span> have a
negative value, indicating that the repeated segment references continue up to a
Media Segment that ends at or overlaps the Period end point [[!MPEGDASH]].

The <code><b>SegmentTemplate</b>@duration</code> attribute is not present [[DASHIF-TIMING]].

The `S@n` attribute <span class=modal-keyword>shall not</span> be used: segment numbers form a continuous sequence
starting with <code><b>SegmentTemplate</b>@startNumber</code>.

The <code><b>SegmentTemplate</b>@eptDelta</code> attribute <span class=modal-keyword>shall not</span> be present with
explicit addressing. The information it represents can be calculated from the
SegmentTimeline, and its presence only creates a possibility of conflicting data.

Updates to the MPD of a dynamic presentation <span class=modal-keyword>may</span> add `S` elements, remove expired `S`
elements, increment <code><b>SegmentTemplate</b>@startNumber</code>, add `S@t` to the first `S`
element or increase `S@r` of the last `S` element, but <span class=modal-keyword>shall not</span> otherwise modify
existing `S` elements.

Issue: Proposed change PC-P2-07, Working Group decision D-P2-07. These rules, and the
rules on addressing modes in [[#segment-information-general]] and on Period start
and end in [[#simple-addressing]], come from the DASH-IF Timing Model and were not
carried over into the draft. Not carried over yet: the Timing Model rules on
unnecessary segment references and on the structure of the index segment. Open:
whether the SegmentTimeline and SegmentTemplate features added by later editions of
ISO/IEC 23009-1 (for example `S@k`, `S@p`, <b>Pattern</b> and
<code><b>SegmentTemplate</b>@endNumber</code>) fall under "addressing modes not
defined in this part".

Explicit addressing is particularly suitable for:

- Content generated on the fly (e.g., live encoding)
- Variable Media Segment durations
- Accurate timeline signaling for multi-period content

#### Simple Addressing (SegmentTemplate with duration) #### {#simple-addressing}

A Representation that uses simple addressing consists of a set of Media Segments
accessed via URLs constructed using a template defined in the MPD, with the MPD
describing the nominal time span of the sample timeline covered by each Media
Segment.

Note: This addressing mode is sometimes called "SegmentTemplate without
SegmentTimeline" in other documents.

Advisement: Simple addressing defines the nominal time span of each Media Segment
in the MPD. The true time span covered by samples within the Media Segment can be
slightly different than the nominal time span (up to ±50% of the nominal
duration).

The <code><b>SegmentTemplate</b>@duration</code> attribute defines the nominal duration of a Media
Segment in timescale units [[!MPEGDASH]].

The <code><b>SegmentTemplate</b>@media</code> attribute <span class=modal-keyword>shall</span> contain the URL template for
referencing Media Segments. The <code><b>SegmentTemplate</b>@initialization</code> attribute <span class=modal-keyword>shall</span>
contain the URL template for referencing Initialization Segments.

Either the `$Time$` or `$Number$` template variable <span class=modal-keyword>shall</span> be present in
<code><b>SegmentTemplate</b>@media</code> to uniquely identify Media Segments:

- If using `$Number$` addressing, the number of the first segment reference is
  defined by <code><b>SegmentTemplate</b>@startNumber</code> (default value 1) [[!MPEGDASH]]
- If using `$Time$` addressing, the template value for each segment reference is
  the segment start point on the sample timeline minus `@eptDelta` [[!MPEGDASH]]

The `@eptDelta` attribute indicates the offset of the first Media Segment relative to
the Period start point. The `@eptDelta` attribute <span class=modal-keyword>shall</span> be present if its
value is not zero.

Note: `@eptDelta` is expressed as an offset from the Period start point to the
segment start point of the first Media Segment [[!MPEGDASH]]. The value will be
negative if the first Media Segment starts before the Period start point.

When simple addressing is used, the Media Segment that starts at or overlaps the
Period start point <span class=modal-keyword>shall</span> contain a sample that starts at or overlaps the Period start
point, and the Media Segment that ends at or overlaps the Period end point <span class=modal-keyword>shall</span>
contain a sample that ends at or overlaps the Period end point.

Simple addressing enables packager logic to be very simple. This simplicity comes
at a cost of reduced applicability to multi-period scenarios and reduced client
compatibility.

### Segment List Computation ### {#segment-list-computation}

A DASH client derives the Segment list for a Representation from the MPD. For
`@duration`-based addressing, the segment sequence is derived from Period timing,
`@duration`, `@timescale`, `@startNumber`, and `@presentationTimeOffset`. For
<b>SegmentTimeline</b>-based addressing, the sequence is derived from the ordered `S`
elements and their `@t`, `@d`, and `@r` values.

For `$Time$` addressing, the value substituted into the URL is the segment start point
on the sample timeline: as signalled by the SegmentTimeline for explicit addressing,
and as defined in [[#simple-addressing]] for simple addressing. For `$Number$` addressing, the
value substituted into the URL is the segment number starting at `@startNumber`.

Issue: Reconstruct the full Part 2 draft Table 5 (mandatory/optional/default
SegmentTemplate parameters for the three modes) and the detailed segment-list
computation examples. [GROUNDED_BY=dashif-iop-v5-part2-draft#45..#51]

### Subsegment Information ### {#subsegment-information}

Subsegment information <span class=modal-keyword>may</span> be used by clients for byte-range access, random
access, trick modes, low-latency operation, and other optimizations. Where CMAF
Chunks are used, the low-latency constraints of Part 4 apply. Subsegment
information <span class=modal-keyword>shall</span> be consistent with the media data and Segment addressing.

### Segment and Representation to Media Presentation Time Mapping ### {#segment-time-mapping}

For each Segment, the media presentation time is derived from media timestamps,
`@timescale`, `@presentationTimeOffset`, and the Period start.

Media Segments contain one or more consecutive media samples, and consecutive
Media Segments in the same Representation contain consecutive media samples
[[!MPEGCMAF]].

# CMAF to DASH Mappings # {#cmaf-to-dash}

## Introduction ## {#cmaf-to-dash-intro}

The CMAF-to-DASH mapping preserves CMAF constraints while exposing DASH client
operations through the MPD. In particular:

- a CMAF Header maps to an Initialization Segment;
- a CMAF Segment maps to a DASH Media Segment;
- a CMAF Track maps to a DASH Representation;
- CMAF Switching Sets map to switchable DASH Representation sets; and
- CMAF Selection Sets map to alternative media-component selections.

The MPD <span class=modal-keyword>shall not</span> signal switching or selection capabilities that are not
supported by the underlying CMAF media.

## Period Connectivity ## {#period-connectivity}

### General ### {#period-connectivity-general}

Content can be offered so that the contents of an Adaptation Set are technically
compatible with the contents of an Adaptation Set in a previous Period
[[!MPEGDASH]]. Such Adaptation Sets are <dfn export>period-connected</dfn>.

The main characteristic of connectivity is that the Initialization Segments of
Representations with matching `@id` in period-connected Adaptation Sets are
functionally equivalent [[!MPEGDASH]]: the Initialization Segment of a
Representation in one period-connected Adaptation Set can be used to initialize
playback of the Representation with the same `@id` in the other. Connectivity is
typically achieved by encoding the content of several Periods with the same encoder
and the same settings.

Advisement: In encrypted content, the content key identifier `default_KID` is part
of the Initialization Segment. Using a different content key breaks period
connectivity that would otherwise exist due to matching codec configuration.

Adaptation Sets <span class=modal-keyword>shall not</span> be signalled as period-connected if the set of
Representations in them is different, even if all shared Representations remain
compatible.

An MPD <span class=modal-keyword>may</span> contain unrelated Periods between Periods that contain
period-connected Adaptation Sets. Period connectivity <span class=modal-keyword>may</span> be chained across any
number of Periods.

Period-connected Adaptation Sets <span class=modal-keyword>should</span> be signalled in the MPD as period-connected.
This signalling helps clients to ensure seamless playback across Period transitions.

<figure>
  <img src="images/PeriodConnectivity.png" alt="Adaptation Sets in later Periods that refer to period-connected Adaptation Sets in earlier Periods.">
  <figcaption>Adaptation Sets can be signalled as period-connected. Arrows point from
  the later to the earlier Period: the client can use the decoder configuration it
  used where the arrow points to.</figcaption>
</figure>

The sample timelines of Representations in period-connected Adaptation Sets
<span class=modal-keyword>may</span> be discontinuous between two Periods (for example due to encoder clock
wrap-around, or content skipped for editorial reasons). See also
[[#period-continuity]].

The following signalling in the MPD indicates that two Adaptation Sets are
period-connected across two Periods [[!MPEGDASH]]:

- The Adaptation Set in the later Period has a <b>SupplementalProperty</b> descriptor
    with `@schemeIdUri` set to `urn:mpeg:dash:period-connectivity:2015` and `@value`
    set to the `Period@id` of the earlier Period.
- The two Adaptation Sets have the same `@id` and the same set of
    `Representation@id` values.

Issue: Proposed change PC-P2-04, Working Group decision D-P2-04. This text follows
the DASH-IF Timing Model [[DASHIF-TIMING]]. It replaces draft text that had no
source, attributed conditions to a clause of ISO/IEC 23009-1 that could not be
verified, and contradicted the Timing Model: it required adjacent Periods and a
continuous timeline, and asked for "period-disconnected" signalling, which does not
exist.

### Segment Overlap on Period Connectivity ### {#segment-overlap-period-connectivity}

As a Period can start or end in the middle of a Media Segment, the same Media
Segment can be referenced by two period-connected Adaptation Sets, with one part of
it scheduled for playback during the earlier Period and the other part during the
later Period. This is likely when no sample timeline discontinuity is introduced by
the transition.

<figure>
  <img src="images/SegmentOverlapOnPeriodConnectivity.png" alt="Segment 4 referenced by both Periods at a period-connected transition.">
  <figcaption>The same Media Segment often exists in two Periods at a
  period-connected transition. On the diagram, this is segment 4.</figcaption>
</figure>

Clients <span class=modal-keyword>should not</span> present a Media Segment twice when it occurs on both sides of a
Period transition in a period-connected Adaptation Set.

Clients <span class=modal-keyword>should</span> ensure seamless playback of period-connected Adaptation Sets in
consecutive Periods. Clients unable to ensure seamless playback <span class=modal-keyword>may</span> incur some
amount of time shift at the Period transition point, provided that the resulting
time shift is permitted by this part.

Note: The exact mechanism that ensures seamless playback depends on client
capabilities and is implementation-specific. A shared Media Segment that overlaps
the Period boundary may need to be detected and deduplicated to avoid presenting it
twice.

### Period Continuity ### {#period-continuity}

In addition to period connectivity, [[!MPEGDASH]] clause 5.3.2.4 defines
<dfn export id="dfn-period-continuity">period continuity</dfn>. Continuity is a special case of period connectivity
that indicates no timeline discontinuity is present at the transition point between
the media samples of the two continuous Periods. Under continuity conditions, the
client is expected to be able to continue seamless playback by merely appending
Media Segments from the new Period, without any reconfiguration at the Period
boundary.

Continuity <span class=modal-keyword>shall not</span> be signalled if the first/last sample in the Media Segment
on the Period boundary does not exactly start/end on the Period boundary. This
cannot be expected to be generally true, as Period boundaries are often an
editorial decision independent of the Media Segment and sample layout.

Period continuity <span class=modal-keyword>may</span> be signalled in the MPD when the above condition is met,
in which case period connectivity <span class=modal-keyword>shall not</span> be simultaneously signalled on the
same Representation. Continuity implies connectivity [[!MPEGDASH]].

The signalling of period continuity is the same as for period connectivity, except
that the value to use for `@schemeIdUri` is `urn:mpeg:dash:period-continuity:2015`
[[!MPEGDASH]] clause 5.3.2.4.

Clients <span class=modal-keyword>may</span> take advantage of any platform-specific optimizations for seamless
playback that knowledge of period continuity enables; beyond that, clients <span class=modal-keyword>shall</span>
treat continuity the same as connectivity.

## Samples on Period Boundaries ## {#samples-on-period-boundaries}

Segment start points and segment end points do not need to be aligned with Period
start and end points [[!MPEGDASH]]. The general expectation is that only the content
within the Period time span is presented. Allowing overflow outside this time span
means that Periods can be started and ended at arbitrary positions on the MPD
timeline without leaving gaps. Starting and ending Periods is an editorial decision,
typically independent of the technical structure of the media.

<figure>
  <img src="images/SamplesOnPeriodBoundary.png" alt="Media Segments and samples that lie partly or entirely outside a Period.">
  <figcaption>Media Segments and samples need not align with Period boundaries. Some
  samples may be entirely outside a Period (grey) and some may overlap the Period
  boundary (yellow).</figcaption>
</figure>

Clients <span class=modal-keyword>shall not</span> present any samples from Media Segments that are entirely outside
the Period, even if such Media Segments are referenced.

If a Media Segment overlaps a Period boundary, clients <span class=modal-keyword>should not</span> present the samples
that lie outside the Period and <span class=modal-keyword>should</span> present the samples that lie partially or
entirely within the Period.

Note: Which samples are presented is up to the client. It may be impractical to
present Media Segments only partially, depending on the client platform, the type of
media samples and the dependencies between samples.

As perfect alignment between sample and Period boundaries cannot be expected,
clients <span class=modal-keyword>may</span> incur a small time shift in either direction (within the extents
permitted by this part) when playing a dynamic
presentation and moving into or out of a Period whose boundary is not aligned with
sample boundaries.

Every sample that a Period presents <span class=modal-keyword>shall</span> be decodable from the Initialization
Segment and the Media Segments that the Period references. A Media Segment that
overlaps the Period start point is referenced by the Period, so samples presented in
the Period can depend on earlier samples in the same Media Segment, but not on
samples that only another Period references.

Issue: Proposed change PC-P2-05, Working Group decision D-P2-05. The client rules
follow the DASH-IF Timing Model. The decodability rule is new: it states what
"Periods are self-contained" ([[#period-timing-general]]) means for decoding. It is a
proposal of the editors, not text from a source, and the Working Group needs to
check it against content with open GOP structures, where the leading samples of a
Media Segment depend on the previous Media Segment. The
draft text it replaces had no source, allowed samples to depend on samples of the
previous Period, which contradicts [[#period-timing-general]], and required
continuous presentation times and random access points at Period boundaries, which
contradicts the Timing Model.

## Tracks of Unequal Length ## {#non-equal-length-tracks}

This subclause is informative.

### General ### {#non-equal-length-tracks-general}

For content processing reasons, some tracks can have a different duration from
others. For example, the audio track might start a fraction of a second before the
video track and end some time before the video track ends.

<figure>
  <img src="images/NonequalLengthTracks-Initial.png" alt="Audio and video tracks with different start and end times.">
  <figcaption>Content with different track lengths, before packaging as DASH.</figcaption>
</figure>

Every Representation covers its Period with Media Segments (see
[[#necessary-references-static]] and [[#necessary-references-dynamic]]). The
following options exist; they can be combined.

### Cutting ### {#cutting-strategy}

<figure>
  <img src="images/NonequalLengthTracks-CutEverything.png" alt="Tracks cut to the shortest common time span.">
  <figcaption>Content may be cut (black) to equalize track lengths.</figcaption>
</figure>

The simplest option is a single Period with Representations cut to the shortest
common time span. Depending on the content that is removed, this may or may not be
acceptable.

### Padding ### {#padding-strategy}

<figure>
  <img src="images/NonequalLengthTracks-PadEverything.png" alt="Tracks padded to the same length.">
  <figcaption>Content may be padded (green) to equalize track lengths.</figcaption>
</figure>

To preserve all track contents, the most interoperable option is to add padding
samples (for example silence or black frames) to all tracks, so that every
Representation covers the entire Period. The padding needs to match the codec
configuration of the real content, which can require changes to the encoding
process.

### Period Splitting ### {#period-splitting-strategy}

<figure>
  <img src="images/NonequalLengthTracks-MakePeriods.png" alt="A new Period starts whenever a track starts or ends.">
  <figcaption>New Periods may be started at any change in the set of available
  tracks.</figcaption>
</figure>

Another option that preserves track contents is to split the content into several
Periods with different sets of Representations, starting a new Period whenever a
track starts or ends (see [[#period-splitting]]).

Some clients are known to fail when moving from a Period with audio and video to a
Period with only one of these components. Such transitions are best avoided unless
the capabilities of the clients are known.

### Combination ### {#mixed-strategy}

<figure>
  <img src="images/NonequalLengthTracks-Mix.png" alt="Cutting, padding and Period splitting combined.">
  <figcaption>The approaches can be combined: cutting in some places (black), padding
  in others (green), and several Periods where needed.</figcaption>
</figure>

### Choosing an Option ### {#strategy-selection}

Considerations include:

- whether all content needs to be preserved (cutting removes content);
- bandwidth (padding adds data);
- client capabilities (Period transitions, and Periods with fewer components);
- the size of the differences (small differences are easily padded); and
- the content type (audio padding is simpler than video padding; subtitles may end
    early without padding).

## Period Splitting ## {#period-splitting}

This subclause is informative.

### General ### {#period-splitting-general}

Common reasons to split a Period in two are:

- to insert an ad Period in the middle of an existing Period;
- a change of parameters of an Adaptation Set (for example the `default_KID` or the
    display aspect ratio) that requires a new Period to update the signalling; and
- Adaptation Sets that become available or unavailable (for example different
    languages).

### How to Split a Period ### {#how-to-split}

<figure>
  <img src="images/SplitInTwoPeriods-Before.png" alt="One Period with audio and video segments and samples, before the split.">
  <figcaption>Presentation with one Period, before splitting.</figcaption>
</figure>

A Period can be split at any point in time, as long as both resulting Periods conform
to this part (for example, each contains at least one Media Segment). Splitting
requires changes to the MPD only, not to the Media Segments. The split can fall in
the middle of a Media Segment and in the middle of a sample:

- a Media Segment that overlaps the Period boundary exists in both Periods
    ([[#segment-overlap-period-connectivity]]);
- Representations that continue across the split are signalled as period-connected
    ([[#period-connectivity]]);
- clients deduplicate boundary-overlapping Media Segments where needed for seamless
    playback, and present only the samples within the current Period
    ([[#samples-on-period-boundaries]]).

<figure>
  <img src="images/SplitInTwoPeriods-After.png" alt="Two Periods that share the Media Segment at the split point.">
  <figcaption>Presentation with two Periods, after splitting. The Media Segments at
  the split point are referenced by both Periods.</figcaption>
</figure>

With indexed addressing, both Periods reference all Media Segments, as they use the
same index segment; clients ignore Media Segments outside the Period. Simple
addressing has significant limitations on alignment at the Period start, which
makes it unsuitable for some multi-Period cases (see [[#simple-addressing]]). Other
Periods, for example ads, can be inserted between the two Periods; this does not
change the addressing and timing of the two Periods.

Issue: Proposed change PC-P2-06, Working Group decision D-P2-06. The two subclauses
become informative and follow the examples of the DASH-IF Timing Model
[[DASHIF-TIMING]]. The draft had turned these examples into requirements without a
source: Period boundaries at random access points, decoder reset, and no sample
dependencies across a boundary for "period-disconnected" Periods, together with
requirements that cannot be tested (for example "decision criteria shall be
clearly defined"). The Timing Model splits Periods at any point.

## Good Multi-Period CMAF Content ## {#good-multi-period}

Multi-Period content is common for ad insertion, program boundaries, blackout
replacement, and service operations. Periods can start and end at any point
([[#period-splitting]]); continuity of an Adaptation Set across Periods is signalled
with period connectivity or period continuity ([[#period-connectivity]],
[[#period-continuity]]).

A service offering continuous multi-Period CMAF content <span class=modal-keyword>should</span> ensure:

- decoder configurations are compatible across Periods where continuity is
    expected;
- the same media component semantics are preserved across adjacent Periods; and
- Period start times and Segment timing are consistent with the intended media
    presentation timeline.

Issue: The Part 2 draft contains substantial unfinished text on Good
Multi-Period CMAF Content, including continuous CMAF multi-Period content,
service-offering requirements, client-processing requirements, and profile
signalling. This draft captures the core intent only; the detailed profile text
must be completed with Part 5 ad-insertion alignment. [GROUNDED_BY=dashif-iop-v5-part2-draft#73..#93]
Following proposals PC-P2-04 to PC-P2-06, the draft's requirements that Period
boundaries align with random access points and that a Period boundary does not
require a decoder reset "unless such discontinuity is intentionally signalled" are
removed: the Timing Model splits Periods at any point and has no signalling for
intended discontinuities.

## Multi-Period Content Profile Signalling ## {#multi-period-profile-signalling}

Where a DASH-IF profile or identifier is used to signal multi-Period CMAF
constraints, the signalling <span class=modal-keyword>shall</span> be present at the MPD or Period level as
specified by that profile. Clients that claim support for the profile <span class=modal-keyword>shall</span>
support the associated multi-Period processing rules.

Issue: Confirm whether legacy v4.3 profile identifiers such as the DASH-IF Mixed
On-Demand profile remain valid, are deprecated, or are replaced by IOP v5
identifiers. [GROUNDED_BY=dashif-iop-v4-3#90]

# Common Service Functions # {#common-service-functions}

## Bandwidth Signalling ## {#bandwidth-signalling}

<code><b>Representation</b>@bandwidth</code> <span class=modal-keyword>shall</span> be authored according to ISO/IEC 23009-1 and
<span class=modal-keyword>shall</span> reflect the bandwidth needed for stable retrieval and playback of the
Representation. Content authors <span class=modal-keyword>should</span> ensure that bandwidth values are
sufficiently accurate for adaptation logic and are consistent across equivalent
Representations.

Issue: Reconcile the Part 2 draft bandwidth-signalling requirements and client
processing guidance with the current MPEG-DASH definition of `@bandwidth` and
with media-specific constraints. [GROUNDED_BY=dashif-iop-v5-part2-draft#94..#97]

## Static Services ## {#static-services}

A static service uses `MPD@type="static"`. All media announced in the MPD is
available for consumption without requiring MPD updates. Static services <span class=modal-keyword>may</span> use
any Segment or Subsegment information mode permitted by this part and the
applicable profile.

For static services:

- <code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be `static`;
- the Media Presentation duration <span class=modal-keyword>shall</span> be determinable from the MPD;
- <code><b>MPD</b>@minimumUpdatePeriod</code> <span class=modal-keyword>shall not</span> be present; and
- dynamic-service-only attributes such as <code><b>MPD</b>@timeShiftBufferDepth</code> and
    <code><b>MPD</b>@suggestedPresentationDelay</code> <span class=modal-keyword>should not</span> be present.

Client implementations <span class=modal-keyword>shall</span> ignore dynamic-only timing information if it is
erroneously present in a static service unless a referenced profile specifies
otherwise.

## Dynamic Services ## {#dynamic-services}

A dynamic service uses `MPD@type="dynamic"`. Media availability evolves over
wall-clock time, and the client derives Segment availability from the MPD and the
time-synchronization rules in Part 4. Dynamic services <span class=modal-keyword>may</span> be MPD-controlled or
<span class=modal-keyword>may</span> use segment-based signalling for MPD validity and updates.

The generic timing and addressing principles in this part apply to dynamic
services; live-service-specific requirements are defined in Part 4.

## MPD Updates ## {#mpd-updates}

An MPD update publishes a new MPD instance for the same Media Presentation. The
updated MPD <span class=modal-keyword>shall</span> maintain a consistent MPD timeline and <span class=modal-keyword>shall</span> update
<code><b>MPD</b>@publishTime</code> whenever the MPD content changes. Clients use the MPD update
mechanisms of ISO/IEC 23009-1, including <code><b>MPD</b>@minimumUpdatePeriod</code>, MPD validity
expiry events, and <code><b>MPD</b>.<b>Location</b></code> where applicable.

Note: DVB-DASH [[DVBDASH]] enumerates a fixed set of MPD update changes that
DVB-DASH players are required to support (adding Representations/Adaptation
Sets, updating <b>SegmentTimeline</b> `S` elements, switching `MPD@type` from
dynamic to static, adding/removing/updating BaseURL and Event/InbandEventStream
elements, and adding/removing Periods without invalidating already-available
Segment references) and a set of attributes that <span class=modal-keyword>shall not</span> change between
updates (`@timeShiftBufferDepth`, `@availabilityStartTime`,
`Period@AssetIdentifier`, `Period@id`/`@start` for a given dynamic Period, and
several per-Representation identifiers). Services targeting DVB-DASH
compatibility should restrict MPD updates to this enumerated set.

Issue: Complete the Part 2 draft MPD update rules and reconcile with Part 4 live
service text to avoid duplication. [GROUNDED_BY=dashif-iop-v5-part2-draft#105..#108]

## MPD and Segment Locations ## {#locations}

The <code><b>MPD</b>.<b>Location</b></code> element <span class=modal-keyword>may</span> be used to redirect clients to another MPD update
location. <b>BaseURL</b> elements at MPD, Period, Adaptation Set, Representation, or
Segment levels <span class=modal-keyword>may</span> be used to resolve Segment URLs, support replication, and
offer content through multiple CDNs. Content authors <span class=modal-keyword>shall</span> ensure that reference
resolution is deterministic and follows ISO/IEC 23009-1.

A service <span class=modal-keyword>may</span> use multiple <b>BaseURL</b> elements for redundancy, load distribution,
or CDN selection. Client behaviour for multiple Base URLs is governed by
ISO/IEC 23009-1 and any applicable DASH-IF part.

## Gaps and Discontinuities ## {#gap-handling}

An MPD can express gaps, for example with a SegmentTimeline whose `S@t` value lies
after the end of the previous Media Segment. The sequence of segment references
provided for a Representation <span class=modal-keyword>shall not</span> leave gaps between Media Segments or define
overlapping Media Segments [[DASHIF-TIMING]]. Every Representation also covers its
Period with Media Segments ([[#necessary-references-static]],
[[#necessary-references-dynamic]]), and consecutive Media Segments contain
consecutive media samples ([[#segment-time-mapping]]). Periods are consecutive, so
there are no gaps between Periods either.

If media is lost, the service applies one of the techniques in
[[#segment-loss-handling]]. For discontinuities of the sample timeline between
Periods, see [[#period-connectivity]].

A client <span class=modal-keyword>shall not</span> infer media availability in an interval that is not signalled by
the MPD or media data.

Issue: Proposed change PC-P2-03, Working Group decision D-P2-03. The draft allowed
signalled gaps here, but forbade them in [[#necessary-references-static]],
[[#necessary-references-dynamic]], [[#segment-loss-handling]] and
[[#forbidden-techniques]], following the DASH-IF Timing Model. This text keeps the
prohibition and states the Timing Model rule on segment references. Parts 3 and 4 still name gap signalling as a use of SegmentTimeline and
need to follow the decision. Client behaviour when a service violates the rule is not
specified yet.

## MPD Size and Structural Limits ## {#mpd-size-limits}

Note: DVB-DASH [[DVBDASH]] imposes hard structural limits on the MPD that are not
mandated by ISO/IEC 23009-1 itself: a maximum MPD size of 256 KB before and after
xlink resolution, a maximum of 64 Periods, a maximum of 16 Adaptation Sets per
Period, and a maximum of 16 Representations per Adaptation Set. DVB-DASH also
requires a minimum Segment duration of 960 ms (except for the final Segment of a
Period) and caps subtitle Segment size at 512 KB. Services that need to remain
usable by DVB-DASH players should keep MPD structure within these limits even
where this part and ISO/IEC 23009-1 do not themselves impose such a limit.

# Content Annotation and Media Mapping # {#content-annotation}

Content annotation and media-specific mapping are handled by the media parts and
by descriptors defined in ISO/IEC 23009-1. This part defines only common
principles: descriptors <span class=modal-keyword>shall</span> be used consistently, <span class=modal-keyword>shall not</span> contradict the
media data, and <span class=modal-keyword>shall</span> provide enough information for a DASH client and the
application to perform selection, switching, accessibility handling, and
protection processing.

Issue: The Part 2 draft contains a future framework for content annotation and
media mapping (including client processing reference model text). This needs to
be reconciled with Parts 7, 8, 9, 10, and HTML5/MSE platform processing before it
can become normative. [GROUNDED_BY=dashif-iop-v5-part2-draft#116..#129]

# Segment Loss Handling # {#segment-loss-handling}

Due to network or other faults, it is possible that Media Segments do not reach
the DASH packager, effectively creating a discontinuity in a Representation. As
DASH clients typically have difficulties processing content with gaps and the
timing model forbids gaps in general, missing segments would likely lead to an
unsatisfactory playback experience for end-users.

<figure>
  <img src="images/MissingSegment.png" alt="A DASH packager might not have every Media Segment available when it needs to publish them. Corrective actions must be taken to ensure an uninterrupted timeline is presented to DASH clients.">
  <figcaption>A DASH packager might not have every Media Segment available when
  it needs to publish them. Corrective actions must be taken to ensure an
  uninterrupted timeline is presented to DASH clients.</figcaption>
</figure>

DASH services <span class=modal-keyword>shall not</span> publish Periods that have missing segments, whether the
segment loss is described by "missing content segments" ([[!MPEGDASH]] clause
6.2.6) or by any other means (including not describing it).

<figure>
  <img src="images/MissingSegment-FixWithPeriodSplitting.png" alt="The simplest correction is to start a new Period that does not include the affected Representation for the duration of the loss. Other Representations remain present and a client can often continue seamless playback without the missing Representation.">
  <figcaption>The simplest correction is to start a new Period that does not
  include the affected Representation for the duration of the loss. Other
  Representations remain present and a client can often continue seamless
  playback without the missing Representation.</figcaption>
</figure>

Instead, DASH services <span class=modal-keyword>should</span> start a new Period that does not include the
Representation that would experience a gap, later restoring the Representation
with a new Period transition. Period-connected Adaptation Sets can enable DASH
clients to perform such transitions seamlessly in some scenarios.

<figure>
  <img src="images/MissingSegment-FixWithPlaceholder.png" alt="Other solutions might involve replacing the missing Media Segment with a placeholder, either from a different Representation or an entirely artificial one.">
  <figcaption>Other solutions might involve replacing the missing Media Segment
  with a placeholder, either from a different Representation or an entirely
  artificial one.</figcaption>
</figure>

Note: Some DASH clients experience difficulties when transitioning to/from a very
short Period (e.g. with a duration of only 1 Media Segment). Implementations
<span class=modal-keyword>may</span> extend the transition Period for better compatibility with such clients.

Alternatively, given a sufficiently capable DASH packager and provided that
technical constraints of Representations are satisfied, the missing Media Segment
<span class=modal-keyword>may</span> be replaced with an aligned Media Segment from a lower bitrate.

# Stand-alone Text Track Timing # {#standalone-text-timing}

Some services store text Adaptation Sets in stand-alone IMSC1 or WebVTT files,
without segmentation or [[!ISOBMFF]] encapsulation.

Note: Storing text tracks in stand-alone files is not permitted by [[!MPEGCMAF]].
A DASH service that is intended to conform to [[!MPEGCMAF]] stores text tracks as
segmented CMAF tracks.

Timecodes in stand-alone text files <span class=modal-keyword>shall</span> be relative to the Period start point.

`@presentationTimeOffset` <span class=modal-keyword>shall not</span> be present in the Representation and <span class=modal-keyword>shall</span>
be ignored by clients if present.

# Forbidden Techniques # {#forbidden-techniques}

Some aspects of [[!MPEGDASH]] are not compatible with the interoperable timing
model defined in this document. In the interest of clarity, they are explicitly
listed here:

- The `@presentationDuration` attribute <span class=modal-keyword>shall not</span> be used. This information
    serves no purpose under the interoperable timing model.
- The `@availabilityTimeComplete` attribute <span class=modal-keyword>shall not</span> be used, except with the value
    `false` on a <b>SegmentTemplate</b> or <b>BaseURL</b> element that applies to a
    Low-Latency Chunked Adaptation Set as defined in Part 4. Outside those Adaptation
    Sets, the concept of "incomplete but available" Media Segments that this attribute
    enables is not part of the interoperable timing model.
- There <span class=modal-keyword>shall not</span> be "missing content segments" ([[!MPEGDASH]] clause 6.2.6) in
    the content. If content is lost during processing, the expectation is that the
    encoder/packager will either replace it with valid content (e.g. content from
    a lower Representation or blank picture or silent audio) or start a new Period
    that does not contain the Representation that incurs data loss (see
    [[#segment-loss-handling]]).

Issue: Proposed change PC-P2-01, Working Group decision D-P2-01. The draft forbade
`@availabilityTimeComplete` for all services, following the DASH-IF Timing Model.
The low-latency change request r8 (clause 9.X.4.5, item 5) requires the attribute,
set to `false`, for Low-Latency Chunked Adaptation Sets, and names it as an
attribute of the Adaptation Set or the Representation. In the MPD schema the
attribute exists only on <b>SegmentBase</b>, <b>SegmentTemplate</b>,
<b>SegmentList</b> and <b>BaseURL</b>, so the exception names those elements. Part 4
defines Low-Latency Chunked Adaptation Sets but does not include the r8 rules for
this attribute yet; Part 4 and this exception need to be agreed together.

# Timing Constraints # {#timing-constraints}

## Large Timescales and Time Values ## {#timescale-constraints}

[[!ECMASCRIPT]] is unable to accurately represent all integer values greater than 2<sup>53</sup> − 1 (`9007199254740991`, `Number.MAX_SAFE_INTEGER`) using built-in types. Therefore, interoperable services cannot use such values.

All timescales and start times used in a DASH presentation <span class=modal-keyword>shall</span> be sufficiently small that no timecode value exceeding 2<sup>53</sup> − 1 will be encountered, even during the publishing of long-lasting live services.

Note: This may require the use of 64-bit fields, although the values must still not exceed 2<sup>53</sup> − 1.

<div class="example">

The issue does not arise with the common 90 KHz timescale. Counting time since the Unix epoch until 11 November 2019 we get `141721093260000` which is well within the allowed range of values.

Another common timescale is 10000000 (10 million timescale units per second) often used by Smooth Streaming. Counting time since the Unix epoch until 11 November 2019 we get `15746788140000000` which does exceed the critical value and will result in broken playback on many clients! To correct such an error, use a smaller timescale or an MPD timeline zero point that is not so far in the past.

</div>

## Representing Durations in XML ## {#xml-duration-constraints}

All units expressed in MPD fields of datatype `xs:duration` <span class=modal-keyword>shall</span> be treated as fixed size:

* 60S = 1M (minute)
* 60M = 1H
* 24H = 1D
* 30D = 1M (month)
* 12M = 1Y

MPD fields having datatype `xs:duration` <span class=modal-keyword>shall not</span> use the year and month units and <span class=modal-keyword>should</span> be expressed as a count of seconds, without using any of the larger units.


# Open Issues and Work Items # {#open-issues}

The following work items remain before Part 2 can be considered complete:

<table class="data">
  <caption>Part 2 open issues and topics to progress.</caption>
  <thead><tr><th>Topic<th>Status<th>Source grounding<th>Next action
  <tbody>
    <tr><td>Overview clause<td>Drafted<td>`dashif-iop-v5-part2-draft#10`<td>Replace the draft's "To be done" with reviewed overview text.
    <tr><td>CMAF structural model figure<td>Open<td>`dashif-iop-v5-part2-draft#13..#17`<td>Redraw the CMAF content model as a clean diagram or table.
    <tr><td>SegmentTemplate parameter table<td>Open<td>`dashif-iop-v5-part2-draft#45..#51`<td>Recreate Table 5 (M/O/defaults for Number+Duration, Time+Duration, Number+SegmentTimeline, Time+SegmentTimeline).
    <tr><td>ISO/IEC 23009-1 clause numbers<td>Open<td>[[!MPEGDASH]]<td>The references name ISO/IEC 23009-1:2022 and ISO/IEC 14496-12:2024. A move to the 2026 editions is a decision for all parts together (D-P2-12). The cited clause numbers come from earlier editions (several through the Timing Model, which is based on the 4th edition) and need to be checked against the 2026 text first.
    <tr><td>Segment-list computation formulae<td>Partial<td>`dashif-iop-v5-part2-draft#46..#51`; `dashif-iop-v4-3#75..#80`<td>Carry over only formulae that add interoperability value beyond current MPEG-DASH.
    <tr><td>Subsegment information<td>Partial<td>`dashif-iop-v5-part2-draft#52..#56`<td>Complete relationship to CMAF chunks and Part 4 low-latency.
    <tr><td>Good Multi-Period CMAF Content<td>Proposed<td>`dashif-iop-v5-part2-draft#73..#93`; `dashif-iop-v4-3#90`; [[DASHIF-TIMING]]<td>Period connectivity, samples on Period boundaries and Period splitting follow the Timing Model (proposals PC-P2-04 to PC-P2-06, decisions D-P2-04 to D-P2-06). Profile signalling remains open (D-P2-10); align with Part 5.
    <tr><td>Bandwidth signalling<td>Partial<td>`dashif-iop-v5-part2-draft#94..#97`<td>Define exact `@bandwidth` interpretation and validator expectations.
    <tr><td>Static/dynamic split<td>Partial<td>`dashif-iop-v5-part2-draft#98..#104`; `dashif-iop-v4-3#74..#80`<td>Deduplicate with Part 3 and Part 4.
    <tr><td>MPD updates<td>Partial<td>`dashif-iop-v5-part2-draft#105..#108`<td>Consolidate with live-service update rules in Part 4.
    <tr><td>Locations/BaseURL<td>Partial<td>`dashif-iop-v5-part2-draft#109..#110`<td>Add normative client and content-author guidance.
    <tr><td>Gap handling<td>Proposed<td>`dashif-iop-v5-part2-draft#111..#115`; [[DASHIF-TIMING]]<td>No gaps or overlaps between the segment references of a Representation, following the Timing Model; handling of gaps in the media (proposal PC-P2-03, decision D-P2-03).
    <tr><td>Clock synchronization and availability time<td>Proposed<td>[[DASHIF-TIMING]]; Low-latency modes change request r8<td>UTCTiming schemes and preference order (PC-P2-02, D-P2-02); `@availabilityTimeComplete` in Low-Latency Chunked Adaptation Sets (PC-P2-01, D-P2-01); align Part 4.
    <tr><td>Segment addressing restrictions<td>Proposed<td>[[DASHIF-TIMING]]<td>Undefined modes, `S@n`, `S@r`, `@eptDelta` and MPD updates of SegmentTimeline (PC-P2-07, D-P2-07).
    <tr><td>CMAF mapping and Timing Model status<td>Open<td>[[DASHIF-TIMING]]; [[!MPEGCMAF]]<td>Decide whether Part 2 replaces the Timing Model as the normative DASH-IF timing text (PC-P2-08, D-P2-08).
    <tr><td>Content annotation framework<td>Open<td>`dashif-iop-v5-part2-draft#116..#129`<td>Reconcile with media parts and event/metadata parts.
</table>

# Change History # {#change-history}

<table class="data">
  <caption>Part 2 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.2<td>2026-12-23<td>Reconciled the requirements with the DASH-IF Timing Model, IOP v4.3 and the low-latency change request r8, with an inventory of stable requirement identifiers (`docs/reconciliation/part02/requirements.yaml`). Editorial corrections: RFC 9110 byte ranges, image text alternatives and keyword markup. Corrections that change the text's meaning: Media Header Box instead of Track Header Box and 2<sup>53</sup> − 1 instead of 2<sup>53</sup>. Proposed changes PC-P2-01 to PC-P2-08 for Working Group decision, each marked by an Issue.
    <tr><td>0.1<td>Initial<td>Consolidated initial Bikeshed draft from the Part 2 working draft and carried-over v4.3 timing/on-demand/multi-period basics; added explicit open issues.
</table>
