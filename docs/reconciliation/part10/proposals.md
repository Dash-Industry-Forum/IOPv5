# Part 10: text of the earlier draft that is not in the published version

The earlier draft (Working Draft 0.4) shared almost no text with DASH-IF IOP-10 v5.0.0. All of it is kept here word for word, clause by clause, for the Working Group. Only the markup of modal verbs was removed. Nothing in this file is agreed.

The draft named these sources in a comment: `Dash-Industry-Forum/DASH-IF-IOP`, branch `v5-old-draft`, files `40-Features.inc.md` and `65-AdInsertion.inc.md`. It did not say which sentence came from which file. The cross-references to Parts 4 and 5 and the section on timed metadata tracks were added later (its change history, version 0.3). The DVB notes name no origin.

"Suggestion" is the view of the person who did the conversion, not a decision.

## P01 Scope (`#scope`)

**Suggestion:** Not needed. Published clause 1 has its own scope. The two list entries on Part 4 and Part 5 could become informative cross-references in clause 1 when those parts are published again. The first paragraph and the DVB note need no place if the callback and DVB texts below are not accepted.

**Text:**

> This document specifies DASH-IF IOP v5 Part 10: <b>Events</b>. Event signalling
> and processing, including MPD events, inband events, timed metadata tracks, and
> DASH Callback events.
>
> This part defines the general event model and the requirements for event
> signalling that are common across service types. Service-type-specific event
> requirements are defined in:
>
> - <b>Part 4</b> (Live and Low-Latency Services) — MPD validity expiry events and
>     inband MPD update signalling for live services.
> - <b>Part 5</b> (Ad Insertion and Content Replacement) — SCTE-35 cue message
>     events, DASH Callback events for ad tracking, and ad-insertion event
>     stream constraints.
>
> Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" profile) defines its own
> constraints on event signalling, including mandatory support for the
> `urn:mpeg:dash:event:2012` MPD validity expiry event and DVB-specific
> application-signalling event streams (e.g. programme metadata and SCTE-35 cue
> messages carried per DVB conventions). Alignment notes with DVB-DASH are
> provided in the relevant clauses below.

## P02 References (`#doc-references`)

**Suggestion:** Not needed. Published clause 2 has its own list. Parts 2, 4, 5 and 12 are needed only if a proposal below that cites them is accepted.

**Text:**

> The following referenced documents are necessary for the application of this
> part:
>
> - ISO/IEC 23009-1 [[!MPEGDASH]].
> - ISO/IEC 23000-19 [[!MPEGCMAF]].
> - DASH-IF IOP v5 Part 2, *Core Principles and CMAF Mapping*.
> - DASH-IF IOP v5 Part 4, *Live and Low-Latency Services*.
> - DASH-IF IOP v5 Part 5, *Ad Insertion and Content Replacement*.
> - DASH-IF IOP v5 Part 12, *Conformance and Reference Tools*.

## P03 Terms and Definitions (`#terms`)

**Suggestion:** Clause 3.1 (Terms). The published clause defines only "ABR encoder", a term that the text does not use, and none of these three. To check first: this draft calls a timed metadata track "a CMAF track", published clause 9.1 says "ISOBMFF metadata tracks".

**Text:**

> Terms and definitions are inherited from ISO/IEC 23009-1, ISO/IEC 23000-19, and
> Part 2 unless defined in this part.
>
> : <dfn export>MPD event</dfn>
> :: An event carried in the MPD as an <b>Event</b> element within an <b>EventStream</b>
>     element at Period level.
>
> : <dfn export>inband event</dfn>
> :: An event carried in a Media Segment as an ISO BMFF `emsg` box.
>
> : <dfn export>timed metadata track</dfn>
> :: A CMAF track carrying timed metadata samples, delivered as a DASH
>     Representation with `@mimeType="application/mp4"`.

## P04 DASH Events Overview (`#events-overview`)

**Suggestion:** Clause 4 or 6.1, as informative text. Two sentences are new requirements for services: `emsg` boxes at the very beginning of the Segment, and the MPD Validity Expiration event first. Compare them with ISO/IEC 23009-1 before proposing them, so that this part does not repeat or change the standard. The placement of `emsg` boxes also touches low-latency chunks (published clause 6.2.2.1 speaks of chunk boundaries).

**Text:**

