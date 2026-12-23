<!--
  Low-Latency Live Services — migrated from
  rag/corpus/drafts/DASH-IF-IOPv5.0-Part4-DRAFT - r1.docx (clause 6),
  grounded via the local RAG index.
  Provenance: dashif-iop-v5-part4-draft-r1#102..#147
  Editorial: OCR artefacts from the source DOCX were corrected; normative
  keywords (shall/should/may) preserved from the source; tables and figures
  from the source are marked as Issue placeholders pending image/table triage.
  Reconciled 2026-12-21 with the DASH-IF change request "Low-Latency Modes for
  DASH", r8 (2020-03-27): lost requirements of r8 clauses 9.X.3 to 9.X.6 are
  restored with r8's words. Every difference is in docs/reconciliation/part04/.
-->

# Low-Latency Live Services # {#low-latency}

## Introduction ## {#ll-introduction}

Note: This clause is migrated from the agreed Part 4 draft (clause 6). Tables and
figures referenced below are pending triage; see
`Images/dashif-iop-v5-part4-draft-r1-images.md`.

Based on a report developed jointly between DVB and DASH-IF on Low-Latency DASH,
this clause defines details on how to support consistent latency in DASH for
linear TV services. Several latency definitions are repeated here for
consistency:

: <dfn>End-to-End Latency</dfn> (EEL)
:: The latency for an action that is captured by the camera until its visibility
    on the remote screen.
: <dfn>Encoder-Display Latency</dfn> (EDL)
:: The latency of the linear playout output (which typically serves as input to
    distribution encoder(s)) to the screen.
: <dfn export>Packager-Display Latency</dfn>
:: The latency after the output of the distribution encoder to the screen.
: <dfn export>CDN latency</dfn>
:: The delay caused by the CDN delivery from CDN input to CDN output.
: <dfn export>Live Edge Start-up Delay</dfn> (LSD)
:: The time between a user action (service access or service join) and the time
    until the first media sample of the service is perceived by the user when
    joining at the live edge; typically also the channel change time.
: <dfn export>Seek Start-up Delay</dfn> (SSD)
:: The time between a user action and the time until the first media sample of
    the service is perceived by the user when seeking to a position other than
    the live edge.

Start-up delay requirements are typically in the range of 1–2 seconds.

## Scenario and Architecture ## {#ll-architecture}

A typical workflow is presented in the reference figure. This figure does not
present a mandatory deployment architecture but is used to illustrate the
considered interfaces addressed in this clause. The source signal is encoded in
several resolutions/bitrates by the ABR encoder, which produces fragmented MP4 or
MP4/CMAF compliant elementary streams and eventually encrypts them. Those streams
are then ingested into the packager using a protocol suitable to deliver the data
in streams/chunks. The packager proceeds with the necessary operations such as
the transformation of the incoming streams' segment durations, DRM preparation of
the streams, and the generation of the DASH manifests.

Two ways are defined to generate low-latency Representations and Media
Presentations:

- Segments short enough to address the latency are generated; or
- the resulting set of files is made available on disk or RAM storage such that
    the origin server can load the chunks as they are produced (CMAF chunked
    delivery).

Issue: Redraw the source architecture figure as Mermaid/draw.io. Original at
`Images/dashif-iop-v5-part4-draft-r1-img01.png` (pending triage).

## Definitions ## {#ll-definitions}

