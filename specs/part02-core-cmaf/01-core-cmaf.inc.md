<!--
  Part 2: Core principles and CMAF mapping.
  Drafted from:
  - dashif-iop-v5-part2-draft#10..#129 (Part 2 working draft)
  - dashif-iop-v4-3#30..#42 (timing/adaptation-set basics)
  - dashif-iop-v4-3#74..#90 (on-demand/live-profile and multi-period basics)
  - dashif-iop-v4-3#192..#206, #242..#247 (period/adaptation-set carry-over)
  - iso-iec-23009-1-2026 and iso-iec-23000-19-2024 as normative baselines
  - DASH-IF Timing Model (Guidelines-TimingModel @6202416), incorporated by
    editor direction A (2026-12-24); see docs/editor-candidate/timing-model-migration.md
  - DASH-IF "Conversion of Live Services to VoD" (DASH-IF-IOP live2vod @5618939)
  - Low-latency modes change request r8 (source status: see Part 4)
  Revision 0.3 implements the IOPv5 editor directions A to H of 2026-12-24; revision 0.4 reconciles it with Part 4.
  Remaining Issues are genuinely open technical questions.
-->

# Scope # {#scope}

This document specifies the core principles for DASH-IF IOP v5 and the mapping of
CMAF content structures to DASH Media Presentations. It defines the shared DASH
and CMAF concepts used by the other parts, including the Media Presentation,
DASH timing model, Segment information, CMAF-to-DASH mappings, multi-Period CMAF
content, bandwidth signalling, static and dynamic services, MPD updates, MPD and
Segment locations, Segment availability, and gap handling.

