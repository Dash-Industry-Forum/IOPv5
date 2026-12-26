<!--
  Low-Latency Live Services — migrated from the agreed Part 4 draft r1
  (clause 6). Source document, chunk identifiers and image manifest:
  docs/reconciliation/part04/provenance.md.
  Editorial: OCR artefacts from the source DOCX were corrected; normative
  keywords (shall/should/may) preserved from the source; tables and figures
  from the source are marked as Issue placeholders pending image/table triage.
  Reconciled 2026-12-21 with the DASH-IF change request "Low-Latency Modes for
  DASH", r8 (2020-03-27): lost requirements of r8 clauses 9.X.3 to 9.X.6 are
  restored with r8's words. Every difference is in docs/reconciliation/part04/.
  Editor's candidate 0.5 (2026-12-24, editor directions D, E and G): r8
  contradictions resolved (see #ll-r8-reconciliation), availability rules for
  chunked delivery, presentation latency computation, ProducerReferenceTime
  placement and linkage, service description placement, latency control and
  failover restored. Record: docs/editor-candidate/part04-resolution-log.md.
-->

# Low-Latency Live Services # {#low-latency}

## Introduction ## {#ll-introduction}

Note: This clause is migrated from the agreed Part 4 draft (clause 6). Tables and
figures of that draft that are not reproduced in this clause are pending editorial
triage.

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

## Sources and Reconciliation of r8 ## {#ll-r8-reconciliation}

*This subclause is informative.*

This clause is based on the DASH-IF Change Request "Low-latency Modes for DASH",
revision r8 [[DASHIF-LL-R8]], published by DASH-IF and marked "Agreed" on its
cover page. Its approving body (beyond the DASH-IF Live Task Force) and an IPR
review are not recorded; the provisions taken from r8 are recorded as such in the
Part 4 requirement inventory. Later draft revisions of the Change Request are not
used as a source of requirements.

The following contradictions in r8, and between r8 and the other sources of this
Part, are resolved as shown:

<table class="data">
<thead><tr><th>Topic</th><th>r8 text</th><th>Resolution in this Part</th></tr></thead>
<tbody>
<tr><td>Presentation time anchor (9.X.5 item 4)</td><td>PTA is "@presentationTime minus @presentationTimeOffset", but the worked example uses PTA = @presentationTimeOffset</td><td>PTA is @presentationTime; the example then gives 3.5 s ([[#ll-client]])</td></tr>
<tr><td>Wall-clock anchor formula (9.X.6.2.3)</td><td>WCA = WC + (PT − PTO), without timescale</td><td>WCA = WC − (PT − PTO)/TS ([[#ll-prft]])</td></tr>
<tr><td>`prft` flags (9.X.6.2.3)</td><td>flags 8 and 16 stated both for encoding time and for capture time</td><td>flags 0: encoder time (`@type` `encoder`); flags 24: capture time (`@type` `captured`) ([[#ll-prft-linkage]])</td></tr>
<tr><td>Addressing (9.X.4.3 item 3)</td><td>SegmentTimeline with "`$Number$` and `$Time$`"</td><td>`$Number$` or `$Time$` ([[#ll-adaptation-set]])</td></tr>
<tr><td>Representation-level availability attributes (9.X.4.5 item 5)</td><td>@availabilityTimeOffset and @availabilityTimeComplete permitted per Representation; the live clause forbade attributes affecting the availability window on Representation level</td><td>The effective values shall be equal for all Representations and should be signalled on Adaptation Set level ([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general), [[#ll-chunked-as]])</td></tr>
<tr><td>@availabilityTimeComplete value (9.X.4.5 item 5, Table 3)</td><td>`FALSE` in the text, `TRUE` in Table 3</td><td>`false` ([[#ll-chunked-as]]); xs:boolean values are written in lower case</td></tr>
<tr><td>Segment Adaptation Set (9.X.4.4 item 3)</td><td>names @availabilityTimeComplete twice</td><td>@availabilityTimeComplete and @availabilityTimeOffset are absent ([[#ll-segment-as]])</td></tr>
<tr><td>UTCTiming presence and schemes (9.X.4.2 item 2)</td><td>"shall", three schemes; the earlier live clause "should", six schemes</td><td>"shall" in both clauses; the general list is in Part 2, the low-latency subset in [[#ll-so-requirements]]</td></tr>
<tr><td>Segment duration variation (9.X.4.3)</td><td>"shall not vary more than indicated in the MPD"</td><td>refers to the simple addressing tolerance of Part 2 ([[#ll-adaptation-set]])</td></tr>
<tr><td>ProducerReferenceTime level (9.X.4.3 item 1)</td><td>on the Adaptation Set; encoders write it per Representation</td><td>Adaptation Set, or every Representation with the same mapping ([[#ll-adaptation-set]])</td></tr>
<tr><td>Robustness (9.X.5 items 10 and 11)</td><td>refers to IOP v4.3 clause 4.8 that the draft did not carry</td><td>restored in [[#live-robustness]]</td></tr>
</tbody>
</table>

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

<!-- Editorial to-do: redraw the source architecture figure as Mermaid/draw.io. Original at
`Images/dashif-iop-v5-part4-draft-r1-img01.png` (pending triage). -->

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
identifier `http://www.dashif.org/guidelines/low-latency-live-v5`. The identifier
is used exactly as written in [[DASHIF-LL-R8]], including `www.`; it is compared as a
string, and no variant without `www.` is defined.

If an MPD signals conformance to this profile, it <span class=modal-keyword>shall</span> follow the requirements
and recommendations of [[#ll-so-requirements]] and the referenced clauses.

Note: A Media Presentation that signals this profile identifier, or that has a
<b>ServiceDescription</b> with `Latency@target`, is a
[low-latency service](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#low-latency-service)
in the sense of Part 2, which permits `urn:mpeg:dash:utc:http-ntp:2014` for it.
The requirements of [[#ll-so-requirements]] apply when the profile identifier is
signalled; a low-latency service without it is a legacy offering ([[#ll-legacy]]).

A legacy service offering is documented in [[#ll-legacy]]. This legacy offering
does not conform to the DASH-IF [=Low-Latency Service Offering=] profile but <span class=modal-keyword>may</span>
be used in practice. DVB Low-Latency DASH is documented in ETSI TS 103 285;
compatibility aspects are documented in [[#ll-dvb]].

### General Service Offering Requirements and Recommendations ### {#ll-so-requirements}

A [=Low-Latency Service Offering=] follows these requirements and
recommendations:

- At least one <b>ServiceDescription</b> element <span class=modal-keyword>shall</span> be present. If the MPD has no
    <b>ServiceDescription</b> element as a child of the <b>MPD</b> element, every Period
    <span class=modal-keyword>shall</span> contain one. The <b>ServiceDescription</b> <span class=modal-keyword>should</span> be a child of the <b>MPD</b>
    element, except where the service configuration changes intentionally at a Period boundary;
    a <b>ServiceDescription</b> of the new Period then carries the new values (see the last item of
    this list). `ServiceDescription@id` <span class=modal-keyword>shall</span> be present; the MPD schema of the 6th
    edition of [[!MPEGDASH]] requires it (in the 5th edition schema it is optional).
    At each level, that is, among the children of the <b>MPD</b> element and among the children of each <b>Period</b> element, at most one <b>ServiceDescription</b> element without a <b>Scope</b> element <span class=modal-keyword>should</span> be present, and at most one for each distinct <b>Scope</b>.

    Note: ISO verification pending (V-11): the precedence between a <b>ServiceDescription</b> of
    the MPD and one of the current Period is taken to be given by ISO/IEC 23009-1, in the table
    that DVB-DASH clause 10.20.3 cites as its Table 4 (clause to be verified); interim treatment:
    where a <b>ServiceDescription</b> of a Period applies, it takes effect for that Period
    ([[#ll-client]]), this Part states no other precedence rule, and the multiplicity check
    `P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS` stays a warning.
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
    The <b>Latency</b> element <span class=modal-keyword>may</span> also contain one or both of the following parameters:
    - `@max`: The service provider's indication about the maximum presentation
        latency in milliseconds. Indicates a content provider's desire for the
        content not to be presented if the latency exceeds the maximum latency.
    - `@min`: The service provider's indication about minimum presentation
        latency in milliseconds for example to avoid inconsistencies with second
        screen applications, overlays, etc.

    If present, `Latency@referenceId` <span class=modal-keyword>shall</span> be the `@id` of a
    <b>ProducerReferenceTime</b> element of the MPD. If <b>ProducerReferenceTime</b>
    elements with different `@type` values are present, `Latency@referenceId`
    <span class=modal-keyword>should</span> be present, except where the following recommendation applies.

    In a Media Presentation with more than one Period, `Latency@referenceId`
    <span class=modal-keyword>should not</span> be present in a <b>ServiceDescription</b> that is a child of the
    <b>MPD</b> element, unless the time mapping of the <b>ProducerReferenceTime</b> element
    that it identifies applies throughout the Media Presentation.

    Note: ISO verification pending (V-24): ISO/IEC 23009-1 (clause to be verified) is
    taken to leave the selection of the <b>ProducerReferenceTime</b> element, and of its
    `@type`, to the client when `Latency@referenceId` is absent, and to give no rule for
    an MPD-level `Latency@referenceId` in a Media Presentation with more than one Period;
    interim treatment: the recommendation above and the client recommendation of
    [[#ll-client]] are IOP recommendations (editor-resolved), an MPD-level
    `Latency@referenceId` in a multi-Period MPD is reported as a warning only, and the
    Part 12 statements are experimental.

    Note: `ProducerReferenceTime@id` is unique within the MPD
    ([Part 2, Producer reference time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#producer-reference-time)),
    so an MPD-level `Latency@referenceId` identifies an element of one Period only. Its time
    mapping applies throughout the Media Presentation if, in every Period, the
    <b>ProducerReferenceTime</b> elements of the same `@type` that apply to the
    Representations relate wall-clock time to the MPD timeline in the same way, for
    example when the Periods are continuous and the producer clock is not reset. Where
    `Latency@referenceId` is omitted, the client uses the applicable
    <b>ProducerReferenceTime</b> element of the current Period ([[#ll-client]]). A
    <b>ServiceDescription</b> of a Period can identify a <b>ProducerReferenceTime</b>
    element of that Period.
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

    This is a subset of the schemes permitted by
    [Part 2, Clock synchronization](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#clock-sync), with `http-ntp` added
    for [low-latency services](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#low-latency-service).
- Low latency content provides a <b>LeapSecondInformation</b> element providing
    correction for leap seconds, as required by [[#live-sync-service]]. When the timing of a future leap second becomes
    known, the <b>LeapSecondInformation</b> element <span class=modal-keyword>should</span> be updated to include
    `@nextLeapChangeTime` and `@nextAvailabilityStartLeapOffset` attributes with
    sufficient notice for players to receive the information before it is needed.
    Such an update <span class=modal-keyword>should not</span> be made less than 24 hours after a previous leap
    second has occurred to ensure that players have time to process the previous
    leap second. For more details, refer to [[#ll-leap-second]].
- Inband Event Streams carrying MPD validity expiration events as defined in
    [[#live-segment-based]] <span class=modal-keyword>should</span> be present. If used, `@value` <span class=modal-keyword>shall</span> be set to `1`.
    Other `@value` codes of the `urn:mpeg:dash:event:2012` scheme identify other
    kinds of MPD events [[MPEGDASH]] (the codes were not checked in this edition);
    an <b>InbandEventStream</b> with such a code is not an MPD validity expiration
    event stream.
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
- Where seamless presentation across a Period boundary is intended, the <b>ServiceDescription</b> parameters (`Latency`, `PlaybackRate`) that apply on both sides of the boundary <span class=modal-keyword>should</span> be the same [[DVBDASH]] (clause 11.18.3).

    This does not prevent an intended change of the latency or of other service
    parameters at a Period boundary: the service signals the new values in a
    <b>ServiceDescription</b> of the new Period, and clients can apply them from the start
    of that Period ([[#ll-client]]), subject to the precedence between the MPD level and
    the Period level noted there.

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

- It <span class=modal-keyword>shall</span> include at least one <b>ProducerReferenceTime</b> element, placed as specified in [Part 2, Producer reference time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#producer-reference-time).
    The rules of that clause on the placement, the uniqueness of `@id`, the format
    of `@wallClockTime`, the value of `@presentationTime`, the consistency of the
    mapping with the Segments and the use of edit lists apply. In addition, the
    following constraints apply in a [=Low-Latency Adaptation Set=]:
    - `@type`: <span class=modal-keyword>shall</span> be set either to `encoder` or `captured`.
    - A <b>UTCTiming</b> element that is identical to one present in the MPD <span class=modal-keyword>shall</span> be
        present and is used for deriving the value of `@wallClockTime`.
    - `@wallClockTime`: <span class=modal-keyword>shall</span> be present and provide the value at the
        `@presentationTime`.
    - `@wallClockTime` <span class=modal-keyword>should</span> be expressed in UTC (`Z`), whatever the scheme of the <b>UTCTiming</b> element.
    - `@inband` <span class=modal-keyword>may</span> be set to `false` or `true`.
    - For more details refer to [[#ll-prft]] and [[#ll-prft-linkage]].
- A [=Low-Latency Adaptation Set=] <span class=modal-keyword>shall</span> be either a [=Low-Latency Segment
    Adaptation Set=] or a [=Low-Latency Chunked Adaptation Set=].
- One of the two <span class=modal-keyword>shall</span> be present:
    - the <code><b>SegmentTemplate</b>@duration</code> attribute and the
        <code><b>SegmentTemplate</b>@media</code> with `$Number$`, or
    - the <b>SegmentTimeline</b> element and the <code><b>SegmentTemplate</b>@media</code>
        with `$Number$` or `$Time$`.

The segment duration <span class=modal-keyword>shall not</span> vary more than permitted for the addressing mode by [Part 2, Simple addressing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing) and [Part 2, Explicit addressing](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#explicit-addressing). These limits are specified in [Part 2, Simple addressing inaccuracy](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing-inaccuracy) and [Part 2, Segment durations](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-durations).

#### Linkage of ProducerReferenceTime and `prft` Boxes #### {#ll-prft-linkage}

A <b>ProducerReferenceTime</b> element and a `prft` box describe the same time
mapping when the `prft` box is carried in a Segment of a Representation to which
the element applies, the `reference_track_ID` of the box is the track of that
Representation, and the `flags` of the box correspond to `@type`. The
correspondence is that of [[DASHIF-LL-R8]] (clauses 9.X.6.2.3 and 9.X.6.3.2):
`flags` equal to 0, the time at which the sample was input to the encoder, for
`encoder`, and `flags` equal to 24 (the flag values 8 and 16 both set), the
capture time, for `captured`. Other `flags` values, for example 1, 2 and 4, which
implementations define or write for the encoder output time and for the times at
which the movie fragment is finalized or written, are not assigned to `encoder` or
`captured` by [[DASHIF-LL-R8]]; this Part does not declare them invalid. No `flags`
value is specified for `application`.

The offsets of an element and of a `prft` box, the criterion for the same mapping
(within the duration of one sample), the requirement that both describe the same
mapping, and the constraints on the `media_time` and the version of the box are
specified in [Part 2, Producer reference time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#producer-reference-time).

If `@inband` is `true`, the Representations <span class=modal-keyword>shall</span> carry `prft` boxes.

The `flags` of these `prft` boxes <span class=modal-keyword>should</span> correspond to `@type` as specified above, that is, as in [[DASHIF-LL-R8]].

Note: ISO verification pending (V-10): the correspondence above, `flags` 0 for `encoder`
and 24 for `captured`, is taken from [[DASHIF-LL-R8]] and assumed to agree with the
semantics of the `flags` of the Producer Reference Time Box in [[ISOBMFF]] (clause to be
verified), which may also give a value for `application` and a meaning to other values;
interim treatment: the presence of the `prft` boxes is required, while the correspondence of
their `flags` to `@type` is a recommendation, not a requirement, until the ISO semantics are
verified; conformance checks accept 0 for `encoder` and 24 for `captured`, report other
values for information only and do not fail content on them, and no value is specified for
`application`.

Note: How the `media_time` of a `prft` box relates to edit lists is not settled by the text available
to the editors; the constraint and its interim treatment are in
[Part 2, Producer reference time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#producer-reference-time),
which carries the ISO verification note V-20.

Note: With `@presentationTime` equal to `@presentationTimeOffset` (recommended in
[Part 2, Producer reference time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#producer-reference-time)) the mapping is
anchored at the start of the Period.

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
        - `@marker` is set to `true`.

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

- Every Representation is offered as a low-latency chunked Representation
    [[DASHIF-LL-R8]]. For this, the [effective availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset) <span class=modal-keyword>shall</span> be greater than zero, <span class=modal-keyword>shall</span> be smaller
    than the maximum Segment duration of the Representation, and <span class=modal-keyword>shall</span> be such
    that the maximum Segment duration minus the effective
    `@availabilityTimeOffset` is smaller than the target latency; it is the
    same for every Representation ([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)).

    Note: ISO verification pending (V-55): the effective values used here add the `@availabilityTimeOffset` of the <b>BaseURL</b> elements used to the value of the segment information, as decided by the editor (ED-12 supplement D5); whether ISO/IEC 23009-1 computes them in the same way is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).

    Note: ISO verification pending (V-56): which levels and mechanisms contribute to the effective availability time offset used here is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).

    Note: ISO verification pending (V-57): the treatment of `INF` and of an explicit 0 in the effective availability time offset used here is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).
- The effective `@availabilityTimeComplete` <span class=modal-keyword>shall</span> be `false` for every Representation, so that the Segments have [chunked availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-complete).

    Note: ISO verification pending (V-58): which `@availabilityTimeComplete` applies on a delivery path is not yet verified ([Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)).
- `@availabilityTimeOffset` and `@availabilityTimeComplete` <span class=modal-keyword>should</span> be signalled
    on the Adaptation Set level or above, including the low-latency <b>BaseURL</b>, and
    `@availabilityTimeComplete` <span class=modal-keyword>should</span> be signalled on one element only for each
    delivery path. The effective values follow the
    rules of [Part 2, Availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset).

The bound on the effective `@availabilityTimeOffset` refers to the maximum Segment duration. The Segment availability start time without adjustment of a Media Segment is the effective availability start time plus the segment end point of the Media Segment on the MPD timeline, and its adjusted Segment availability start time is that time minus the effective `@availabilityTimeOffset` ([Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)). For a Segment whose duration is shorter than the effective `@availabilityTimeOffset`, for example the last Segment of a Period, the adjusted Segment availability start time is earlier than the Segment availability start time without adjustment minus the Segment duration, which is the wall-clock time that corresponds to the start of the Segment on the MPD timeline. A client <span class=modal-keyword>should not</span> request such a Segment before its Segment availability start time without adjustment minus its duration, that is, it applies the effective `@availabilityTimeOffset` to a Segment only up to the duration of that Segment. This limits when the client requests the Segment; it does not change the Segment availability times of [[!MPEGDASH]] and Part 2.

Note: The origin can still receive earlier requests from clients that do not apply this limit; it
then holds them until the media is produced. Services can avoid this by an effective
`@availabilityTimeOffset` smaller than the duration of every Segment.

Note: Availability time offsets are additive (IOPv5 editor decision ED-12 supplement D5). Where a
Low-Latency Chunked Adaptation Set gives `@availabilityTimeOffset` both on the segment information
and on the low-latency <b>BaseURL</b>, the bounds above apply to their sum, the
[effective availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)
of the path; for example 1.5 s on the <b>SegmentTemplate</b> and 0.75 s on the <b>BaseURL</b> give
2.25 s, which is not smaller than a Segment duration of 2 s. The same effective value is used for
the adjusted Segment availability start times, the live edge ([[#live-edge]]) and the request
limit for short Segments above.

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

- The client <span class=modal-keyword>shall</span> compute the presentation latency within each Period based on
    a wall-clock anchor WCA and a presentation time anchor PTA, determined as
    follows:
    - If a <b>ProducerReferenceTime</b> element ([[#ll-adaptation-set]]) applies to
        the Representation: the client <span class=modal-keyword>shall</span> use a <b>UTCTiming</b> element
        contained in it for clock synchronization; WCA is its `@wallClockTime`; PTA
        is its `@presentationTime`; and TS is the `@timescale` of the
        Representation. If `@inband` is `true`, the client <span class=modal-keyword>should</span> use the `prft`
        boxes of the Segments to re-verify the mapping ([[#ll-prft-linkage]]).
        The client <span class=modal-keyword>should</span> use the <b>ProducerReferenceTime</b> element identified by `Latency@referenceId` of the applicable <b>ServiceDescription</b> if that element is in the current Period, and otherwise, in particular when `Latency@referenceId` is absent, the <b>ProducerReferenceTime</b> element of the current Period that applies to the Representation, with the `@type` of the identified element or, without `Latency@referenceId`, with the `@type` that the client selects ([[#ll-so-requirements]]).

        Note: ISO verification pending (V-24): ISO/IEC 23009-1 (clause to be verified) is
        taken to let the client select the <b>ProducerReferenceTime</b> element, and its
        `@type`, when `Latency@referenceId` is absent; interim treatment: the selection
        above is an IOP recommendation (editor-resolved), and the Part 12 statement is
        experimental.
    - Otherwise (legacy content, [[#ll-legacy]]): WCA is the Period start in
        wall-clock time, i.e. the sum of the
        [effective availability start time](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#dynamic-services)
        (<code><b>MPD</b>@availabilityStartTime</code> with the offset of the
        <b>LeapSecondInformation</b> element applied) and the start of the Period, and PTA
        is the `@presentationTimeOffset` of the Representation.
    - The presentation latency PL, in seconds, of a presentation time PT that is
        presented at the wall-clock time WC is `PL = (WC − WCA) − (PT − PTA)/TS`.

    Example: With a `@timescale` of 20, `@presentationTimeOffset` and
    `@presentationTime` of 1000, a `@wallClockTime` of 20:15:00 and a sample
    with presentation time 4740 presented at 20:18:10.5, PL = 190.5 s −
    (4740 − 1000)/20 s = 190.5 s − 187 s = 3.5 s.
- At a Period boundary, the client <span class=modal-keyword>should</span> continue latency control without resetting its playback position, using the WCA and PTA of the new Period as specified above. If the producer time mappings of the two Periods are not continuous, the presentation latency computed with the anchors of the new Period can differ from that before the boundary although the playback position is unchanged; the client then returns to the target latency by its latency control ([[#ll-latency-control]]). A client is not required to respond to a change of the latency parameters of the <b>ServiceDescription</b> during the presentation of a Period [[DVBDASH]] (clause 10.20.4); it <span class=modal-keyword>may</span> apply the parameters that apply to the new Period from its start.
- The client <span class=modal-keyword>shall</span> implement means to support the service description functionality
    (either in the DASH client signaled through MPD or by the means of an API,
    precedence is implementation specific). The parameter interpretation is as
    follows:
    - When consuming in live mode, the client <span class=modal-keyword>should</span> play the content within a
        tolerance of 500 ms of the target latency, computed as above, taking into
        account its own capabilities, the network conditions and the past
        streaming performance. DASH-IF low-latency clients <span class=modal-keyword>should</span> implement the
        presentation time target and constraints of clause 10.20.4 of the DVB-DASH
        specification [[DVBDASH]].
    - A <b>ServiceDescription</b> whose <b>Scope</b> the client does not recognize is
        ignored ([[#ll-so-requirements]]). A <b>ServiceDescription</b> that is a child of the <b>MPD</b> element applies to the whole Media Presentation, and one that is a child of a <b>Period</b> element applies to that Period only [[DVBDASH]] (clause 10.20.3); the precedence between the two levels is that of [[!MPEGDASH]] (clause to be verified). The MPD level is recommended ([[#ll-so-requirements]]). A <b>ServiceDescription</b> of a Period is used where the service configuration changes intentionally at a Period boundary, and where it applies, it takes effect for that Period; beyond this, the precedence is pending verification (V-11, noted in [[#ll-so-requirements]]), and deployed clients differ in how they resolve the two levels.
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

    Note: The offset that compensates the Segment availability times is the
    [effective availability time offset](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-offset)
    of the delivery path used, the sum of the applicable values (ED-12 supplement D5), and the
    completeness is the effective availability time completeness of that path.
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
    latency. For more details, refer to [[#ll-failover]] and [[#live-robustness]].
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

The following recommendations of r8 [[DASHIF-LL-R8]] (clauses 9.X.1, 9.X.6 and
9.X.7) are kept as guidance: HTTPS is used for all requests; one Representation
with more frequent random access points can be offered to support fast joining;
and with `$Time$` addressing, a client relies on the <b>SegmentTimeline</b> rather
than on nominal Segment durations.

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
support measuring [=End-to-End Latency=] (EEL) (`@type="captured"`) and one to measure
[=Encoder-Display Latency=] (EDL) (`@type="encoder"`).

If the Representations carry `prft` boxes, a packager can derive the
<b>ProducerReferenceTime</b> element from them. A `prft` box with `flags` equal
to 0 expresses the time at which the sample entered the encoder (`@type`
`encoder`); a `prft` box with `flags` equal to 24 (8 and 16 set) expresses the
capture time (`@type` `captured`), as in [[DASHIF-LL-R8]] (the ISO verification of
the `flags` semantics is pending, see [[#ll-prft-linkage]]). To signal the element at the
`@presentationTimeOffset` (PTO) of the Representation, the packager:

- takes the wall-clock time WC and the presentation time PT of one `prft` box;
- derives the wall-clock time that corresponds to the PTO as
    `WCA = WC − (PT − PTO)/TS`, with TS the `@timescale` of the Representation;
- writes WCA as `@wallClockTime` in `xs:dateTime` format and PTO as
    `@presentationTime`.

Note: This corrects the formula of r8 (clause 9.X.6.2.3), which adds the
difference and omits the timescale, and the statement of the `flags` values
([[#ll-r8-reconciliation]]).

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

Note: Fast Switching Adaptation Set generation and signalling is not specified in
this edition. Reconciliation against Low-Latency CR r8/r9 found no new normative construct:
both CRs specify resynchronization via the existing <b>Resync</b> element (see
[[#ll-resync]]) rather than a distinct "Addressable Resync Representation". The
ARR concept is retained only as a forward-looking term pending MPEG-DASH.

The following sequence illustrates fast tune-in (redrawn as Mermaid from the
corresponding figure of the source draft).

<figure class="diagram" style="max-width:100%;overflow-x:auto;">
<pre class=mermaid>
%%{init: {'theme':'neutral','themeVariables':{'fontSize':'18px','fontFamily':'system-ui, Segoe UI, Arial, sans-serif','actorBkg':'#eef3f8','actorBorder':'#33475b','signalColor':'#333','noteBkgColor':'#fff7e6','noteBorderColor':'#c9a227','noteTextColor':'#1b1f24'},'sequence':{'useMaxWidth':false,'mirrorActors':false,'messageFontSize':16,'actorFontSize':18}}}%%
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

<!-- Editorial to-do: migrate the configuration-parameter tables (Tables 1-4 of r8) once
tables are triaged; r8 Table 3 "availabilityTimeComplete TRUE" is not carried (see #ll-r8-reconciliation). -->
For [=Low-Latency Segment Adaptation Set=]s, the chunk duration is identical to
the Segment Duration, which is at most 50% and preferably at most 30% of the
target latency ([[#ll-segment-as]]). For [=Low-Latency Chunked Adaptation Set=]s
with multiple Representations whose Segment Duration is not smaller than the
target latency, a Representation is added whose bitrate is the lowest of the
Adaptation Set and whose chunks create Resync Marker Points ([[#ll-chunked-as]]).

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
  -write_prft 1 \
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
  option; it is not needed for producer reference time signalling when
  `-write_prft 1` is used and is therefore not in the skeleton.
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
<b>Representation</b> elements, not in the <b>AdaptationSet</b>, with the same mapping in
every Representation; this meets the [=Low-Latency Adaptation Set=] requirement of
[[#ll-adaptation-set]]. FFmpeg also places the <b>SegmentTemplate</b>, with
`@availabilityTimeOffset` and `@availabilityTimeComplete`, in each Representation;
the values are the same for every Representation, as
[Part 2, Segment availability](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-availability-general)
requires, but the recommendation to signal them on the Adaptation Set is not met.
FFmpeg also does not write the low-latency profile identifier, a <b>PlaybackRate</b>
element unless `-min_playback_rate`/`-max_playback_rate` are set, a
<b>LeapSecondInformation</b> element or MPD validity expiration events; these have to be
added by other workflow components.

**Example 1: Basic Low-Latency Chunked DASH with $Number$ addressing**

This example creates a low-latency DASH stream with 1.5-second segments, 0.5-second
chunks, and simple `$Number$` addressing. At 30 frames per second a GOP of 45 frames
makes every Segment start with a key frame. The inputs are read in real time (`-re`):
without it, FFmpeg produces the media faster than real time, and the
<b>ProducerReferenceTime</b> and the Segment availability times in the MPD do not
match the wall-clock time at which the Segments are produced:

<pre>
ffmpeg -hide_banner -y \
  -re -f lavfi -i "testsrc2=size=1280x720:rate=30" \
  -re -f lavfi -i "sine=frequency=1000:sample_rate=48000" \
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
SegmentTimeline FFmpeg writes no @availabilityTimeOffset, but with `-streaming 1` and
`-ldash 1` it writes @availabilityTimeComplete `false`. The MPD therefore does not meet
[[#ll-chunked-as]] (effective @availabilityTimeOffset greater than zero) or
[Part 2, Availability time complete](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#availability-time-complete)
(`false` only with an effective @availabilityTimeOffset greater than zero), and has to
be corrected after FFmpeg, for example by adding @availabilityTimeOffset equal to the
Segment duration minus the chunk duration (here 1.5 s) on the Adaptation Set.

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
needs faster hardware or lower resolutions to run as a live encoder. It uses a
SegmentTimeline with `-streaming 1` and `-ldash 1` like Example 2, so its MPD has to be
corrected in the same way (@availabilityTimeOffset 1 s).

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

As in Example 2, the MPD has @availabilityTimeComplete `false` without
@availabilityTimeOffset, for video and audio, and has to be corrected after FFmpeg.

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

As in Example 2, the video Adaptation Set has @availabilityTimeComplete `false`
without @availabilityTimeOffset and has to be corrected after FFmpeg (@availabilityTimeOffset 1 s).
The unchunked audio Adaptation Set (`frag_type=none`) has neither attribute, as a
[=Low-Latency Segment Adaptation Set=] requires; its 1 s Segments are within 30 % of the
target latency of 3.5 s ([[#ll-segment-as]]).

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

Note: A <b>Broadcast TV Profile</b> extension (issue #88) is explicitly deferred to a future
version in both Low-Latency CR r8 (clause 9.X.6.4.4) and r9; no
normative text exists to migrate yet. Tracked as future work.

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

### Latency Control ### {#ll-latency-control}

A low-latency client keeps the presentation latency ([[#ll-client]]) close to
the target latency of the service description:

- If the latency exceeds the target by more than the tolerance, the client
    increases the playback rate, within the `PlaybackRate@max` of the service
    description, or seeks forward to a Resynchronization Point when the
    difference is too large to be recovered by the playback rate (catch-up).
- If the latency falls below the target (for example after a buffer refill), or
    below `Latency@min`, the client decreases the playback rate, within
    `PlaybackRate@min`.
- If the latency exceeds `Latency@max`, the client resynchronizes at the live
    edge, for example by joining at the next Resynchronization Point or the next
    Segment, and informs the application.
- Playback rate changes are applied gradually so that they are not perceived,
    as described for DVB-DASH clients in clause 10.20.6 of [[DVBDASH]].
- At a Period boundary, the client keeps its playback position and computes the
    latency with the anchors of the new Period ([[#ll-client]]). If the producer time
    mapping changes at the boundary, or the <b>ServiceDescription</b> that applies to
    the new Period has another target, the latency control above brings the latency to
    the target that applies to the new Period.

### Failover ### {#ll-failover}

After a loss of connectivity, a buffer underrun or HTTP errors
([[#live-robust-http]]), a low-latency client:

- re-synchronizes its clock if the errors indicate a clock error
    ([[#live-sync-client]]);
- requests the Segment that contains the live edge and uses the
    Resynchronization Points ([[#ll-resync]]) to resume close to the target
    latency instead of presenting stale media;
- switches to a Representation with lower bandwidth or more frequent
    Resynchronization Points, if available;
- refreshes the MPD if the failure persists, since the service can have
    signalled a new Period or the end of the service ([[#live-mpd-last-segment]]).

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