: <dfn>Low-Latency Service Offering</dfn>
:: A Service Offering that contains information to support a [=Low-Latency DASH
    Client=] to provide the service in the target latency of typically 2 to 10
    seconds; the target latency can be defined by the service provider. Target
    latency <span class=modal-keyword>may</span> be [=End-to-End Latency=] or [=Encoder-Display Latency=] as
    defined in [[#ll-introduction]].
: <dfn>Low-Latency Adaptation Set</dfn>
:: An Adaptation Set that can be consumed based on the low-latency service
    offering.
: <dfn>Low-Latency Chunked Adaptation Set</dfn>
:: A [=Low-Latency Adaptation Set=] offered containing Representations that
    follow the requirements of this specification, namely providing early access to Segments as well as CMAF chunked content.
: <dfn>Low-Latency Segment Adaptation Set</dfn>
:: A [=Low-Latency Adaptation Set=] offered containing Representations that
    follow the requirements of this specification, namely providing short enough Segments to be consumed as a low-latency service.
: <dfn>Low-Latency DASH Client</dfn>
:: A client that follows this specification in order to consume the Media
    Presentation of a [=Low-Latency Service Offering=] and can meet the target
    latency requirements.

## Low-Latency Service Offering ## {#ll-service-offering}

### General ### {#ll-so-general}

A Media Presentation that follows a DASH-IF [=Low-Latency Service Offering=]
according to this specification <span class=modal-keyword>should</span> be signalled with the `@profiles`
identifier `http://www.dashif.org/guidelines/low-latency-live-v5`.

If an MPD signals conformance to this profile, it <span class=modal-keyword>shall</span> follow the requirements
and recommendations of [[#ll-so-requirements]] and the referenced clauses.

A legacy service offering is documented in [[#ll-legacy]]. This legacy offering
does not conform to the DASH-IF [=Low-Latency Service Offering=] profile but <span class=modal-keyword>may</span>
be used in practice. DVB Low-Latency DASH is documented in ETSI TS 103 285;
compatibility aspects are documented in [[#ll-dvb]].

### General Service Offering Requirements and Recommendations ### {#ll-so-requirements}

A [=Low-Latency Service Offering=] follows these requirements and
recommendations:

- At least one <b>ServiceDescription</b> element <span class=modal-keyword>shall</span> be present.
- One or several <b>Scope</b> elements <span class=modal-keyword>may</span> be present. The <b>Scope</b> element specifies
    the scope of the service description element. If present, the service
    description only targets DASH clients within the scope of this descriptor.
    DASH clients not in scope (i.e. not recognizing any of the scope descriptor
    elements) are expected to ignore this service description.
- A <b>Latency</b> element <span class=modal-keyword>shall</span> be present including a `@target` attribute providing
    the service provider's preferred presentation latency in milliseconds
    computed relative to the producer reference time. Target latency <span class=modal-keyword>may</span> be
    [=End-to-End Latency=] or [=Encoder-Display Latency=] as defined in
    [[#ll-introduction]], depending on the type of the producer reference time.
    The <b>Latency</b> element <span class=modal-keyword>may</span> also contain one of the following parameters:
    - `@max`: The service provider's indication about the maximum presentation
        latency in milliseconds. Indicates a content provider's desire for the
        content not to be presented if the latency exceeds the maximum latency.
    - `@min`: The service provider's indication about minimum presentation
        latency in milliseconds for example to avoid inconsistencies with second
        screen applications, overlays, etc.
- A <b>PlaybackRate</b> element <span class=modal-keyword>may</span> be present to provide a permission on the
    boundaries for this service. If present, it <span class=modal-keyword>shall</span> contain at least one of the
    following:
    - `@max`: The maximum playback rate that the content provider indicates is
        appropriate for the purposes of automatically adjusting playback latency
        and buffer occupancy during normal playback, where 1.0 is normal playback
        speed.
    - `@min`: The minimum playback rate that the content provider indicates is
        appropriate for the purposes of automatically adjusting playback latency
        and buffer occupancy during normal playback, where 1.0 is normal playback
        speed.
- Other service description parameters <span class=modal-keyword>may</span> be present, for details refer to Annex K
    of ISO/IEC 23009-1.
- At least one <b>UTCTiming</b> element description <span class=modal-keyword>shall</span> be present with the value
    being millisecond accurate and <span class=modal-keyword>shall</span> be restricted to `@schemeIdUri` set to one
    of the following:
    - `urn:mpeg:dash:utc:http-xsdate:2014`
    - `urn:mpeg:dash:utc:http-iso:2014`
    - `urn:mpeg:dash:utc:http-ntp:2014`
- Low latency content <span class=modal-keyword>should</span> provide a <b>LeapSecondInformation</b> element providing
    correction for leap seconds. When the timing of a future leap second becomes
    known, the <b>LeapSecondInformation</b> element <span class=modal-keyword>should</span> be updated to include
    `@nextLeapChangeTime` and `@nextAvailabilityStartLeapOffset` attributes with
    sufficient notice for players to receive the information before it is needed.
    Such an update <span class=modal-keyword>should not</span> be made less than 24 hours after a previous leap
    second has occurred to ensure that players have time to process the previous
    leap second. For more details, refer to [[#ll-leap-second]].
- Inband Event Streams carrying MPD validity expiration events as defined in
    [[#live-segment-based]] <span class=modal-keyword>should</span> be present. If used, `@value` <span class=modal-keyword>shall</span> be set to `1`.
- For each media type at least one [=Low-Latency Adaptation Set=] <span class=modal-keyword>shall</span> be present
    as defined in [[#ll-adaptation-set]]. This includes that only [=Low-Latency
    Segment Adaptation Set=]s as defined in [[#ll-segment-as]] or only [=Low-Latency
    Chunked Adaptation Set=]s as defined in [[#ll-chunked-as]] or a combination of
    both <span class=modal-keyword>may</span> be present.
- For each [=Low-Latency Adaptation Set=] in the entire Media Presentation, the
    <b>UTCTiming</b> elements included in each one <b>ProducerReferenceTime</b> element
    <span class=modal-keyword>shall</span> be identical.
- Event Message Streams <span class=modal-keyword>may</span> be used in low-latency media presentations. If Inband
    Event Streams are present, then they <span class=modal-keyword>should</span> be carried in [=Low-Latency Segment
    Adaptation Set=]s as defined in [[#ll-segment-as]], if present.

Note: The scope <span class=modal-keyword>may</span>, for example, be used to offer content to clients on
different network conditions for which the expectation of the target latency is
different. DASH-IF does not define a scope description at this stage; it focuses
on the interpretation of the Service Description assuming that the client is in
scope.

For protected content, the rules documented in the Content Protection clause
apply. Service implementation guidelines are provided in
[[#ll-guidelines]].

### Low-Latency Adaptation Set ### {#ll-adaptation-set}

A [=Low-Latency Adaptation Set=] follows these requirements and recommendations:

- It <span class=modal-keyword>shall</span> include at least one <b>ProducerReferenceTime</b> element with the
    following constraints:
    - `@id`: provide a unique id for this reference.
    - `@type`: <span class=modal-keyword>shall</span> be set either to `encoder` or `captured`.
    - A <b>UTCTiming</b> element that is identical to one present in the MPD <span class=modal-keyword>shall</span> be
        present and is used for deriving the value of `@wallClockTime`.
    - `@wallClockTime`: <span class=modal-keyword>shall</span> be present and provide the value at the
        `@presentationTime`.
    - `@presentationTime`: <span class=modal-keyword>shall</span> be the value of `@presentationTimeOffset`, if
        present, or 0 otherwise.
    - `@inband` <span class=modal-keyword>may</span> be set to `FALSE` or `TRUE`.
    - For more details refer to [[#ll-prft]].
- A [=Low-Latency Adaptation Set=] <span class=modal-keyword>shall</span> be either a [=Low-Latency Segment
    Adaptation Set=] or a [=Low-Latency Chunked Adaptation Set=].
- One of the two <span class=modal-keyword>shall</span> be present:
    - the <code><b>SegmentTemplate</b>@duration</code> attribute and the
        <code><b>SegmentTemplate</b>@media</code> with `$Number$`, or
    - the <b>SegmentTimeline</b> element and the <code><b>SegmentTemplate</b>@media</code>
        with `$Number$` and `$Time$`.

The segment duration <span class=modal-keyword>shall not</span> vary more than indicated in the MPD.

Note: The producer reference time is provided at the start of the Period.

### Low-Latency Segment Adaptation Set ### {#ll-segment-as}

A [=Low-Latency Segment Adaptation Set=] follows these requirements and
recommendations:

- It <span class=modal-keyword>shall</span> conform to a [=Low-Latency Adaptation Set=].
- Each Segment <span class=modal-keyword>should</span> include only a single movie fragment header (`moof`). If a
    Segment includes only a single `moof`, then it <span class=modal-keyword>may</span> carry an `smds` brand and
    <span class=modal-keyword>shall</span> signal this by including the `smds` brand in `@segmentProfiles`.
- `@availabilityTimeComplete` and `@availabilityTimeOffset` for all
    Representations <span class=modal-keyword>shall</span> be absent, indicating that the Segments are completely
    available when requested.
- The Segment duration <span class=modal-keyword>shall not</span> exceed 50% of the target latency and <span class=modal-keyword>should not</span>
    exceed 30% of the target latency.

A [=Low-Latency Segment Adaptation Set=] is identified by the settings above as
well as by the absence of the <b>Resync</b> element.

### Low-Latency Chunked Adaptation Set ### {#ll-chunked-as}

A [=Low-Latency Chunked Adaptation Set=] follows these requirements and
recommendations:

- It <span class=modal-keyword>shall</span> conform to a [=Low-Latency Adaptation Set=].
- Each Adaptation Set <span class=modal-keyword>shall</span> conform to an Adaptation Set according to the DASH
    profile for CMAF content as defined in MPEG DASH.
- Each Segment <span class=modal-keyword>shall</span> conform to a CMAF Fragment but <span class=modal-keyword>may</span> — and typically <span class=modal-keyword>should</span> —
    contain more than one CMAF chunk. CMAF chunks <span class=modal-keyword>should</span> be generated such that
    the range of presentation times contained in any CMAF chunk of the CMAF Track
    does not overlap with the range of presentation times in any other CMAF chunk
    of the same CMAF Track.
- A <b>Resync</b> element <span class=modal-keyword>should</span> be assigned to each Representation (possibly
    defaulted) signalling the properties of the Segments and the chunks used
    (chunk size, chunk duration, chunk properties). See [[#ll-resync]].
- Any `emsg` box <span class=modal-keyword>shall</span> be placed as follows:
    - It <span class=modal-keyword>may</span> be placed in between any `mdat` and `moof` box or before the first
        `moof` box.
    - If not placed before the first `moof` box, an equivalent `emsg` with the same
        `id` value <span class=modal-keyword>shall</span> be present before the first `moof` box of the next Segment.
- One of the following <span class=modal-keyword>should</span> be applied for any Adaptation Set that contains more
    than one Representation:
    - the segment duration is smaller than the anticipated client buffer size. An
        upper bound to the client buffer size is the target latency as provided in
        the service description. Hence, the maximum segment duration <span class=modal-keyword>shall</span> be
        smaller than the signaled target latency and <span class=modal-keyword>should</span> be smaller than half of
        the signaled target latency, or
    - at least one Representation is present with `@bandwidth` value is the lowest in
        the Adaptation Set and it contains a <b>Resync</b> element with the following
        settings:

        - the `@type` value is set to `1` or `2`.
        - The `@dT` is set such that the value normalized by the `@timescale` of the
            Representation is at most the signaled target latency and <span class=modal-keyword>should</span> be
            smaller than half of the signaled target latency.
        - `@marker` is set to `TRUE`.

        The `@qualityRanking` <span class=modal-keyword>should</span> be used for this Representation with an
        indication that quality is worse than the one of all other Representations.

        If this mode is used, then in addition the following applies for all
        Representations in Adaptation Set:

        - CMAF chunks <span class=modal-keyword>shall</span> be generated such that the range of presentation times
            contained in any CMAF chunk of the CMAF Track do not overlap with the
            range of presentation times in any other CMAF chunk of the same CMAF
            Track.
        - CMAF chunks <span class=modal-keyword>shall</span> be aligned in decode and presentation time across all
            Representations.

        Additional Representations with higher values for `@bandwidth` <span class=modal-keyword>may</span> be
        present with <b>Resync</b> set as above and permitting faster downswitching or
        faster random access. In the latter case the `@type` value <span class=modal-keyword>may</span> be set also
        `3`. The `@qualityRanking` <span class=modal-keyword>should</span> be used.

Issue: The rules of the change request r8 (clause 9.X.4.5, item 5) for
`@availabilityTimeOffset` and `@availabilityTimeComplete` are not included yet. They
allow both attributes on Representation level, which [[#availability-window]] does not
permit. The Working Group needs to decide.

Note: The second option permits downswitching within Segments and Resynchronization
within Segments. For details on content generation, refer to [[#ll-resync]].

Note: Other options to support faster downswitching exist. As an example, an
Adaptation Set with the same content <span class=modal-keyword>may</span> be provided with smaller Segment duration. The
signaling for such an Adaptation Set is for further study.

Note: The resynchronization feature was introduced in ISO/IEC
23009-1:2020/Amd.1. As correct handling is not guaranteed by legacy DASH clients
(including, for example, DVB LL-DASH clients), content authors <span class=modal-keyword>should</span> be careful
in relying on this information.

### Legacy Setup ### {#ll-legacy}

As low-latency DASH services have developed over time, this clause documents
legacy aspects compared to the DASH-IF [=Low-Latency Service Offering=] profile.
In such a legacy setup one or more of the following applies:

- The <b>ServiceDescription</b> element might not be present. In particular, the target
    latency <span class=modal-keyword>may</span> be absent, but <span class=modal-keyword>may</span> be provided by external means (for example by
    the application setting the value through an API).
- The <b>ProducerReferenceTime</b> element might not be present. In this case, the
    Period Start time is assumed to be used as the wall-clock time and the value
    of `@presentationTimeOffset` is assumed as the corresponding presentation
    time.
- The Segment durations for [=Low-Latency Segment Adaptation Set=]s <span class=modal-keyword>may</span> exceed
    the 50% target value.
- The [=Low-Latency Chunked Adaptation Set=]s might not conform to an Adaptation
    Set according to the DASH profile for CMAF content as defined in MPEG DASH.
- The <b>Resync</b> element might not be present.

### DVB Low-Latency DASH ### {#ll-dvb}

DVB Low-Latency DASH is documented in ETSI TS 103 285. As that specification was
completed prior to the DASH-IF specification, a few issues are documented here:

- Per TS 103 285 clause 10.20.3, DVB DASH clients consider themselves in scope
    where a <b>ServiceDescription</b> element contains a <b>Scope</b> element with
    `@schemeIdUri` set to `urn:dvb:dash:lowlatency:scope:2019`.
- The DVB-DASH Content Provider Guidelines (informative) recommend the use of
    `@duration` together with `$Number$`, whereas DASH-IF makes no such
    recommendation.
- DVB DASH does not mention the <b>Resync</b> element, but the presence of the element
    would not break a DVB-DASH client.
- DVB DASH signals Adaptation Sets used for low-latency purposes with an
    <b>EssentialProperty</b> or <b>SupplementalProperty</b> descriptor with `@schemeIdUri`
    set to `urn:dvb:dash:lowlatency:critical:2019` and `@value` set to `true`. If
    the <b>SupplementalProperty</b> descriptor is used, this does not impact regular
    low-latency DASH clients.

## Low-Latency Client ## {#ll-client}

For a DASH-IF [=Low-Latency DASH Client=] the following applies. The client <span class=modal-keyword>shall</span>
be able to consume content offered with the DASH-IF [=Low-Latency Service
Offering=] profile as defined in [[#ll-so-requirements]]. Specifically, this
includes:

- Support for media segments that contain more than one pair of `moof` and
    `mdat` boxes, where each `moof`/`mdat` pair <span class=modal-keyword>may</span> contain any number of ISO
    BMFF samples between 1 and the full segment duration inclusive.
- Support for playing two or more Adaptation Sets for which the Segments of one
    Adaptation Set do not align with the Segments of another (e.g. due to
    differing segment durations), or where the Segments of one Adaptation Set
    contain multiple `moof`/`mdat` pairs and the Segments of another have only a
    single `moof`/`mdat` pair. In particular playing back [=Low-Latency Segment
    Adaptation Set=]s and [=Low-Latency Chunked Adaptation Set=]s at the same time
    <span class=modal-keyword>shall</span> be supported.

The client <span class=modal-keyword>should</span> be able to consume legacy low-latency content as defined in
[[#ll-legacy]].

The client <span class=modal-keyword>should</span> be able to consume DVB DASH low-latency content as defined in
[[#ll-dvb]]. For detailed requirements on DVB-DASH clients, please refer to TS 103
285, clause 10.20.

In the following, more detailed requirements and recommendations are provided,
assuming a DASH-IF [=Low-Latency Service Offering=] profile. Indications when
consuming legacy low-latency content are also provided.

Issue: The rules of the change request r8 for the computation of the presentation
latency (clause 9.X.5, item 4) and for the tolerance to the target latency (item 5a) are
not included yet. The text of r8 gives two different values for the presentation time
anchor. The Working Group needs to decide.

- The client <span class=modal-keyword>shall</span> implement means to support the service description functionality
    (either in the DASH client signaled through MPD or by the means of an API,
    precedence is implementation specific). The parameter interpretation is as
    follows:
    - If the max latency is set, the service provider indicates the maximum
        presentation latency in milliseconds. This value indicates a content
        provider's desire for the content not to be presented if the latency exceeds
        the maximum latency. A client when consuming in live mode, <span class=modal-keyword>should not</span> exceed
        the described max latency and, if it happens, inform the application that
        this event happens. Examples to maintain the latency <span class=modal-keyword>may</span> be to switch to
        lower available bitrates, drop certain media components, or other means to
        maintain the latency, to the extreme to even terminate the service.
    - If the min latency is set, the client <span class=modal-keyword>shall not</span> fall below the described min
        latency.
    - If the playback speed element is present, clients <span class=modal-keyword>should</span> use these tools to
        adapt to the target latency but <span class=modal-keyword>should not</span> exceed the max/min playback
        rates. DASH-IF low latency clients <span class=modal-keyword>should</span> implement the catch-up modes in
        clause 10.20.6 of the DVB-DASH specification.
- The client <span class=modal-keyword>shall</span> parse the `@availabilityTimeOffset` and <span class=modal-keyword>should</span> access Segments at
    adjusted segment availability times (i.e., compensated by
    `@availabilityTimeOffset`). Clients <span class=modal-keyword>shall</span> parse the `@availabilityTimeComplete`,
    and if set to false, clients <span class=modal-keyword>should</span> request the next segment after the last HTTP
    chunk of the previous Segment is received.
- The Clients <span class=modal-keyword>should</span> implement an appropriate joining algorithm to support fast
    enough random access and at the same time meet the latency constraints. The
    following aspects <span class=modal-keyword>should</span> be considered:
    - If random access within Segments is signaled (see the item on
        Resynchronization Point information below), then client <span class=modal-keyword>should</span> use such
        random access points in order to join within the joining time as well as to
        keep the client in the target latency.
    - If no such random Access points are present, or if they are too far spread
        apart to meet the latency requirements, the client is recommended, depending
        on the wall-clock time to
        - Either download the latest available Segment from the beginning, but then
            do seek or an accelerated decoding to reach the time. Note that this <span class=modal-keyword>may</span>
            need a client that supports faster than real-time decoding.
        - Or to wait for the next segment to appear if this is expected to happen
            within the random access bounds and then request and start decoding the
            new Segment. If the latency is too short and the client supports
            decelerated decoding, it <span class=modal-keyword>may</span> apply this to reach the target latency.
    - The guidelines on joining a low latency stream in DVB DASH, clause 10.20.7,
        <span class=modal-keyword>should</span> be considered.
    - Suitable combination of the above.
- Clients <span class=modal-keyword>should</span> implement mechanisms to use Resynchronization Point information in
    operation.
    - If a <b>Resync</b> element is present, clients <span class=modal-keyword>should</span> support finding
        Resynchronization Points in Segments using the functionality described in
        ISO/IEC 23009-1:2020/Amd.1, Annex A.12.3.
    - If the <b>Resync</b> element signals random access points within Segments,
        clients <span class=modal-keyword>should</span> use this information in order to join a Representation such
        that both, access times and latency requirements are supported. This is
        documented in ISO/IEC 23009-1:2020/Amd.1, Annex A.12.2.
    - If one or several Representations are available for which the client can
        downswitch or resynchronize after losses or buffer underruns, the DASH client
        <span class=modal-keyword>should</span> implement means for early Resynchronization in the Segment.
- Clients <span class=modal-keyword>should</span> implement an appropriate bandwidth estimation when requesting
    Segments that are not yet complete at the time of request. Clients <span class=modal-keyword>should</span> use
    such an algorithm when requesting Segments of [=Low-Latency Chunked Adaptation
    Set=]s. For more details, refer to [[#ll-client-guidelines]].
- Clients <span class=modal-keyword>should</span> implement appropriate failover mechanisms to resume to the target
    latency. For more details, refer to [[#ll-client-guidelines]].
- Clients <span class=modal-keyword>should</span> implement the Buffer management and drift avoidance functions as
    defined in clause 10.20.8 of the DVB DASH specification.
- Clients <span class=modal-keyword>should</span> follow the Content Protection relevant recommendations and
    guidelines as provided in Part 6.

## Guidelines for Low-Latency Service Offering (Informative) ## {#ll-guidelines}


### General ### {#ll-guidelines-general}

This clause provides further guidelines and considerations for a [=Low-Latency
Service Offering=] beyond the requirements and recommendations in
[[#ll-service-offering]]. It is not meant to provide a normative implementation
but provides a reference implementation as well as a set of guidelines on how to
operate a headend for low-latency distribution.

Note: This clause is a starting point; more information is expected to be added
over time.

### Encoding and CMAF Chunk Duration ### {#ll-chunk-duration}

CMAF chunks are a way to reduce streaming latency without decreasing the IDR
frame frequency and the DASH segment sizes. In the general case — for example
with typical efficient encoding configurations using B-frames — creating chunks
with a duration of one sample per chunk is not desirable. This applies not only
to video but also to audio and possibly subtitles.

For <b>video</b>, to make each chunk displayable without waiting for more data, it
is important that all B-frames which <span class=modal-keyword>should</span> be displayed before the P-frame are
included in the chunk. As an example, hierarchical B-frames with the display
order `I0 B1 B2 B3 P4 | B5 B6 B7 P8 | ...` have a decode (send) order
`I0 P4 B1 B2 B3 | P8 B6 B5 B7 | ...`; the chunk <span class=modal-keyword>should</span> therefore be broken after
a multiple of 4–5 frames (160–200 ms for 25 Hz video). The general recommendation
is to place chunk boundaries so that all display times are before the earliest
display time of the next chunk.

For <b>audio</b>, the bitrate is relatively low (e.g. a 200 ms audio chunk at
64 kbps is ~1.6 kB), which <span class=modal-keyword>may</span> be too small to propagate through network or
receiver buffers. It <span class=modal-keyword>may</span> therefore make sense to use longer chunks (e.g. 0.5 s
for audio), or not apply chunking for audio and instead run at a shorter Segment
duration.

For <b>subtitles</b>, chunking is generally undesirable: an IMSC-1 sample is a TTML
XML document with relatively large boilerplate (~2 kB) even for a short sentence.
Splitting a 2 s subtitle segment into 10 chunks would increase the bitrate by an
order of magnitude and increase client XML parsing. It is therefore suggested
that subtitles are not chunked but delivered as separate segments every 1 s or
so.

### Producer Reference Time ### {#ll-prft}

The Producer Reference Time supplies times corresponding to the production of
associated media. This information permits, among others, to (i) provide media
clients with information to enable consumption and production to proceed at
equivalent rates, thus avoiding possible buffer overflow or underflow, and
(ii) enable measuring and potentially controlling the latency between production
of the media time and playout. The Producer Reference Time (`prft`) is defined in
ISO/IEC 14496-12. The information <span class=modal-keyword>may</span> be provided inband as part of the Segments
(in the `prft` box), in the MPD, or both. In the context of the low-latency DASH
service offerings, providing information in the MPD is strongly recommended, whereas
providing inband information is left to the deployment.

Regardless, whether the inband information is present or not, it is recommended to
provide information in the MPD for the `@wallClockTime` and the `@presentationTime`.

Note that multiple producer reference time elements <span class=modal-keyword>may</span> be added, for example one to
support measuring End-to-End Latency (EEL) (`@type="captured"`) and one to measure
Encoding+Distribution Latency (EDL) (`@type="encoder"`).

### Service Description ### {#ll-service-description}

Annex K of ISO/IEC 23009-1 defines the DASH Service Description. In the DASH
model, the DASH client has significant control over the algorithms and user
perception for a DASH service (rate adaptation algorithm, buffer strategy, buffer
duration, and the resulting latency and channel access times). However, leaving
all decisions to the client <span class=modal-keyword>may</span> result in inconsistent behaviour across
implementations. Hence, Annex K defines a service description reference model for
the client that the content provider indicates is appropriate for automatically
adjusting playback latency and buffer occupancy during normal playback.

### Resynchronization Points ### {#ll-resync}

Consistent insertion and signalling of Resynchronization Points is recommended,
following ISO/IEC 23009-1:2020/Amd.1. Signalling Resynchronization Points can be
used by DASH clients for several purposes:

- Fast random access while maintaining low latency.
- Quick resynchronization after buffer underruns.
- In-Segment downswitching when buffer draining is observed.
- Understanding the applied chunk size and duration and hence support for rate
    adaptation.

The following is recommended:

- Provide <b>Resync</b> signaling for each [=Low-Latency Chunked Adaptation Set=] by
    adding a <b>Resync</b> element with the following parameters (if known), on
    Adaptation Set level:
    - `@dT` providing the maximum and nominal duration of each chunk.
    - `@dImax` providing the maximum size of a chunk. If unknown, parameter <span class=modal-keyword>may</span> be
        omitted.
    - `@dImin` providing the minimum size of a chunk. If unknown, parameter <span class=modal-keyword>may</span> be
        omitted.
    - `@type` is set to `0` to indicate that these are CMAF chunks without any
        promise for specific random-access capabilities beyond parsing.
- Provide <b>Resync</b> signaling for each random-access Representation by adding a
    <b>Resync</b> element with the following parameters, on Representation level:
    - `@dT` providing the maximum and nominal distance of two random access points.
    - `@dImax` providing the maximum size of the data in between the two random
        access points. If unknown, parameter <span class=modal-keyword>may</span> be omitted.
    - `@dImin` providing the minimum size of the data in between the two random
        access points. If unknown, parameter <span class=modal-keyword>may</span> be omitted.
    - `@type` is set to `1`, `2` or `3` to indicate that random access is possible.

### Fast Switching Adaptation Sets ### {#ll-fast-switching}

Issue: Fast Switching Adaptation Set generation and signalling is for further
study. Reconciliation against Low-Latency CR r8/r9 (see
`rag/reports/reconcile-low-latency-r8-r9.md`) found no new normative construct:
both CRs specify resynchronization via the existing <b>Resync</b> element (see
[[#ll-resync]]) rather than a distinct "Addressable Resync Representation". The
ARR concept is retained only as a forward-looking term pending MPEG-DASH.

The following sequence illustrates fast tune-in (redrawn as Mermaid from the
source Word figure; see `Images/dashif-iop-v5-part4-draft-r1-images.md` for the
original figures pending triage).

<figure class="diagram" style="max-width:100%;overflow-x:auto;">
<pre class=mermaid>
%%{init: {'theme':'neutral','themeVariables':{'fontSize':'18px','fontFamily':'system-ui, Segoe UI, Arial, sans-serif','actorBkg':'#eef3f8','actorBorder':'#33475b','signalColor':'#333','noteBkgColor':'#fff7e6','noteBorderColor':'#c9a227'},'sequence':{'useMaxWidth':false,'mirrorActors':false,'messageFontSize':16,'actorFontSize':18}}}%%
sequenceDiagram
    participant C as Client
    participant O as Origin
    C->>O: Request low-latency segments (chunked transfer)
    O-->>C: CMAF chunks (early availability)
    Note over C,O: Fast tune-in via Addressable Resync Representation
</pre>
<figcaption>Fast tune-in with an Addressable Resync Representation.</figcaption>
</figure>

### Leap Second Information ### {#ll-leap-second}

For details of settings and usage of Leap Second Information, please refer to
DVB-DASH, clause 11.18.2.4.

### MPD Generation for CMAF Media ### {#ll-mpd-cmaf}

It is recommended to apply the DASH Profile for CMAF content in case CMAF content
is used.

### Service Configuration Parameters ### {#ll-config-params}

Issue: Migrate configuration-parameter tables (Table 1–4 in the source) once
tables are triaged. For [=Low-Latency Segment Adaptation Set=]s, the chunk
duration is identical to the Segment Duration; the Segment Duration is at most 30%
of the target latency. For [=Low-Latency Chunked Adaptation Set=]s with multiple
Representations, if the Segment Duration is larger than 50% of the target
latency, a Representation is added whose bitrate is identical to the lowest
bitrate Representation and whose chunks create Resync Marker Points.

#### Example: FFmpeg Configuration #### {#ll-ffmpeg-config}

The agreed Part 4 draft included an informative FFmpeg example for generating a
Low-Latency DASH representation. That text is restored here as historical
implementation guidance. FFmpeg option names and behavior evolve over time, so
implementers should verify the exact syntax against the current FFmpeg
documentation for the DASH muxer:
<a href="https://ffmpeg.org/ffmpeg-formats.html#dash-2">FFmpeg Formats Documentation — dash</a>.

FFmpeg provides settings that can be used to generate a low-latency DASH
representation, including DASH output, CMAF-oriented fragment formatting,
timeline/addressing control, producer reference time export, and a target
latency. A representative command-line skeleton derived from the source draft is
shown below:

<pre>
ffmpeg \
  -framerate ${INPUT_FPS} \
  -i ${INPUT} \
  -f lavfi -i sine \
  -pix_fmt yuv420p \
  -c:v ${VCODEC} -b:v:0 RBW[v,1] -b:v:1 RBW[v,2] ... \
  -map 0:v:0 -map 0:v:0 \
  -c:a ${ACODEC} -b:a RBW[a,1] -ac 2 \
  -map 1:a:0 \
  -use_timeline $TIMELINE \
  -utc_timing_url "UTCTime" \
  -format_options "movflags=cmaf" \
  -frag_type $DURATION \
  -adaptation_sets "id=0,seg_duration=SD[v],frag_duration=CD[v],streams=0,1 id=1,seg_duration=SD[a],frag_type=none,streams=NoSS" \
  -g:v 20 -keyint_min:v 20 -sc_threshold:v 0 -streaming $ASType -ldash $LLDASH -tune zerolatency \
  -export_side_data $PRFT \
  -write_prft $PRFT \
  -target_latency ${TargetLatency} \
  -color_primaries ${COLOR} -color_trc ${COLOR} -colorspace ${COLOR} \
  -f dash \
  ${HTTP_OPTS} \
  ${PROTO}://${SERVER}:${PORT}/${ID}/${ID}.mpd \
  ${TS_OUT_CMD}
</pre>

The source draft also mapped the main low-latency service parameters to FFmpeg
settings as follows:

- Low-latency presentation: `-ldash 1` together with `-streaming 1` for chunked
  operation.
- Target latency: `-target_latency <TargetLatency>` (in seconds).
- UTC timing source: `-utc_timing_url <UTCTime>`.
- Addressing scheme: `-use_template 1`, with `-use_timeline 0` for `@duration`
  based addressing or `-use_timeline 1` for `SegmentTimeline`, and media segment
  names based on `$RepresentationID$-$Number$.m4s` or
  `$RepresentationID$-$Time$.m4s`.
- Producer reference time: `-write_prft 1`.
- Nominal segment duration: `-seg_duration <SD[i]>` (noting in the draft that
  this could only be set globally).
- Nominal chunk duration: `-frag_duration <CD[i]>` (also noted in the draft as
  globally scoped).
- Fragment type: `-frag_type duration` for time-based chunking (other values:
  `none`, `every_frame`, `pframes`).
- Video representation bitrate ladder: `-c:v ${VCODEC} -b:v:0 ... -b:v:1 ...`.
- Audio representation settings: `-c:a ${ACODEC} -b:a RBW[a,1] -ac 2`.
- Adaptation sets: `-adaptation_sets "id=0,streams=v id=1,streams=a"` to group
  streams into separate adaptation sets.
- Format options for CMAF: `-format_options "movflags=cmaf"`.

Note: The skeleton above is illustrative: it uses placeholders and shell variables
and was not run. The option names were checked against the DASH muxer of FFmpeg 9.0.1.
Tested command lines are in [[#ll-ffmpeg-examples]]. Key
differences from earlier FFmpeg releases:

- `-ldash`, `-streaming`, `-target_latency`, `-utc_timing_url`, `-write_prft`,
  `-use_template`, `-use_timeline`, `-seg_duration`, `-frag_duration`,
  `-frag_type`, and `-adaptation_sets` are all confirmed present in FFmpeg 9.0.
- `-export_side_data` is a global codec option, not a DASH muxer
  option, and may not be required for producer reference time signalling when
  `-write_prft` is used.
- The `-frag_type` parameter accepts enumerated values (`none`, `every_frame`,
  `duration`, `pframes`), not arbitrary strings.

The draft also recorded limitations of the then-current FFmpeg support. In that
source snapshot, maximum latency, minimum latency, change lead time, reference
buffer duration, leap-second signalling, and MPD validity expiration events were
not supported directly by FFmpeg. Implementers should therefore treat FFmpeg as
one possible encoder/packager realization and verify which parts of the complete
[=Low-Latency Service Offering=] are realized in FFmpeg itself versus in
surrounding workflow components.

For a minimal low-latency DASH encoding example using FFmpeg with synthetic test
sources, see the smoke-test script in the IOPv5 repository at
`tests/ll_dash_smoketest.bat` (or equivalent shell script
for non-Windows platforms).

#### FFmpeg Command-Line Examples #### {#ll-ffmpeg-examples}

The following examples demonstrate different FFmpeg configurations for low-latency
DASH. All examples use synthetic test sources for reproducibility. Each command line
below was run as written with FFmpeg 9.0.1 (December 2026), both as shown and in real
time (`-re` before each input) to inspect the MPD while it is dynamic. The notes after
each example say what the MPD then signals. Other FFmpeg versions can behave differently.

FFmpeg writes the value of `-utc_timing_url` into the MPD without XML escaping, so an
`&` in the URL has to be given as `&amp;`, as in the examples; otherwise the MPD is
not well-formed XML. FFmpeg signals the URL with the `urn:mpeg:dash:utc:http-xsdate:2014`
scheme.

In all examples FFmpeg places the <b>ProducerReferenceTime</b> elements in the
<b>Representation</b> elements, not in the <b>AdaptationSet</b>. Whether this meets the
[=Low-Latency Adaptation Set=] requirement of [[#ll-adaptation-set]] is an open question.
FFmpeg also does not write the low-latency profile identifier, a <b>PlaybackRate</b>
element unless `-min_playback_rate`/`-max_playback_rate` are set, a
<b>LeapSecondInformation</b> element or MPD validity expiration events; these have to be
added by other workflow components.

**Example 1: Basic Low-Latency Chunked DASH with $Number$ addressing**

This example creates a low-latency DASH stream with 1.5-second segments, 0.5-second
chunks, and simple `$Number$` addressing. At 30 frames per second a GOP of 45 frames
makes every Segment start with a key frame:

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=1280x720:rate=30" \
  -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
  -t 10 \
  -c:v libx264 -tune zerolatency -g 45 -keyint_min 45 -sc_threshold 0 \
  -b:v 2000k -maxrate 2200k -bufsize 4000k -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ac 2 \
  -use_template 1 -use_timeline 0 \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,streams=v id=1,streams=a" \
  -seg_duration 1.5 \
  -frag_duration 0.5 \
  -frag_type duration \
  -streaming 1 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 3.5 \
  -f dash output.mpd
</pre>

The MPD uses SegmentTemplate@duration (1.5 s), @availabilityTimeOffset 1 s,
@availabilityTimeComplete `false`, <b>Resync</b> elements and a <b>Latency</b>@target of 3500.

**Example 2: Low-Latency DASH with SegmentTimeline ($Time$ addressing)**

This example uses `SegmentTimeline` for more precise timing control:

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=1280x720:rate=30" \
  -f lavfi -i "sine=frequency=440:sample_rate=48000" \
  -t 10 \
  -c:v libx264 -tune zerolatency -g 30 -keyint_min 30 -sc_threshold 0 \
  -b:v 1500k -pix_fmt yuv420p \
  -c:a aac -b:a 96k -ac 2 \
  -use_template 1 -use_timeline 1 \
  -media_seg_name 'chunk-stream$RepresentationID$-$Time$.$ext$' \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,streams=v id=1,streams=a" \
  -seg_duration 2.0 \
  -frag_duration 0.5 \
  -frag_type duration \
  -streaming 1 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 4.0 \
  -f dash output_timeline.mpd
</pre>

Without `-media_seg_name`, FFmpeg uses `$Number$` also with a SegmentTimeline. With a
SegmentTimeline FFmpeg writes no @availabilityTimeOffset.

**Example 3: Multi-Bitrate ABR Ladder with Low-Latency**

This example creates multiple video representations for adaptive bitrate streaming:

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=1920x1080:rate=30" \
  -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
  -t 10 \
  -map 0:v -map 0:v -map 0:v -map 1:a \
  -c:v:0 libx264 -b:v:0 3000k -s:v:0 1920x1080 \
  -c:v:1 libx264 -b:v:1 1500k -s:v:1 1280x720 \
  -c:v:2 libx264 -b:v:2 800k -s:v:2 854x480 \
  -tune:v zerolatency -g:v 45 -keyint_min:v 45 -sc_threshold:v 0 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ac 2 \
  -use_template 1 -use_timeline 1 \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,streams=0,1,2 id=1,streams=3" \
  -seg_duration 1.5 \
  -frag_duration 0.5 \
  -frag_type duration \
  -streaming 1 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 4.0 \
  -f dash output_abr.mpd
</pre>

On the test machine this example encoded at about 0.3 to 0.4 times real time, so it
needs faster hardware or lower resolutions to run as a live encoder.

**Example 4: Low-Latency Segment Adaptation Set (no chunking)**

This example creates short segments without CMAF chunking, suitable for simpler
client implementations:

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=1280x720:rate=25" \
  -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
  -t 10 \
  -c:v libx264 -tune zerolatency -g 25 -keyint_min 25 -sc_threshold 0 \
  -b:v 2000k -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ac 2 \
  -use_template 1 -use_timeline 1 \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,streams=v id=1,streams=a" \
  -seg_duration 1.0 \
  -frag_type none \
  -streaming 0 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 3.5 \
  -f dash output_segments.mpd
</pre>

`-ldash 1` is needed for the <b>Latency</b> element and the <b>ProducerReferenceTime</b>
elements, but FFmpeg then also writes @availabilityTimeComplete `false`, which a
[=Low-Latency Segment Adaptation Set=] does not carry ([[#ll-segment-as]]). The MPD has to
be corrected after FFmpeg.

**Example 5: Ultra-Low-Latency with Per-Frame Chunking**

This example demonstrates the most aggressive chunking strategy (experimental):

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=640x360:rate=25" \
  -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
  -t 5 \
  -c:v libx264 -tune zerolatency -g 25 -keyint_min 25 -sc_threshold 0 \
  -b:v 800k -pix_fmt yuv420p \
  -c:a aac -b:a 64k -ac 2 \
  -use_template 1 -use_timeline 1 \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,streams=v id=1,streams=a" \
  -seg_duration 1.0 \
  -frag_type every_frame \
  -streaming 1 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 1.5 \
  -f dash output_ultra_low.mpd
</pre>

Note: Per-frame chunking (`-frag_type every_frame`) creates very small chunks and
significantly increases HTTP overhead. It should only be used for ultra-low-latency
scenarios (< 2 seconds target latency) where the trade-off is acceptable.

**Example 6: Custom Segment and Chunk Durations per Adaptation Set**

This example shows different timing configurations for video and audio:

<pre>
ffmpeg -hide_banner -y \
  -f lavfi -i "testsrc2=size=1280x720:rate=30" \
  -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
  -t 10 \
  -c:v libx264 -tune zerolatency -g 45 -keyint_min 45 -sc_threshold 0 \
  -b:v 2000k -pix_fmt yuv420p \
  -c:a aac -b:a 128k -ac 2 \
  -use_template 1 -use_timeline 1 \
  -utc_timing_url "https://time.akamai.com/?iso&amp;amp;ms" \
  -format_options "movflags=cmaf" \
  -adaptation_sets "id=0,seg_duration=1.5,frag_duration=0.5,streams=v id=1,seg_duration=1.0,frag_type=none,streams=a" \
  -streaming 1 \
  -ldash 1 \
  -write_prft 1 \
  -target_latency 3.5 \
  -f dash output_custom.mpd
</pre>

Note: In FFmpeg 9.0, per-adaptation-set `seg_duration` and `frag_duration` can be
specified within the `-adaptation_sets` parameter, overriding the global values.

**Key Parameter Trade-offs:**

- <b>Segment Duration (`-seg_duration`)</b>: Shorter segments reduce latency but
  increase manifest size and HTTP request overhead. Recommended: 1–2 seconds for
  low-latency, 0.5–1 second for ultra-low-latency.
- <b>Chunk Duration (`-frag_duration`)</b>: Smaller chunks enable earlier playback
  start but increase overhead. Recommended: 0.5–1.0 seconds for video, 0.5–2.0
  seconds for audio.
- <b>Fragment Type (`-frag_type`)</b>: `duration` provides predictable timing,
  `every_frame` minimizes latency but maximizes overhead, `none` disables chunking.
- <b>Target Latency (`-target_latency`)</b>: For a [=Low-Latency Segment Adaptation Set=]
  the Segment duration is at most 50 % of the target latency, and 30 % is recommended
  ([[#ll-segment-as]]), so the target latency is at least about 3.3× the Segment
  duration. For a [=Low-Latency Chunked Adaptation Set=] with more than one
  Representation, the Segment duration is smaller than the target latency, and less
  than half is recommended ([[#ll-chunked-as]]), unless a Resync Representation is
  offered.
- <b>Streaming Mode (`-streaming`)</b>: Set to `1` for chunked transfer encoding
  (required for [=Low-Latency Chunked Adaptation Set=]s), `0` for complete segments.

#### livesim2 Low-Latency Configuration #### {#ll-livesim2-config}

The DASH-IF livesim2 tool provides a live DASH simulator that can be configured
for low-latency operation. livesim2 is available at
<a href="https://github.com/Dash-Industry-Forum/livesim2">github.com/Dash-Industry-Forum/livesim2</a>
and is deployed at <a href="https://livesim2.dashif.org">livesim2.dashif.org</a>.

**Basic Low-Latency Configuration**

livesim2 supports low-latency DASH through URL parameters. The general URL pattern
for low-latency streams is:

<pre>
https://livesim2.dashif.org/livesim2/chunkdur_&lt;CD&gt;/ato_&lt;ATO&gt;/ltgt_&lt;TL&gt;/&lt;content&gt;/Manifest.mpd
</pre>

Where:
- `chunkdur_<CD>`: CMAF chunk duration in seconds (e.g., `chunkdur_0.5` for 500ms chunks).
- `ato_<ATO>`: Availability Time Offset in seconds (e.g., `ato_1.5` for 1.5 seconds).
- `ltgt_<TL>`: Low-latency target latency in milliseconds as an integer (e.g.,
  `ltgt_3500` for a 3.5s target). Decimal values such as `ltgt_3.5` are invalid.
- `<content>`: The base content path (e.g., `testpic_2s` for 2-second segments).

Note: The example MPD URLs below were checked against the public livesim2
deployment and returned `HTTP 200 OK` with `Content-Type: application/dash+xml`.

**Example 1: Basic Low-Latency Stream (3.5s target latency)**

<pre>
<a href="https://livesim2.dashif.org/livesim2/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd</a>
</pre>

This configuration provides:
- 2-second segments (`testpic_2s`)
- 0.5-second CMAF chunks (`chunkdur_0.5`)
- 1.5-second availability time offset (`ato_1.5`): the Segment duration minus the chunk duration
- 3.5-second target latency signalled in ServiceDescription (`ltgt_3500`)

**Example 2: Ultra-Low-Latency Stream (2.5s target latency)**

<pre>
<a href="https://livesim2.dashif.org/livesim2/chunkdur_0.2/ato_1.8/ltgt_2500/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/chunkdur_0.2/ato_1.8/ltgt_2500/testpic_2s/Manifest.mpd</a>
</pre>

This configuration provides:
- 2-second segments
- 0.2-second (200ms) CMAF chunks for ultra-low latency
- 1.8-second availability time offset (the Segment duration minus the chunk duration)
- 2.5-second target latency, larger than the 2-second Segment duration as
  [[#ll-chunked-as]] requires when more than one Representation is offered

**Example 3: Low-Latency with SegmentTimeline**

<pre>
<a href="https://livesim2.dashif.org/livesim2/segtimeline_1/chunkdur_0.5/ato_1.5/ltgt_4000/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/segtimeline_1/chunkdur_0.5/ato_1.5/ltgt_4000/testpic_2s/Manifest.mpd</a>
</pre>

This configuration adds:
- `segtimeline_1`: Enables SegmentTimeline instead of `@duration`
- Provides more precise timing information

**Example 4: Low-Latency with Multiple Periods**

<pre>
<a href="https://livesim2.dashif.org/livesim2/periods_60/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/periods_60/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd</a>
</pre>

This configuration adds:
- `periods_60`: Creates a new Period every 60 seconds
- Useful for testing Period transitions in low-latency scenarios

**Example 5: Low-Latency with UTC Timing**

<pre>
<a href="https://livesim2.dashif.org/livesim2/utc_httpisoms/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/utc_httpisoms/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd</a>
</pre>

This configuration adds:
- `utc_httpisoms`: Includes a UTCTiming element with the `http-iso` scheme and
  millisecond accuracy (`?iso&ms`), one of the schemes that
  [[#ll-so-requirements]] permits for low-latency services

**Example 6: Low-Latency Multi-Period with Continuous Timeline**

<pre>
<a href="https://livesim2.dashif.org/livesim2/continuous_1/periods_60/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd">https://livesim2.dashif.org/livesim2/continuous_1/periods_60/chunkdur_0.5/ato_1.5/ltgt_3500/testpic_2s/Manifest.mpd</a>
</pre>

This configuration adds:
- `continuous_1`: Maintains continuous timeline across Period boundaries
- Useful for testing seamless Period transitions

**Testing with dash.js Reference Player**

All livesim2 URLs can be tested directly in the dash.js reference player:

<pre>
https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html
</pre>

To test a low-latency stream:
1. Open the dash.js reference player URL above.
2. Paste any of the livesim2 MPD URLs into the "Custom DASH URL" field, or use
   one of the direct launch links below.
3. Click "Load" if the stream is not loaded automatically.
4. Enable or tune low-latency settings in the player settings if needed.
5. Monitor the latency metrics in the player's debug panel.

**Direct dash.js Launch Links for Testing**

The following links open the dash.js reference player with a pre-configured
livesim2 MPD URL and `autoLoad=true`, so playback is started directly by the
reference player. The dash.js reference player expects the MPD URL in the `stream`
query parameter. The `autoplay=true` and `muted=true` parameters are included to
permit browser autoplay policies to start playback without user interaction.

- <a href="https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html?stream=https%3A%2F%2Flivesim2.dashif.org%2Flivesim2%2Fchunkdur_0.5%2Fato_1.5%2Fltgt_3500%2Ftestpic_2s%2FManifest.mpd&autoLoad=true&autoplay=true&muted=true">Launch Basic Low-Latency (3.5s target) in dash.js</a>
- <a href="https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html?stream=https%3A%2F%2Flivesim2.dashif.org%2Flivesim2%2Fchunkdur_0.2%2Fato_1.8%2Fltgt_2500%2Ftestpic_2s%2FManifest.mpd&autoLoad=true&autoplay=true&muted=true">Launch Ultra-Low-Latency (2.5s target) in dash.js</a>
- <a href="https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html?stream=https%3A%2F%2Flivesim2.dashif.org%2Flivesim2%2Fsegtimeline_1%2Fchunkdur_0.5%2Fato_1.5%2Fltgt_4000%2Ftestpic_2s%2FManifest.mpd&autoLoad=true&autoplay=true&muted=true">Launch Low-Latency with SegmentTimeline in dash.js</a>
- <a href="https://reference.dashif.org/dash.js/latest/samples/dash-if-reference-player/index.html?stream=https%3A%2F%2Flivesim2.dashif.org%2Flivesim2%2Futc_httpisoms%2Fchunkdur_0.5%2Fato_1.5%2Fltgt_3500%2Ftestpic_2s%2FManifest.mpd&autoLoad=true&autoplay=true&muted=true">Launch Low-Latency with UTC Timing in dash.js</a>

**Key livesim2 Parameters for Low-Latency**

- `chunkdur_<dur>`: CMAF chunk duration (0.2–1.0 seconds typical)
- `ato_<offset>`: Availability Time Offset in seconds
- `ltgt_<latency>`: Target latency signalled in ServiceDescription, in milliseconds
  as an integer (for example `ltgt_3500` for 3.5 seconds)
- `segtimeline_1`: Enable SegmentTimeline
- `utc_httpisoms`, `utc_httpxsdatems`: Add a millisecond-accurate UTCTiming element
- `continuous_1`: Continuous timeline across Periods
- `periods_<dur>`: Period duration in seconds
- `timeoffset_<offset>`: Start time offset for testing catch-up

**Recommended Configurations by Use Case**

- **Standard Low-Latency (3–5s)**: `chunkdur_0.5/ato_1.5/ltgt_3500`
- **Ultra-Low-Latency (2–3s)**: `chunkdur_0.2/ato_1.8/ltgt_2500`
- **Broadcast-Style (5–10s)**: `chunkdur_1.0/ato_1/ltgt_7000`

Note: The availability time offset (`ato`) is smaller than the Segment duration.
Change request r8 recommends the Segment duration minus the chunk duration: with the
2-second Segments of `testpic_2s`, 1.5 s for 0.5-second chunks, 1.8 s for 0.2-second
chunks and 1 s for 1-second chunks.

### MPD Generator and Packager Operation ### {#ll-packager}

This clause introduces a reference DASH packager for low-latency that also adds a
period boundary at indicated times. The implementation is an example only; other
approaches <span class=modal-keyword>may</span> be used. The basic operation of the DASH packager is as follows:

- The DASH packager creates an initial MPD based on the configuration
    information in [[#ll-config-params]].
- The DASH packager acts as a slave to the ABR encoder and incoming data formats.
- The DASH packager formats and generates MPDs dynamically and ingests the
    Segments into the CDN.
- The DASH packager ensures the Segment availability times in the MPD are correct
    at the origin.

Two backward-compatible reference profiles are described in the source:
<b>Simple Live</b> (using `$Number$` and `@duration` for duration signalling, with
`@minimumUpdatePeriod` or inband MPD validity expirations) and <b>Main Live</b>
(using `$Time$` and <b>SegmentTimeline</b>). In both, each CMAF fragment generates one
DASH segment and each CMAF chunk is offered as an HTTP chunk.

Issue: A <b>Broadcast TV Profile</b> extension is explicitly deferred to a future
version in both Low-Latency CR r8 (clause 9.X.6.4.4) and r9; no
normative text exists to migrate yet. Tracked as future work (see
`rag/reports/reconcile-low-latency-r8-r9.md`).

## Client Implementation Guidelines (Informative) ## {#ll-client-guidelines}


### General ### {#ll-client-guidelines-general}

The following <span class=modal-keyword>should</span> be considered for a low-latency client implementation:

- It <span class=modal-keyword>should</span> be configurable regarding using the low-latency mode and which
    configuration to use (e.g. how aggressive it is in latency maintenance).
- Updates and considerations in the ABR logic and throughput estimation apply
    (see [[#ll-bandwidth]]).
- Start-up operations <span class=modal-keyword>should</span> be considered to maintain latency and manage
    start-up delays; joining needs to be done carefully (it is better to wait for
    the next RAP than to play out stale content).

If requested to act as a low-latency client, the client is preferably configured
with the Low-Latency Service Parameters, using parameters from different sources
of information in priority order (MPD Service Description first, then other MPD
information such as the legacy service offering, then the client's own logic).

### Connection Bandwidth Estimation ### {#ll-bandwidth}

If the connection bandwidth available for downloading media segments is lower than
the required bitrate of all the Representations being played, this leads to
reduced buffer occupancy at the player and the need for downward adaptation can be
detected straightforwardly. Excess connection bandwidth is more difficult to
observe. One possible approach could involve measuring HTTP/1.1 chunked
transfer-encoding chunks or HTTP/2 frames, provided these are of sufficient size.
If the HTTP chunk/frame structure is not visible (e.g. in a browser-based client
using the Fetch API), this estimation is harder.

### Reference Playback ### {#ll-reference-playback}

The reference playback platform is expected to support the CTA WAVE Device
Playback Specification requirements, in particular playback of low-latency and
chunked content.

## Low-Latency DASH and Multicast ## {#ll-multicast}

Note: This will be addressed in future versions.