> DASH events are messages having type, timing and optional payload. They can
> appear either in the MPD (as a Period-level <b>EventStream</b> element) or inband,
> as ISO BMFF boxes of type `emsg`. The `emsg` boxes shall be placed at the very
> beginning of the Segment, i.e. prior to any media data, so that a DASH client
> needs a minimal amount of parsing to detect them.
>
> DASH defines events that are processed directly by a DASH client:
>
> - <b>MPD Validity Expiration</b> — signals that the current MPD snapshot is no
>     longer valid and a new MPD must be fetched. See [[#inband]] and Part 4
>     (Section "MPD- and Segment-based Live Service Offering").
> - <b>MPD Patch</b> — provides an XML patch that can be applied to the client's
>     in-memory representation of the MPD.
> - <b>MPD Update</b> — provides a complete new MPD snapshot.
>
> User-defined events are also possible. The DASH client does not process these
> directly — they are passed to an application, or discarded if there is no
> application willing or registered to process these events. A possible client API
> would allow an application to register callbacks for specific event types,
> triggered when the DASH client parses the `emsg` box in a Segment or the
> <b>Event</b> element in the MPD. User-defined events can, for example, be used to
> signal cue messages such as SCTE-35 in an ad-insertion context (see Part 5,
> Section "IF-3 Opportunity Metadata and SCTE-35 MPD Events").
>
> If several `emsg` boxes are present in a Segment and one of them is the MPD
> Validity Expiration event, the `emsg` carrying it shall always appear first.

## P05 Update Signaling via In-Band Events (`#inband`)

**Suggestion:** Part 4 (live services), not Part 10: it is about MPD updates, and the Part 4 draft already has a clause on inband events for MPD validity expiry. The Part 4 editor should compare the two. The paragraph "Services shall define `MPD@minimumUpdatePeriod=0`" must stay limited to services that use this method; the limit is in the second paragraph only. If the text stays in Part 10, it would be a new clause after 6.2.6, and Table 10-1 (scheme `urn:mpeg:dash:event:2012`) could point to it. The limit "a `@value` of 1 or 3" is also new.

**Text:**

> Services may signal the MPD validity duration by embedding in-band messages
> into Representations instead of specifying a fixed validity duration in the MPD.
> This allows services to trigger MPD refreshes at exactly the desired time and to
> avoid needless MPD refreshes.
>
> This clause only applies to services and clients that use in-band MPD validity
> signaling. For the complete requirements on MPD updates and snapshot validity in
> live services, see Part 4 (Section "Live Service Offering including MPD Updates").
>
> Services shall define `MPD@minimumUpdatePeriod=0` and add an in-band event
> stream to every audio Representation or, if no audio Representations are
> present, to every video Representation. The in-band event stream may also be
> added to other Representations. The in-band event stream shall be identical in
> every Representation where it is present.
>
> The in-band event stream shall be signaled on the adaptation set level by an
> <b>InbandEventStream</b> element with `@schemeIdUri="urn:mpeg:dash:event:2012"` and
> a `@value` of 1 or 3, where:
>
> * A value of `1` indicates that in-band events only extend the MPD validity
>     duration.
> * A value of `3` indicates that in-band events also contain the updated MPD
>     snapshot when updates occur.
>
> Services shall update <code><b>MPD</b>@publishTime</code> to a unique value after every MPD
> update.
>
> Note: <code><b>MPD</b>@publishTime</code> is merely a version label. The value is not used in
> timing calculations.
>
> <div class="example">
> Using in-band signaling and `MPD@minimumUpdatePeriod=0`, each Media Segment
> increases the validity period of the MPD by the duration of the Media Segment
> by default. When a validity event arrives, it carries the validity end timestamp
> of the MPD, enabling the client to determine when a new MPD refresh is needed.
> </div>
>
> Services shall emit in-band events as `emsg` boxes to signal the MPD validity
> duration using the following logic:
>
> * Lack of an in-band MPD validity event in a Media Segment indicates that an
>     MPD that was valid at the start of the Media Segment remains valid up to the
>     end of the Media Segment.
> * The presence of an in-band MPD validity event in a Media Segment indicates
>     that the MPD with <code><b>MPD</b>@publishTime</code> equal to the event's `publish_time`
>     field remains valid up to the event start time.
>
> The in-band events used for signaling MPD validity duration shall have
> `schemeIdUri` and `value` matching the <b>InbandEventStream</b> element. Clients
> shall not use in-band events for MPD validity update signaling if these fields
> on the events do not match the <b>InbandEventStream</b> element or if the
> <b>InbandEventStream</b> element is not present in the MPD.
>
> In-band events with `value=3` shall provide an updated MPD in the event's `mpd`
> field as UTF-8 encoded text without a byte order mark.
>
> Clients may perform MPD refreshes or process an event-embedded MPD immediately
> upon reading the event, without waiting for the moment signaled by the event
> timestamp. Services shall ensure that an updated MPD is available and valid
> starting from the moment a validity event is signaled.
>
> Multiple Media Segments may signal the same validity update event (identified
> by a matching `id` field on the event), enabling the signal to be delivered
> several segments in advance of the MPD expiration.
>
> In-band MPD validity events shall not be signaled in a static MPD but may be
> present in the Media Segments referenced by a static MPD, in which case they
> shall be ignored by clients.
>
> Note: The above may happen when a live service is converted to an on-demand
> service for catchup/recording purposes.
>
> Note: DVB-DASH [[DVBDASH]] mandates support for the
> `urn:mpeg:dash:event:2012` in-band MPD validity expiry event, consistent with
> the signalling defined in this clause, and requires DVB-DASH Live players to
> react by fetching an updated MPD. Services should confirm they set
> `MPD@minimumUpdatePeriod=0` and populate the <b>InbandEventStream</b> element
> exactly as required by this clause to remain compatible with DVB-DASH players.

## P06 MPD Events (`#mpd-events`)

**Suggestion:** Mostly covered by published clause 7.1. One new requirement: "The `@timescale` attribute shall be present if ... are used". It is stricter than the published text ("should be set, otherwise it is inferred to be 1"). The references to Part 5 and DVB could become informative notes in 7.3.

**Text:**

> In addition to tracking events (e.g. ad starts, quartile tracking), a server
> may also need to signal additional metadata to the application. There is no need
> for a generic DASH client to implement this functionality directly — it is enough
> to provide opaque information that the client passes to an external module. The
> <code><b>Event</b>@schemeIdUri</code> provides the addressing mechanism, while MPD events allow
> opaque payloads to be embedded in the MPD.
>
> MPD events shall be carried in <b>EventStream</b> elements at Period level. Each
> <b>EventStream</b> element shall carry a `@schemeIdUri` that identifies the event
> type. The `@timescale` attribute shall be present if <code><b>Event</b>@presentationTime</code> or
> <code><b>Event</b>@duration</code> are used.
>
> For ad-insertion cue messages (e.g. SCTE-35), see Part 5 (Section "IF-3
> Opportunity Metadata and SCTE-35 MPD Events") for the specific requirements on
> MPD event stream signalling.
>
> Note: DVB-DASH [[DVBDASH]] defines its own application-signalling and
> programme-metadata event streams (using DVB-specific `@schemeIdUri` values
> distinct from the SCTE-35 signalling referenced above) for carrying DVB SI-like
> metadata within the MPD. Services offering DVB-DASH-compatible programme
> metadata or ad-cue signalling should consult ETSI TS 103 285 clause 9 for the
> complete set of required event stream descriptors, in addition to the SCTE-35
> requirements in Part 5.

## P07 DASH Callback Events (`#callback-events`)

**Suggestion:** A new clause next to clause 10, where Table 10-1 lists the callback scheme without any explanation. Part 5 (IF-6) says that the callback scheme "is specified in Part 10", so either this text comes back or Part 5 points to ISO/IEC 23009-1.

**Text:**

> DASH Callback events, defined in ISO/IEC 23009-1, are a simple native
> implementation of time-based impression reporting (e.g. quartiles). A callback
> event is a promise by the DASH client to issue an HTTP GET request to a provided
> URL at a given offset from `PeriodStart`. The body of the HTTP response is
> ignored. Callback events may be signaled as either MPD events or inband events.
>
> For ad tracking and measurement using DASH Callback events in an ad-insertion
> context, see Part 5 (Section "IF-8 Ad Tracking and Measurement").

## P08 Timed Metadata Tracks (`#timed-metadata`)

Heading only; the text is in the next three entries.

## P09 General (`#timed-metadata-general`)

**Suggestion:** Clause 9.3 (Common use-cases) could take the examples. The first example, subtitle and caption data, conflicts with the last note of the draft clause "Timing", which gives text tracks to Part 9.

**Text:**

> Timed metadata tracks carry time-aligned metadata samples as CMAF tracks
> delivered as DASH Representations. They are used for metadata that must be
> precisely synchronized with media playback, such as:
>
> - Subtitle and caption data (see Part 9 for text-specific requirements).
> - Dynamic metadata for HDR/WCG content.
> - Application-specific metadata (e.g. chapter markers, interactive overlays).
> - Accessibility metadata.

## P10 Signalling (`#timed-metadata-signalling`)

**Suggestion:** Clause 9.2.5. To resolve first: the published text makes the Role element optional and forbids the value "main"; the draft says "should carry a Role descriptor". The published text also requires a single Representation in a single Adaptation Set and defines a descriptor (`urn:dashif:events:metadataconfiguration:2022`) that the draft does not know.

**Text:**

> A timed metadata Representation shall use `@mimeType="application/mp4"` and
> shall carry a `@codecs` string identifying the metadata format.
>
> The <b>AdaptationSet</b> containing timed metadata Representations shall carry a
> `@mimeType="application/mp4"` and should carry a <b>Role</b> descriptor indicating
> the purpose of the metadata (e.g. `urn:mpeg:dash:role:2011` with value
> `supplementary`, `caption`, `subtitle`, or `description`).

## P11 Timing (`#timed-metadata-timing`)

**Suggestion:** Clause 9.2.2. The requirements on Period boundaries (samples aligned, metadata split at the boundary) are new and need a technical decision. The note on the border between Part 9 and Part 10 is useful in clause 1 or 9.1.

**Text:**

> Timed metadata tracks shall follow the same timing model as media tracks in
> the same Period. The `@presentationTimeOffset` and `@timescale` attributes
> shall be consistent with the Period timing as defined in Part 2.
>
> Timed metadata samples shall be aligned with the Period boundaries. Metadata
> that spans a Period boundary shall be split at the boundary, with each part
> carried in the respective Period.
>
> Note: The ownership boundary between timed metadata tracks (Part 10) and
> text/subtitle tracks (Part 9) is defined by the `@mimeType`: text tracks use
> `application/mp4` with IMSC1 or WebVTT codecs and are governed by Part 9;
> other timed metadata tracks are governed by this part.

## P12 Open Issues and Work Items (`#open-issues`)

**Suggestion:** Not specification text. The open rows (conformance mapping for Part 12, a validator for Part 10, MPD Patch events, border between Part 10 and Part 11) should become GitHub issues.

**Text:**

> <table class="data">
>   <caption>Part 10 open issues and topics to progress.</caption>
>   <thead><tr><th>Topic<th>Status<th>Next action
>   <tbody>
>     <tr><td>Cross-part alignment<td>Partial<td>Cross-references to Part 4 (MPD update timing) and Part 5 (SCTE-35, ad tracking) added as plain-text section references. Verify section names once Part 4 and Part 5 are finalized.
>     <tr><td>Timed metadata track ownership<td>Partial<td>Ownership boundary with Part 9 (text tracks) defined by @mimeType. Ownership boundary with Part 11 (additional technologies) still needs to be defined.
>     <tr><td>Conformance mapping<td>Open<td>Add Part 12 conformance mapping for Part 10 (event stream signalling, inband events, timed metadata).
>     <tr><td>Validator-start tool<td>Open<td>Create `tools/validation/validate_part10_events_mpd.py` covering EventStream signalling, InbandEventStream presence, and timed metadata track constraints.
>     <tr><td>MPD Patch events<td>Open<td>Add normative requirements for MPD Patch events (ISO/IEC 23009-1 Amendment 3) once the amendment is finalized.
> </table>

## P13 Change History (`#change-history`)

**Suggestion:** History of the earlier draft. Kept here only as a record; the specification now has the change history of the published version.

**Text:**

> <table class="data">
>   <caption>Part 10 change history.</caption>
>   <thead><tr><th>Version<th>Date<th>Change
>   <tbody>
>     <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 10.
>     <tr><td>0.2<td>Migration<td>Migrated general DASH events model and in-band MPD validity/update signaling from DASH-IF-IOP v5-old-draft.
>     <tr><td>0.3<td>Reconciliation<td>Added cross-references to Part 4 (MPD update timing) and Part 5 (SCTE-35, ad tracking). Added timed metadata tracks section. Added terms and definitions. Updated scope to reference Parts 4 and 5 for service-type-specific event requirements.
>     <tr><td>0.4<td>Fix<td>Replaced cross-document `[[#section-id]]` anchors with plain-text section references to fix Bikeshed build errors.
> </table>
