<!--
  Part 3: On-demand services.
  Drafted from DASH-IF IOP v4.3 clause "On-Demand Services":
  dashif-iop-v4-3#72..#90. Revision 0.3 implements IOPv5 editor direction F
  (2026-12-24): Part 2 is the common reference for timing, Segment addressing
  and static services, and this part states only the on-demand differences.
-->

# Scope # {#scope}

This document specifies DASH-IF IOP v5 requirements and recommendations for
on-demand services. An on-demand service is a DASH Media Presentation for which
the media is available before playback and for which clients have flexibility to
start, pause, seek, and perform trick-mode operations subject to the advertised
MPD and media structure.

This part builds on [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html),
the common technical reference for timing, Segment addressing and static services;
this part states only the constraints that are specific to on-demand services.
Media-specific constraints are defined in Parts 7, 8, and 9. Content protection
constraints are defined in Part 6. The conversion of a live service into an
on-demand service is specified in
[Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod);
this part states the constraints on the resulting on-demand service. Trick-mode
signalling is specified in
[Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#trick-mode).

# References # {#doc-references}

The following referenced documents are necessary for the application of this
part:

- ISO/IEC 23009-1 [[!MPEGDASH]].
- ISO/IEC 14496-12 [[!ISOBMFF]].
- ISO/IEC 23000-19 [[!MPEGCMAF]].
- DASH-IF IOP v5 Part 2, *Core Principles and CMAF Mapping*.
- DASH-IF IOP v5 Part 4, *Live and Low-Latency Services*, for the conversion of
    live services.

The following documents are informative: DASH-IF IOP v4.3 [[DASHIF-IOP43]], from
which this part is derived, and the DASH-IF guideline for the conversion of live
services to on-demand services [[DASHIF-LIVE2VOD]].

Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" specification) defines its own
on-demand profile, based on the on-demand profiles of ISO/IEC 23009-1. Content that
also targets DVB-DASH players follows that specification as well; this part does
not restate its constraints.

# Terms and Definitions # {#terms}

: <dfn export>On-Demand Service</dfn>
:: A DASH service offered using a static Media Presentation (`MPD@type="static"`),
    in which all media announced in the MPD is available for playback, from
    <code><b>MPD</b>@availabilityStartTime</code> if that attribute is present.
: <dfn export>DASH-IF On-Demand Profile</dfn>
:: The DASH-IF interoperability profile for on-demand services with one Indexed
    Self-Initializing Media Segment per Representation, identified by
    `http://dashif.org/guidelines/dash-if-ondemand` ([[#ondemand-profile]]).
: <dfn export>Live-Profile Segment Structures</dfn>
:: Simple addressing or explicit addressing as defined in Part 2, the Segment
    structures also used by live services, when used by an on-demand service
    ([[#ondemand-live-profile-structures]]).
: <dfn export>Mixed On-Demand Content</dfn>
:: Multi-Period on-demand content in which each Period uses either the DASH-IF
    On-Demand Profile or live-profile Segment structures, signalled with the
    identifier `http://dashif.org/guidelines/dash-if-mixed` ([[#mixed-on-demand]]).

# On-Demand Services # {#on-demand-services}

## Introduction ## {#introduction}

MPEG-DASH provides several tools for on-demand streaming. A DASH Media
Presentation with `MPD@type="static"` indicates that all media announced in the
MPD is available for playback. This enables clients to start at different times,
pause playback, seek, and perform trick modes such as fast-forward where
supported by the media and MPD.

An on-demand service uses one of the following Segment structures:

- indexed addressing with one Indexed Self-Initializing Media Segment per
    Representation, signalled with the DASH-IF On-Demand Profile
    ([[#ondemand-profile]]);
- live-profile Segment structures, that is simple or explicit addressing
    ([[#ondemand-live-profile-structures]]), which is also the usual result of the
    conversion of a live service ([[#live-to-ondemand]]); or
- a choice between the two per Period, signalled as mixed on-demand content
    ([[#mixed-on-demand]]).

Earlier IOP versions described both on-demand services using live-profile
segment structures and on-demand services using the MPEG-DASH On-Demand profile.
IOP v5 keeps these options. Part 2 provides the common timing and Segment
information model, and the clauses below state only the on-demand differences.

## Common MPD Requirements ## {#common-mpd-requirements}

The MPD of an on-demand service <span class=modal-keyword>shall</span> have <code><b>MPD</b>@type</code> set to `static` and <span class=modal-keyword>shall</span> conform to the rules for static services of [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#static-services).

This list is informative; the requirements are those of Part 2, and they apply
unchanged to every on-demand service, whatever its Segment structure:

- the Media Presentation duration is determinable from the MPD; the duration of
    the last Period is given by <code><b>Period</b>@duration</code>, by
    <code><b>MPD</b>@mediaPresentationDuration</code>, or by both
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#first-last-period-timing));
- <code><b>MPD</b>@minimumUpdatePeriod</code> is not present
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#static-services));
- <code><b>MPD</b>@timeShiftBufferDepth</code> and <code><b>MPD</b>@suggestedPresentationDelay</code> are
    recommended not to be present, and clients ignore them if they are present
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#static-services));
- `@availabilityTimeOffset` and `@availabilityTimeComplete` are recommended not to
    be present, and clients ignore them if they are present
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general));
- <code><b>MPD</b>@availabilityStartTime</code> can be present; if it is, all Media Segments are
    available from that time
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#static-services)).

Note: IOP v4.3 recommends ("should not") the absence of the attributes of dynamic
services and of `@availabilityTimeOffset` in a static MPD, and lists
<code><b>MPD</b>@availabilityStartTime</code> as optional for on-demand services. IOP v5 keeps these
levels for all on-demand services, including those that use live-profile Segment
structures. Earlier drafts of this part made the attributes of dynamic services
forbidden with live-profile Segment structures and required that the availability
of Segments does not depend on the wall clock; both statements are withdrawn.

## Period Timing ## {#period-timing}

The Period timing of an on-demand service is that of a static presentation in
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#first-last-period-timing):
the first Period starts at the zero point of the MPD timeline (with a
<code><b>Period</b>@start</code> value of 0 seconds), and the duration of the last Period is
given by <code><b>Period</b>@duration</code>, by <code><b>MPD</b>@mediaPresentationDuration</code>, or by both.
Every Representation covers the entire time span of its Period, except for gaps
signalled in a <b>SegmentTimeline</b>
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#necessary-references-static),
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#signalled-gaps)).
These rules also apply, without exception, to a static MPD that results from a
live service ([[#live-to-ondemand]]).

The constraints on the start of the Periods of multi-Period on-demand content are
in [[#service-offering]]. See Part 2 for the general Period timing rules that apply
to all DASH-IF Media Presentations.

## Segment Information Derivation ## {#segment-information-derivation}

Based on the MPD, a DASH client derives the list of Segments for each
Representation in each Period, as specified in Part 2 for all addressing modes
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-information),
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-list-computation)).
The <b>SegmentList</b> element is not used
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-list)).

For explicit addressing, the `S` elements of the <b>SegmentTimeline</b> and their
`@t`, `@d`, and `@r` values define the Segment timeline, including any gaps
signalled as specified in
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#signalled-gaps);
clients handle such gaps as specified in
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-client-behaviour).
For indexed addressing, the Segment Index Box lists the subsegments
([[#ondemand-profile]], [[#client-operation]]).

Synchronized playout and seamless switching are achieved by aligning
Representations according to presentation time within the Period; the mapping to
the MPD timeline and the synchronization rule for clients are those of
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-time-mapping).

## On-Demand Services Using Live-Profile Segment Structures ## {#ondemand-live-profile-structures}

On-demand content <span class=modal-keyword>may</span> use simple addressing or explicit addressing, the Segment structures also used by live services, instead of indexed addressing ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-information)).

This can simplify reuse of live packagers and client logic, and it is the usual
Segment structure of a static MPD that results from a live service
([[#live-to-ondemand]]).

The MPD information for these Representations is that of Part 2: the
SegmentTemplate parameters
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-template-parameters)),
explicit addressing
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#explicit-addressing))
and simple addressing
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing)).
The only differences for an on-demand service are those of a static MPD
([[#common-mpd-requirements]], [[#period-timing]]): all Segments are available
(from <code><b>MPD</b>@availabilityStartTime</code>, if present), and the duration of the last
Period is known. These Part 2 clauses replace the table of IOP v4.3 for live
profiles used for on-demand services.

Note: Explicit addressing gives the accurate Segment timing in the MPD. With simple
addressing, the Segment timing derived from the MPD can differ from the media
timing within the limits of
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing-inaccuracy).

## On-Demand Services Converted from Live Services ## {#live-to-ondemand}

A completed live service can be offered as an on-demand service by converting its
MPD to a static MPD
([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod),
[[DASHIF-LIVE2VOD]]). Part 4 specifies the live-side procedure; the resulting
static MPD is an on-demand service under this part, and the rules of Part 2 and of
this part apply to it like to any other on-demand service. In particular:

- <code><b>MPD</b>@availabilityStartTime</code> can be kept from the live MPD or set to a later
    time ([[#common-mpd-requirements]]); an MPD that keeps it also keeps at least one
    <b>UTCTiming</b> element, as Part 2 recommends for a static MPD with
    <code><b>MPD</b>@availabilityStartTime</code>
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#clock-sync));
- <code><b>MPD</b>@minimumUpdatePeriod</code> is not present, and <code><b>MPD</b>@timeShiftBufferDepth</code> is
    recommended not to be present ([[#common-mpd-requirements]]);
- the addressing mode of the live service, simple or explicit addressing with the
    same template identifiers, is normally kept, so that the Segment URLs do not change
    ([[#ondemand-live-profile-structures]]); the DASH-IF On-Demand Profile applies
    only if the Representations are packaged again with indexed addressing. With
    simple addressing, moving the Period start to the first presentation time to be
    presented also sets `@eptDelta` and, with `$Number$`, `@startNumber`
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-period-start)).
    With simple addressing and `$Time$`, the URLs stay the same only if that time is a
    segment start point of every such Representation, because the `$Time$` value is
    `@presentationTimeOffset` plus a multiple of `@duration`; otherwise the
    Representation is converted to explicit addressing
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-to-explicit)),
    whose `$Time$` values are the segment start points and therefore match the live URLs
    when the live service used no `@eptDelta`;
- gaps of the live service can remain as signalled gaps in the
    <b>SegmentTimeline</b>; the gap-free constraint set of Part 2 applies only if the
    MPD declares it
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-free-constraints));
- the first Period starts at 0, with `@presentationTimeOffset` set to the earliest
    presentation time to be presented, and the duration of the last Period follows
    [[#period-timing]]; both are set by the conversion procedure of Part 4; and
- `emsg` boxes for MPD validity expiration events can remain in the Segments; in
    the absence of an <b>InbandEventStream</b> element for their scheme, clients
    ignore them
    ([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod-offering)).

## On-Demand Services Using the MPEG-DASH On-Demand Profile ## {#ondemand-profile}

On-demand services <span class=modal-keyword>may</span> use on-demand DASH profiles defined by ISO/IEC 23009-1.

DASH-IF defines the DASH-IF On-Demand Profile, identified by
`http://dashif.org/guidelines/dash-if-ondemand`. IOP v5 keeps this identifier with
the meaning it has in IOP v4.3 [[DASHIF-IOP43]]: content that signals it meets the
constraints of IOP v4.3 clause 3.10.3 and the rules of IOP v4.3 clause 3.2.4 on the
presence of attributes and elements, unless a media-specific part of IOP v5 (Parts 7, 8
and 9) specifies otherwise for its media type ([[#ondemand-presence-rules]]). IOP v5 does
not define a new profile under this identifier, and it does not remove any of these
constraints.

Content that signals the DASH-IF On-Demand Profile <span class=modal-keyword>shall</span> meet the constraints of IOP v4.3 clause 3.10.3 [[DASHIF-IOP43]].

The list below restates the constraints of IOP v4.3 clause 3.10.3 for convenience, in the
terms of IOP v5. Where the list and IOP v4.3 clause 3.10.3 differ, IOP v4.3 applies, unless
the difference is one of the following recorded deliberate corrections: the attributes of
Table 6 of IOP v4.3 that belong to <b>SegmentBase</b> ([[#ondemand-profile-mpd]]), and the
Segment Index Box field values, which the list makes mandatory and whose agreement with IOP
v4.3 clause 3.10.3 is pending verification task V-06.

Content that claims the DASH-IF On-Demand Profile <span class=modal-keyword>shall</span> signal its identifier in <code><b>MPD</b>@profiles</code>; the identifier <span class=modal-keyword>may</span> additionally be signalled in the `@profiles` attribute of the Adaptation Sets or Representations to which it applies.

Note: Under the profile conformance rules of IOP v4.3 (clause 2.4.2), a profile is claimed
only by <code><b>MPD</b>@profiles</code>; the Adaptation Sets and Representations whose
`@profiles` does not include it are not part of the claim
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#multi-period-profile-signalling)).

The following applies to content that signals the DASH-IF On-Demand Profile:

- The service offering <span class=modal-keyword>shall</span> conform to the Extended ISO Base Media File Format On Demand profile of ISO/IEC 23009-1 [[!MPEGDASH]] (clause 8.9 in the edition cited by IOP v4.3; number unchecked).

    Note: ISO verification pending (V-01): the clause number of the Extended ISO Base Media File
    Format On Demand profile is that of the edition of ISO/IEC 23009-1 that IOP v4.3 cites and has not
    been checked against the cited edition; until it is, the requirement refers to the named profile,
    and the clause number is given for orientation only.

- Each Representation <span class=modal-keyword>shall</span> contain one Segment that complies with the Indexed Self-Initializing Media Segment format of ISO/IEC 23009-1 (clause 6.3.5.2 in the edition cited by IOP v4.3; number unchecked) and <span class=modal-keyword>shall</span> use indexed addressing as specified in [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#indexed-addressing).

    Note: ISO verification pending (V-01): the clause number of the Indexed Self-Initializing Media
    Segment format is that of the edition of ISO/IEC 23009-1 that IOP v4.3 cites and has not been
    checked against the cited edition; until it is, the requirement refers to the named Segment
    format, and the clause number is given for orientation only.

- <code><b>SegmentBase</b>@indexRange</code> <span class=modal-keyword>shall</span> be present in the MPD.
- The Segment <span class=modal-keyword>shall</span> contain a single Segment Index Box (`sidx`), which is the index segment of [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#index-segment-structure).
- The Segment Index Box <span class=modal-keyword>shall</span> reference every subsegment of the Segment, in order, so that the referenced subsegments follow each other without gaps up to the end of the Segment.
- Each subsegment <span class=modal-keyword>shall</span> consist of one CMAF Fragment (one movie fragment), as in IOP v4.3, which equates subsegments and movie fragments for this profile.
- The fields of the Segment Index Box <span class=modal-keyword>shall</span> have the values that [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#index-segment-structure) recommends for all indexed addressing; in particular, `reference_type` is 0 for every reference, `starts_with_SAP` is 1, `SAP_type` is 1 or 2, and `SAP_delta_time` is 0.
- <code><b>AdaptationSet</b>@subsegmentAlignment</code> <span class=modal-keyword>shall</span> be `true`.
- <code><b>AdaptationSet</b>@subsegmentStartsWithSAP</code> <span class=modal-keyword>shall</span> be 1 or 2.
- The Adaptation Sets and Representations <span class=modal-keyword>shall</span> meet the rules of IOP v4.3 clause 3.2.4 on the presence of attributes and elements [[DASHIF-IOP43]], as listed in [[#ondemand-presence-rules]], except where a media-specific part of IOP v5 specifies otherwise for the media type concerned.

The single Segment Index Box was introduced in IOP v3 based on deployment
experience and for alignment with DVB-DASH. Part 2 recommends the Segment Index
Box field values for all indexed addressing; the DASH-IF On-Demand Profile makes
them mandatory, as IOP v4.3 does.

Note: v4.3 emphasized operational advantages of the on-demand profile: fewer
files, easier content management, improved cache behaviour, and lower
packager/origin/CDN complexity.

### MPD Information for the DASH-IF On-Demand Profile ### {#ondemand-profile-mpd}

The following table summarises the MPD information of content that signals the
DASH-IF On-Demand Profile. It restates, in the terms of IOP v5, Table 6 of IOP
v4.3.

<table class="data" id="ondemand-profile-mpd-table">
  <caption>MPD information for the DASH-IF On-Demand Profile.</caption>
  <thead><tr><th>MPD information<th>Status<th>Specified in
  <tbody>
    <tr><td><code><b>MPD</b>@type</code><td>`static`<td>[[#common-mpd-requirements]]
    <tr><td><code><b>MPD</b>@availabilityStartTime</code><td>Optional; if present, all Segments are available from that time<td>Part 2, Static Services
    <tr><td><code><b>MPD</b>@mediaPresentationDuration</code><td>Present, unless the last Period has a <code><b>Period</b>@duration</code><td>Part 2, First and Last Period Timing
    <tr><td><code><b>MPD</b>@minBufferTime</code><td>Present<td>ISO/IEC 23009-1 (MPD schema)
    <tr><td><code><b>Period</b>@start</code><td>Optional; 0 for the first Period<td>[[#period-timing]], [[#service-offering]]
    <tr><td><code><b>AdaptationSet</b>@subsegmentAlignment</code><td>`true`<td>[[#ondemand-profile]]
    <tr><td><code><b>AdaptationSet</b>@subsegmentStartsWithSAP</code><td>1 or 2<td>[[#ondemand-profile]]
    <tr><td><code><b>Representation</b>@bandwidth</code><td>Present<td>ISO/IEC 23009-1 (MPD schema)
    <tr><td>`Representation/BaseURL`<td>Present; the URL of the Segment<td>Part 2, Indexed Addressing
    <tr><td><code><b>SegmentBase</b>@timescale</code><td>Present; equal to the timescale of the `sidx` and `mdhd` boxes<td>Part 2, Indexed Addressing
    <tr><td><code><b>SegmentBase</b>@presentationTimeOffset</code><td>Optional; default 0<td>ISO/IEC 23009-1
    <tr><td><code><b>SegmentBase</b>@indexRange</code><td>Present; the byte range of the Segment Index Box<td>[[#ondemand-profile]], [[#service-offering]]
    <tr><td>`SegmentBase/Initialization@range`<td>Present; the byte range of the Initialization Segment<td>Part 2, Indexed Addressing
</table>

Note: Table 6 of IOP v4.3 names the attributes `@timescale`,
`@presentationTimeOffset` and `@indexRange` on <b>SegmentTemplate</b>. They belong to
<b>SegmentBase</b>, the element used with indexed addressing; the table above
corrects this.

### Presence of Attributes and Elements ### {#ondemand-presence-rules}

The rules of IOP v4.3 clause 3.2.4 [[DASHIF-IOP43]] that apply to content that signals the
DASH-IF On-Demand Profile ([[#ondemand-profile]]) concern the video and audio Adaptation Sets
(IOP v4.3 clause 3.2.13) and their Representations. This list restates them; the requirement is
the one of [[#ondemand-profile]]:

- a video Adaptation Set has `@maxWidth` (or `@width`, if all its Representations have the same
    width), `@maxHeight` (or `@height`, if all its Representations have the same height),
    `@maxFrameRate` (or `@frameRate`, if all its Representations have the same frame rate) and
    `@par`;
- each Representation of a video Adaptation Set has `@width`, `@height` and `@frameRate`, each
    unless the attribute is present on the Adaptation Set, and `@sar`;
- on a video Adaptation Set and its Representations, `@scanType` is absent or `progressive`;
- an audio Adaptation Set has `@lang`;
- each Representation of an audio Adaptation Set has `@audioSamplingRate` and an
    <b>AudioChannelConfiguration</b> element, each unless it is present on the Adaptation Set.

IOP v4.3 clause 3.2.4 also recommends that `@minWidth` and `@minHeight` are not present on a
video Adaptation Set, and permits `@maxWidth` and `@maxHeight` to describe the target display
size rather than the largest coded Representation.

A media-specific part specifies otherwise for its media type where it states a different rule
for the same attribute or element, including an explicit optional status or a cardinality that
permits absence.
[Part 8](https://dashif.org/Guidelines/iop-v5/part08-audio.html#audio-constraints) specifies
otherwise for audio in the following respects, and its provisions take precedence over the
rules above:

- Part 8 makes `@lang` optional for an audio Adaptation Set that is referenced by a
    Preselection, so that the `@lang` rule does not apply to such an Adaptation Set;
- Part 8 gives `@audioSamplingRate` the usage status "O" (optional), so that the rule above for
    `@audioSamplingRate` does not apply: its absence from an audio Adaptation Set and its
    Representations does not depart from the DASH-IF On-Demand Profile;
- Part 8 gives the <b>AudioChannelConfiguration</b> element the cardinality "0..N", so that the
    rule above for <b>AudioChannelConfiguration</b> does not apply: its absence from an audio
    Adaptation Set and its Representations does not depart from the DASH-IF On-Demand Profile.

Where `@audioSamplingRate` or <b>AudioChannelConfiguration</b> is present, the provisions of
Part 8 on its value and scheme apply. Parts 7, 8 and 9 contain no other rule that differs from
those above. The rules of IOP v4.3 clause 3.2.4 do not cover text and image
Adaptation Sets, such as the Thumbnail Tile Adaptation Sets of
[Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#thumbnail-tile-signalling).

Note: The DASH-IF Conformance Software and dashcheck apply these rules to every MPD whose
<code><b>MPD</b>@profiles</code> contains an identifier that starts with
`http://dashif.org/guidelines/dash`, which includes the DASH-IF On-Demand Profile.

Note: Because the IOP v4.3 clause 3.2.4 rules for `@audioSamplingRate` and
<b>AudioChannelConfiguration</b> do not apply where Part 8 permits their absence, an IOP v5
conformance check does not report their absence, neither as an error nor as a warning (Part 12).
The DASH-IF Conformance Software and dashcheck, which apply the IOP v4.3 clause 3.2.4 rules as
described in the note above, can report the absence of these two items in content that conforms
to this part.

### Thumbnail Tile Adaptation Sets in On-Demand Content ### {#ondemand-thumbnails}

In content that signals the DASH-IF On-Demand Profile, and in a Period of mixed on-demand content that uses the DASH-IF On-Demand Profile ([[#mixed-on-demand]]), a Thumbnail Tile Adaptation Set of [Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#thumbnail-tile-signalling) <span class=modal-keyword>may</span> use the addressing that Part 11 specifies for it, simple addressing with `$Number$`, instead of indexed addressing.

Such a Thumbnail Tile Adaptation Set is excluded from the constraints of the DASH-IF
On-Demand Profile ([[#ondemand-profile]], [[#ondemand-profile-mpd]], [[#service-offering]]),
including the conformance to the Extended ISO Base Media File Format On Demand profile, the
Segment structure, the Segment Index and the MPD information, and from the rule of
[[#mixed-on-demand]] that all Representations of one Period use the same kind of Segment
structure; the rules of Part 11 apply to it instead. The content still claims the DASH-IF
On-Demand Profile for its other Adaptation Sets, and all other requirements of this part apply
to the Media Presentation.

The exception above concerns the addressing of the Thumbnail Tile Adaptation Set only. Its
profile signalling is a separate matter, which this part leaves open: the use of a
<b>SegmentTemplate</b> does not require a Thumbnail Tile Adaptation Set to signal
`urn:mpeg:dash:profile:isoff-live:2011` or another identifier of a profile for live-profile
Segment structures, and this part sets no requirement on the `@profiles` attribute of a
Thumbnail Tile Adaptation Set, in content that signals the DASH-IF On-Demand Profile and in
mixed on-demand content alike. In mixed on-demand content, the rules of [[#mixed-on-demand]]
on profile signalling apply to the other Adaptation Sets and not to a Thumbnail Tile Adaptation
Set. DASH-IF defines no profile identifier for Thumbnail Tile Adaptation Sets.

Note: ISO verification pending (V-50): how ISO/IEC 23009-1 applies the profiles that
<code><b>MPD</b>@profiles</code> lists to a Thumbnail Tile Adaptation Set, whose Segments are
image files and not ISO Base Media File Format Segments, has not been checked against the
standard: the inheritance of `@profiles` from the MPD to an Adaptation Set, the subset relation
between the levels (see also V-09), and whether an on-demand profile claimed in
<code><b>MPD</b>@profiles</code> constrains, or excludes from the claim, an Adaptation Set that
uses <b>SegmentTemplate</b> addressing. The exception above applies whatever the outcome; until
the verification is done, no profile signalling of a Thumbnail Tile Adaptation Set is required,
and no conformance check fails content on it (Part 12).

## Service Offering Requirements and Guidelines ## {#service-offering}

Content that signals the DASH-IF On-Demand Profile <span class=modal-keyword>shall</span> provide the MPD information that [[#ondemand-profile-mpd]] lists as present. The byte range given by <code><b>SegmentBase</b>@indexRange</code> <span class=modal-keyword>shall</span> contain the complete Segment Index Box, so that a client can retrieve the Segment Index with one request.

For multi-Period on-demand content, the start of every Period <span class=modal-keyword>shall</span> be determinable from the MPD: each Period after the first has a <code><b>Period</b>@start</code>, or the previous Period has a <code><b>Period</b>@duration</code>. Where the start of a Period is given both by its <code><b>Period</b>@start</code> and by the start of the previous Period (explicit, or derived as for the first Period) plus the <code><b>Period</b>@duration</code> of the previous Period, the two values <span class=modal-keyword>shall</span> be equal. Adjacent Periods that are intended for continuous playout <span class=modal-keyword>should</span>
follow the Good Multi-Period CMAF Content requirements of Part 2.

Note: The rule excludes early terminated Periods
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-timing-general))
from on-demand content; Part 4 uses them only in live services.

See [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#good-multi-period)
for Good Multi-Period CMAF Content, and
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-connectivity)
for the signalling of Period connectivity and continuity.

## Client Operation, Requirements and Guidelines ## {#client-operation}

A client derives the Segment or byte-range request list of each Representation and
schedules playback according to presentation time, as specified in
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-list-computation)
and [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-time-mapping).

For the On-Demand profile, the client typically requests the initialization data
and the Segment Index, parses the `sidx` box, and constructs a list of URL and
byte-range requests for the referenced subsegments. A client <span class=modal-keyword>may</span> retrieve only
the initial portion of a Representation index to reduce startup delay, provided
it can continue retrieving index information as needed without violating the
presentation timeline.

Since the Segment Index Box references every subsegment, a client can build the
complete subsegment map of a Representation from it, and can choose its request
size independently of the subsegment duration, for example by requesting several
consecutive subsegments with one byte-range request.

## Seeking and Trick Modes ## {#seeking-trick-modes}

*This subclause is informative.*

In an on-demand service, clients can start at, and seek to, any position of the
presentation. The Segment Index Box of indexed addressing and the
<b>SegmentTimeline</b> of explicit addressing give the positions and types of the
stream access points
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#subsegment-information)).
Trick-mode signalling and the corresponding client behaviour are specified in
[Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#trick-mode);
this part adds no trick-mode requirements. Start positions selected by an MPD
anchor (for example `#t=`) are described in
[Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#mpd-anchors).

## Mixed On-Demand Content ## {#mixed-on-demand}

On-demand content <span class=modal-keyword>may</span> be offered as multiple Periods.

DASH-IF defines a mixed on-demand profile, identified by
`http://dashif.org/guidelines/dash-if-mixed`, for multi-Period on-demand content in
which each Period uses either live-profile Segment structures or the DASH-IF
On-Demand Profile [[DASHIF-IOP43]]. The following applies to content that signals
this identifier in <code><b>MPD</b>@profiles</code>. The rules below on profile signalling
(the `@profiles` of the Adaptation Sets and Representations and the identifiers that
<code><b>MPD</b>@profiles</code> contains for them) do not apply to a Thumbnail Tile Adaptation
Set ([[#ondemand-thumbnails]]).

All Representations of one Period <span class=modal-keyword>shall</span> conform either to the live-profile Segment structures of [[#ondemand-live-profile-structures]] or to the DASH-IF On-Demand Profile of [[#ondemand-profile]].

Each Adaptation Set <span class=modal-keyword>shall</span> signal, in its own `@profiles` attribute or in the `@profiles` attribute of each of its Representations, the identifier of the profile to which its Representations conform: an identifier of a profile for live-profile Segment structures (for example `urn:mpeg:dash:profile:isoff-live:2011` or `urn:mpeg:dash:profile:cmaf:2019`), or an identifier of an on-demand profile (for example `http://dashif.org/guidelines/dash-if-ondemand` or `urn:mpeg:dash:profile:isoff-on-demand:2011`) for the DASH-IF On-Demand Profile. The same `@profiles` attribute <span class=modal-keyword>shall</span> also contain `http://dashif.org/guidelines/dash-if-mixed`.

Note: ISO verification pending (V-09): the rule assumes that the `@profiles` of an Adaptation Set
or Representation replaces, for that element, the identifiers inherited from the higher level
and is a subset of them, as IOP v4.3 clause 2.4.2 describes; this inheritance and subset
semantics of ISO/IEC 23009-1 has not been checked against the standard. Until it is, the rule
stands on IOP v4.3 clause 2.4.2 as an editor-resolved requirement.

Note: Under the profile conformance rules of IOP v4.3 (clause 2.4.2), an Adaptation Set whose
`@profiles` does not include `http://dashif.org/guidelines/dash-if-mixed` is removed when
conformance to the mixed profile is checked. Listing the mixed identifier together with the
structure identifier keeps every Adaptation Set in the check of both profiles.

Note: Whatever on-demand identifier a Period signals, its Representations conform to the
DASH-IF On-Demand Profile (the rule above), so validators apply the checks of
[[#ondemand-profile]] to every Representation with indexed addressing in mixed on-demand
content. `http://dashif.org/guidelines/dash-if-ondemand` states this conformance most
precisely.

<code><b>MPD</b>@profiles</code> <span class=modal-keyword>shall</span> also contain each identifier that is signalled on the Adaptation Sets and Representations.

Note: IOP v4.3 asks for the profile signalling "in each Period", but the
<b>Period</b> element has no `@profiles` attribute in any edition of the MPD schema
[[!MPEGDASH]]. The signalling on the Adaptation Sets, which the schema allows,
implements that requirement
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#multi-period-profile-signalling)).
The rule on <code><b>MPD</b>@profiles</code> follows the profile conformance rules of IOP v4.3
(clause 2.4.2), under which only <code><b>MPD</b>@profiles</code> claims a profile.

Note: ISO verification pending (V-09): ISO/IEC 23009-1 is recalled to require the same through a
subset relation of `@profiles` between the levels of the MPD; the claim has not been checked
against the standard, and the rule above stands on IOP v4.3 clause 2.4.2 until it is (see
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#multi-period-profile-signalling)).

IOP v4.3 spells the identifier `http://dashif.org/guidelines/dash-if-mixed` in its
list of identifiers and `http://dashif.org/guidelines/dash-if-mixed-ondemand` in its
clause on mixed on-demand content. Part 1 and the DASH-IF Conformance Software use
the first spelling, which IOP v5 keeps. Content <span class=modal-keyword>should not</span> signal `http://dashif.org/guidelines/dash-if-mixed-ondemand`. Clients that support mixed on-demand content <span class=modal-keyword>should</span> treat `http://dashif.org/guidelines/dash-if-mixed-ondemand` as equivalent to `http://dashif.org/guidelines/dash-if-mixed`.

A client claiming support for mixed on-demand content <span class=modal-keyword>shall</span> support multi-Period playback, indexed addressing and the live-profile Segment structures used by the Periods. Mixed on-demand content is static; the identifier
does not imply support for dynamic services.

Note: DVB-DASH [[DVBDASH]] defines its own profiles. Content with several Periods
that also targets DVB-DASH players follows the DVB-DASH profile constraints in
every Period.

# Change History # {#change-history}

<table class="data">
  <caption>Part 3 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.6<td>2026-12-26<td>Campaign 12 final editor decisions (supplement to editor decision ED-12). D1: the explicit optional status of `@audioSamplingRate` ("O") and the cardinality "0..N" of <b>AudioChannelConfiguration</b> in Part 8 take precedence over the IOP v4.3 clause 3.2.4 presence rules (application of question Q1); their absence is not a departure from the DASH-IF On-Demand Profile and is not reported by an IOP v5 conformance check; the editor's note and the interim warning of revision 0.5 are removed (P3-R042 unchanged in wording). D2: the Thumbnail Tile addressing exception (P3-R043) is kept and separated from the profile signalling of Thumbnail Tile Adaptation Sets, which this part leaves open: no Thumbnail Tile Adaptation Set is required to signal `urn:mpeg:dash:profile:isoff-live:2011` because it uses a <b>SegmentTemplate</b>, the requirement on its `@profiles` (P3-R045) is retired, the profile signalling rules of mixed on-demand content do not apply to it, no DASH-IF thumbnail profile identifier is defined, and the profile semantics are verification task V-50 (note "ISO verification pending (V-50)"); examples updated, new example of mixed content with thumbnails.
    <tr><td>0.5<td>2026-12-25<td>Campaign 12: editor decisions implemented (instruction blocks A to E of the IOPv5 editor, recorded in the decision register): the DASH-IF On-Demand Profile identifier keeps its IOP v4.3 meaning, including the IOP v4.3 clause 3.2.4 presence rules unless a media-specific part specifies otherwise, with a new subclause listing them and the Part 8 exception for Adaptation Sets referenced by a Preselection (question Q1); a normative exception for Thumbnail Tile Adaptation Sets of Part 11 in content that signals the DASH-IF On-Demand Profile and in on-demand Periods of mixed content (FR-04); notes "ISO verification pending" on the profile inheritance and subset semantics for mixed on-demand content (recommendation 2.7, V-09) and on the ISO/IEC 23009-1 clause numbers of the profile (V-01); examples completed with the presence rules and a new example with thumbnails; the drafting clause "Open Issues and Work Items" removed, its question kept as verification task V-01. Campaign 12 review fixes: content that signals the DASH-IF On-Demand Profile meets IOP v4.3 clause 3.10.3 (new P3-R044); the list restates it, and IOP v4.3 applies where they differ, except for the recorded corrections (Table 6, V-06); the reading of the optional statuses of Part 8 for `@audioSamplingRate` and <b>AudioChannelConfiguration</b> is an open question with an editor's note, checked as a warning only; a Thumbnail Tile Adaptation Set excepted by FR-04 does not claim the on-demand profiles, the exception names the Extended ISO Base Media File Format On Demand profile, its own `@profiles` names the profile whose addressing it uses (new P3-R045, V-09), and its identifier in mixed content is stated; the example with thumbnails corrected.
    <tr><td>0.4 (campaign 11)<td>2026-12-25<td>Recommendations of the campaign 11 editor review package (`docs/editor-candidate/c11/EDITOR-REVIEW-PACKAGE.md`, category 2), to apply on the editor's acceptance; the revision number changes when the candidate goes to WG review: in mixed on-demand content, the `@profiles` that carries the structure identifier of an Adaptation Set also contains `http://dashif.org/guidelines/dash-if-mixed` (IOP v4.3 clause 2.4.2; OQ-05); the examples are updated and the open question is removed.
    <tr><td>0.4<td>2026-12-24<td>Corrections after an independent technical review (`docs/editor-candidate/review-fixes-p2-p3.md`): the DASH-IF On-Demand Profile identifier and the identifiers of mixed content are required in <code><b>MPD</b>@profiles</code> (IOP v4.3 2.4.2); each subsegment of the DASH-IF On-Demand Profile is one CMAF Fragment; the identifier lists of mixed content are examples and name `urn:mpeg:dash:profile:cmaf:2019`, and the DASH-IF On-Demand Profile checks apply to every indexed Period of mixed content; Period start consistency uses the derived start of the previous Period; conversion of live services with simple addressing and `$Time$`; UTCTiming kept with `@availabilityStartTime`.
    <tr><td>0.3<td>2026-12-24<td>Editor's candidate implementing IOPv5 editor direction F of 2026-12-24: the common MPD, Period timing, Segment information and client rules are references to Part 2 (static services, first and last Period timing, signalled gaps, segment time mapping); the duration of the last Period can be given by `MPD@mediaPresentationDuration`; the attributes of dynamic services are "should not" for all on-demand services and `MPD@availabilityStartTime` is permitted; the MPD information for live-profile Segment structures refers to Part 2; new clause on on-demand services converted from live services; the DASH-IF On-Demand Profile identifier is kept with the IOP v4.3 constraints (Extended On-Demand profile, `sidx` field values, subsegment alignment and SAP, MPD information table with `SegmentBase`); mixed on-demand content uses the identifier `http://dashif.org/guidelines/dash-if-mixed` with per-Adaptation-Set `@profiles` signalling; new informative clause on seeking and trick modes (trick modes in Part 11); DVB-DASH notes reduced to statements that need no verification.
    <tr><td>0.2<td>Reconciliation<td>Added static period coverage diagram and cross-reference to Part 2 necessary segment references; created images directory.
    <tr><td>0.1<td>Initial<td>Initial Bikeshed draft from DASH-IF IOP v4.3 on-demand services, aligned with Part 2.
</table>
