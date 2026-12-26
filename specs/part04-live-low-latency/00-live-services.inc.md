<!--
  Live Services — migrated from DASH-IF IOP v4.3 (clause 4, "Live Services")
  via the already-reconciled Part 4 draft clause 5, and aligned to the current
  MPEG-DASH baseline (ISO/IEC 23009-1).
  Provenance: dashif-iop-v4-3#91..#174 ; dashif-iop-v5-part4-draft-r1#30..#100 ;
  iso-iec-23009-1-2026 (UTCTiming, MPD@type, segment availability).
  Editorial: the outdated v4.3 "first/second edition" and "simple vs main live
  interoperability point" framing is intentionally replaced by generic
  references to MPEG-DASH (ISO/IEC 23009-1); normative keywords preserved.
  Fixed 2026-07-28: removed <img /> self-closing slashes, fixed duplicate dfn
  IDs, updated obsolete RFC7232 reference.
  Editor's candidate 0.5 (2026-12-24, editor directions C, D, E, G): restored
  the live-specific provisions of the DASH-IF Timing Model and of IOP v4.3
  clauses 4.3.6, 4.4.3.4-4.4.3.6, 4.7.2-4.7.3 and 4.8.2-4.8.6; general timing
  rules referenced in Part 2; live-to-VoD conversion from the DASH-IF feature
  "Conversion of Live Services to VoD" (live2vod). Resolution record:
  docs/editor-candidate/part04-resolution-log.md.
-->

# Live Services # {#live-services-clause}

## Introduction ## {#live-introduction}