This part incorporates the DASH-IF Timing Model [[DASHIF-TIMING]]. It is the
common technical reference of DASH-IF IOP v5 for the DASH timing model: provisions
of the Timing Model that apply to all services are specified in this part;
provisions that apply only to live services are specified in Part 4, which refers
to this part for the common model. Where this part deliberately differs from the
Timing Model, the difference is listed in [[#timing-model-differences]]. This part
also takes over the general provisions of the DASH-IF guideline for the conversion
of live services to on-demand services [[DASHIF-LIVE2VOD]]; the conversion
procedure itself is specified in Part 4.

This part is normative for the common structures used by the other IOP v5 parts.
Media-specific constraints are defined in Parts 7, 8, and 9; live and low-latency
service constraints are defined in Part 4; on-demand-service constraints are
defined in Part 3; content protection constraints are defined in Part 6; ad
insertion and content replacement constraints are defined in Part 5.

Clause numbers of ISO/IEC 23009-1 cited in this part refer to the edition named in
the references. Where a clause number has been taken from an earlier edition (for
example through the Timing Model, which is based on the fourth edition) and has not
been checked against the cited edition, it is marked "number unchecked".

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

The following documents are sources of this part; their provisions are specified in
this part and they are cited for background only:

- DASH-IF, *DASH-IF Implementation Guidelines: The DASH Timing Model*
    [[DASHIF-TIMING]].
- DASH-IF, *DASH-IF Implementation Guidelines: Conversion of Live Services to VoD*
    [[DASHIF-LIVE2VOD]].
- DASH-IF, *Guidelines for Implementation: DASH-IF Interoperability Points*,
    version 4.3 [[DASHIF-IOP43]].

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
: <dfn export id=low-latency-service>low-latency service</dfn>
:: A Media Presentation whose MPD signals the Part 4 low-latency profile identifier
    `http://www.dashif.org/guidelines/low-latency-live-v5` in <code><b>MPD</b>@profiles</code>, or
    contains, as a child of the <b>MPD</b> element or of a <b>Period</b> element, a
    <b>ServiceDescription</b> element with a <b>Latency</b> element that has a `@target`
    attribute. Part 2 and Part 4 use this one definition, and their validators apply the same
    test.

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

A DASH-IF Media Presentation <span class=modal-keyword>shall</span> use CMAF-compliant media tracks, unless an
exception listed in [[#cmaf-exceptions]] applies. The use of CMAF with DASH is defined by the DASH
profile for CMAF content in ISO/IEC 23009-1 [[!MPEGDASH]]; this part adds
interoperability constraints. A DASH client consumes CMAF media through the
DASH MPD, not directly through the CMAF content model; therefore the CMAF model
is mapped into Periods, Adaptation Sets, Representations, Initialization
Segments, Media Segments, and Subsegments.

Conformance of the media tracks to the CMAF track and container constraints
[[!MPEGCMAF]] is sufficient for this part. This part does not require conformance to
a CMAF media profile. Where a media-specific part (Parts 7, 8 and 9) or a profile
requires a CMAF media profile or defines further media-specific constraints, those
requirements apply in addition, as specified in that part. This follows the DASH-IF
Timing Model, which requires CMAF-compatible containers but no conformance to CMAF
media profiles [[DASHIF-TIMING]].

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

## Exceptions to the Use of CMAF ## {#cmaf-exceptions}

CMAF is the assumed media format of DASH-IF IOP v5, but its use is not mandatory
for every media type. This clause lists every case in which IOP v5 content or
signalling departs from the CMAF assumption of [[#cmaf-structural-model]]; the
Part 13 feature inventory marks the same cases.

The following are exceptions to the use of CMAF-compliant media tracks:

1. <b>Stand-alone text files</b> (`text-standalone`). Text Adaptation Sets that use a
    single IMSC1 or WebVTT file per Representation, without segmentation or
    [[!ISOBMFF]] encapsulation, where a part or profile permits them. The timing rules
    are specified in [[#standalone-text-timing]]. Part 9 does not currently permit
    stand-alone ("sidecar") text files; the rules apply to services that use them
    under another part or profile.
2. <b>Non-CMAF text profiles</b> (`text-non-cmaf`). The additional text profiles of
    IOP v4.3 to which Part 9 refers.
3. <b>Additional audio formats</b> (`audio-non-cmaf`). The audio formats of IOP v4.3
    without a CMAF media profile that Part 8 lists as additional formats (for example
    Dolby TrueHD, DTS-HD Lossless, MPEG Surround and MPEG-H 3D Audio `mha1`/`mha2`).
    Part 8 and the referenced DASH-IF audio amendment specify their packaging; where
    they are packaged in CMAF-compliant tracks, only the absence of a CMAF media
    profile is an exception, which this part does not require anyway.
4. <b>Image Segments</b> (`thumbnails`). Thumbnail and other image Adaptation Sets
    defined by Part 11, whose Segments are image files (for example JPEG tiles) and
    not CMAF Segments. The timing and addressing rules of this part apply to such
    Adaptation Sets as far as they are applicable to Segments without media samples;
    Part 11 specifies the remaining constraints. In a Thumbnail Tile Adaptation Set of
    Part 11, `@timescale` <span class=modal-keyword>may</span> be absent from all levels of the segment information that apply to a Representation, in which case the Segment duration is given in seconds, and `@codecs` <span class=modal-keyword>may</span> be absent from the Adaptation Set and its Representations [[DASHIF-IOP43]] (clause 6.2.6).
    These permissions concern only the absence of the attributes: a `@timescale` given at a
    higher level applies to the Representation as inherited segment information
    ([[#segment-information-inheritance]]), and its absence at a lower level does not
    override it. The constraints of this part and of Parts 7 to 9 that concern CMAF tracks,
    such as the sample timeline, the Initialization Segment, the CMAF brands and the codec
    and media profile signalling, do not apply to image Segments.
5. <b>Chunked Adaptation Sets outside the DASH profile for CMAF content</b>
    (`cmaf-chunked-delivery`). Part 4 specifies where Low-Latency Adaptation Sets are
    required to conform to the DASH profile for CMAF content of [[!MPEGDASH]] and
    where legacy chunked Adaptation Sets need not; their media tracks are
    CMAF-compliant.

An exception permits only the deviation stated for the Adaptation Set concerned; the
other requirements of this part continue to apply to the MPD and to all other
Adaptation Sets.

The following are not exceptions but are excluded from DASH-IF IOP v5:

- <b>Multiplexed content</b> (`content-component`). Each Representation carries
    exactly one CMAF track.

    The <b>ContentComponent</b> element <span class=modal-keyword>shall not</span> be used.

    This applies to all addressing modes; [[#indexed-addressing]] states the
    corresponding rule for CMAF track files.
- <b>Other profiles of ISO/IEC 23009-1</b> (`profile-other-iso`), in particular the
    MPEG-2 TS based profiles, which are outside the CMAF assumption.

    <code><b>MPD</b>@profiles</code> and the `@profiles` attributes of Adaptation Sets and Representations <span class=modal-keyword>shall not</span> contain the identifiers of the MPEG-2 TS based profiles of ISO/IEC 23009-1, `urn:mpeg:dash:profile:mp2t-main:2011` and `urn:mpeg:dash:profile:mp2t-simple:2011`.

    The other profiles of ISO/IEC 23009-1 are not excluded by an identifier rule; content
    that signals them also conforms to the requirements of this part.
- <b>Non-CMAF video profiles of IOP v4.3</b> (`cmaf-video-profiles`); Part 7 does not
    include them. This is a statement about the scope of Part 7, which
    specifies the video requirements; this part adds no rule.
- <b>Identifiers of earlier DASH-IF interoperability points</b>
    (`profile-dashif-legacy`), which Part 1 (Annex A) lists for reference; they are not
    redefined by IOP v5, except the DASH-IF On-Demand Profile identifier
    `http://dashif.org/guidelines/dash-if-ondemand` and the mixed on-demand identifier
    `http://dashif.org/guidelines/dash-if-mixed`, which Part 3 specifies. This is
    informative: content can still signal an earlier identifier, which then states
    conformance to the earlier guideline, not to IOP v5.

# DASH Media Presentation — Core Functionalities # {#dash-core}

## DASH-IF Media Presentation ## {#dashif-media-presentation}

A DASH-IF Media Presentation <span class=modal-keyword>shall</span> conform to ISO/IEC 23009-1 [[!MPEGDASH]] and
the applicable DASH-IF IOP v5 parts. Unless otherwise specified, DASH-IF IOP v5
uses CMAF media as the segment format baseline. The requirements of this part
ensure that the MPD provides the information a DASH client needs to select
Adaptation Sets, choose Representations, derive Segment URLs, map Segment media
times to presentation times, and schedule Segment requests.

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
`@presentationTimeOffset`. Clients use the MPD timing information and the media
timing information to present samples at the intended Media Presentation time
([[#segment-time-mapping]]).

For dynamic services, availability is additionally constrained by
<code><b>MPD</b>@availabilityStartTime</code>, `@availabilityTimeOffset`, Segment duration, and the
rules for Segment Availability Start Time and Segment Availability End Time in
ISO/IEC 23009-1, [[#segment-availability]] and Part 4.

Note: This part incorporates the DASH-IF Timing Model [[DASHIF-TIMING]]; the mapping
of every Timing Model statement to this part or to Part 4 is documented in the
migration table of the editor's candidate (`docs/editor-candidate/timing-model-migration.md`).

### Differences from the DASH-IF Timing Model ### {#timing-model-differences}

This subclause is informative.

This part deliberately differs from the DASH-IF Timing Model [[DASHIF-TIMING]] in
the following points. All other provisions of the Timing Model that apply to all
services are specified in this part without change of meaning; provisions for live
services only are specified in Part 4.

<table class="data">
  <caption>Deliberate differences between Part 2 and the DASH-IF Timing Model.</caption>
  <thead><tr><th>Topic<th>DASH-IF Timing Model<th>This part<th>Reason
  <tbody>
    <tr><td>Gaps in the segment references<td>Forbidden<td>Permitted when signalled in a SegmentTimeline; forbidden in the gap-free constraint set ([[#gap-handling]], [[#gap-free-constraints]])<td>Editor direction C; existing practice of IOP v4.3 and [[DASHIF-LIVE2VOD]]
    <tr><td>Combination of several `@availabilityTimeOffset` values<td>Sum of all values that apply through <b>SegmentBase</b>, <b>SegmentTemplate</b> or <b>BaseURL</b> elements<td>Sum, with the value of the segment information taken by inheritance (a lower level replaces a higher level) and only the <b>BaseURL</b> elements used to resolve the URL counted ([[#availability-time-offset]])<td>ED-12 supplement D5 (additive, no double counting); working reading, ISO verification pending (V-56)
    <tr><td>`@availabilityTimeComplete`<td>Not used<td>Permitted with rules on levels and values ([[#availability-time-complete]])<td>Editor direction D; low-latency chunked delivery
    <tr><td>Availability attributes on the Representation level<td>Not permitted<td>Same effective values for every Representation of an Adaptation Set; Adaptation Set level or above recommended ([[#segment-availability-general]])<td>Editor directions D and E (MPEG-DASH semantics, equivalent signalling); r8 9.X.4.5 item 5; packager output
    <tr><td>Static presentation at the URL of the live presentation<td>May remain at the same URL<td>A new URL is recommended; the same URL only under the conditions of Part 4 ([Part 4, Transition at the same MPD URL](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod-transition))<td>[[DASHIF-LIVE2VOD]]
    <tr><td>Duration of the last Period of a static MPD<td>`Period@duration` required<td>`Period@duration` or <code><b>MPD</b>@mediaPresentationDuration</code> ([[#first-last-period-timing]])<td>[[DASHIF-LIVE2VOD]]
    <tr><td>Timescale of indexed addressing<td>Track Header Box (`tkhd`)<td>Media Header Box (`mdhd`) ([[#indexed-addressing]])<td>Error in the Timing Model; `tkhd` has no timescale field
    <tr><td>Largest time value<td>2<sup>53</sup><td>2<sup>53</sup> − 1 ([[#timescale-constraints]])<td>Largest safe integer of [[!ECMASCRIPT]]
    <tr><td>Clock synchronization schemes<td>Four schemes<td>Four schemes, and `http-ntp` in low-latency services ([[#clock-sync]])<td>Low-latency change request r8
    <tr><td>Producer reference time<td>Not covered<td>General mapping rules ([[#producer-reference-time]])<td>Editor direction E
    <tr><td>Later-edition segment addressing features<td>Not covered<td>Not used unless another part permits them ([[#segment-addressing-features]])<td>Editor direction B
</table>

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

If the end of a Period, given by its start and its <code><b>Period</b>@duration</code>, is earlier
than the <code><b>Period</b>@start</code> of the next Period, the Period is an <dfn export>early
terminated Period</dfn> [[DASHIF-IOP43]]: the time span between the end of the Period and the
start of the next Period belongs to no Period and has no media. Part 4 uses early terminated
Periods when an encoder fails in a live service
([Part 4, Encoder and segmenter failure](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-robust-encoder-failure)).
Clients treat that time span like a signalled gap ([[#gap-client-behaviour]]). The end of a
Period is never later than the start of the next Period, because Periods do not overlap.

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
duration of the last Period <span class=modal-keyword>shall</span> be signalled by a <code><b>Period</b>@duration</code>, by
<code><b>MPD</b>@mediaPresentationDuration</code>, or by both. See Part 3 for additional on-demand
service constraints and Part 4 for the conversion of a live service to a static MPD.

For dynamic presentations (`MPD@type="dynamic"`), the first Period <span class=modal-keyword>shall</span> start at or
after the zero point of the MPD timeline (with a <code><b>Period</b>@start</code> value of 0 seconds
or greater). The last Period <span class=modal-keyword>may</span> have a <code><b>Period</b>@duration</code>, in which case it has a
fixed duration. If without <code><b>Period</b>@duration</code>, the last Period in a dynamic
presentation has an unlimited duration that may later be shortened by an MPD
update. See Part 4 for additional live and low-latency service constraints.

<code><b>MPD</b>@mediaPresentationDuration</code> <span class=modal-keyword>may</span> be present in an MPD. If present, it <span class=modal-keyword>shall</span>
accurately match the duration between the zero point on the MPD timeline and the
end of the last Period.

Clients <span class=modal-keyword>shall</span> calculate the total duration of a static
presentation by adding up the durations of each Period, where the duration of a last
Period without <code><b>Period</b>@duration</code> is derived from
<code><b>MPD</b>@mediaPresentationDuration</code> [[!MPEGDASH]].

Note: The durations that are added up include those of XLink Periods, which are
known only after the XLink is resolved; for this reason only the client can always
compute the total duration, and <code><b>MPD</b>@mediaPresentationDuration</code>, if present,
covers them as well.

Note: The DASH-IF Timing Model requires <code><b>Period</b>@duration</code> on the last
Period of a static MPD. The DASH-IF guideline for the conversion of live services to
on-demand services [[DASHIF-LIVE2VOD]] permits either attribute, because a converted
MPD often only adds <code><b>MPD</b>@mediaPresentationDuration</code> to the live MPD.
Where both are present, they agree; in ISO/IEC 23009-1,
<code><b>MPD</b>@mediaPresentationDuration</code> determines the end of the last Period
[[!MPEGDASH]] (Annex A.3.2, number unchecked).

Note: ISO verification pending (V-41): the client rule above takes from ISO/IEC 23009-1 (Annex
A.3.2, number unchecked) that <code><b>MPD</b>@mediaPresentationDuration</code> determines the end
of a last Period without <code><b>Period</b>@duration</code>; the claim, not only the clause number,
has not been checked against the cited edition. Interim treatment: the rule applies as an
editor-resolved requirement, and its Part 12 statement is experimental.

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

A sample timeline is linear. Encoders are expected to use a timescale and timestamp
fields large enough to avoid any wrap-around. If the sample timeline of a
representation wraps around, a new period <span class=modal-keyword>shall</span> be started at the wrap-around point to establish a new sample timeline.

The sample timeline is formed after any [[!ISOBMFF]] edit list in the Initialization
Segment has been applied (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 7.3.2, number
unchecked). Values in the MPD that refer to the sample timeline, such as
`@presentationTimeOffset`, `S@t` and the value substituted for `$Time$`, are
therefore presentation times after the edit list. For the use of edit lists together
with producer reference times, see [[#producer-reference-time]].

A sample timeline is measured in <dfn export>timescale units</dfn> defined as a number of units per second. This value (the <dfn export>timescale</dfn>) <span class=modal-keyword>shall</span> be present in the MPD as <code><b>SegmentTemplate</b>@timescale</code> or <code><b>SegmentBase</b>@timescale</code> (depending on the addressing mode).

<figure>
	<img src="images/PresentationTimeOffset.png" alt="@presentationTimeOffset is the key component in establishing the relationship between the MPD timeline and a sample timeline.">
	<figcaption>`@presentationTimeOffset` is the key component in establishing the relationship between the MPD timeline and a sample timeline.</figcaption>
</figure>

The zero point of a sample timeline <span class=modal-keyword>may</span> be at the start of the period or at any earlier point. The point on the sample timeline indicated by `@presentationTimeOffset` is equivalent to the period start point on the MPD timeline (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 5.3.9.2).

`@presentationTimeOffset` is provided by <code><b>SegmentTemplate</b>@presentationTimeOffset</code> or
<code><b>SegmentBase</b>@presentationTimeOffset</code>, depending on the addressing mode; if it is absent,
its value is 0 timescale units [[!MPEGDASH]].

Note: To transform a sample timeline position `SampleTime` to an MPD timeline position, use the formula `MpdTime = Period@start + (SampleTime - @presentationTimeOffset) / @timescale`.

Note: While `@timescale` is optional in [[!MPEGDASH]], its default value of 1 is
unlikely to match real content and more likely indicates an authoring error; this
part therefore requires its presence.

### Referencing Media Segments ### {#timing-segment-references}

#### General #### {#timing-segment-references-general}

Each segment reference addresses a media segment that corresponds to a specific time span on the sample timeline. The exact mechanism used to define segment references depends on the addressing mode used by the representation.

A media segment is an HTTP-addressable data structure that contains media samples
and is referenced by the MPD via a segment reference. Its structure is that of a
CMAF Segment consisting of one or more CMAF Fragments [[!MPEGCMAF]], unless an
exception in [[#cmaf-exceptions]] applies. Different media segments can be different
byte ranges of the same URL.

The <dfn export>segment start point</dfn> is the point on the MPD timeline where the
media segment starts according to its segment reference. The <dfn export>segment end
point</dfn> is the segment start point plus the media segment duration defined by
the segment reference.

A media segment <span class=modal-keyword>shall</span> contain the media samples that exactly match the time span on the sample timeline that its segment reference associates with it, except with simple addressing, where the inaccuracy defined in [[#simple-addressing-inaccuracy]] is permitted.

Advisement: All timing provisions of this part refer to the nominal timing described
in the MPD unless otherwise noted. DASH clients are expected to operate with nominal
times in their playback logic, even if the real values differ within the permitted
inaccuracy. In [[!MPEGDASH]] terminology, the segment start point often equals the
earliest presentation time of the media segment; it differs when simple addressing
inaccuracy is present.

Media segments in different representations of the same adaptation set are aligned
[[!MPEGCMAF]]: they contain media samples for the same time span on the sample
timeline, both nominally and in the true sample timing, also with simple addressing.

#### Necessary Segment References in Static Presentations #### {#necessary-references-static}

In a static presentation, a representation <span class=modal-keyword>shall</span> provide enough media segments to cover the entire time span of the period, except for gaps signalled as specified in [[#gap-handling]].

<figure>
	<img src="images/StaticMpdMustBeCovered.png" alt="In a static presentation, the entire period must be covered with media segments.">
	<figcaption>In a static presentation, the entire period must be covered with media segments.</figcaption>
</figure>

#### Necessary Segment References in Dynamic Presentations #### {#necessary-references-dynamic}

In a dynamic presentation, a representation <span class=modal-keyword>shall</span> provide enough media segments to cover the time span of the period that intersects with the time shift buffer at any point during the MPD validity duration, except for gaps signalled as specified in [[#gap-handling]].

<figure>
	<img src="images/MandatorySegmentReferencesInDynamicMpd.png" alt="In a dynamic presentation, the time shift buffer and MPD validity duration determine the set of required segment references for each representation.">
	<figcaption>In a dynamic presentation, the time shift buffer and MPD validity duration determine the set of required segment references for each representation.</figcaption>
</figure>

Note: The time shift buffer and the MPD validity duration of a dynamic presentation are
defined in Part 4 ([Part 4, Time shift buffer](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#time-shift-buffer),
[Part 4, MPD snapshot validity](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-mpd-snapshot-validity)).

Note: It is a valid and common situation that a media segment is required to be referenced but is not yet available. See [[#segment-availability]] for segment availability timing rules.

#### Unnecessary Segment References #### {#unnecessary-segment-references}

An <dfn export>unnecessary segment reference</dfn> is a segment reference that is not
required by [[#necessary-references-static]] or [[#necessary-references-dynamic]].

In a static presentation, the MPD <span class=modal-keyword>shall not</span> contain unnecessary segment references, except for representations that use indexed addressing.

In a dynamic presentation, the MPD <span class=modal-keyword>shall not</span> contain unnecessary segment references, except a segment reference for which one of the following applies:

1. it is for future content and will eventually become necessary;
2. it is defined by indexed addressing;
3. it is defined by an `S` element that uses `S@r` to define several segment
    references, some of which are necessary; or
4. its removal is not permitted by the rules for removing content in MPD updates
    (Part 4).

Note: Simple addressing defines segment references only for the time span of the
period, so it does not create unnecessary segment references in a static
presentation, given the range of `@eptDelta` required in [[#simple-addressing]].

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

In a [=low-latency service=], `urn:mpeg:dash:utc:http-ntp:2014` <span class=modal-keyword>may</span> also be used. Part 4
restricts low-latency services to `http-xsdate`, `http-iso` and `http-ntp`, which
provide millisecond accuracy.

A client presenting a dynamic presentation <span class=modal-keyword>shall</span> synchronize its local clock according to the <b>UTCTiming</b> elements in the MPD and <span class=modal-keyword>shall</span> emit a warning or error to application developers when clock synchronization fails, no <b>UTCTiming</b> elements are defined, or none of the referenced clock synchronization mechanisms is supported by the client.

A DASH client <span class=modal-keyword>shall not</span> use a synchronization method that is not listed in the MPD unless explicitly instructed to do so by the application developer.

Advisement: The use of a "default time source" by DASH clients is not allowed, because it often hides interoperability problems and introduces inconsistent behaviour due to device clock differences.

The `@schemeIdUri` of a <b>UTCTiming</b> element contained in a <b>ProducerReferenceTime</b> element <span class=modal-keyword>shall</span> also be one of the schemes permitted above for the service ([[#producer-reference-time]]).

A static MPD that contains <code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>should</span> contain at least one <b>UTCTiming</b> element [[DASHIF-IOP43]].

A static MPD without <code><b>MPD</b>@availabilityStartTime</code> needs no <b>UTCTiming</b>
element. If a static MPD contains <b>UTCTiming</b> elements, the rules on schemes above apply
to them. The requirement of at least one <b>UTCTiming</b> element applies to dynamic MPDs
only; IOP v4.3 (clause 4.7.2) recommends one also for a static MPD with
<code><b>MPD</b>@availabilityStartTime</code>, for example a static MPD converted from a live
service ([Part 3, On-demand services converted from live services](https://dashif.org/Guidelines/iop-v5/part03-on-demand.html#live-to-ondemand)).

Note: The list of schemes follows the DASH-IF Timing Model [[DASHIF-TIMING]]. IOP v4.3
[[DASHIF-IOP43]] also listed `urn:mpeg:dash:utc:ntp:2014` and
`urn:mpeg:dash:utc:http-ntp:2014`, noting that an NTP client can be non-trivial to
implement, especially in browser-based clients; `http-ntp` is therefore permitted
only in low-latency services, as in the low-latency change request r8, and
`urn:mpeg:dash:utc:ntp:2014` is not used.

The requirements of this clause are the common requirements for all dynamic
presentations. Part 4 specifies the additional requirements for live and
low-latency services, including the use of the synchronized clock in latency
calculations, and refers to this clause for the permitted schemes.

### Segment Availability ### {#segment-availability}

#### General #### {#segment-availability-general}

A Media Segment is <dfn export>available</dfn> when an HTTP request to acquire it can be
started and successfully performed to completion by a client [[!MPEGDASH]]. In a
static presentation, all Media Segments are available at all times (from
<code><b>MPD</b>@availabilityStartTime</code>, if present). In a dynamic presentation, Media
Segments become available and cease to be available with the passage of time.

In a dynamic presentation, the MPD timeline is mapped to wall-clock time at the
effective availability start time ([[#dynamic-services]]). For a Media Segment with
segment end point `SE` on the MPD timeline, the Segment availability start time
without adjustment is the effective availability start time plus `SE` [[!MPEGDASH]].
The adjusted Segment availability start time is that time minus the effective
availability time offset of the delivery path used to request the Media Segment
([[#availability-time-offset]]). The
<dfn export>Segment availability end time</dfn> (SAET) of a Media Segment is its Segment
availability start time without adjustment plus <code><b>MPD</b>@timeShiftBufferDepth</code> plus
the duration of the Media Segment [[DASHIF-IOP43]] [[!MPEGDASH]]; without
<code><b>MPD</b>@timeShiftBufferDepth</code>, a Media Segment does not cease to be available.
[Part 4, Time shift buffer](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#time-shift-buffer)
specifies the time shift buffer of live services.

An <dfn export>availability window</dfn> is the time span on the MPD timeline that
determines which Media Segments a client can expect to be available: at wall-clock
time `now`, it extends from `now - MPD@timeShiftBufferDepth` (or from the effective
availability start time if <code><b>MPD</b>@timeShiftBufferDepth</code> is absent) to
`now + ATO`, where `ATO` is the effective `@availabilityTimeOffset`. Media Segments
whose segment end point lies inside or at the end of the availability window are
available [[!MPEGDASH]]. Each Adaptation Set has its own availability window for each
delivery path, that is, for each choice of the <b>BaseURL</b> elements that can be used to
request its Media Segments, since the effective `@availabilityTimeOffset` can differ between
paths ([[#availability-time-offset]]).

Note: The availability window ends the availability of a Media Segment when its segment
end point leaves the time shift buffer, one Media Segment duration before its Segment
availability end time. A client that uses the availability window is therefore
conservative; a service keeps a Media Segment available until its Segment availability
end time (Part 4).

Advisement: It is the responsibility of the service to ensure that Media Segments
are available when the MPD describes them as available. The criterion is a
successful download by clients, not successful publishing by a packager.

Clients <span class=modal-keyword>may</span> at any time attempt to acquire any Media Segment that the MPD signals as available. Clients <span class=modal-keyword>shall not</span> attempt to acquire Media Segments that the MPD does not signal as available.

Clients <span class=modal-keyword>should not</span> assume that Media Segments described by the MPD as available are available, and <span class=modal-keyword>should</span> implement retry and fallback behaviour for services that publish late or remove content early ([[#segment-loss-handling]]).

For each delivery path of an Adaptation Set, the attributes that affect the availability window, `@availabilityTimeOffset` and `@availabilityTimeComplete`, <span class=modal-keyword>shall</span> have the same effective values for every Representation of the Adaptation Set.

Note: ISO verification pending (V-55): the effective values used here add the `@availabilityTimeOffset` of the <b>BaseURL</b> elements used to the value of the segment information, as decided by the editor (ED-12 supplement D5); whether ISO/IEC 23009-1 computes them in the same way is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-56): which levels and mechanisms contribute to the effective availability time offset used here is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-57): the treatment of `INF` and of an explicit 0 in the effective availability time offset used here is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-58): which `@availabilityTimeComplete` applies on a delivery path is not yet verified ([[#availability-time-offset]]).

These attributes <span class=modal-keyword>should</span> be given on the Adaptation Set level or above, and not on a <b>SegmentTemplate</b>, <b>SegmentBase</b> or <b>BaseURL</b> element that is a child of a <b>Representation</b>.

Note: The DASH-IF Timing Model [[DASHIF-TIMING]] forbids these attributes on the
Representation level so that every Adaptation Set has one availability window. The
rule above keeps that property and also accepts the equivalent signalling of the same
values in every Representation, which ISO/IEC 23009-1 permits and deployed packagers
produce (for example a <b>SegmentTemplate</b> with the attributes in each
Representation) [[!MPEGDASH]]. The 2022 and 2026 editions of the MPD schema also have a
`@timeShiftBufferDepth` attribute on <b>SegmentBase</b>, <b>SegmentTemplate</b> and
<b>BaseURL</b>, which changes the start of the availability window of the Representations
to which it applies; this part uses only <code><b>MPD</b>@timeShiftBufferDepth</code>, and Part 4
specifies the constraints on the time shift buffer of live services
([Part 4, Time shift buffer](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#time-shift-buffer)).

In a static presentation, `@availabilityTimeOffset` and `@availabilityTimeComplete` <span class=modal-keyword>should not</span> be present; clients ignore them.

#### Availability Time Offset #### {#availability-time-offset}

`@availabilityTimeOffset` makes Media Segments available earlier than their segment
end point, by the given number of seconds, for example because they are delivered in
chunks ([[#availability-time-complete]]) or because they are produced in advance. The
value `INF` indicates that availability is not restricted by the segment end point
[[!MPEGDASH]]. The attribute can be given on the segment information (<b>SegmentBase</b>,
<b>SegmentList</b> and <b>SegmentTemplate</b> elements) and on <b>BaseURL</b> elements [[!MPEGDASH]].

Availability time offsets are additive: the values that apply to a Media Segment
through distinct contributing levels or mechanisms are added; they do not overwrite each
other (IOPv5 editor decision ED-12 supplement D5). IOP v4.3 computes the offset of a
Segment as the sum of the values present on all levels that are processed in
determining its URL [[DASHIF-IOP43]] (clause 4.3.2.2.5), and the DASH-IF Timing Model
as the sum of all values that apply through <b>SegmentBase</b>, <b>SegmentTemplate</b>
or <b>BaseURL</b> elements [[DASHIF-TIMING]]. ISO/IEC 23009-1 is read here (ISO verification
pending, V-55 and V-56, see the notes below) as follows: the value given on segment information
follows the inheritance of segment information ([[#segment-information-inheritance]]), and a
value given on the <b>BaseURL</b> used to request a Media Segment is combined with it by
addition [[!MPEGDASH]] (clause 5.3.9.5.3, number unchecked). Addition is distinguished from three relations that do not add values:

- Inheritance within the segment information: a <b>SegmentBase</b>, <b>SegmentList</b> or
    <b>SegmentTemplate</b> on a lower level that gives `@availabilityTimeOffset`
    replaces the value of the higher levels; the values are not added.
- Selection of a delivery path: where a level has several <b>BaseURL</b> elements, a
    request uses one of them; the values of the alternatives that are not used do not
    contribute.
- Repetition of an inherited value: a value that a lower level states again, for example
    the same value in the <b>SegmentTemplate</b> of every Representation, is the inherited
    value and is counted once.

<b>BaseURL</b> elements are not inherited: values given on <b>BaseURL</b> elements of different
levels of one delivery path are added, also when they are equal (for example 1 s on the
Adaptation Set <b>BaseURL</b> and 1 s on a relative Representation <b>BaseURL</b> give 2 s). A
service that means one offset gives it on one of them.

A <dfn export>delivery path</dfn> of a Representation is a choice of one <b>BaseURL</b>
on each of the MPD, Period, Adaptation Set and Representation levels that have
<b>BaseURL</b> elements. The <b>BaseURL</b> elements of a path that are processed in
determining the URL of a Media Segment are those from the lowest level up to and including
the first one that is an absolute URL (a network-path reference, starting with `//`, is
treated in the same way); a <b>BaseURL</b> above it is not used to resolve the URL.

The <dfn export>effective availability time offset</dfn> of a Representation for a
delivery path is the sum of two contributions:

1. The segment information contribution: the `@availabilityTimeOffset` of the segment
    information in effect for the Representation, that is, the value given on the lowest
    level of the segment information that gives it ([[#segment-information-inheritance]]),
    or 0 if no level gives it.
2. The <b>BaseURL</b> contribution: the sum of the `@availabilityTimeOffset` values of the
    <b>BaseURL</b> elements of the path that are processed in determining the URL, each
    counted once; a <b>BaseURL</b> without the attribute contributes 0.

If a contribution is `INF`, the effective availability time offset is `INF`. The value 0,
given or by default, adds nothing; given on a lower level of the segment information, it
replaces a value of a higher level. Where the text refers to the effective availability
time offset of a Representation without naming a path, the value applies to each of its
paths. Parts 2 and 4 use this one value for the adjusted Segment availability start time
and the availability window ([[#segment-availability-general]]), for chunked availability
([[#availability-time-complete]]), and for the low-latency rules of Part 4
([Part 4, Low-latency chunked Adaptation Set](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#ll-chunked-as)).
The <dfn export>effective availability time completeness</dfn> of a delivery path is the
`@availabilityTimeComplete` of the lowest-level element that gives it among the segment
information and the <b>BaseURL</b> elements of the path processed in determining the URL, the
segment information being taken before the <b>BaseURL</b> of the same level, or `true` if no
such element gives it.

Clients <span class=modal-keyword>shall</span> use, for a Media Segment that they request through a delivery path, the effective availability time offset of that path to compute the adjusted Segment availability start time of the Media Segment and the availability window.

Note: The requirement above and the effective values it uses follow the working reading of this
clause; the details listed in the following notes are not verified, and Part 12 holds the checks
that depend on them experimental.

Note: ISO verification pending (V-55): whether ISO/IEC 23009-1:2022 adds a `@availabilityTimeOffset`
given on the <b>BaseURL</b> used for a request to the value of the segment information (cited as
clause 5.3.9.5.3, number unchecked) has not been checked against the cited edition. Working reading:
addition, as decided by the editor (ED-12 supplement D5) and as IOP v4.3 and the DASH-IF Timing
Model compute it.

Note: ISO verification pending (V-56): which levels and mechanisms add is not confirmed against the
cited edition: within the segment information, inheritance (working reading) or addition of the
values of all levels (the wording of IOP v4.3 clause 4.3.2.2.5); for <b>BaseURL</b> elements on several
levels of one path, addition (working reading) or the lowest value only; and whether a <b>BaseURL</b>
above an absolute <b>BaseURL</b> contributes (working reading: no). Checks whose result depends on
these details are experimental.

Note: ISO verification pending (V-57): the treatment of the special and boundary values is not
confirmed against the cited edition: `INF` combined with a finite value (working reading: `INF`), the
value 0 on a lower level of the segment information (working reading: it replaces the inherited
value), and whether negative values are permitted (this part does not use them).

Note: ISO verification pending (V-58): which `@availabilityTimeComplete` applies when several elements
of a delivery path give `@availabilityTimeOffset` is not confirmed against the cited edition. Working
reading: the effective availability time completeness defined above.

Note: ISO verification pending (V-59): the clause numbers cited in this clause (5.3.9.5.3 for the
combination, and the clauses of the <b>SegmentBase</b> and <b>BaseURL</b> semantics) and any change of
these semantics in the 6th edition of ISO/IEC 23009-1 are not checked.

Note: Deployed clients differ in how they combine several values: some add them, others use the
value of the lowest level only. A service that gives the whole offset of each path on one element
obtains the same effective value from both; this part does not require it.

Note: A service that offers the same content on a low-latency and a regular delivery path can give
`@availabilityTimeOffset` on the low-latency <b>BaseURL</b> only, on the Adaptation Set level or above
as recommended above; the regular path then has the effective availability time offset of the
segment information, and the Representations of the Adaptation Set have the same value on each path.

#### Availability Time Complete #### {#availability-time-complete}

`@availabilityTimeComplete` indicates whether the Media Segments are complete at the
adjusted Segment availability start time (`true`, the default) or only become
complete at the unadjusted Segment availability start time (`false`) [[!MPEGDASH]]. With
`false`, a Media Segment requested between the two times is delivered progressively,
for example chunk by chunk with HTTP chunked transfer encoding; this is <dfn export>chunked
availability</dfn>. With `true`, every available Media Segment can be downloaded at
once (<dfn export>complete-segment availability</dfn>).

`@availabilityTimeComplete` <span class=modal-keyword>shall</span> be given only on an element that also gives `@availabilityTimeOffset`.

The value `false` <span class=modal-keyword>shall</span> be used only when the effective availability time offset is greater than 0 and finite.

Note: ISO verification pending (V-55): the effective values used here add the `@availabilityTimeOffset` of the <b>BaseURL</b> elements used to the value of the segment information, as decided by the editor (ED-12 supplement D5); whether ISO/IEC 23009-1 computes them in the same way is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-56): which levels and mechanisms contribute to the effective availability time offset used here is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-57): the treatment of `INF` and of an explicit 0 in the effective availability time offset used here is not yet verified ([[#availability-time-offset]]).

Note: ISO verification pending (V-58): which `@availabilityTimeComplete` applies on a delivery path is not yet verified ([[#availability-time-offset]]).

The value `true` <span class=modal-keyword>should not</span> be signalled explicitly; it is the default.

Clients that request a Media Segment with chunked availability before its unadjusted
Segment availability start time receive it progressively and can start processing
CMAF Chunks as they arrive. Part 4 specifies the use of chunked availability in
low-latency services, including the values of `@availabilityTimeOffset` and the
client behaviour
([Part 4, Low-latency chunked Adaptation Set](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#ll-chunked-as)).

### Producer Reference Time ### {#producer-reference-time}

A <b>ProducerReferenceTime</b> element in the MPD associates a presentation time of a
Representation with a wall-clock time at which the media was produced, for example
encoded or captured [[!MPEGDASH]]. A Producer Reference Time Box (`prft`) in a Media
Segment carries the same kind of association for a sample of a track [[!ISOBMFF]].
This clause specifies the common rules for both; their use for latency measurement
and control in live and low-latency services is specified in Part 4.

<b>ProducerReferenceTime</b> elements <span class=modal-keyword>shall</span> be signalled either as children of the Adaptation Set or in every Representation of the Adaptation Set, with the same mapping in every Representation.

If <b>ProducerReferenceTime</b> elements with the same `@type` apply to a Representation both from the Adaptation Set and from the Representation, they <span class=modal-keyword>shall</span> describe the same mapping.

For each value of `@type`, an Adaptation Set or Representation <span class=modal-keyword>shall not</span> contain more than one <b>ProducerReferenceTime</b> element.

The value of <code><b>ProducerReferenceTime</b>@id</code> <span class=modal-keyword>shall</span> be unique within the MPD.

<code><b>ProducerReferenceTime</b>@wallClockTime</code> <span class=modal-keyword>shall</span> be an `xs:dateTime` value with a time zone indicator, whatever the scheme of the associated <b>UTCTiming</b> element.

Note: The schema types `@wallClockTime` as `xs:string`. The restriction to
`xs:dateTime` with a time zone (preferably `Z`) makes the value an unambiguous UTC
instant; values taken from NTP timestamps are converted to UTC.

The mapping signalled by a <b>ProducerReferenceTime</b> element is the offset, in
seconds, between wall-clock time and presentation time:

<pre>
O_mpd = W - P / TS_mpd
</pre>

where `W` is `@wallClockTime` in seconds, `P` is `@presentationTime`, and `TS_mpd` is
the `@timescale` of the segment information of the Representation. The mapping
signalled by a `prft` box is

<pre>
O_box = U - m / TS_mdhd
</pre>

where `U` is the NTP timestamp of the box converted to UTC seconds, `m` is its
`media_time`, and `TS_mdhd` is the timescale in the Media Header Box of the
reference track. Two mappings are the same if their offsets are equal; implementations
compare them with a tolerance of no more than the duration of one sample.

If `prft` boxes are present for a Representation that also has a <b>ProducerReferenceTime</b> element of the corresponding type, the two mappings <span class=modal-keyword>shall</span> be the same within the duration of one sample.

A `prft` box corresponds to a <b>ProducerReferenceTime</b> element if it is in a Media
Segment of the same Representation, its `reference_track_ID` identifies the track of
the Representation, and its `flags` correspond to `@type` as specified in
[Part 4, Linkage of ProducerReferenceTime and prft boxes](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#ll-prft-linkage),
which takes the correspondence from the DASH-IF change request "Low-latency Modes for DASH"
(r8): `flags` 0 for `encoder` and 24 for `captured`.

Note: ISO verification pending (V-10): the correspondence of the `flags` of a `prft` box to
`@type`, on which the requirement above depends to select the `prft` boxes it compares, is
taken from the DASH-IF change request r8 and assumed to agree with the semantics of the
`flags` of the Producer Reference Time Box in [[!ISOBMFF]] (clause to be verified). Interim
treatment: the r8 correspondence is used, as in Part 4, and the Part 12 statement of the
requirement is experimental until the semantics are verified.

<code><b>ProducerReferenceTime</b>@presentationTime</code> <span class=modal-keyword>should</span> be equal to the `@presentationTimeOffset` of the Representation (0 if absent), so that the mapping is anchored at the Period start.

Note: A mapping anchored at another presentation time is valid, as long as it is
consistent with the media; what matters for interoperability is the offset, not the
anchor.

The `media_time` of a `prft` box <span class=modal-keyword>shall not</span> be truncated: if the media time of the sample to which the box refers is 2<sup>32</sup> or larger, version 1 of the box <span class=modal-keyword>shall</span> be used.

Note: `media_time` is an unsigned field, so a `prft` box can refer only to a sample with a
non-negative media time. A truncated value is detected by comparing `media_time` with the
media time of the samples of the Media Segment (both readings of the edit list, see the
Note below).

In a Representation that carries producer reference times, an edit list that shifts the presentation timeline relative to the media timeline <span class=modal-keyword>should not</span> be used; the earliest presentation time is instead set with the Track Fragment Decode Time Box (`tfdt`) and composition offsets.

Note: ISO verification pending (V-20): whether the `media_time` of a `prft` box is a
time on the media timeline of the track (before the edit list is applied) or on the
presentation timeline (after the edit list) is not settled by the text of ISO/IEC
14496-12 and ISO/IEC 23009-1 available to the editors (clause to be verified);
interim treatment: packagers in the field use both readings, so the offsets computed
with the two formulae above differ by the edit-list shift when an edit list is
present; until the reading is confirmed, the recommendation above avoids the case, and
conformance checks report both readings instead of failing on a difference of the size
of the edit-list shift.

## DASH Representation Structures and Signalling ## {#representation-structures}

### General ### {#representation-general}

Representations in an Adaptation Set are alternatives for the same media
component unless otherwise signalled. The codec, profile, resolution, language,
role, accessibility, content-protection, and essential and supplemental property
signalling that a client needs to select and play the content is specified by the
media-specific parts (Parts 7, 8 and 9) and Part 6.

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
support all addressing modes defined in this part. In particular, segment
information given by <b>SegmentList</b> elements is not an addressing mode of this
part ([[#segment-list]]), and the addressing features listed in
[[#segment-addressing-features]] are not part of the three addressing modes.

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

#### Segment Lists #### {#segment-list}

The <b>SegmentList</b> element <span class=modal-keyword>shall not</span> be used.

Note: A segment list enumerates a URL for every Media Segment. It is not one of the
addressing modes of the DASH-IF Timing Model [[DASHIF-TIMING]], it is excluded at
Period level by DVB-DASH [[DVBDASH]], and every interoperable use of it can be
expressed with explicit addressing.

#### Segment Addressing Features of Later Editions #### {#segment-addressing-features}

Later editions of ISO/IEC 23009-1 add segment addressing features that are not part
of the addressing modes of this part: <code><b>SegmentTemplate</b>@endNumber</code>, the `@k` attribute on
segment information and on `S` elements, <code><b>S</b>@p</code>, <code><b>S</b>@pE</code>, <code><b>S</b>@ssp</code>,
the <b>Pattern</b> and <b>SegmentSequenceProperties</b> elements, the `$SubNumber$` template
identifier together with `@endSubNumber`, the `@tolerance` attribute of <b>SegmentTemplate</b>
and <b>SegmentList</b>, the <b>FailoverContent</b> element, and `@pdDelta` [[!MPEGDASH]].

These features <span class=modal-keyword>shall not</span> be used, unless another part of DASH-IF IOP v5 permits a feature for the services that it specifies.

Note: The list follows the MPD schemas of the 2022 and 2026 editions (MPEGGroup/DASHSchema);
the edition in which each feature was added was not checked against the text of the
standard. `@tolerance` (schema default 50) is excluded because the permitted inaccuracy of
simple addressing is defined in [[#simple-addressing-inaccuracy]]. At the time of this
revision, Part 5 permits `@pdDelta` for ad insertion and
content replacement; no part permits the other features. A part that permits one of
these features specifies the client behaviour required for it. `@pdDelta` is not the
`@presentationDuration` attribute that [[#forbidden-techniques]] excludes.

#### Inheritance of Segment Information #### {#segment-information-inheritance}

Segment information can be given at Period, Adaptation Set and Representation level.
An attribute or element given at a lower level overrides the same attribute or
element given at a higher level, and attributes and elements not given at a lower
level are inherited from the higher level [[!MPEGDASH]].

All segment information elements that apply to a Representation <span class=modal-keyword>shall</span> be of the same kind: either all <b>SegmentTemplate</b> or all <b>SegmentBase</b>.

At most one <b>SegmentTimeline</b> element <span class=modal-keyword>shall</span> apply to a Representation.

Note: Common practice is to give the <b>SegmentTemplate</b> at Adaptation Set level and
to give only Representation-specific attributes, such as `@presentationTimeOffset`
for Representations with different sample timelines, at Representation level. The
effective value of an attribute is the value at the lowest level at which it is
given, or its default value. For `@availabilityTimeOffset` see
[[#availability-time-offset]].

#### Template Variables #### {#template-variables}

The template identifiers of ISO/IEC 23009-1 that can be used in
<code><b>SegmentTemplate</b>@media</code> are `$RepresentationID$`, `$Number$`, `$Bandwidth$`,
`$Time$` and the escape sequence `$$`; `$Number$`, `$Bandwidth$` and `$Time$` can carry a
width format tag such as `%05d` [[!MPEGDASH]].

This part requires at least one of `$Time$` and `$Number$` in
<code><b>SegmentTemplate</b>@media</code> ([[#explicit-addressing]], [[#simple-addressing]]);
Part 4 requires `$Number$` for low-latency Adaptation Sets with simple addressing, and `$Number$` or `$Time$` with a
SegmentTimeline ([Part 4, Low-latency Adaptation Sets](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#ll-adaptation-set)); it does not require the combination.

<code><b>SegmentTemplate</b>@media</code> <span class=modal-keyword>should not</span> contain both `$Time$` and `$Number$`.

If both are used, the segment number and the segment start point substituted into the URL
identify the same Media Segment.

Note: ISO verification pending (V-08): whether ISO/IEC 23009-1 permits `$Time$` and `$Number$`
together in one <code><b>SegmentTemplate</b>@media</code> has not been checked against the
standard (an independent review recalls a sentence of earlier editions that permits only one
of them). Until it is, the recommendation above is an interim rule and conformance checks
report the combination as an experimental warning. The public DASH-IF texts differ: the Timing
Model and this part require "either" identifier; the segment list derivation of IOP v4.3
[[DASHIF-IOP43]] substitutes `$Number$` if present and `$Time$` otherwise; the low-latency
change request r8 (clause 9.X.4.3, item 3) literally asks for a SegmentTimeline "with
`$Number$` and `$Time$`", which Part 4 reads as "or"; the MPD schema and the schematron rules
of the DASH-IF Conformance Software have no rule on the combination.

<code><b>SegmentTemplate</b>@initialization</code> <span class=modal-keyword>shall not</span> contain `$Time$` or `$Number$` [[!MPEGDASH]].

Note: ISO verification pending (V-01): the rule restates ISO/IEC 23009-1 (the Initialization
Segment template contains neither identifier); the specific claim has not been checked against
the cited edition. Until it is, the rule stays an agreed restatement, and its check is a
publication gate.

Representations that use simple addressing <span class=modal-keyword>should</span> use `$Number$` rather than `$Time$` in <code><b>SegmentTemplate</b>@media</code>.

Note: With simple addressing, the value substituted for `$Time$` is the segment start
point minus `@eptDelta` ([[#simple-addressing]]), which clients compute from the
nominal timing; clients that do not support `@eptDelta` or that round differently
request URLs that do not exist.

#### Segment Durations #### {#segment-durations}

With explicit addressing, the duration of every Media Segment is signalled by
`S@d`; durations can vary between Media Segments. With simple addressing, every Media
Segment has the nominal duration <code><b>SegmentTemplate</b>@duration</code>; the true durations
can deviate as specified in [[#simple-addressing-inaccuracy]]. With indexed
addressing, the durations are given by the index segment.

If <code><b>MPD</b>@maxSegmentDuration</code> is present, the duration of every Media Segment of the Media Presentation, as signalled in the MPD or in the index segment, <span class=modal-keyword>shall not</span> exceed it [[!MPEGDASH]].

Note: ISO verification pending (V-01): the rule restates the ISO/IEC 23009-1 semantics of
<code><b>MPD</b>@maxSegmentDuration</code>; the specific claim has not been checked against the
cited edition. Until it is, the rule stays an agreed restatement, and its check is a
publication gate.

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

##### Structure of the Index Segment ##### {#index-segment-structure}

The index segment <span class=modal-keyword>shall</span> consist of a single Segment Index Box (`sidx`) [[!ISOBMFF]].

The fields of the Segment Index Box are defined by [[!ISOBMFF]]. Their values <span class=modal-keyword>should</span> be determined as follows:

- `reference_ID`: the `track_ID` of the track that contains the data of the
    Representation;
- `timescale`: the `timescale` of the Media Header Box, equal to
    <code><b>SegmentBase</b>@timescale</code>;
- `earliest_presentation_time`: the segment start point of the first Media Segment
    on the sample timeline, in timescale units;
- `first_offset`: the distance in bytes from the end of the index segment to the
    first Media Segment (0 if the first Media Segment immediately follows);
- `reference_count`: the number of Media Segments referenced by the index segment;
- `reference_type`: 0 for every reference;
- `referenced_size`: the size of the Media Segment in bytes (Media Segments are
    consecutive, so this is also the distance to the next Media Segment);
- `subsegment_duration`: the duration of the Media Segment in timescale units;
- `starts_with_SAP`: 1;
- `SAP_type`: the type of the stream access point with which the Media Segment
    starts, 1 or 2 for CMAF Segments that start with a SAP of type 1 or 2; and
- `SAP_delta_time`: 0.

##### Moving the Period Start Point (Indexed Addressing) ##### {#indexed-period-start}

This subclause is informative.

To start a Period at a later point than the natural start of its Representations,
for example when splitting a Period, a service that uses indexed addressing updates
<code><b>SegmentBase</b>@presentationTimeOffset</code> to the desired start point on the sample
timeline and updates <code><b>Period</b>@duration</code> to the new duration.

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

The <code><b>SegmentTemplate</b>@duration</code> attribute <span class=modal-keyword>should not</span> be present with explicit addressing [[DASHIF-TIMING]].

Note: ISO verification pending (V-08): the DASH-IF Timing Model states in its definition of
explicit addressing that `@duration` is not present with a SegmentTimeline and attributes the
rule to ISO/IEC 23009-1 (clause number to be verified); whether the standard prohibits the
combination has not been checked. Until it is, the rule is a recommendation and conformance
checks report the combination as an experimental warning. If ISO/IEC 23009-1 prohibits the
combination, the rule becomes a requirement restating it; if it does not, a stronger rule
would be an additional IOP constraint, which needs an editor decision. The DASH-IF Conformance
Software and dashcheck reject the combination. Clients that meet it use the SegmentTimeline.

The `S@n` attribute <span class=modal-keyword>shall not</span> be used: segment numbers form a continuous sequence
starting with <code><b>SegmentTemplate</b>@startNumber</code>.

The <code><b>SegmentTemplate</b>@eptDelta</code> attribute <span class=modal-keyword>shall not</span> be present with
explicit addressing. The information it represents can be calculated from the
SegmentTimeline, and its presence only creates a possibility of conflicting data.

Updates to the MPD of a dynamic presentation <span class=modal-keyword>may</span> add `S` elements, remove expired `S`
elements, increment <code><b>SegmentTemplate</b>@startNumber</code>, add `S@t` to the first `S`
element, increase `S@r` of the last `S` element, replace a negative `S@r` of the last `S`
element by the non-negative value that describes the same Media Segments up to that point,
and, where content is removed from the end of the presentation as permitted by
[Part 4, Removing content from the MPD](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-mpd-remove-content),
remove `S` elements or decrease `S@r` for the removed Media Segments, but <span class=modal-keyword>shall not</span>
otherwise modify existing `S` elements.

Note: Replacing a negative `S@r` by a non-negative value is needed to append an `S`
element with another duration after an open-ended one. Part 4 permits the removal at the
end only for Media Segments that start after the `EarliestRemovalPoint`, that is, that are
not yet available to any client.

A discontinuity between the end of one Media Segment and the `S@t` of the next `S`
element signals a gap; gaps are permitted only as specified in [[#gap-handling]].
Overlapping Media Segments are not permitted ([[#gap-handling]]).

Note: The rules of this subclause, and the rules on addressing modes in
[[#segment-information-general]] and on the Period start and end in
[[#simple-addressing]], are those of the DASH-IF Timing Model [[DASHIF-TIMING]].

Explicit addressing is particularly suitable for:

- Content generated on the fly (e.g., live encoding)
- Variable Media Segment durations
- Accurate timeline signaling for multi-period content

##### Moving the Period Start Point (Explicit Addressing) ##### {#explicit-period-start}

This subclause is informative.

To start a Period at a later point than the natural start of its Representations, a
service that uses explicit addressing updates
<code><b>SegmentTemplate</b>@presentationTimeOffset</code> to the desired start point on the
sample timeline, updates <code><b>Period</b>@duration</code>, removes any unnecessary segment
references ([[#unnecessary-segment-references]]) and, with `$Number$` addressing,
increments <code><b>SegmentTemplate</b>@startNumber</code> by the number of Media Segments removed
from the beginning of the Representation. Part 4 specifies the constraints on removing
segment references in MPD updates.

#### Simple Addressing (SegmentTemplate with duration) #### {#simple-addressing}

A Representation that uses simple addressing consists of a set of Media Segments
accessed via URLs constructed using a template defined in the MPD, with the MPD
describing the nominal time span of the sample timeline covered by each Media
Segment.

Note: This addressing mode is sometimes called "SegmentTemplate without
SegmentTimeline" in other documents.

Advisement: Simple addressing defines the nominal time span of each Media Segment
in the MPD. The true time span covered by samples within the Media Segment can be
slightly different than the nominal time span, within the limits of
[[#simple-addressing-inaccuracy]].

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

The set of segment references consists of the first Media Segment, starting
`@eptDelta` timescale units relative to the Period start point, and all following
Media Segments in a consecutive series of equal time spans of
<code><b>SegmentTemplate</b>@duration</code> timescale units, ending with a Media Segment that ends
at or overlaps the Period end point [[!MPEGDASH]]. Simple addressing therefore cannot
signal gaps.

The `@eptDelta` attribute indicates the offset of the first Media Segment relative to
the Period start point. The `@eptDelta` attribute <span class=modal-keyword>shall</span> be present if its
value is not zero.

The value of `@eptDelta` <span class=modal-keyword>shall</span> be greater than the negative of <code><b>SegmentTemplate</b>@duration</code> and not greater than 0, and the sum of `@presentationTimeOffset` and `@eptDelta` <span class=modal-keyword>shall not</span> be negative.

Note: The first Media Segment then starts at or before the Period start point and ends
after it. A positive `@eptDelta` would leave the start of the Period without a Media
Segment, which simple addressing cannot signal as a gap ([[#signalled-gaps]]); a value of
the negative of `@duration` or less would make the first segment reference an
[=unnecessary segment reference=]; a negative sum would give the first Media Segment a
negative start on the sample timeline, which no `S@t` can express
([[#simple-to-explicit]]).

Advisement: `@eptDelta` was added in the fourth edition of [[!MPEGDASH]]. Clients that
do not support it can fail to begin or end the playback of Periods that use simple
addressing with a non-zero `@eptDelta`; explicit addressing avoids the problem.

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

##### Inaccuracy of Media Segment Timing with Simple Addressing ##### {#simple-addressing-inaccuracy}

With simple addressing, the samples of a Media Segment <span class=modal-keyword>may</span> cover a time span on the sample timeline that differs from the nominal time span in the MPD, within the limits of this subclause.

The deviation is the offset between an edge of the nominal time span and the same
edge of the true time span covered by the samples of the Media Segment; it is
evaluated separately for the start and the end edge. The deviation of either edge <span class=modal-keyword>shall not</span> exceed 50 % of the nominal Media Segment duration, in either direction (see ISO/IEC 23009-1 [[!MPEGDASH]] clause 7.2.1, number unchecked).

Advisement: The permitted deviation does not relax any other requirement of this
part unless that requirement states an exception. In particular, the Period start and
end rules above apply to the true sample timing.

Note: The true duration of a Media Segment can thus be between one sample and 200 %
of the nominal duration. The permitted inaccuracy allows clients to reason with the
average duration; content is expected to be packaged so that deviations in one
direction are compensated later, not accumulated.

<div class="example">

For a Media Segment with a nominal start 8 seconds after the Period start and a
nominal duration of 4 seconds, in a Period of unlimited duration, samples from 8 to
12 s, from 6 to 14 s, from 9.9 to 10 s, from 6 to 10 s or from 10 to 14 s are all
permitted. For the first Media Segment of a Period with nominal start 0 and duration
4 s, samples from 1 to 5 s are not permitted, because the Media Segment would not
contain a sample that starts at or overlaps the Period start point.

</div>

##### Moving the Period Start Point (Simple Addressing) ##### {#simple-period-start}

This subclause is informative.

When the true timing of the Media Segments deviates from the nominal timing, the
Period start and end rules usually make it impossible to move the Period start point
or to split a Period that uses simple addressing; such content is converted to
explicit addressing ([[#simple-to-explicit]]) or repackaged. When the nominal timing
matches the true timing, a service moves the Period start point by updating
<code><b>SegmentTemplate</b>@presentationTimeOffset</code> and <code><b>SegmentTemplate</b>@eptDelta</code>,
renaming the Media Segments if `$Time$` is used and `@eptDelta` changed, incrementing
<code><b>SegmentTemplate</b>@startNumber</code> by the number of Media Segments removed if
`$Number$` is used, and updating <code><b>Period</b>@duration</code>. A non-zero `@eptDelta`
can be avoided only by choosing a Period start point that coincides with a segment
start point of all Representations that use simple addressing.

##### Converting Simple Addressing to Explicit Addressing ##### {#simple-to-explicit}

This subclause is informative.

A Representation that uses simple addressing without timing inaccuracy can be
converted to explicit addressing as follows; with inaccuracy, the content is
repackaged instead:

1. Calculate `SegmentCount = Ceil((Period@duration - @eptDelta / @timescale) / (@duration / @timescale))`,
    with durations in seconds.
2. Add one <b>SegmentTimeline</b> element with one `S` element to the
    <b>SegmentTemplate</b>; set `S@t` to `@presentationTimeOffset + @eptDelta`, `S@d` to
    `@duration` and `S@r` to `SegmentCount - 1`.
3. Remove <code><b>SegmentTemplate</b>@duration</code> and <code><b>SegmentTemplate</b>@eptDelta</code>.
4. If `$Time$` is used, rename the Media Segments to match the segment start points,
    as explicit addressing does not subtract `@eptDelta`.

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

For explicit addressing, the segment start point of the first Media Segment of an
`S` element is `S@t` if present, otherwise the segment end point of the previous
Media Segment (0 for the first `S` element); every Media Segment of the `S` element
lasts `S@d`, and `S@r` gives the number of additional Media Segments (a negative
value on the last `S` element repeats up to the Period end point, or until the next
MPD update in a dynamic presentation) [[!MPEGDASH]]. For simple addressing, Media
Segment `k` (counting from 0) starts at `@presentationTimeOffset + @eptDelta + k × @duration`
on the sample timeline and has number `@startNumber + k`. For indexed addressing, the
Media Segments, their durations and byte ranges are listed by the index segment.

<table class="data" id="segment-template-parameters">
  <caption>SegmentTemplate parameters for the four SegmentTemplate modes (M: mandatory, O: optional, —: not present). Defaults per [[!MPEGDASH]].</caption>
  <thead><tr><th>Parameter<th>Number + Duration<th>Time + Duration<th>Number + SegmentTimeline<th>Time + SegmentTimeline
  <tbody>
    <tr><td>`@media`<td>M, with `$Number$`<td>M, with `$Time$`<td>M, with `$Number$`<td>M, with `$Time$`
    <tr><td>`@initialization`<td>M<td>M<td>M<td>M
    <tr><td>`@timescale`<td>M<td>M<td>M<td>M
    <tr><td>`@duration`<td>M<td>M<td>—<td>—
    <tr><td><b>SegmentTimeline</b><td>—<td>—<td>M<td>M
    <tr><td>`@startNumber`<td>O (default 1)<td>O (not used in URLs)<td>O (default 1)<td>O (not used in URLs)
    <tr><td>`@presentationTimeOffset`<td>O (default 0)<td>O (default 0)<td>O (default 0)<td>O (default 0)
    <tr><td>`@eptDelta`<td>M if not 0<td>M if not 0<td>—<td>—
    <tr><td>`S@n`, `@endNumber`, `@k`, <b>Pattern</b><td>—<td>—<td>—<td>—
    <tr><td>`@availabilityTimeOffset`, `@availabilityTimeComplete`<td colspan=4>O, see [[#segment-availability]]
</table>

Note: The Time + Duration mode is permitted but not recommended
([[#template-variables]]).

### Subsegment Information ### {#subsegment-information}

Clients can use subsegment information for byte-range access, random
access, trick modes, low-latency operation, and other optimizations. Where CMAF
Chunks are used, the low-latency constraints of Part 4 apply. Subsegment
information <span class=modal-keyword>shall</span> be consistent with the media data and Segment addressing.

### Segment and Representation to Media Presentation Time Mapping ### {#segment-time-mapping}

For each Segment, the media presentation time is derived from media timestamps,
`@timescale`, `@presentationTimeOffset`, and the Period start.

A sample with presentation time `PT` on the sample timeline (after any edit list,
[[#timing-sampletimeline]]) of a Representation in a Period with start `PS` is
presented at the MPD timeline position `PS + (PT - @presentationTimeOffset) / @timescale`.
In a dynamic presentation, that position corresponds to the wall-clock time obtained
by adding it to the effective availability start time ([[#dynamic-services]]).

Clients <span class=modal-keyword>shall</span> use presentation time, not download order, as the synchronization basis across Adaptation Sets and between the Representations of an Adaptation Set.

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

Note: Period connectivity and period continuity are the only MPD signalling of this
part for the relationship between Periods. No other signalling (for example of
"period-disconnected" content) is defined; the absence of both descriptors means that
the client cannot assume that its decoder configuration can be reused.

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

Note: This part does not add decoding-dependency restrictions at Period boundaries.
Decoding follows the established model: Periods are self-contained
([[#period-timing-general]]), a client starts decoding a Representation at a stream
access point as signalled by the media (for example by the SAP signalling of the
index segment or the CMAF Segment structure), and a Media Segment that overlaps the
Period start point is referenced by the Period, so it is available to the client for
decoding. Samples that precede the Period start point in such a Media Segment are
decoded but not presented (see the client rules above). Seamless
decoding across a boundary is indicated only by period connectivity or period
continuity ([[#period-connectivity]], [[#period-continuity]]).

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

Random access and Period splitting are thus constrained only by the requirements
that each resulting Period satisfies: the Period coverage rules
([[#necessary-references-static]], [[#necessary-references-dynamic]]), the Period
start and end rules of the addressing mode (in particular [[#simple-addressing]]),
and, where the Representations continue, the period connectivity rules
([[#period-connectivity]]). No requirement of this part places Period boundaries at
random access points; services that need to place a boundary at a random access
point for a specific purpose (for example a profile of Part 5) follow that part.

Note: Changing the `default_KID` of an Adaptation Set is a common reason to split a
Period: the Initialization Segments of the two Periods then differ, so the
Adaptation Sets are not period-connected ([[#period-connectivity-general]]).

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

Content that satisfies the requirements of this part on Periods
([[#period-timing]]), Period connectivity and continuity
([[#period-connectivity]], [[#period-continuity]]), samples on Period boundaries
([[#samples-on-period-boundaries]]) and addressing modes of period-connected
Representations ([[#segment-information-general]]) is Good Multi-Period CMAF Content
in the sense of this part. Part 5 specifies the additional constraints for ad
insertion and content replacement. No signalling of intended discontinuities exists
beyond the absence of period connectivity, and Period boundaries need not coincide
with random access points ([[#period-splitting]]).

## Multi-Period Content Profile Signalling ## {#multi-period-profile-signalling}

Where a DASH-IF profile or identifier is used to signal multi-Period CMAF
constraints, the identifier <span class=modal-keyword>shall</span> be signalled in <code><b>MPD</b>@profiles</code> and <span class=modal-keyword>may</span> additionally be signalled in the `@profiles` attribute of the Adaptation Sets or Representations to which it applies, as specified by that profile. Clients that claim support for the profile <span class=modal-keyword>shall</span>
support the associated multi-Period processing rules.

Each identifier in the `@profiles` attribute of an Adaptation Set <span class=modal-keyword>should</span> also be contained in <code><b>MPD</b>@profiles</code>, and each identifier in the `@profiles` attribute of a Representation <span class=modal-keyword>should</span> also be contained in the `@profiles` attribute of its Adaptation Set, or in <code><b>MPD</b>@profiles</code> if the Adaptation Set has none.

Note: Under the profile conformance rules of IOP v4.3 (clause 2.4.2) [[DASHIF-IOP43]], an
MPD conforms to a profile only if the profile is in <code><b>MPD</b>@profiles</code>; for the
check, every Adaptation Set and Representation whose `@profiles`, given or inherited from the
higher level, does not include the profile is removed. An identifier signalled only on an
Adaptation Set therefore claims nothing.

Note: ISO verification pending (V-09): whether ISO/IEC 23009-1 requires the `@profiles` value of
an Adaptation Set or Representation to be a subset of the value at the higher level, which
would make an MPD that lists an identifier only at a lower level non-conforming, and how
`@profiles` is inherited between the levels, have not been checked against the standard. Until
they are, the rule above is a recommendation and conformance checks report a violation as an
experimental warning.

Note: The <b>Period</b> element has no `@profiles` attribute in any edition of the MPD
schema [[!MPEGDASH]]. Signalling that differs between Periods is therefore expressed
on the Adaptation Sets of each Period, in addition to <code><b>MPD</b>@profiles</code>.
The DASH-IF On-Demand Profile identifier and the mixed on-demand identifier of IOP v4.3
are specified for IOP v5 by Part 3, the mixed identifier with per-Adaptation-Set
signalling. The other identifiers of earlier IOP versions are listed in Part 1 (Annex A)
and are not redefined by this part.

# Common Service Functions # {#common-service-functions}

## Bandwidth Signalling ## {#bandwidth-signalling}

<code><b>Representation</b>@bandwidth</code> <span class=modal-keyword>shall</span> be authored according to ISO/IEC 23009-1 and
<span class=modal-keyword>shall</span> reflect the bandwidth needed for stable retrieval and playback of the
Representation. Content authors <span class=modal-keyword>should</span> ensure that bandwidth values are
sufficiently accurate for adaptation logic and are consistent across equivalent
Representations.

Note: In ISO/IEC 23009-1, `@bandwidth` and <code><b>MPD</b>@minBufferTime</code> together
describe a hypothetical constant-bitrate channel: if the Representation is delivered
over a channel of `@bandwidth` bits per second, starting at any stream access point,
a client that first buffers `@minBufferTime` worth of data can present it without
interruption [[!MPEGDASH]]. This part adds no other interpretation; media-specific
parts can constrain the values further.

## Static Services ## {#static-services}

A static service uses `MPD@type="static"`. All media announced in the MPD is
available for consumption without requiring MPD updates. Static services <span class=modal-keyword>may</span> use
any Segment or Subsegment information mode permitted by this part and the
applicable profile.

For static services:

- <code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be `static`;

    Note: ISO verification pending (V-01): this item restates ISO/IEC 23009-1 (a static Media
    Presentation has `MPD@type` `static`); the claim has not been checked against the cited edition.
    Until it is, the item stays an agreed restatement, and its check is a publication gate.

- the Media Presentation duration <span class=modal-keyword>shall</span> be determinable from the MPD;

    Note: ISO verification pending (V-01): this item restates ISO/IEC 23009-1 (the duration of a
    static Media Presentation is determinable from the MPD); the claim has not been checked against
    the cited edition. Until it is, the item stays an agreed restatement, and its check is a
    publication gate.

- <code><b>MPD</b>@minimumUpdatePeriod</code> <span class=modal-keyword>shall not</span> be present; and
- dynamic-service-only attributes such as <code><b>MPD</b>@timeShiftBufferDepth</code> and
    <code><b>MPD</b>@suggestedPresentationDelay</code> <span class=modal-keyword>should not</span> be present.

Client implementations <span class=modal-keyword>shall</span> ignore dynamic-only timing information if it is
erroneously present in a static service unless a referenced profile specifies
otherwise.

<code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>may</span> be present in a static MPD; if it is present, all Media Segments are available from that time [[!MPEGDASH]].

Note: ISO verification pending (V-01): the permission and the availability of all Media Segments
from <code><b>MPD</b>@availabilityStartTime</code> restate ISO/IEC 23009-1; the specific claim has
not been checked against the cited edition. Until it is, the rule stays an agreed restatement,
and its check is a publication gate.

Note: A static MPD can result from the conversion of a live service, and the rules
of this part apply to it like to any static MPD: the first Period starts at 0 with
`@presentationTimeOffset` set to the earliest presentation time to be presented, the
duration of the last Period follows [[#first-last-period-timing]], the addressing
mode of the live service is normally kept (Part 3 describes when simple addressing with
`$Time$` needs conversion to explicit addressing), and signalled gaps can remain ([[#gap-handling]])
[[DASHIF-LIVE2VOD]]. The conversion procedure and the transition of clients from the
live MPD are specified in Part 4.

## Dynamic Services ## {#dynamic-services}

A dynamic service uses `MPD@type="dynamic"`. Media availability evolves over
wall-clock time, and the client derives Segment availability from the MPD and the
clock synchronization rules of [[#clock-sync]]. Part 4 specifies how MPD validity and
updates are signalled, in the MPD or in the Segments.

In a dynamic presentation, the zero point of the MPD timeline is mapped to the
wall-clock time given by the <dfn export>effective availability start time</dfn>, which is
<code><b>MPD</b>@availabilityStartTime</code> with any offset of the
<b>LeapSecondInformation</b> element applied [[!MPEGDASH]]. The rules for publishing and
processing leap-second information are specified in Part 4.

The generic timing and addressing principles in this part apply to dynamic
services; live-service-specific requirements, including the time shift buffer,
presentation delay, MPD update constraints and the end of a live service, are
defined in Part 4.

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

The constraints on what an MPD update can change, how content is added to and
removed from the MPD, MPD validity and refresh, and the end of a live service are
specified in Part 4, which is the only part whose services use MPD updates. For
updates of <b>SegmentTimeline</b> elements, see also [[#explicit-addressing]].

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

This clause specifies when a Representation can have gaps in its segment references,
how clients handle gaps and missing media, and a constraint set for services without
gaps.

### Signalled Gaps ### {#signalled-gaps}

A <dfn export>gap</dfn> is a time span within a Period for which a Representation has no
segment reference. Periods follow each other on the MPD timeline; the only time span
between two Periods that belongs to no Period is the one after an [=early terminated
Period=] ([[#period-timing-general]]). Consecutive Media Segments contain consecutive media
samples ([[#segment-time-mapping]]), so a gap within a Period is always a gap in the segment
references.

The segment references of a Representation <span class=modal-keyword>shall not</span> define overlapping Media Segments.

A Representation that uses explicit addressing <span class=modal-keyword>may</span> contain gaps that are signalled in its <b>SegmentTimeline</b>.

A gap is signalled in a <b>SegmentTimeline</b> by:

- an `S` element whose `S@t` is greater than the segment end point of the previous
    Media Segment (the gap lies between the two);
- a first Media Segment whose segment start point lies after the Period start point
    (the gap lies at the start of the Period); or
- in a Period whose end is known, a last Media Segment that ends before the Period
    end point and is not followed by a negative `S@r` (the gap lies at the end of the
    Period).

Simple addressing and indexed addressing cannot signal gaps: with these modes, a
Representation covers its Period completely ([[#necessary-references-static]],
[[#necessary-references-dynamic]]). Gaps are not signalled by "missing content
segments" ([[#forbidden-techniques]]). In a dynamic presentation, a time span at the
live edge for which the MPD does not yet contain segment references is not a gap.

Note: The DASH-IF Timing Model [[DASHIF-TIMING]] forbids gaps. IOP v4.3
[[DASHIF-IOP43]] signalled gaps in the SegmentTimeline of live services, and the
DASH-IF guideline for the conversion of live services to on-demand services
[[DASHIF-LIVE2VOD]] keeps such gaps in the converted MPD. Not all deployed clients
handle gaps well; services that need the widest interoperability avoid them and can
declare this with the gap-free constraint set ([[#gap-free-constraints]]). If media
is lost, the techniques of [[#segment-loss-handling]] avoid gaps. For
discontinuities of the sample timeline between Periods, see
[[#period-connectivity]].

### Client Behaviour for Gaps and Missing Media ### {#gap-client-behaviour}

A client <span class=modal-keyword>shall not</span> infer media availability in an interval that is not signalled by
the MPD or media data.

A client <span class=modal-keyword>shall not</span> treat a signalled gap as the end of the Period or of the Media Presentation.

When the presentation reaches a signalled gap in the selected Representation, a client <span class=modal-keyword>should</span> switch to a Representation of the same Adaptation Set that has Media Segments for the time span of the gap, if one exists.

If no such Representation exists, the client <span class=modal-keyword>should</span> continue to advance the presentation time through the gap, presenting the other media components and concealing the missing media component (for example with silence or by holding the last picture), and resume the presentation of the Adaptation Set with the first Media Segment after the gap.

The same behaviour applies when a referenced Media Segment cannot be retrieved
([[#segment-loss-handling]]).

### Gap-Free Constraint Set ### {#gap-free-constraints}

The <dfn export>gap-free constraint set</dfn> is a stricter interoperability constraint set for
services whose Representations have no gaps. It is identified by the identifier
`http://dashif.org/guidelines/gap-free-v5`.

An MPD that includes the identifier `http://dashif.org/guidelines/gap-free-v5` in <code><b>MPD</b>@profiles</code> <span class=modal-keyword>shall</span> conform to the gap-free constraint set.

In an MPD that conforms to the gap-free constraint set, every Representation <span class=modal-keyword>shall</span> provide segment references for the entire time span of each Period that it is part of (in a dynamic presentation, for the time span required by [[#necessary-references-dynamic]]), without any gap.

An MPD that conforms to the gap-free constraint set <span class=modal-keyword>shall not</span> contain an [=early terminated Period=].

The other requirements of this part, including those on segment loss handling
([[#segment-loss-handling]]), apply unchanged. The constraint set corresponds to the
timing model of the DASH-IF Timing Model [[DASHIF-TIMING]]. A client that supports
the gap-free constraint set can rely on the absence of gaps, for example to compute
the Media Segment that contains a given presentation time without consulting the
SegmentTimeline of every Representation.

Note: Before defining a new identifier, the existing identifiers were evaluated. The
profiles of ISO/IEC 23009-1 (including the profiles for CMAF content) permit
SegmentTimeline discontinuities; the CMAF brands constrain the structure of tracks
and fragments, not the segment references of the MPD; the identifiers of earlier
DASH-IF interoperability points (Part 1, Annex A) combine media and service
constraints, and IOP v4.3 itself signalled gaps in live services; the low-latency
identifier of Part 4 identifies low-latency services; the DVB-DASH profile
identifiers identify DVB services [[DVBDASH]]; and the period-continuity descriptor
[[!MPEGDASH]] describes the transition between two Periods, not the content of a
Period. None of them states the absence of gaps, so a new identifier is defined.
DASH-IF avoids defining identifiers where possible (Part 1); the identifier is to be
entered in the DASH-IF identifier catalogue when this part is published.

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

The descriptors and attributes for each media type and their client processing are
specified in Parts 7, 8 and 9 (video, audio and text), Part 10 (events and timed
metadata) and Part 6 (content protection). The content annotation framework of the
Part 2 working draft, including its client processing reference model, is not part
of this part; it is not needed for the interoperability requirements of this part.

# Segment Loss Handling # {#segment-loss-handling}

Due to network or other faults, it is possible that Media Segments do not reach
the DASH packager, effectively creating a discontinuity in a Representation. As
DASH clients typically have difficulties processing content with gaps, missing
segments would likely lead to an unsatisfactory playback experience for end-users,
and segment references to Media Segments that do not exist make clients fail.

<figure>
  <img src="images/MissingSegment.png" alt="A DASH packager might not have every Media Segment available when it needs to publish them. Corrective actions must be taken to ensure an uninterrupted timeline is presented to DASH clients.">
  <figcaption>A DASH packager might not have every Media Segment available when
  it needs to publish them. Corrective actions must be taken to ensure an
  uninterrupted timeline is presented to DASH clients.</figcaption>
</figure>

DASH services <span class=modal-keyword>shall not</span> publish Periods that have missing segments, whether the
segment loss is described by "missing content segments" ([[!MPEGDASH]] clause
6.2.6, number unchecked) or not described at all (a segment reference to a Media
Segment that is not made available); a gap signalled as specified in
[[#signalled-gaps]] is not a missing segment.

Note: ISO verification pending (V-42): the requirement above takes from ISO/IEC 23009-1 (clause
6.2.6, number unchecked) that the standard describes a loss of Media Segments as "missing content
segments", and that this description is distinct from a gap signalled as in
[[#signalled-gaps]]; the claim, not only the clause number, has not been checked against the
cited edition. Interim treatment: the requirement applies to both forms of segment loss as an
editor-resolved requirement, and its Part 12 statement is experimental.

<figure>
  <img src="images/MissingSegment-FixWithPeriodSplitting.png" alt="The simplest correction is to start a new Period that does not include the affected Representation for the duration of the loss. Other Representations remain present and a client can often continue seamless playback without the missing Representation.">
  <figcaption>The simplest correction is to start a new Period that does not
  include the affected Representation for the duration of the loss. Other
  Representations remain present and a client can often continue seamless
  playback without the missing Representation.</figcaption>
</figure>

Instead, DASH services <span class=modal-keyword>should</span> start a new Period that does not include the
Representation that would experience a gap, later restoring the Representation
with a new Period transition, or, with explicit addressing and outside the gap-free
constraint set, signal a gap ([[#signalled-gaps]]). Period-connected Adaptation Sets can enable DASH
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

A client that cannot retrieve a referenced Media Segment, after retrying and after trying the other <b>BaseURL</b> elements that apply, <span class=modal-keyword>should</span> handle the time span of the Media Segment like a signalled gap ([[#gap-client-behaviour]]) instead of stopping the presentation.

HTTP requests for the MPD and for Segments normally result in a 200 (OK) response, or
206 (Partial Content) for a byte-range request; other 2xx and 3xx responses can also
occur [[!MPEGDASH]]. A client that receives a 4xx or 5xx response <span class=modal-keyword>should</span> react to it as specified for the status code in [[!RFC9110]].

Clients <span class=modal-keyword>should</span> follow redirections (for example 301 and 307), since services use them in normal operation.

Note: These rules follow IOP v4.3 [[DASHIF-IOP43]] clause 4.8.2.1, which takes them from
ISO/IEC 23009-1 (Annex A.7, number unchecked), and apply to all services. A 4xx response
for a Segment can mean that the Segment is no longer or not yet available.

Note: ISO verification pending (V-43): the client rules on HTTP responses above are taken, through
IOP v4.3 clause 4.8.2.1, from ISO/IEC 23009-1 (Annex A.7, number unchecked); the agreement of the
rules with the cited edition, not only the clause number, has not been checked. Interim treatment:
the rules apply as published in IOP v4.3 (agreed); they are recommendations, and their Part 12
statements cannot fail.

Note: In a dynamic presentation, a Media Segment that is not yet available because
the client clock or the service is late is not lost; clients retry within the
availability window ([[#segment-availability-general]]). Part 4 specifies the
robustness and failure handling of live clients, including their reaction to HTTP
errors
([Part 4, Robust operation](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-robustness)).

# Stand-alone Text Track Timing # {#standalone-text-timing}

Some services store text Adaptation Sets in stand-alone IMSC1 or WebVTT files,
without segmentation or [[!ISOBMFF]] encapsulation.

Note: Storing text tracks in stand-alone files is not permitted by [[!MPEGCMAF]].
A DASH service that is intended to conform to [[!MPEGCMAF]] stores text tracks as
segmented CMAF tracks. Stand-alone text files are an exception to the use of CMAF
([[#cmaf-exceptions]]); this clause specifies their timing wherever a part or
profile permits them.

Timecodes in stand-alone text files <span class=modal-keyword>shall</span> be relative to the Period start point.

`@presentationTimeOffset` <span class=modal-keyword>shall not</span> be present in the Representation and <span class=modal-keyword>shall</span>
be ignored by clients if present.

# Forbidden Techniques # {#forbidden-techniques}

Some aspects of [[!MPEGDASH]] are not compatible with the interoperable timing
model defined in this document. In the interest of clarity, they are explicitly
listed here:

- The `@presentationDuration` attribute <span class=modal-keyword>shall not</span> be used. This information
    serves no purpose under the interoperable timing model.
- The <b>SegmentList</b> element and the later-edition addressing features are
    not used ([[#segment-list]], [[#segment-addressing-features]]).
- There <span class=modal-keyword>shall not</span> be "missing content segments" ([[!MPEGDASH]] clause 6.2.6) in
    the content. If content is lost during processing, the expectation is that the
    encoder/packager will either replace it with valid content (e.g. content from
    a lower Representation or blank picture or silent audio) or start a new Period
    that does not contain the Representation that incurs data loss (see
    [[#segment-loss-handling]]).

Note: The DASH-IF Timing Model also forbade `@availabilityTimeComplete`. This part
permits it under the rules of [[#availability-time-complete]], which Part 4 uses for
Low-Latency Chunked Adaptation Sets
([Part 4, Low-latency chunked Adaptation Set](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#ll-chunked-as)).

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


# Change History # {#change-history}

<table class="data">
  <caption>Part 2 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.7<td>2026-12-26<td>Campaign 12, editor decision ED-12 supplement D5 (availability time offsets are additive, not overwritten): the requirement that `@availabilityTimeOffset` be given on at most one element of a delivery path (P2-R171, editor direction D, issue #41 option iii) is removed; the effective availability time offset of a delivery path is defined as the segment information contribution (by inheritance) plus the values of the <b>BaseURL</b> elements used to resolve the URL, distinguished from inheritance, from the selection of a delivery path and from repeated inherited values (no double counting), with `INF` and 0 covered; definitions of delivery path and effective availability time completeness; a client requirement to use the effective value of the path (P2-R217); notes "ISO verification pending" V-55 to V-59 replace V-40; a row on the combination of several values added to the differences from the Timing Model. After review: P2-R169 and P2-R173 carry the notes "ISO verification pending" V-55 to V-58, since their effective values rest on the unverified calculation; <b>SegmentList</b> named among the segment information that can give the attribute.
    <tr><td>0.6<td>2026-12-25<td>Campaign 12: editor decisions implemented (instruction blocks A to E of the IOPv5 editor, recorded in the decision register): in a Thumbnail Tile Adaptation Set, the permission to omit `@timescale` and `@codecs` covers all levels of the segment information, an inherited `@timescale` still applies, and the CMAF track constraints do not apply to image Segments (recommendation 2.3); <code><b>SegmentTemplate</b>@duration</code> with explicit addressing returns to "should not" (the campaign 11 recommendation of row 0.5 (campaign 11) had made it "shall not"), with an experimental check until the ISO/IEC 23009-1 text is checked, and the Note separates an ISO-derived requirement from an additional IOP constraint (recommendation 2.6, V-08); notes "ISO verification pending" on `$Time$` with `$Number$` (V-08), on the `@profiles` subset and inheritance (V-09) and on the five restatements P2-R111, P2-R112, P2-R189, P2-R191 and P2-R197 (V-01), the Issue on `$Time$` with `$Number$` replaced by its note; the Issue on edit lists and producer reference time replaced by a note "ISO verification pending (V-20)", without a requirement change (live stream); the drafting clause "Open Issues and Work Items" removed, its questions kept in the open-questions register of the editor's candidate. Campaign 12 review fixes: the correspondence of the `prft` `flags` to `@type` is attributed to the DASH-IF change request r8 through Part 4, with a note "ISO verification pending (V-10)"; notes "ISO verification pending" on the ISO-derived claims whose substance a requirement rests on, not only their clause number: the end of the last Period from `MPD@mediaPresentationDuration` (V-41), the addition of `@availabilityTimeOffset` values (V-40), "missing content segments" (V-42) and the HTTP response rules (V-43).
    <tr><td>0.5 (campaign 11)<td>2026-12-25<td>Recommendations of the campaign 11 editor review package (`docs/editor-candidate/c11/EDITOR-REVIEW-PACKAGE.md`, category 2), to apply on the editor's acceptance; the revision number changes when the candidate goes to WG review: <code><b>SegmentTemplate</b>@duration</code> shall not be present with explicit addressing (DASH-IF Timing Model; OQ-03); in a Thumbnail Tile Adaptation Set, `@timescale` and `@codecs` may be absent (IOP v4.3 clause 6.2.6; OQ-21).
    <tr><td>0.5<td>2026-12-24<td>Corrections after an independent technical review (`docs/editor-candidate/review-fixes-p2-p3.md`): definition of a low-latency service used by Parts 2 and 4; range of `@eptDelta` with simple addressing; early terminated Periods, excluded by the gap-free constraint set; Segment availability end time; availability window, effective `@availabilityTimeOffset` and the same-value rule per delivery path; low-latency BaseURL on the Adaptation Set level or above; element-level `@timeShiftBufferDepth` left to Part 4; MPD updates may replace a negative `S@r` and remove content at the end as Part 4 permits; testable `prft` `media_time` rule; profile identifiers in <code><b>MPD</b>@profiles</code> (IOP v4.3 2.4.2) and a recommendation for the `@profiles` subset relation; later-edition addressing features completed from the 2022 and 2026 schemas; recommendations against `$Time$` with `$Number$` and against `@duration` with a SegmentTimeline (open questions); UTCTiming recommended for a static MPD with `@availabilityStartTime`; MPEG-2 TS profile identifiers excluded; the DASH-IF On-Demand Profile identifier named among the identifiers Part 3 specifies.
    <tr><td>0.4<td>2026-12-24<td>Reconciliation with Part 4 revision 0.5 (`docs/editor-candidate/p2-p4-consistency.md`): availability attributes may be given in every Representation with the same effective values (Adaptation Set level recommended), listed as a difference from the Timing Model; general handling of HTTP responses and redirections (IOP v4.3 4.8.2.1); links to the Part 4 time shift buffer, MPD validity, chunked Adaptation Set and robustness clauses; a static MPD with `@availabilityStartTime` and UTCTiming; open question on `$Time$` and `$Number$` in one template; same-URL transition of live presentations listed as a difference from the Timing Model.
    <tr><td>0.3<td>2026-12-24<td>Editor's candidate implementing the IOPv5 editor directions A to H of 2026-12-24: incorporation of the DASH-IF Timing Model with a list of deliberate differences; exceptions to the use of CMAF; segment lists, later-edition addressing features, inheritance, template variables, segment durations, unnecessary segment references, index segment structure and simple addressing inaccuracy; signalled gaps, client behaviour for gaps and missing media, and the gap-free constraint set; segment availability, `@availabilityTimeOffset` and `@availabilityTimeComplete`; producer reference time; static MPDs from the conversion of live services; removal of the decodability rule at Period boundaries. All proposal Issues resolved; two open questions remain (clause "Open Issues and Work Items", removed in revision 0.6).
    <tr><td>0.2<td>2026-12-23<td>Reconciled the requirements with the DASH-IF Timing Model, IOP v4.3 and the low-latency change request r8, with an inventory of stable requirement identifiers (`docs/reconciliation/part02/requirements.yaml`). Editorial corrections: RFC 9110 byte ranges, image text alternatives and keyword markup. Corrections that change the text's meaning: Media Header Box instead of Track Header Box and 2<sup>53</sup> − 1 instead of 2<sup>53</sup>. Proposed changes PC-P2-01 to PC-P2-08 for Working Group decision, each marked by an Issue.
    <tr><td>0.1<td>Initial<td>Consolidated initial Bikeshed draft from the Part 2 working draft and carried-over v4.3 timing/on-demand/multi-period basics; added explicit open issues.
</table>