Note: This clause is migrated from DASH-IF IOP v4.3 (Live Services) and aligned
to the current edition of MPEG-DASH [[!MPEGDASH]]. References to specific past
editions of ISO/IEC 23009-1 have been removed in favour of the current edition.
The general timing rules (MPD timeline, Period timing, addressing modes, clock
synchronization, gaps and Segment loss) are specified in
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html) [[DASHIF-IOP5-PART2]]; this clause contains the provisions that
are specific to dynamic Media Presentations. The sources of the provisions are
listed in [[#live-sources]].

MPEG-DASH [[!MPEGDASH]] provides several tools to support live services. This
clause provides requirements and recommendations for both content authoring and
client implementations. It clarifies and refines the interoperability details of
dynamic (live) service configurations and client behaviour, based on the features
of the current edition of ISO/IEC 23009-1.

Note: Earlier versions of this document distinguished a "simple live" and a
"main live" interoperability point tied to the 2012 and 2014 editions of
MPEG-DASH. That distinction is no longer maintained: the current edition of
ISO/IEC 23009-1 provides a unified set of live tools, and this clause is written
against that baseline. Low-latency operation is specified separately in
[[#low-latency]].

Note: DVB-DASH [[DVBDASH]] defines a Live profile that constrains a subset of
the live mechanisms described in this clause: it requires explicit or simple
SegmentTemplate addressing (excluding Period.SegmentList and multiplexed
Representations), a minimum Segment duration of 960 ms (except the final
Segment of a Period), and a bounded MPD size and structure (see Part 2, "MPD
Size and Structural Limits"). Alignment notes relevant to specific live
mechanisms are provided in the clauses below.

## Sources and Status of the Provisions ## {#live-sources}

*This subclause is informative.*

The provisions of this Part are taken from the following sources. Each
requirement of this Part is recorded with its source in the Part 4 requirement
inventory (`docs/reconciliation/part04/requirements.yaml`).

- DASH-IF IOP v4.3 [[DASHIF-IOP43]], clause 4 (Live Services), in particular
    clauses 4.3.6 (live edge), 4.4.3 (MPD updates and last Segment signalling),
    4.7 (time synchronization) and 4.8 (robust operation). These are agreed
    DASH-IF provisions; superseded framing (edition-specific interoperability
    points) is not carried forward.
- The live-specific provisions of the DASH-IF Timing Model [[DASHIF-TIMING]]
    (time shift buffer, presentation delay, MPD update constraints, adding and
    removing content, end of live content, MPD refreshes). The general
    provisions of the Timing Model are carried by Part 2. The Timing Model
    publication remains available unchanged; its deprecation is prepared but
    not performed by this Part.
- The DASH-IF feature "Conversion of Live Services to VoD" [[DASHIF-LIVE2VOD]]
    for the live-side procedure in [[#live-to-vod]]. The static MPD that results
    from the conversion is constrained by Part 2 and
    [Part 3](https://dashif.org/Guidelines/iop-v5/part03-on-demand.html) [[DASHIF-IOP5-PART3]].
- For [[#low-latency]], the DASH-IF Change Request "Low-latency Modes for DASH",
    revision r8 [[DASHIF-LL-R8]]. r8 is publicly available and marked "Agreed" on
    its cover page; the approving body (beyond the DASH-IF Live Task Force) and
    an IPR review are not recorded. Contradictions within r8 and between r8 and
    other sources are resolved in [[#ll-r8-reconciliation]]. Later draft
    revisions of that Change Request are not used as a source of requirements.

## Overview: Dynamic and Live Media Presentations ## {#live-overview}

A DASH Media Presentation with <code><b>MPD</b>@type</code> set to `dynamic` allows media to be
made available over time, and its availability <span class=modal-keyword>may</span> also be removed over time.
This has two major effects:

1. The content author can announce a DASH Media Presentation for which not all
    content is yet available, but only becomes available over time.
2. Clients follow a timed playout schedule as intended by the content author.

Dynamic services <span class=modal-keyword>may</span> be used for different types of service:

: <dfn export>Dynamic Distribution of Available Content</dfn>
:: Content that is made available as dynamic content but is entirely generated
    prior to distribution. The details of the Media Presentation — in particular
    the Segments (duration, URLs) — are known and can be announced in a single
    MPD without MPD updates.
: <dfn export>MPD-controlled Live Service</dfn>
:: A live service for which the client polls and reloads the MPD following
    <code><b>MPD</b>@minimumUpdatePeriod</code> to discover newly available Segments and Periods.
: <dfn export>MPD- and Segment-controlled Live Service</dfn>
:: A live service for which the client is additionally informed of MPD changes
    by inband information carried in the Segments (for example, MPD validity
    expiry events), reducing reliance on periodic MPD polling.

## Dynamic Segment Download ## {#live-segment-download}

### Background and Assumptions ### {#live-download-background}

The dynamic segment download function is a key component of live services and <span class=modal-keyword>may</span>
also be used for scheduling a playout. In this clause it is assumed, unless
stated otherwise, that the client has access to a single instance of an MPD and
that all information about the entire Media Presentation is contained in that
MPD; MPD updates are addressed in [[#live-mpd-updates]].

We refer to such a service as a *dynamic service*: its defining feature is that
Segments are made available over time following the schedule of the media
timeline. Dynamic services are documented primarily to explain the timing model
of Segment availability, which forms the basis for live services.

### Period Timing ### {#live-period-timing}

For a live service (dynamic presentation), the timing of the first and the last
Period follows [Part 2, First and last Period timing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#first-last-period-timing):
the first Period starts at or after the zero point of the MPD timeline, and a
last Period without <code><b>Period</b>@duration</code> has an unlimited duration that can
later be shortened by an MPD update.

Note: A Period with an unlimited duration can be converted to fixed duration by
an MPD update, so even a nominally unlimited duration is effectively constrained
by the MPD validity duration of the current MPD snapshot.

These constraints enable live services to start at any point on the MPD timeline
and support both fixed-duration and open-ended Periods for ongoing live content.

Periods
added by MPD updates follow the Period connectivity, Period continuity and
Period splitting rules of
[Part 2, Period connectivity](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-connectivity),
[Part 2, Period continuity](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-continuity) and
[Part 2, Period splitting](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-splitting); no additional signalling is
defined for live services.

### Live Edge ### {#live-edge}

Detecting the live edge and checking the consistency of an MPD with the Segments
offered by the service is supported by the following rules [[DASHIF-IOP43]]:

- If the MPD contains <code><b>MPD</b>@publishTime</code> with the value PUBT, all Segments that
    are available according to [[#live-segment-derivation]] with `NOW` set to
    PUBT <span class=modal-keyword>shall</span> be available when the MPD is published.
- If a Representation uses a <b>SegmentTimeline</b> whose last `S` element has a
    non-negative `@r`, the last Segment described by that <b>SegmentTimeline</b> <span class=modal-keyword>shall</span>
    have an adjusted Segment availability start time earlier than PUBT, and the sum of
    that adjusted Segment availability start time and the Segment duration <span class=modal-keyword>shall</span> be later
    than PUBT.

The second rule applies to the Period that contains PUBT; Periods that ended
before PUBT or start after it are not at the live edge. The adjusted Segment availability start time is the Segment availability start
time minus the effective `@availabilityTimeOffset` of the delivery path used
([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)).
Without an effective `@availabilityTimeOffset` the two times are equal and the
rule is that of IOP v4.3 [[DASHIF-IOP43]]; with chunked availability
([[#ll-chunked-as]]) the last Segment described is the one that is being
produced and can already be requested. If the Representation can be requested
through several delivery paths with different
[effective availability time offsets](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset),
the rule applies to the largest of them.

Note: ISO verification pending (V-55): the effective values used here add the `@availabilityTimeOffset` of the <b>BaseURL</b> elements used to the value of the segment information, as decided by the editor (ED-12 supplement D5); whether ISO/IEC 23009-1 computes them in the same way is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).

Note: ISO verification pending (V-56): which levels and mechanisms contribute to the effective availability time offset used here is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).

Note: ISO verification pending (V-57): the treatment of `INF` and of an explicit 0 in the effective availability time offset used here is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).

A client <span class=modal-keyword>should</span> avoid requesting Segments exactly at their computed Segment
availability start time, in particular if its synchronization with the server
clock is uncertain. If the client receives 404 responses for Segments it
computed as available, it <span class=modal-keyword>should</span> delay its requests slightly and apply
[[#live-robust-segment-unavailability]]. A service <span class=modal-keyword>may</span> announce Segment
availability start times with a small safety margin after the time at which the
Segments are actually published.

### Segment Availability Timing Model ### {#live-timing-model}

Segment availability is governed by the timing model of ISO/IEC 23009-1. For a
Media Presentation accessible at time `NOW` at its location:

- All Segments for all Representations in all Periods announced in an MPD <span class=modal-keyword>shall</span> be
    available no later than their announced Segment Availability Start Time
    (SAST) at their derived URLs.
- All such Segments <span class=modal-keyword>shall</span> remain available at least until their announced Segment
    Availability End Time (SAET) at their derived URLs. SAET is defined in
    [Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general).
- For all Media Segments, the Segment in a Period is available no later than its
    adjusted Segment availability start time `PSwc + (EPT − PTO)/TS + d − ATO`, where
    `PSwc` is the Period start in wall-clock time, `EPT` the earliest presentation
    time of the Segment and `PTO` the `@presentationTimeOffset`, both in the
    `@timescale` `TS`, `d` the Segment duration in seconds and `ATO` the effective
    `@availabilityTimeOffset` of the delivery path used
    ([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)).

Note: The derivation of SAST, SAET, and Segment URLs follows the addressing and
timing rules of ISO/IEC 23009-1 (<b>SegmentTemplate</b>, <b>SegmentTimeline</b>,
`@availabilityStartTime`, `@availabilityTimeOffset`, `@presentationTimeOffset`).

### Segment Information Derivation ### {#live-segment-derivation}

Based on an MPD available at time `NOW` on the server, a synchronized DASH client
derives the list of Segments for each Representation in each Period. The following
definitions, aligned with ISO/IEC 23009-1, apply:

: <dfn export>available Segment</dfn>
:: A Segment that is accessible at its assigned HTTP-URL: an HTTP GET to the URL
    returns the Segment with a 2xx status code.
: <dfn export>valid Segment URL</dfn>
:: An HTTP-URL that is promised to reference a Segment during its Segment
    availability period.
: <dfn export>NOW</dfn>
:: The wall-clock time on the content server. All wall-clock-related information
    in the MPD is expressed relative to `NOW`.

<b>MPD information.</b> For a dynamic service without MPD updates: <code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span>
be `dynamic`; <code><b>MPD</b>@mediaPresentationDuration</code> <span class=modal-keyword>shall</span> be present, or the
<code><b>Period</b>@duration</code> of the last Period <span class=modal-keyword>shall</span> be present; <code><b>MPD</b>@minimumUpdatePeriod</code>
<span class=modal-keyword>shall not</span> be present. <code><b>MPD</b>@timeShiftBufferDepth</code> and
<code><b>MPD</b>@suggestedPresentationDelay</code> <span class=modal-keyword>should</span> be provided.

<b>Period information.</b> Each Period *i* is assigned a Period start time in
wall-clock time (PSwc[i]) and a Period end time in wall-clock time (PEwc[i]),
determined per ISO/IEC 23009-1:

- If <code><b>Period</b>@start</code> is present, PSwc[i] is the sum of <code><b>MPD</b>@availabilityStartTime</code>
    (AST) and `@start`.
- Otherwise, if the previous Period has `@duration`, PSwc[i] is the previous
    Period start plus that duration (`@start`, if also present, takes precedence).
- The Period end time PEwc[i] is the start of the next Period (PSwc[i+1]). For
    the last Period it is the sum of AST and <code><b>MPD</b>@mediaPresentationDuration</code>,
    or the sum of PSwc[i] and <code><b>Period</b>@duration</code>; without either, the
    last Period has an unlimited duration
    ([Part 2, First and last Period timing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#first-last-period-timing)).
    An MPD update does not extend the duration of a Period
    ([[#live-mpd-update-constraints]], [[#live-mpd-add-content]]).
- For a last Period with an unlimited duration in an MPD with
    <code><b>MPD</b>@minimumUpdatePeriod</code>, the Segment list that a client derives
    from the MPD at time `NOW` ends at `NOW` plus <code><b>MPD</b>@minimumUpdatePeriod</code>,
    the end of the MPD validity duration ([[#live-mpd-snapshot-validity]]); IOP v4.3
    (clauses 4.4.2.2 and 4.4.3.1) uses this time as PEwc[i] [[DASHIF-IOP43]].
    Which of these Segments are available follows from [[#availability-window]].

<b>Representation information.</b> For a Period *i*, when <code><b>SegmentTemplate</b>.<b>SegmentTimeline</b></code>
is present (and <code><b>SegmentTemplate</b>@duration</code> is not), the <b>SegmentTimeline</b> contains
`S` elements with `@t` (start time), `@d` (duration), and `@r` (repeat count),
from which the number and timing of Segments — and hence SAST/SAET and URLs — are
derived using `@timescale` and the effective `@availabilityTimeOffset` of the delivery path used. The use
of a negative `@r` is constrained by
[Part 2, Explicit addressing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#explicit-addressing). A gap in the
<b>SegmentTimeline</b> signals that no media is present for the gap; signalled
gaps are permitted in live services as specified in
[Part 2, Gap handling](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-handling), and services that claim the gap-free
constraint set of
[Part 2, Gap-free constraint set](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-free-constraints)
do not use them.

<b>Media time information.</b> Each Media Segment *k* has an earliest presentation
time (EPT[k,r,i]) and an accurate duration, measured in media presentation time.
EPT <span class=modal-keyword>may</span> be estimated from the MPD, as `PTO + (SAST − d − PSwc)·TS` with the unadjusted Segment availability start time SAST and the announced Segment duration `d` in seconds, or determined accurately from the Segment itself.

### Service Offering Requirements and Guidelines ### {#live-so-requirements}

For dynamic service offerings, the MPD <span class=modal-keyword>shall</span> conform to DASH-IF IOP and <span class=modal-keyword>shall</span> at
least contain the mandatory information required by ISO/IEC 23009-1 for a dynamic
Media Presentation:

- <code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be set to `dynamic`.
- <code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>shall</span> be present and provides the wall-clock anchor
    for the Media Presentation timeline.
- The first Period <span class=modal-keyword>shall</span> have a <code><b>Period</b>@start</code> attribute [[DASHIF-IOP43]] (clause 4.3.2.1, Table 8; clause 4.4.2.1, Table 13).

    Note: ISO verification pending (V-23): whether ISO/IEC 23009-1 itself requires
    <code><b>Period</b>@start</code> on the first Period of a dynamic MPD, or permits its
    absence (an early available Period, clause to be verified), is not confirmed;
    interim treatment: the requirement applies as a DASH-IF requirement taken from IOP
    v4.3 (agreed) whatever the outcome, and it is recorded as an additional IOP
    constraint if ISO/IEC 23009-1 does not require it.
- <code><b>MPD</b>@publishTime</code> <span class=modal-keyword>shall</span> be present. It is updated whenever the MPD
    content changes, as required by
    [Part 2, MPD updates](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#mpd-updates), so that clients can
    detect a changed MPD.
- Where the presentation end time is not known in advance,
    <code><b>MPD</b>@minimumUpdatePeriod</code> <span class=modal-keyword>shall</span> be present; the content described by
    the MPD is then valid for the MPD validity duration
    ([[#live-mpd-snapshot-validity]]).

Content <span class=modal-keyword>may</span> be offered as a single Period or as multiple Periods (for example for
ad insertion opportunities, program changes, or operational purposes). Segment
information <span class=modal-keyword>may</span> be provided using <b>SegmentTemplate</b> with `@duration`, or using
<b>SegmentTemplate</b> with `SegmentTimeline`.

Note: A dynamic Media Presentation that is never updated and has no known end
(no <code><b>MPD</b>@minimumUpdatePeriod</code>, no <code><b>MPD</b>@mediaPresentationDuration</code> and no
`@duration` of the last Period) is permitted by the Timing Model
[[DASHIF-TIMING]] but is not supported by this Part: as in IOP v4.3 (clause
4.4.2.1, Table 13) [[DASHIF-IOP43]], a dynamic MPD without a known end has
<code><b>MPD</b>@minimumUpdatePeriod</code>, as required above for a dynamic service
offering of this Part. This is a constraint of this Part on its live service offerings,
not a prohibition in MPEG-DASH: content can use such a Media Presentation outside the claim
of this Part, and clients that implement only this Part need not support it. A first Period
without <code><b>Period</b>@start</code> is not used in a live service of this Part, because the first
Period has a <code><b>Period</b>@start</code> (the requirement above, with the note V-23); ISO/IEC
23009-1 is taken to call such a Period an early available Period (clause to be verified;
V-23), and clients differ in how they treat it.

### Availability Window ### {#availability-window}

The terms available and availability window, the computation of the availability
window and the client rules on acquiring Media Segments are specified in
[Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general).
The rule that `@availabilityTimeOffset` and `@availabilityTimeComplete` have the
same effective values for every Representation of an Adaptation Set, and are
preferably given on the Adaptation Set level or above, is also specified there.
This clause adds the live-specific provisions.

In a dynamic presentation, the time shift buffer depth in effect for a Representation (<code><b>MPD</b>@timeShiftBufferDepth</code>, or a `@timeShiftBufferDepth` of the segment information or of a <b>BaseURL</b> element that applies to the Representation) <span class=modal-keyword>shall</span> be the same for every Representation of an Adaptation Set, so that each Adaptation Set has one availability window.

<figure>
  <img src="Images/AvailabilityWindow.png">
  <figcaption>The availability window determines which Media Segments can be
  expected to be available, based on where their segment end point lies.</figcaption>
</figure>

Note: A DASH service will typically make Media Segments available some seconds
ahead of the current time, depending on its configuration and latency target.
Furthermore, some Periods <span class=modal-keyword>may</span> be entirely prepared in advance and available at all
times (e.g., ads inserted between truly live content).

In the live services of this Part, the availability window at wall-clock time `now`
extends from `now - MPD@timeShiftBufferDepth` (the start of the time shift buffer,
[[#time-shift-buffer]]) to `now + ATO`, where `ATO` is the
[effective availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)
of the Representations of the Adaptation Set for the delivery path used. Several
`@availabilityTimeOffset` values that apply through distinct levels or mechanisms are added
(IOPv5 editor decision ED-12 supplement D5); a value repeated on a lower level of the segment
information is counted once.

Note: If <code><b>MPD</b>@availabilityEndTime</code> is present, no Segment is available after
that time [[!MPEGDASH]]. `@timeShiftBufferDepth` can also be signalled on
<b>SegmentBase</b> and <b>SegmentTemplate</b> elements and on <b>BaseURL</b> elements in
recent editions of [[!MPEGDASH]] (the 5th and 6th edition schemas have these
attributes). The time shift buffer of this clause uses
<code><b>MPD</b>@timeShiftBufferDepth</code>; where an element-level value applies to a
Representation, the rule above requires it to be the same for every
Representation of the Adaptation Set.

Despite best efforts, DASH services occasionally fail to achieve the availability
windows advertised in the MPD. The client retry and fallback behaviour required by
[Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general) is
specified for live services in [[#live-robustness]].

### Time Shift Buffer ### {#time-shift-buffer}

The <dfn export id="dfn-time-shift-buffer">time shift buffer</dfn> is a time span on the MPD timeline that defines
the set of Media Segments that a client is allowed to present at the current moment
in time according to the wall clock (`now`).

This is the mechanism by which clients can introduce a <dfn export>time shift</dfn> (an
offset) between wall clock time and the MPD timeline when presenting dynamic
presentations. The time shift is zero when a client is presenting the Media Segment
at the end point of the time shift buffer.

The following additional factors further constrain the set of Media Segments that
can be presented at the current time:

1. [[#availability-window]] - not every Media Segment in the time shift buffer is
   guaranteed to be available.
2. [[#presentation-delay]] - the service <span class=modal-keyword>may</span> define a delay that forbids the use of
   a section of the time shift buffer.

The time shift buffer extends from `now - MPD@timeShiftBufferDepth` to `now`. In
the absence of <code><b>MPD</b>@timeShiftBufferDepth</code>, the start of the time shift buffer is
the effective availability start time.

<figure>
  <img src="Images/TimeShiftBuffer.png">
  <figcaption>Media Segments overlapping the time shift buffer may potentially be
  presented by a client if other constraints do not forbid it.</figcaption>
</figure>

Clients <span class=modal-keyword>may</span> present samples from Media Segments that overlap the time shift buffer,
assuming no other constraints forbid it. Clients <span class=modal-keyword>shall not</span> present samples from Media
Segments that are entirely outside the time shift buffer.

The start of the time shift buffer <span class=modal-keyword>may</span> be before the start of the first Period,
for example when the presentation has just started, or when the service uses an
effectively unlimited time shift buffer.

A dynamic presentation <span class=modal-keyword>shall</span> contain a Period that ends at or overlaps the end
point of the time shift buffer, except when reaching the end of live content.
At the end of live content ([[#live-mpd-end]]), the last Period <span class=modal-keyword>may</span> end before
the end of the time shift buffer.

Clients <span class=modal-keyword>shall not</span> allow seeking into regions of the time shift buffer that are not
covered by Periods.

Note: This applies both before and after the Periods described by the MPD.

Note: DVB-DASH [[DVBDASH]] requires DVB-DASH Live players to support a minimum
time shift buffer depth of 4 hours where offered by the service, and defines
its own recommended default `@timeShiftBufferDepth` values per service type.
Services intending to remain usable by DVB-DASH Live players should confirm
that `@timeShiftBufferDepth` is set consistently with the DVB-DASH Content
Provider Guidelines rather than relying on IOP v5 defaults alone.

### Presentation Delay ### {#presentation-delay}

There is a natural conflict between the availability window and the time shift
buffer. It is legal for a client to present Media Segments as soon as they overlap
the time shift buffer, yet such Media Segments might not yet be available.

The mechanism that allows DASH clients to resolve this conflict is the
<dfn export id="dfn-presentation-delay">presentation delay</dfn>, which decreases the time shift buffer by moving its
end point into the past, creating an <dfn export>effective time shift buffer</dfn> with a
reduced duration.

Clients <span class=modal-keyword>shall</span> calculate a suitable presentation delay to ensure that the Media
Segments it schedules for playback are available and that there is sufficient time
to download them once they become available.

Note: Calculating an optimal presentation delay requires knowledge of Segment
durations, availability timing, network conditions, and buffer requirements.

The information required to calculate an optimal presentation delay might not always
be available to DASH clients. Services <span class=modal-keyword>may</span> define the
<code><b>MPD</b>@suggestedPresentationDelay</code> attribute to provide a suggested presentation
delay. Clients <span class=modal-keyword>should</span> use <code><b>MPD</b>@suggestedPresentationDelay</code> when provided by the MPD, except as specified below for low-latency operation.
When <code><b>MPD</b>@suggestedPresentationDelay</code> is used, the client ignores any presentation
delay that it calculated itself.

A client that plays a [=Low-Latency Service Offering=] in low-latency mode at the live edge, with a <b>ServiceDescription</b> that applies and contains `Latency@target`, <span class=modal-keyword>should</span> use `Latency@target` as the target of its latency control as specified in [[#ll-client]], and <span class=modal-keyword>should not</span> use <code><b>MPD</b>@suggestedPresentationDelay</code> for that purpose. In all other cases, for example after a seek away from the live edge or when the client does not play in low-latency mode, the rules on <code><b>MPD</b>@suggestedPresentationDelay</code> above apply [[DVBDASH]] (clauses 10.9.2 and 10.20.1).

Note: In low-latency operation at the live edge, `Latency@target` is the target of
the latency control and not necessarily the initial playback position: the client can
join at a position that its joining algorithm selects, for example the start of a
Segment or a Resynchronization Point ([[#ll-client]]), and then converge to the target
latency ([[#ll-latency-control]]). In regular live operation, the presentation delay
determines the playback position relative to the live edge from the start of playback.

Note: A service that signals both values can make the two modes consistent by setting <code><b>MPD</b>@suggestedPresentationDelay</code> to a value that results in approximately the presentation latency given by `Latency@target`.

The effective time shift buffer is the time span from the start of the time
shift buffer to `now - PresentationDelay`. Services <span class=modal-keyword>shall not</span> define a value for
<code><b>MPD</b>@suggestedPresentationDelay</code> that results in an effective time shift buffer of
negative or zero duration. Clients <span class=modal-keyword>shall</span> constrain seeking to the effective time
shift buffer. Clients <span class=modal-keyword>shall not</span> attempt to present Media Segments that are entirely
outside the effective time shift buffer.

Advisement: <code><b>MPD</b>@minBufferTime</code> does not control the presentation delay. It
describes the permitted jitter of the content encoding [[!MPEGDASH]] and is not
a substitute for <code><b>MPD</b>@suggestedPresentationDelay</code>.

<figure>
  <img src="Images/WindowInteractions.png">
  <figcaption>The interaction between availability window, time shift buffer, and
  presentation delay determines which Media Segments can be presented at any given
  time.</figcaption>
</figure>

## Live Service Offering including MPD Updates ## {#live-mpd-updates}

Note: MPD updates by MPD Patch documents [[MPEGDASH]] are not covered by this
edition. None of the sources of this Part ([[#live-sources]]) specifies their use,
and no interoperability evidence was available; services that use MPD Patch also
provide the complete MPD as specified in this clause
([Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#mpd-patch)).

### Preliminaries ### {#live-updates-preliminaries}

To offer a live service with an unknown presentation end time using a single
evolving MPD, the service provider publishes an initial MPD prior to the
presentation start so that clients <span class=modal-keyword>may</span> access it in advance. The MPD is assigned
a publish time, and clients reload the MPD over time to discover newly available
Segments and Periods.

### Service Offering Requirements and Guidelines ### {#live-updates-requirements}

For a live service offering that relies on MPD updates:

- The same general dynamic service requirements in [[#live-so-requirements]]
    apply at any time `NOW` that the MPD is present on the server.
- An MPD update that ends the Media Presentation ([[#live-mpd-end]]) <span class=modal-keyword>shall</span> be
    published no later than the end of the Media Presentation minus the
    <code><b>MPD</b>@minimumUpdatePeriod</code> of the previous MPD [[DASHIF-IOP43]].
- An MPD update that adds a Period <span class=modal-keyword>shall</span> be published no later than the
    start of the new Period minus the <code><b>MPD</b>@minimumUpdatePeriod</code> of the
    previous MPD [[DASHIF-IOP43]].
- On each change, the service writes a new MPD with an updated
    <code><b>MPD</b>@publishTime</code>, as required by
    [Part 2, MPD updates](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#mpd-updates); clients detect the change by comparing
    publish times.
- <code><b>MPD</b>@minimumUpdatePeriod</code> <span class=modal-keyword>may</span> be set to `0` when the timeline is not
    predictable; the MPD then has no validity after it is retrieved
    ([[#live-mpd-snapshot-validity]]).
- The service <span class=modal-keyword>should</span> perform changes well in advance of the time at which clients
    process the changed information.

Note: The two publication deadlines follow from [[#live-mpd-remove-content]]
with a `PublishingDelay` of zero: a client that downloaded the previous MPD just
before the update can derive Segment references up to the end of its MPD
validity duration. A service with a publishing delay publishes the update
earlier by that delay. <code><b>MPD</b>@minimumUpdatePeriod</code> is typically chosen
according to the rate at which the timeline is extended and to the lead time
with which the service can announce changes.

Note: MPD updates are the baseline mechanism for live. Additional, lower-latency
signalling of MPD changes is provided by the segment-based mechanism in
[[#live-segment-based]].

### MPD Snapshot Validity ### {#live-mpd-snapshot-validity}

The MPD of a dynamic presentation remains valid not only at its moment of initial
publishing but through the entire <dfn export>MPD validity duration</dfn>, which is a
time span of duration <code><b>MPD</b>@minimumUpdatePeriod</code> starting from the moment the MPD
download is started by a client [[!MPEGDASH]].

Clients <span class=modal-keyword>shall</span> process state changes that occur during the MPD validity duration.
For example, new Media Segments will become available over time if they are
referenced by the MPD and old ones become unavailable, even without downloading a
new snapshot of the MPD.

The presence or absence of <code><b>MPD</b>@minimumUpdatePeriod</code> <span class=modal-keyword>shall</span> be used by DASH services
to signal whether and when the MPD might be updated:

- A nonzero value for <code><b>MPD</b>@minimumUpdatePeriod</code> defines the MPD validity duration
    of the present snapshot of the MPD, starting from the moment its download was
    initiated. This allows the service to provide regular updates to the MPD while
    limiting the refresh interval to avoid overload.
- The value 0 for <code><b>MPD</b>@minimumUpdatePeriod</code> indicates that the MPD has no
    validity after the moment it is retrieved. In such a situation, the client
    <span class=modal-keyword>shall</span> acquire a new MPD whenever it wants to make new Media Segments available.
- Absence of the <code><b>MPD</b>@minimumUpdatePeriod</code> attribute indicates an infinite
    validity (the MPD will never be updated).

In addition to <code><b>MPD</b>@minimumUpdatePeriod</code>, a service <span class=modal-keyword>may</span> signal the MPD validity
by inband MPD validity expiration events ([[#live-segment-based]]). A client that
processes these events for the MPD validity ignores
<code><b>MPD</b>@minimumUpdatePeriod</code> for this purpose. Services <span class=modal-keyword>shall not</span> require clients to
support inband events; they are an optimization that reduces MPD requests.

### Constraints on MPD Updates ### {#live-mpd-update-constraints}

An MPD update replaces the MPD snapshot that clients have processed. To prevent
changes of information already processed by clients, the following constraints
apply to every MPD update of a dynamic Media Presentation [[DASHIF-TIMING]]
[[DASHIF-IOP43]]:

- <code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>shall not</span> change. Leap-second adjustments are made
    through the <b>LeapSecondInformation</b> element ([[#live-sync-service]]).
- <code><b>MPD</b>@id</code>, if present, <span class=modal-keyword>shall not</span> change [[DASHIF-IOP43]].
- <code><b>Period</b>@id</code> and <code><b>Period</b>@start</code> of an existing Period <span class=modal-keyword>shall not</span> change.
- <code><b>Period</b>@duration</code> of an existing Period <span class=modal-keyword>shall not</span> change, except as permitted
    by [[#live-mpd-remove-content]] and [[#live-mpd-end]].
- <code><b>AdaptationSet</b>@id</code> <span class=modal-keyword>shall</span> be present on every <b>AdaptationSet</b> element.
- The set of `@id` values of the Adaptation Sets of an existing Period, and the
    set of `@id` values of the Representations of an existing Adaptation Set,
    <span class=modal-keyword>shall not</span> change; the relative order of these elements <span class=modal-keyword>shall not</span> change.
- A Representation of an existing Period <span class=modal-keyword>shall</span> keep functionally equivalent
    attributes and elements and functionally identical Segments with the same
    indices as the Representation with the same `@id` in the previous MPD
    (IOP v4.3 clause 4.4.3.3, which restates ISO/IEC 23009-1 [[DASHIF-IOP43]]),
    except for the addition of an <b>InbandEventStream</b> element permitted below.
- An MPD update <span class=modal-keyword>may</span> add an <b>InbandEventStream</b> element to an Adaptation Set or a Representation of an existing Period, to request that clients start processing the corresponding inband `emsg` boxes, as permitted by [Part 10, MPD update constraints](https://dashif.org/Guidelines/iop-v5/part10-events.html#inband-mpd-update).
    The Segments, which carry the `emsg` boxes, do not change.

    Note: ISO verification pending (V-21): whether the MPD update constraints of
    ISO/IEC 23009-1 (clause to be verified) permit the addition of an
    <b>InbandEventStream</b> element to an existing Period is not confirmed; interim
    treatment: this Part follows the published Part 10, the addition is not a violation
    of the preceding constraint, and any other change of the attributes and elements of
    an existing Representation remains excluded.
- Changes of the Segment references of an existing Period, including changes of
    the <b>SegmentTimeline</b>, <span class=modal-keyword>shall</span> follow
    [Part 2, Explicit addressing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#explicit-addressing) and
    [[#live-mpd-add-content]] and [[#live-mpd-remove-content]]. The removal or
    shortening of `S` elements at the end of the MPD timeline that
    [[#live-mpd-remove-content]] permits is one of the changes that Part 2
    permits for explicit addressing.

Note: Restarting a live presentation by publishing, at the same MPD URL, an MPD
with a new <code><b>MPD</b>@availabilityStartTime</code> is an MPD update that the first
constraint above does not permit; [[#live-robust-encoder-failure]] and
[[#live-robust-redundancy]] give the means to use instead
([Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#restart)).

Clients <span class=modal-keyword>shall</span> use `@id` to track the identity of Periods, Adaptation Sets and
Representations across MPD updates, instead of relying on the order of XML
elements.

Note: DVB-DASH [[DVBDASH]] lists the MPD changes permitted for DVB-DASH
services; the constraints above are within that list.

### Adding Content to the MPD ### {#live-mpd-add-content}

[[!MPEGDASH]] allows the following mechanisms for adding content to a dynamic
presentation:

- Additional Segment references <span class=modal-keyword>may</span> be added to the last Period.
- Additional Periods <span class=modal-keyword>may</span> be added to the end of the MPD.

Segment references <span class=modal-keyword>shall not</span> be added to any Period other than the last Period.

<figure>
  <img src="Images/MpdUpdate-AddContent.png">
  <figcaption>MPD updates can add both Segment references and Periods (additions
  highlighted in blue).</figcaption>
</figure>

A live service will typically use a Period with an unlimited duration to
continuously add new Segment references. Adding Segment references does not
change the duration of the last Period. An MPD update <span class=modal-keyword>may</span> add Segment references
to the last Period and add Periods at the same time. An MPD update that adds content <span class=modal-keyword>may</span> be
combined with an MPD update that removes content.

With simple addressing (<code><b>SegmentTemplate</b>@duration</code>) or explicit addressing with
a negative `@r`, a Period can describe a sequence of Segment references that
extends to the end of the Period. Such a self-extending sequence is equivalent
to an explicitly defined sequence that extends to the end of the Period; clients
<span class=modal-keyword>may</span> derive new Segment references from it between MPD updates.

### Removing Content from the MPD ### {#live-mpd-remove-content}

[[!MPEGDASH]] allows the following mechanisms for removing content from a dynamic
presentation:

- The last Period <span class=modal-keyword>may</span> change from unlimited duration to fixed duration.
- The duration of the last Period <span class=modal-keyword>may</span> be shortened.
- One or more Periods <span class=modal-keyword>may</span> be removed entirely from the end of the MPD timeline.
- Expired Periods and Segment references that no longer overlap the time shift
    buffer <span class=modal-keyword>may</span> be removed from the start of the MPD timeline.

Several of these mechanisms <span class=modal-keyword>may</span> be combined in one MPD update.

Removal of content is only allowed if the content to be removed is expired or not
yet available to clients and guaranteed not to become available within the MPD
validity duration of any MPD snapshot potentially downloaded by clients.

To determine the content that may be removed, calculate `EarliestRemovalPoint` as
follows for each Adaptation Set:

1. Let `PublishingDelay` be the end-to-end delay for MPD update publishing (the
    time between the MPD generator creating a new version and it becoming published
    to all clients on the CDN edge).
2. Let `AvailabilityWindowEnd` be the end point of the availability window.
3. Let `EarliestRemovalPoint` be `AvailabilityWindowEnd + MPD@minimumUpdatePeriod + PublishingDelay`.

An MPD update removing content from the end of the MPD timeline <span class=modal-keyword>shall not</span> remove any Segment references to Media
Segments with a segment start point before or at `EarliestRemovalPoint`.
The removal of expired content from the start of the MPD timeline is specified
at the end of this clause.

<figure>
  <img src="Images/MpdUpdate-RemoveContent.png">
  <figcaption>MPD updates can remove both Segment references and Periods (removals
  highlighted in red).</figcaption>
</figure>

Services cannot be assumed to determine `EarliestRemovalPoint` perfectly. Clients
<span class=modal-keyword>shall not</span> fail catastrophically if an MPD update removes media that the client has already buffered; the
client <span class=modal-keyword>may</span> show an unexpected time shift or a visible transition at the point of
removal or when it processes the MPD update.

Content also expires with the passage of time, and expired content is removed
from the start of the MPD timeline as follows [[DASHIF-TIMING]].

Explicitly defined Segment references (`S` elements) <span class=modal-keyword>shall</span> be removed when they
have expired (i.e. the segment end point has fallen out of the time shift buffer).
An `S` element with a non-zero `@r` <span class=modal-keyword>shall not</span> be removed before all Segments it
describes have expired.
Periods with their end points before the time shift buffer <span class=modal-keyword>shall</span> be removed.

### End of Live Content ### {#live-mpd-end}

Live services can reach a point where no more content will be produced. When an
MPD is updated to a state that describes the final content of a live service, the
service <span class=modal-keyword>shall</span>:

- Define the end of the Media Presentation, by a <code><b>Period</b>@duration</code> of the last
    Period or by <code><b>MPD</b>@mediaPresentationDuration</code>.
- Remove the <code><b>MPD</b>@minimumUpdatePeriod</code> attribute.
- Cease performing MPD updates, except for a change to `static` as specified in
    [[#live-to-vod]].

This signals to clients that no more content will be added to the MPD.

Upon detecting the removal of <code><b>MPD</b>@minimumUpdatePeriod</code>, clients <span class=modal-keyword>should</span> present a
user experience suitable for end of live content.

Note: A common mistake is to treat the eventual cessation of new content as a
transient or fatal error, resulting in potentially infinite loading even before
the final Media Segment is presented to the user.

If the ending live service is to be converted to a static presentation for
on-demand viewing, the service <span class=modal-keyword>may</span> change <code><b>MPD</b>@type</code> to `static` when
<code><b>MPD</b>@minimumUpdatePeriod</code> is removed or do so at a later time. Clients <span class=modal-keyword>shall not</span>
lose track of the playback position if a dynamic presentation becomes a static
presentation. This applies even if the static presentation extends beyond the
time shift buffer of the dynamic presentation. The conditions for the change and
the resulting static MPD are specified in [[#live-to-vod]].

The MPD of a dynamic presentation in which all content has expired, and which is
not converted to a static presentation, <span class=modal-keyword>should</span> be removed, so that requests for the
MPD result in a 404 (Not Found) response.

### Signalling the Last Segment ### {#live-mpd-last-segment}

The service <span class=modal-keyword>should</span> signal the end of a Representation, and in particular the last
Segment that is actually offered, by an MPD update according to
[[#live-mpd-end]]. When the last Segment offered is earlier than the last Segment
described by the MPD, for example because the encoder stopped, the service
<span class=modal-keyword>should</span> signal this by one of the following means [[DASHIF-IOP43]]:

- An MPD update that sets the end of the Media Presentation, or that uses a
    <b>SegmentTimeline</b> in which the `@r` of the last `S` element is zero or
    positive.
- The `lmsg` brand in the last Segment. If `lmsg` is used for a Representation,
    the `@segmentProfiles` attribute of that Representation <span class=modal-keyword>should</span> include the
    `lmsg` brand. If `@segmentProfiles` of a Representation includes the `lmsg`
    brand, the last Segment of the Representation in a Period <span class=modal-keyword>shall</span> carry the
    `lmsg` brand.
- A <b>SupplementalProperty</b> descriptor with `@schemeIdUri` set to
    `http://dashif.org/guidelines/last-segment-number` and `@value` set to the
    number of the last Segment, in the Adaptation Set or Representation.

A client that receives a 404 response for a Segment after the signalled or
expected end of a Representation <span class=modal-keyword>shall</span> refresh the MPD before it treats the
response as an error. A client <span class=modal-keyword>should</span> check Segments for the `lmsg` brand when
`@segmentProfiles` includes it, and does not request Segments later than one
that carries the brand.

### MPD Refreshes ### {#live-mpd-refreshes}

To stay informed of MPD updates, clients need to perform <dfn export>MPD refreshes</dfn>
at appropriate moments to download updated MPD snapshots.

Clients presenting dynamic presentations <span class=modal-keyword>shall</span> execute the following MPD refresh
logic:

1. When an MPD snapshot is downloaded, it is valid for the MPD validity duration
    as measured from the moment the download is initiated.
2. A client can expect to be able to successfully download any Media Segments that
    the MPD defines as available at any point during the MPD validity duration.
3. The client <span class=modal-keyword>may</span> refresh the MPD at any point to obtain more Segment references
    or extend the MPD validity duration.

Note: There is no requirement that clients poll for updates at
<code><b>MPD</b>@minimumUpdatePeriod</code> interval. They can do so as often or as rarely as they
wish — this attribute simply defines the MPD validity duration.

Clients using HTTP to perform MPD refreshes <span class=modal-keyword>should</span> use conditional GET requests
as specified in [[!RFC9110]] to avoid unnecessary data transfers when the
contents of the MPD do not change between refreshes.

## MPD- and Segment-based Live Service Offering ## {#live-segment-based}

### Preliminaries ### {#live-segment-based-preliminaries}

In addition to periodic MPD polling, ISO/IEC 23009-1 allows the client to be
informed of MPD changes by inband information carried in the Segments. This
reduces the need for frequent MPD requests and allows the timeline to be extended
and terminated with lower signalling latency.

### Service Offering Requirements and Guidelines ### {#live-segment-based-requirements}

For a service offering that relies on segment-based MPD update signalling:

- The service <span class=modal-keyword>shall</span> carry inband events indicating MPD validity expiry (the
    `urn:mpeg:dash:event:2012` scheme, or the applicable scheme of the current
    edition) so that clients learn when the current MPD is no longer valid.
- The <b>InbandEventStream</b> element <span class=modal-keyword>shall</span> be signalled for the Adaptation Sets or
    Representations that carry these events.
- When segment-based updates are used, the client <span class=modal-keyword>may</span> extend the timeline based
    on Segment information without reloading the MPD until an MPD validity expiry
    event indicates that a new MPD is required.

Note: DVB-DASH [[DVBDASH]] mandates support for the `urn:mpeg:dash:event:2012`
MPD validity expiry event and requires that DVB-DASH Live players react to it
by fetching an updated MPD. DVB-DASH also restricts the set of changes a
segment-based or MPD-based update may make (see Part 2, "MPD Updates" for the
enumerated list); services should confirm their update pattern falls within
that list when DVB-DASH compatibility is required.

## Availability Time Synchronization between Client and Server ## {#live-time-sync}

### Background ### {#live-sync-background}

According to ISO/IEC 23009-1, in order to correctly access MPDs and Segments that
become available over time, DASH servers and clients <span class=modal-keyword>should</span> synchronize their
clocks to a globally accurate time standard. Segment availability times are
announced in wall-clock time in the MPD, and the client needs access to the same
time base as the MPD generation in order to request Segments at the right time.

### Service Provider Requirements and Guidelines ### {#live-sync-service}

If the Media Presentation is dynamic, or if <code><b>MPD</b>@availabilityStartTime</code> is
present, the service <span class=modal-keyword>shall</span> provide a Media Presentation as follows:

- The Segment availability times announced in the MPD <span class=modal-keyword>should</span> be generated from a
    device synchronized to a globally accurate timing source, preferably using
    NTP.
- The MPD of a dynamic presentation <span class=modal-keyword>shall</span> contain at least one <b>UTCTiming</b> element with `@schemeIdUri` set
    to one of the schemes permitted by
    [Part 2, Clock synchronization](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#clock-sync), which also specifies the
    client behaviour when none of the signalled methods can be used. This
    restates the Part 2 requirement. A static MPD with
    <code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>should</span> contain at least one such
    <b>UTCTiming</b> element [[DASHIF-IOP43]].
- The time servers referenced by the <b>UTCTiming</b> elements <span class=modal-keyword>shall</span> be accessible to
    the clients and <span class=modal-keyword>shall</span> provide the time of the source used to generate the
    Segment availability times [[DASHIF-IOP43]].

Note: The `urn:mpeg:dash:utc:http-head:2014` scheme depends on the `Date` header
of the response, which caches can change, and `urn:mpeg:dash:utc:direct:2014`
carries the time in the MPD itself and is therefore only accurate if the MPD is
not cached. Schemes for low-latency services are constrained in
[[#ll-so-requirements]].

The timing of the MPD (<code><b>MPD</b>@availabilityStartTime</code> and the times derived from
it) is expressed in UTC and does not include leap seconds; the media timeline
continues without interruption when a leap second occurs. The MPD of a dynamic presentation <span class=modal-keyword>shall</span> contain a <b>LeapSecondInformation</b> element unless the service does not intend the presentation to remain accessible across the end of June or the end of December, the times at which leap seconds can occur.
Clients <span class=modal-keyword>shall</span> process <b>LeapSecondInformation</b> and apply the offset it signals when they compute Segment availability times [[DASHIF-TIMING]]. <b>LeapSecondInformation</b> is further constrained for low-latency services in
[[#ll-so-requirements]].

Note: DVB-DASH requires support for `http-xsdate` and `http-head`.

### Client Requirements and Guidelines ### {#live-sync-client}

If the Media Presentation is dynamic, or if <code><b>MPD</b>@availabilityStartTime</code> is
present, the client <span class=modal-keyword>should</span> do the following:

- If none of the <b>UTCTiming</b> methods of the MPD can be used, the client <span class=modal-keyword>should</span> report
    this to the application and use another time source, such as its system
    clock, only when the application instructs it to do so, as specified in
    [Part 2, Clock synchronization](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#clock-sync). The anticipated inaccuracy of the
    timing source <span class=modal-keyword>should</span> be taken into account when requesting Segments close to
    their availability-time boundaries.
- The client synchronizes its clock with one of the announced <b>UTCTiming</b>
    methods, as required by
    [Part 2, Clock synchronization](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#clock-sync) for dynamic presentations; for a
    static presentation with <code><b>MPD</b>@availabilityStartTime</code>, it <span class=modal-keyword>should</span> do so. The client
    <span class=modal-keyword>shall not</span> request Segments prior to their Segment Availability Start Time with
    reference to the chosen <b>UTCTiming</b> method.
- The client <span class=modal-keyword>shall</span> take time zones into account; all times of the MPD and of the
    time servers are expressed in UTC.
- The client <span class=modal-keyword>should not</span> query the time servers more often than needed to keep its
    clock within the accuracy it requires, and <span class=modal-keyword>may</span> choose the accuracy depending
    on the latency it targets.
- If the client observes Segment request failures that indicate a clock
    error, it <span class=modal-keyword>should</span> re-synchronize its clock as specified in
    [[#live-robust-segment-unavailability]].

Note: DASH-IF IOP v4.3 [[DASHIF-IOP43]], clause 4.7.3, is the source of the
client rules above.

## Client Operation, Requirements and Guidelines ## {#live-client}

### General ### {#live-client-general}

A DASH client offering a live service consumes the MPD and, using a clock
synchronized per [[#live-time-sync]], derives the available Segments per
[[#live-segment-derivation]]. The client schedules requests so that a Segment is
requested no earlier than its Segment Availability Start Time and no later than
its Segment Availability End Time, and manages a buffer to absorb throughput
variation while maintaining the presentation schedule.

### Joining, Initial Buffering and Playout ### {#live-client-joining}

When joining a live service, the client <span class=modal-keyword>should</span>:

- Determine the live edge from the MPD timeline and the synchronized wall-clock
    time, taking <code><b>MPD</b>@suggestedPresentationDelay</code> into account where present to
    select the initial presentation time.
- Begin playout at a presentation time that leaves sufficient buffer within the
    time-shift buffer (<code><b>MPD</b>@timeShiftBufferDepth</code>) to avoid rebuffering, while
    honouring any latency target of the service.
- Prefer to start at a random access point rather than presenting stale media,
    to keep the join latency consistent.
- Not request Segments prior to their Segment Availability Start Time with
    reference to the chosen <b>UTCTiming</b> method (see [[#live-sync-client]]).

Note: Detailed low-latency joining, buffer management, and resynchronisation are
specified in [[#low-latency]].

## Robust Operation ## {#live-robustness}

### General ### {#live-robust-general}

Live services are exposed to failures of the encoder, the packager, the origin
and the network. This clause collects the means to operate a live service
robustly [[DASHIF-IOP43]]. The general handling of HTTP responses, redirections
and Segment loss that applies to all services is specified in
[Part 2, Segment loss handling](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-loss-handling); the provisions
below are specific to dynamic Media Presentations.

Services <span class=modal-keyword>shall</span> follow [[#live-robust-segment-unavailability]] to
[[#live-robust-redundancy]], and clients <span class=modal-keyword>shall</span> implement means to handle
service offerings that use them.

### HTTP Errors in Live Services ### {#live-robust-http}

The client of a live service reacts to HTTP errors as follows:

- If the client receives a 4xx response for an Initialization Segment or a
    Media Segment, the resource can be not yet available or no longer
    available. The client <span class=modal-keyword>should</span> first check that its clock is synchronized
    ([[#live-sync-client]]); if the clock is believed accurate, or if the error
    recurs after a correction, the client <span class=modal-keyword>should</span> refresh the MPD.
- If the client receives a 5xx response, the client <span class=modal-keyword>should</span> refresh the MPD.
- In both cases, if several <b>BaseURL</b> elements are available, the client <span class=modal-keyword>may</span>
    request the same content from an alternative location.
- If the client receives repeated errors for requests of the MPD, it <span class=modal-keyword>may</span>
    terminate the service.

### Segment Unavailability ### {#live-robust-segment-unavailability}

A service <span class=modal-keyword>should</span> signal that a Segment is unavailable by a 404 (Not Found)
response. The `Date` header of the response <span class=modal-keyword>should</span> be generated from the
clock that generates the Segment availability times, so that a client whose
clock agrees with that header can conclude that the Segment is lost rather than
requested too early.

### Encoder and Segmenter Failure ### {#live-robust-encoder-failure}

When the input or the encoder of one or more Representations fails, the service
<span class=modal-keyword>should</span> apply one of the following means, in the order of preference given
[[DASHIF-IOP43]]:

1. Offer replacement content (for example a slate) that conforms to the
    Adaptation Set, if needed in a new Period.
2. Extend the <b>SegmentTimeline</b> with the Segments that the encoder still
    produces, and add a new Period when the encoder recovers, following
    [Part 2, Period connectivity](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-connectivity).
3. Signal a gap in the <b>SegmentTimeline</b> or an early terminated Period
    (a Period with `@start` and `@duration` for which the media ends before the
    next Period starts), while the MPD timeline continues. This is permitted by
    [Part 2, Signalled gaps](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#signalled-gaps) but not by the
    [Part 2, Gap-free constraint set](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-free-constraints).

A client that encounters missing media in a live service advances its
presentation according to the MPD timeline as specified in
[Part 2, Client behaviour for gaps and missing media](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-client-behaviour).

To avoid the effects of encoder clock drift, the segmenter <span class=modal-keyword>should not</span> be
synchronized to the encoder clock; Periods added because of drift <span class=modal-keyword>should</span> be
Period-continuous where possible, and the Segments <span class=modal-keyword>should</span> carry
ProducerReferenceTime information ([[#ll-prft]]) so that clients can observe
the drift.

### Redundant Encoders and Origins ### {#live-robust-redundancy}

To support switching between redundant encoders or origins, the service <span class=modal-keyword>should</span>
use the following means, in the order of preference given:

1. Offer the redundant instances to the client, for example by several
    <b>BaseURL</b> elements, so that the client can select an available one.
2. Insert a new Period at the time of the switch, Period-connected or
    Period-continuous ([[#live-period-timing]]) where the redundant instances
    produce aligned media.
3. Publish a new MPD that keeps only the timing continuity of the previous one.
    This is the least preferred means because clients can lose their position.

Note: IOP v4.3 clauses 4.8.7 and 4.8.8 only required the means of its clauses
4.8.2 to 4.8.6; they are replaced by the requirement in [[#live-robust-general]].

## Provisioning of Live Content in On-Demand Mode ## {#live-to-vod}

A completed live service <span class=modal-keyword>may</span> be offered subsequently as an on-demand service. In
this case the Media Presentation is converted to <code><b>MPD</b>@type</code> set to `static`, the
timeline is finalised, and <code><b>MPD</b>@minimumUpdatePeriod</code> and live-only signalling
(such as <code><b>MPD</b>@timeShiftBufferDepth</code> and MPD validity expiration events) are
removed or adjusted per ISO/IEC 23009-1. A <b>UTCTiming</b> element is kept if
<code><b>MPD</b>@availabilityStartTime</code> is kept ([[#live-sync-service]]).

This clause specifies the live-side procedure of the conversion. It is based on
the DASH-IF feature "Conversion of Live Services to VoD" [[DASHIF-LIVE2VOD]].
The resulting static MPD <span class=modal-keyword>shall</span> conform to
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html) and to the on-demand constraints of
[Part 3](https://dashif.org/Guidelines/iop-v5/part03-on-demand.html).

### Scenarios ### {#live-to-vod-scenarios}

*This subclause is informative.*

The conversion reuses the Segments of the live service, and in most cases its
MPD with modifications, so that cached Segments remain usable. Problems of the
live distribution can be corrected (for example by accurate Segment durations
or by signalling unavailable Segments), and the content can be augmented, for
example with ads. The on-demand content is a time window of the live
presentation: it starts at the media presentation time <em>T<sub>0</sub></em>
in the live Period <em>P<sub>0</sub></em>, and ends at the media presentation
time <em>T<sub>1</sub></em> in the live Period <em>P<sub>1</sub></em>, which is
<em>P<sub>0</sub></em> or a later Period. Three scenarios are distinguished:

- A scheduled and bounded live service, such as a sports event, is offered on
    demand after it ends ([[#live-to-vod-scheduled]]).
- A time window is extracted from a continuous (for example 24/7) live service.
- A live service is transitioned to on demand at the same MPD URL
    ([[#live-to-vod-transition]]).

### Content Offering ### {#live-to-vod-offering}

When a live service is offered on demand, the following applies:

- The Segments of the live service <span class=modal-keyword>should</span> be reused, at the same URLs, for
    the on-demand service.
- The on-demand MPD is derived from the live MPD: <code><b>MPD</b>@type</code> is `static`;
    <code><b>MPD</b>@availabilityStartTime</code> <span class=modal-keyword>may</span> be removed, kept, or set to a later
    time (for example the latest Segment availability time of the live
    service); <code><b>MPD</b>@timeShiftBufferDepth</code> and <code><b>MPD</b>@minimumUpdatePeriod</code>
    <span class=modal-keyword>should not</span> be present.
- The Period structure <span class=modal-keyword>may</span> be kept or changed. Periods that were only added
    for ad insertion opportunities and are signalled as Period-continuous are
    preferably merged; Periods added for ad insertion are preferably placed at
    Segment boundaries of the video Adaptation Sets.
- The presentation duration is given by <code><b>MPD</b>@mediaPresentationDuration</code> or,
    if absent, by the start and <code><b>Period</b>@duration</code> of the last Period; when both
    are present, they agree, as required by
    [Part 2, First and last Period timing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#first-last-period-timing).
- The static MPD <span class=modal-keyword>should</span> use a <b>SegmentTimeline</b> with the accurate timing of
    the Segments, including any gaps of the live service, even if the live
    service used <code><b>SegmentTemplate</b>@duration</code>. The accurate timing can require
    parsing the Segments (at least up to the `tfdt` box).
- For a Representation whose live Segments are reused, the same template variables (`$Number$` or `$Time$`) as in the live service
    <span class=modal-keyword>shall</span> be used, so that the Segment URLs remain the same.
    A Representation that is repackaged for the on-demand service, for example a
    trick-mode Representation with one Segment per Period and indexed addressing
    ([Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#trick-mode-live-to-vod)),
    does not reuse the live Segments; this requirement and the preceding recommendation
    on the <b>SegmentTimeline</b> do not apply to it, and its addressing follows the
    rules for the addressing mode it uses.
- <b>InbandEventStream</b> elements for MPD validity expiration events <span class=modal-keyword>should not</span>
    be present in the static MPD. The `emsg` boxes are not removed from the
    Segments, since this would change the cached Segments; clients ignore them
    in the absence of the <b>InbandEventStream</b> element.

Note: Part 2 recommends that `@availabilityTimeOffset` and `@availabilityTimeComplete` are not
present in a static MPD, and clients ignore them there
([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)).
Since the offsets of the live MPD are additive, a conversion that follows this recommendation
removes every contribution, on the segment information and on each <b>BaseURL</b>; removing only
some of them would leave the others in the static MPD, where a client that does not ignore them
would still add them.

The Period timing of the on-demand MPD is derived from the live MPD as follows,
where *PeriodStart* is the Period start in the live MPD, in seconds on the MPD
timeline [[!MPEGDASH]]. <em>T<sub>0</sub></em> and <em>T<sub>1</sub></em> are
media presentation times of an Adaptation Set, in its `@timescale` `TS`, and
<em>PTO<sub>0</sub></em> and <em>PTO<sub>1</sub></em> are the
`@presentationTimeOffset` values of that Adaptation Set in the live Periods
<em>P<sub>0</sub></em> and <em>P<sub>1</sub></em>. The start and the end of the
on-demand content on the MPD timeline of the live MPD are
<em>τ<sub>0</sub></em> = *PeriodStart*(<em>P<sub>0</sub></em>) +
(<em>T<sub>0</sub></em> − <em>PTO<sub>0</sub></em>)/`TS` and
<em>τ<sub>1</sub></em> = *PeriodStart*(<em>P<sub>1</sub></em>) +
(<em>T<sub>1</sub></em> − <em>PTO<sub>1</sub></em>)/`TS`; they are the same
for all Adaptation Sets.

- For the first Period <em>P<sub>0</sub></em>: <code><b>Period</b>@start</code> <span class=modal-keyword>shall</span> be
    removed or set to zero; the `@presentationTimeOffset` of each Adaptation
    Set <span class=modal-keyword>shall</span> be set to <em>T<sub>0</sub></em>, the media presentation time at
    which the on-demand content starts, in the `@timescale` of the Adaptation
    Set (<em>T<sub>0</sub></em> can be inside the first included Segment); if
    <em>P<sub>0</sub></em> is also the last Period <em>P<sub>1</sub></em>, its
    duration <span class=modal-keyword>shall</span> be <em>τ<sub>1</sub></em> − <em>τ<sub>0</sub></em>, otherwise it
    <span class=modal-keyword>shall</span> be the *PeriodStart* of the second Period minus <em>τ<sub>0</sub></em>.
- For every further Period except the last, the duration <span class=modal-keyword>shall</span> be the
    *PeriodStart* of the next Period minus its own *PeriodStart*.
- For the last Period <em>P<sub>1</sub></em>, if it is not
    <em>P<sub>0</sub></em>, the duration <span class=modal-keyword>shall</span> be <em>τ<sub>1</sub></em>
    minus its *PeriodStart*.

- The durations are preferably signalled by <code><b>Period</b>@duration</code> without
    <code><b>Period</b>@start</code>; <code><b>Period</b>@start</code> <span class=modal-keyword>may</span> be used instead, and the duration of
    the last Period <span class=modal-keyword>may</span> be signalled by <code><b>MPD</b>@mediaPresentationDuration</code>.
    When <code><b>Period</b>@start</code> is used, the <code><b>Period</b>@start</code> of each Period after the
    first is its *PeriodStart* in the live MPD minus <em>τ<sub>0</sub></em>, as follows from the
    durations above.

Example: A live Period <em>P<sub>0</sub></em> starts at 3600 s on the MPD
timeline with a `@presentationTimeOffset` of 0 and a `@timescale` of 90000, the
on-demand content starts 10 s into it (<em>T<sub>0</sub></em> = 900000, so
<em>τ<sub>0</sub></em> = 3610 s), and the next live Period starts at 3700 s.
The first on-demand Period has a `@presentationTimeOffset` of 900000 and a
duration of 3700 s − 3610 s = 90 s.

Note: The source text of [[DASHIF-LIVE2VOD]] describes the last Period by
repeating the rule for the first Period, and describes <em>P<sub>1</sub></em>
as "not earlier than Period <em>P<sub>1</sub></em>"; the rules above apply the
evident intent (<em>P<sub>1</sub></em> not earlier than <em>P<sub>0</sub></em>).
The source also subtracts the media presentation times <em>T<sub>0</sub></em>
and <em>T<sub>1</sub></em> from *PeriodStart* values on the MPD timeline, which
is correct only when the `@presentationTimeOffset` divided by the `@timescale`
equals *PeriodStart*; the rules above use the MPD times
<em>τ<sub>0</sub></em> and <em>τ<sub>1</sub></em> instead.

### Scheduled and Bounded Live Service ### {#live-to-vod-scheduled}

For a scheduled live service whose live and on-demand offerings start and end
at the same times, the live MPD <span class=modal-keyword>should</span> set <code><b>MPD</b>@availabilityStartTime</code> to
the availability time of the first Period and the <code><b>Period</b>@start</code> of the first
Period to zero. The conversion then requires no change of the Period timing,
only:

- adding <code><b>MPD</b>@mediaPresentationDuration</code>;
- removing <code><b>MPD</b>@minimumUpdatePeriod</code>;
- changing <code><b>MPD</b>@type</code> from `dynamic` to `static`.

These changes <span class=modal-keyword>may</span> be made in one MPD update, or the first two in one update
and the change of <code><b>MPD</b>@type</code> in a later update.

### Transition at the Same MPD URL ### {#live-to-vod-transition}

In general, and in particular for 24/7 services or when the on-demand service
starts before the live service ends, the on-demand MPD <span class=modal-keyword>should</span> be published at
a new MPD URL; the Segments and their URLs are shared. Publishing the static MPD
at a new URL is also the only way to offer content that has already expired from
the live service, since the MPD update constraints do not permit expired content
to become available again ([[#live-mpd-update-constraints]]).

If the MPD URL of the live service is reused:

1. Once the last Segment and the duration of the service are known, the live
    MPD <span class=modal-keyword>should</span> be updated as specified in [[#live-mpd-end]] by adding
    <code><b>MPD</b>@mediaPresentationDuration</code> and removing <code><b>MPD</b>@minimumUpdatePeriod</code>.
    Clients that are playing can then complete playback without further MPD
    updates.
2. The service <span class=modal-keyword>may</span> change <code><b>MPD</b>@type</code> to `static` while keeping the Period
    structure and timing only if the first Period has a <code><b>Period</b>@start</code> of zero
    and <code><b>MPD</b>@availabilityStartTime</code> is the start of the live presentation
    ([[#live-to-vod-scheduled]]), and if no Segment of the presentation has left
    the time shift buffer (for example because <code><b>MPD</b>@timeShiftBufferDepth</code> is
    at least the duration of the presentation); this change <span class=modal-keyword>may</span> be made at the same time as
    step 1.
3. Otherwise the service <span class=modal-keyword>should not</span> change <code><b>MPD</b>@type</code> or the Period structure
    before a grace period of <code><b>MPD</b>@minimumUpdatePeriod</code> (of the last MPD that had it)
    plus <code><b>MPD</b>@maxSegmentDuration</code> has passed after step 1. After the grace
    period, the service <span class=modal-keyword>may</span> apply all modifications of
    [[#live-to-vod-offering]].

Content changes made together with the change of <code><b>MPD</b>@type</code> in step 2 follow
the same rules as other MPD updates of a dynamic presentation
([[#live-mpd-update-constraints]]) [[DASHIF-TIMING]]. The modifications of step 3
are made after clients are expected to have stopped processing MPD updates
[[DASHIF-LIVE2VOD]] [[DASHIF-IOP43]] (clause 4.6.4); they are not subject to [[#live-mpd-update-constraints]].

Note: ISO verification pending (V-22): whether ISO/IEC 23009-1 subjects the MPD update
that makes the MPD static to its MPD update constraints (clause to be verified) is not
confirmed; the DASH-IF Timing Model applies the constraints to content changes made
together with a change of <code><b>MPD</b>@type</code> to `static`, whereas the live2vod
feature permits all on-demand modifications after the grace period and IOP v4.3
(clause 4.6.4) permits them together with the change of <code><b>MPD</b>@type</code>;
interim treatment: the rules above apply, and the question matters only for clients
that still process MPD updates after the grace period.

### Client Behaviour ### {#live-to-vod-client}

A client that plays an on-demand presentation derived from a live service:

- <span class=modal-keyword>should</span> handle gaps in the <b>SegmentTimeline</b> as specified in
    [Part 2, Gap handling](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#gap-handling), for example by switching to a
    Representation without the gap;
- <span class=modal-keyword>shall</span> ignore `emsg` boxes for which no <b>InbandEventStream</b> element is
    present in the MPD;
- <span class=modal-keyword>should</span> start playback at the beginning of a static presentation, unless a
    start time is selected, for example by an MPD anchor.

A client that accesses a dynamic MPD for the first time <span class=modal-keyword>should</span> start at the
live edge, unless a start time is selected. If the live edge is close to or
after the end of the presentation, the client <span class=modal-keyword>should</span> present the last seconds
of the presentation and refresh the MPD, expecting a change of
<code><b>MPD</b>@type</code> to `static`. Clients <span class=modal-keyword>should</span> support the change of
<code><b>MPD</b>@type</code> from `dynamic` to `static` after <code><b>MPD</b>@minimumUpdatePeriod</code> has
been removed, as long as the Period structure does not change.

Example MPDs for the conversion are provided in
`examples/live2vod-scheduled-dynamic.mpd` (live MPD during the event),
`examples/live2vod-scheduled-ended.mpd` (after step 1 of
[[#live-to-vod-transition]]) and `examples/live2vod-scheduled-static.mpd` (the
static MPD).

Note: Trick modes for live services, including Trick-Mode Adaptation Sets after the
conversion to an on-demand service, are specified in
[Part 11](https://dashif.org/Guidelines/iop-v5/part11-additional-technologies.html#trick-mode-live).
Trick-mode Representations whose live Segments are reused keep their live addressing
([[#live-to-vod-offering]]); repackaged trick-mode Representations use the addressing
that Part 11 recommends.
Consistent-delay live services of IOP v4.3 are not part of this edition.
