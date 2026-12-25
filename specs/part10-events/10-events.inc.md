<!--
  Part 10: Events and Timed Metadata.
  Bikeshed edition of DASH-IF IOP-10 v5.0.0, published 2023-01-26:
  https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part10-v5.0.0.pdf
  The words are those of the published document. Candidate 5.0.1-draft.1 (unchanged in draft.2) corrects the
  editorial errata listed in docs/editor-candidate/c11/errata-part10-changes.md; the other
  known errors are kept. The technical correction candidate 5.1.0-draft.1 (branch
  maintenance/part10-technical-contenttype) also changes @contentType "meta" to "application"
  (editor decision Q3; change list docs/editor-candidate/c12/part10-technical-contenttype.md). Differences, errors and the text of the earlier draft are in
  docs/reconciliation/part10/.
-->

<h2 class="no-num" id="exec_summary">Executive summary</h2>

Part 10 of DASH-IF IOP v5 provides a common timing and client processing model for application MPD events, inband events, and timed metadata tracks. This processing model describes a timing model for the DASH client to process and use a common processing pipeline to parse the event and metadata instances, and dispatch them to the Application. This part also includes a sample API for applications to subscribe to one or more event and/or timed metadata schemes. Additionally, this part provides authoring guidelines and best practices for using the DASH events and metadata tracks to carry application-specific sparse events through the DASH client. Finally, a few event schemes and their timing characteristics that are currently defined in some consortia specifications are described as examples.

<h2 class="no-num" id="intro">Introduction</h2>

This document is Part 10 of a multipart set of documents, collectively called “IOP V5.0.0”. All the parts are:

1. Overview, architecture and interfaces
2. Core principles and CMAF mapping
3. DASH on-demand services
4. DASH live and low-latency live services
5. Ad insertion and content replacement
6. Content protection
7. Video
8. Audio
9. Text
10. Events and timed metadata (this document)
11. Additional functionalities
12. Conformance and reference tools

# Scope # {#scope}

The scope of this part is the timing and processing of the DASH event and timed metadata track timing as well as the corresponding DASH client-Application API for these events and metadata.

The DASH standard includes MPD events to include in DASH manifest. It also enables including inband events to be carried with the media segments. Finally, it allows the streaming of metadata tracks. All three functionalities <span class=modal-keyword>may</span> be used to deliver application-related events to the Application. Since these data are time-sensitive, the DASH client must receive this data and pass it to Application such that the application can use them on time.

This part draws the timing model for DASH events and timed metadata tracks based on the MPEG DASH specification. Based on this timing model, this document also includes a client processing model for these data. This part also includes an API for dispatching events and timed metadata information to the Application. Finally, authoring guidelines and best practices are provided for content/service providers on how to use DASH events and timed metadata to deliver application-specific sparse data through the DASH client.

# References # {#doc-references}

## Normative references ## {#normative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

The following referenced documents are necessary for the application of the present document.

1. ISO/IEC 23009-1 "Information technology - Dynamic adaptive streaming over HTTP (DASH) - Part 1: Media presentation description and segment formats", 5th Edition [[!MPEGDASH]]

2. ISO/IEC 14496-12 “Information technology -- Coding of audio-visual objects -- Part 12: ISO base media file format” [[!ISOBMFF]]

3. ISO/IEC 23000-19 “Information technology — Multimedia application format (MPEG-A) — Part 19 Common media application format (CMAF) for segmented media” [[!MPEGCMAF]]

4. ISO/IEC 23001-18 “Information technology — Multimedia application format (MPEG-B) — Part 18 Event message track format for the ISO base media file format” [[!MPEGB18]]

## Informative references ## {#informative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are not necessary for the application of the present document, but they assist the user with regard to a particular subject area.

1. ANSI/SCTE 35 2020, Digital Program Insertion Cueing Message for Cable [[SCTE35]]

2. SCTE 214-1 2022, MPEG DASH for IP-Based Cable Services Part 1: MPD Constraints and Extensions, [https://www.scte.org/documents/5085/SCTE_214-1_2022.pdf](https://www.scte.org/documents/5085/SCTE_214-1_2022.pdf) [[SCTE214-1]]

# Definition of terms, symbols and abbreviations # {#definitions}

## Terms ## {#terms}

For the purposes of the present document, the following terms apply:

<dfn export>ABR encoder</dfn> – live encoder that converts a broadcast stream or mezzanine into a ladder of different bit-rate tracks

## Symbols ## {#symbols}

For the purposes of the present document, the following symbols apply:

## Abbreviations ## {#abbreviations}

For the purposes of the present document, the following abbreviations apply:

: <dfn export>CMAF</dfn>
:: Common Media Application Format
: <dfn export>DASH</dfn>
:: Dynamic Adaptive Streaming over HTTP
: <dfn export>DASH-IF</dfn>
:: DASH Industry Forum
: <dfn export>HTTP</dfn>
:: HyperText Transfer Protocol
: <dfn export>ISO</dfn>
:: International Organization for Standardization
: <dfn export>LAT</dfn>
:: Latest Arrival Time
: <dfn export>MPD</dfn>
:: Media Presentation Description
: <dfn export>MPEG</dfn>
:: Moving Picture Experts Group
: <dfn export>SCTE</dfn>
:: Society of Cable Telecommunications Engineers

# Introduction # {#events-introduction}

This part describes the DASH events and timed metadata track timing and processing model. It describes the timing models of MPD and inband events as well as the timing model of the timed metadata tracks. This part also outlines the DASH player’s reference architecture for processing the DASH events as well as timed metadata tracks, the possible dispatch modes and the information carried to the Application. Finally, it defines the reference API for the Application to subscribe to the events and/or metadata tracks as well as the API for dispatching event instances and metadata samples.

A server/application provider <span class=modal-keyword>should</span> consider the information provided in this section for building interactive applications as the timing and processing model of the events and metadata impact the usability and capabilities of applications built using these features.

# Client processing for DASH Event streams and timed metadata tracks # {#client-processing}

The DASH-IF client <span class=modal-keyword>shall</span> conform to MPEG-DASH [[!MPEGDASH]] clause A.13 except the following clauses which are optional:

* A.13.11.

# Inband event authoring # {#inband-event-authoring}

## General characteristics and constraints ## {#inband-general}

Inband events are signalled in media segments using the <code>DASHEventMessageBox</code> as defined in MPEG-DASH [[!MPEGDASH]] clause 5.10.3.3.

Presence of Inband events <span class=modal-keyword>should</span> be signalled using an <code><b>InbandEventStream</b></code> element in the Media Presentation Description (MPD).

Inband Events signalled by DASHEventMessageBoxes with a <code>scheme_id_uri</code> and value announced in the MPD by a corresponding <code><b>InbandEventStream</b></code> element <span class=modal-keyword>may</span> be ignored by a DASH client.

[Table 6-1](#table-inbandeventstream) details constraints of attributes in the InbandEventStream Element.

<table class="data" id="table-inbandeventstream">
  <caption>Recommended usage of optional InbandEventStream attributes</caption>
  <tbody>
    <tr>
      <td><code>@xlink:href</code></td>
      <td><span class=modal-keyword>May</span> be present in case the <code><b>InbandEventStream</b></code> is a remote element</td>
    </tr>
    <tr>
      <td><code>@xlink:actuate</code></td>
      <td><span class=modal-keyword>Shall</span> be set to <code>&#39;onLoad&#39;</code> or absent</td>
    </tr>
    <tr>
      <td><code>@schemeIdUri</code></td>
      <td><span class=modal-keyword>Shall</span> be set to the <code>scheme_id_uri</code> value used in <code>DASHEventMessageBox</code>es of the event stream that are expected to be processed by the DASH client.</td>
    </tr>
    <tr>
      <td><code>@value</code></td>
      <td><span class=modal-keyword>Should</span> be set to the <code>value</code> field used in the <code>DASHEventMessageBox</code>es of the event stream (if present) that are expected to be processed by the DASH client. Otherwise, it <span class=modal-keyword>shall</span> be absent.</td>
    </tr>
    <tr>
      <td><code>@timescale</code></td>
      <td>This attribute <span class=modal-keyword>should</span> be absent, if present it <span class=modal-keyword>shall</span> match the <code>timescale</code> field used in the corresponding <code>DASHEventMessageBox</code>es.</td>
    </tr>
  </tbody>
</table>

NOTE: Since MPEG-DASH 5<sup>th</sup> edition, <code><b>InbandEventStream</b></code> <span class=modal-keyword>shall not</span> carry the <code><b>InbandEventStream</b>@presentationTimeOffset</code> attribute, instead the <code><b>SegmentTemplate</b></code>/<code><b>SegmentBase</b>@presentationTimeOffset</code> associated to the media representation carrying the event message box is applied for calculating the correct event start time. In other words, it is assumed the media segments and the <code>DASHEventMessageBox</code> carried in them use the same presentation time offset (after taking into account a possibly different timescale.)

Each Inband event is defined by the following parameters in the MPEG-DASH [[!MPEGDASH]] <code>DASHEventMessageBox</code> (clause 5.10.3.3), shown in [Table 6-2](#table-emsg-fields).

<table class="data" id="table-emsg-fields">
  <caption>Recommended usage of fields in the DASHEventMessageBoxes</caption>
  <thead><tr><th>Field</th><th>Field type</th><th>Comment</th></tr></thead>
  <tbody>
    <tr>
      <td><code>emsg.version</code></td>
      <td>flag</td>
      <td>Defined by the version flag, version 0 is used for segment relative timing, version 1 for representation relative timing</td>
    </tr>
    <tr>
      <td><code>emsg.scheme_id_uri</code></td>
      <td>string</td>
      <td>Signals a uri to define the scheme as defined by the developer of the scheme (which <span class=modal-keyword>may</span> be another external organization)</td>
    </tr>
    <tr>
      <td><code>emsg.value</code></td>
      <td>string</td>
      <td>Field <span class=modal-keyword>may</span> be set according to the guidelines provided by the used scheme, otherwise it <span class=modal-keyword>shall</span> be set to the empty string</td>
    </tr>
    <tr>
      <td><code>emsg.timescale</code></td>
      <td>unsigned int 32</td>
      <td>This field <span class=modal-keyword>should</span> be the same as in mdhd box of the initialization segment of the Representation.
        <p class="note">NOTE: In a CMAF track, the mdhd timescale and this field are required to be equal according to CMAF [[!MPEGCMAF]].</p></td>
    </tr>
    <tr>
      <td><code>emsg.presentation_time</code></td>
      <td>unsigned int 64</td>
      <td><span class=modal-keyword>Shall</span> be set to the relative time offset of the event start time. <code>presentation_time</code> is relative to <code><b>Period</b>@start</code> adjusted with the <code>@presentationTimeOffset</code> associated to the media representation carrying the <code>DASHEventMessageBox</code>.
        <p class="note">NOTE: the <code><b>InbandEventStream</b></code> element, since the 5<sup>th</sup> edition of MPEG-DASH no longer carries the <code>@presentationTimeOffset</code></p></td>
    </tr>
    <tr>
      <td><code>emsg.presentation_time_delta</code></td>
      <td>unsigned int 32</td>
      <td><span class=modal-keyword>Shall</span> be set to the relative time offset of event start time in the scale of <code>timescale</code>. <code>presentation_time_delta</code> is relative to the segment’s earliest presentation time.</td>
    </tr>
    <tr>
      <td><code>emsg.event_duration</code></td>
      <td>unsigned int 32</td>
      <td><span class=modal-keyword>Shall</span> be set to the event duration in units of the <code>timescale</code>.</td>
    </tr>
    <tr>
      <td><code>emsg.id</code></td>
      <td>unsigned int 32</td>
      <td>Unique identifier to distinguish events with the same <code>scheme_id_uri</code> and <code>value</code> and to detect repetitions.
        <p>Two Inband event instances are identified to be equivalent if they have identical values in the following fields:</p>
        <ul>
          <li><code>scheme_id_uri</code></li>
          <li><code>value</code></li>
          <li><code>id</code></li>
        </ul></td>
    </tr>
    <tr>
      <td><code>emsg.message_data</code></td>
      <td>unsigned int8[]</td>
      <td><span class=modal-keyword>Shall</span> be set to the message data payload, i.e. the data to be passed to the application containing the scheme specific message. It <span class=modal-keyword>may</span> be empty if no message data is needed to be passed to the application.</td>
    </tr>
  </tbody>
</table>

## Authoring guidelines for Inband Events ## {#inband-authoring-guidelines}

### Dispatch mode selection ### {#inband-dispatch-mode}

The scheme URI/value owner establishes the dispatch mode for the use of information carried by Inband Events:

* In on-receive dispatch, the <code>event_duration</code> is the active duration of the event from the start of the event instance.
* In on-start dispatch, the <code>event_duration</code> indicates the valid duration in which the DASH client would dispatch the event to the application.

Therefore, the recommendations for on-receive dispatch and on-start dispatch are as follows:

<ol>
  <li>The on-receive dispatch mode is recommended in the following cases:
    <ol type="a">
      <li>On-receive dispatch mode is used for events that typically have a “state” or convey a “state.” In this case, an event instance is usually expected to carry information about its active interval. The active interval of an event instance is the duration in which the properties of the event instance are valid for that duration. For example, it is an interval in which a specific text is overlayed over the video. The active interval is signalled by the event_duration field.</li>
      <li>The on-receive dispatch mode is used whenever instantly exposing the event to the Application has benefits for the application logic.</li>
    </ol>
  </li>
  <li>The on-start dispatch mode is recommended in the following cases:
    <ol type="a">
      <li>The on-start dispatch mode is used for events that typically do not have any “state” and convey a “change of state” instead. In this case, an event instance doesn’t have an active interval. It is a toggle switch that <span class=modal-keyword>may</span> cause a change of state. In this case, the event instance carries the duration in which the event can be conveyed to the application.</li>
      <li>The on-start dispatch mode is used whenever exposing the event instance at the start time of the event instance is beneficial to the application logic. An example of this could be a message or popup to be present during the specific start time, or the common case of monitoring viewer events when viewing an ad break. In the last example, when reaching the media time corresponding to the event, the application <span class=modal-keyword>may</span> trigger a callback to a server or tracker and the triggering of the event. Therefore, the on-start mode is required to match the event time to the actual presentation time and dispatch time accurately.</li>
    </ol>
  </li>
</ol>

### Duplication of Inband Events in Periods ### {#inband-duplication}

#### Duplicating the event instances in representations in one Adaptation Set #### {#inband-duplication-one-adaptation-set}

Due to dynamic switching between two or more representations in one Adaptation Set by the DASH client, the event instances <span class=modal-keyword>should</span> be duplicated across all representations of one Adaptation Set such that in the case of switching, the DASH client does not miss an event instance. The switching between representations <span class=modal-keyword>may</span> occur at the segment boundaries, or the chunk boundaries in the case of low latency streaming, and in both cases, adequate repeating of one event instance <span class=modal-keyword>should</span> be considered to assure that the DASH client does not miss an event.

#### Duplicating the event instances in different Adaptation Sets #### {#inband-duplication-different-adaptation-sets}

Inband events <span class=modal-keyword>may</span> also be present in more than one Adaptation Set in case that only one of those Adaptation Sets is selected for download and playback by a client. For example, in case an MPD includes multiple AdaptationSet elements of the same @contentType, each <span class=modal-keyword>should</span> carry the InbandEventStream. Since each Adaptation Set or Representation <span class=modal-keyword>may</span> have a different <code>@presentationTimeOffset</code> as well as a different time scale, the <code>presentation_time</code>/<code>presentation_time_delta</code>, <code>event_duration</code> and <code>timescale</code> values of each <code>DASHEventMessageBox</code> must be adjusted to align its timing with the same event in other Representations.

#### Repeating the event instances in one Period #### {#inband-repeating-one-period}

The recommendations are as follows:

1. Since <code>DASHEventMessageBox</code>(es) with version 1 carry the presentation time relative to the media Period@start time adjusted with <code><b>SegmentTemplate</b>@presentationTimeOffset</code> or SegmentBase@presentationTimeOffset, any event instance can be repeated with the same values for the presentation_time and duration fields and identical values for scheme_id_uri, value, and id. Therefore, that <code>DASHEventMessageBox</code> can be exactly repeated in two or more segments, without any need for updating its fields.
2. Since <code>DASHEventMessageBox</code>(es) based on version 0 carry the presentation time relative to the segment’s earliest presentation time (EPT), any event instance for repeating the same event must have a different presentation_time_delta field. If the event has started in the past, the event instance cannot signal that start time, since the offset is a non-negative number. In this case, the duration field needs to be updated to reflect the remaining active time of the event.
3. The <code>DASHEventMessageBox</code>(es) <span class=modal-keyword>should</span> be repeated in all segments that fall in their active duration.

#### Repeating the event in different Periods #### {#inband-repeating-different-periods}

Inband events from a previous Period that continue into the next Period <span class=modal-keyword>should</span> be repeated, including an <code><b>InbandEventStream</b></code> element in the MPD and <code>DASHEventMessageBox</code>es in the media segments.

### Event timing constraints ### {#inband-event-timing}

#### Early insertion of Inband Events #### {#inband-early-insertion}

As part of the event scheme definition, the event scheme owner <span class=modal-keyword>should</span> define and publish the minimum in-advance offset to insert a <code>DASHEventMessageBox</code> relative to the intended event start time, such that the DASH client has enough time to dispatch and the Application has enough time to process the event and take the required operations before the event’s start time. In this case, all inserted <code>DASHEventMessageBox</code>(es) <span class=modal-keyword>shall</span> be conforming to this offset.

If such in-advance offset is not defined, it is recommended that <code>DASHEventMessageBox</code>(es) are inserted at least 4 seconds before the corresponding media presentation time of the event’s start time. For example, in the case of 2-second segments, the event is repeated in 2 segments prior to and the segment during which the event is starting. This practice avoids “missing” any events by the DASH client while enabling the processing that <span class=modal-keyword>may</span> be required to activate the event by the application.

#### Early insertion of InbandEventStream Element #### {#inbandeventstream-early-insertion}

The InbandEventStream Element corresponding to the <code>DASHEventMessageBox</code>(es) <span class=modal-keyword>should</span> be present in the MPD before the actual <code>DASHEventMessageBox</code>(es) appear in the available segments.

<code>DASHEventMessageBox</code>(es) without a corresponding InbandEventStream element <span class=modal-keyword>may</span> be ignored by DASH clients.

#### The ‘event_duration’ field #### {#inband-event-duration}

The event duration <span class=modal-keyword>may</span> have a significant meaning for the application, such as when the application uses the event duration in its logic. The repeated events when using version 0 <span class=modal-keyword>may</span> have different <code>event_duration</code> for any event that is already in its active interval.

<code>DASHEventMessageBox</code> version 1, the equivalent event instances that carry information for the same event can have the same <code>event_duration</code>.

### Inband Event message_data and payload size constraints ### {#inband-payload-size}

The content author <span class=modal-keyword>should</span> consider the impact of the size of <code>DASHEventMessageBox</code>es on the representation actual bandwidth. The size and the frequency <span class=modal-keyword>may</span> have a significant impact on the required bandwidth for downloading segments.

### MPD update constraints ### {#inband-mpd-update}

The recommendations are as follows:

<ol>
  <li>Only <code>DASHEventMessageBox(es)</code> that are listed in <code><b>InbandEventStream</b></code> would be parsed by the client.
    <p class="note">NOTE: DASH events, such as MPD validity expiration and callback events also must be indicated in MPD to be processed by the client.</p></li>
  <li>In an MPD update, a new <code><b>InbandEventStream</b></code> element <span class=modal-keyword>may</span> be introduced to request the DASH client start processing the corresponding inband emsgs.</li>
</ol>

### Efficiency and Deployment Constraints ### {#inband-efficiency}

Following recommendations and constraints apply with regard to efficiency and deployment.

1. Only inband events relevant to the application <span class=modal-keyword>should</span> be included.
2. Inband events <span class=modal-keyword>should</span> be identical for different users.
3. An MPD update <span class=modal-keyword>may</span> add or remove an event scheme, thus only event schemes relevant for a given timespan <span class=modal-keyword>should</span> be signalled.

## Common use-cases ## {#inband-use-cases}

Some common use-cases for inband Events include the following:

1. Tracking events: These are events that are triggered on presentation time and can be used by an application to report viewing of certain presentation times in the media.
2. The id3 metadata, such metadata <span class=modal-keyword>may</span> convey authoring information valid at a specific point in time to the media.

# MPD event authoring # {#mpd-events}

## General Properties and constraints ## {#mpd-events-general}

The MPD events, defined in the EventStream Element of MPEG-DASH [[!MPEGDASH]] clause 5.10.2.2, have the following characteristics:

<ol>
  <li>The EventStream Element is signalled inside a Period Element
    <ol type="a">
      <li>The optional <code>@timescale</code> <span class=modal-keyword>should</span> be set, otherwise it is inferred to be 1.</li>
      <li><code>@schemeIdUri</code> <span class=modal-keyword>shall</span> be set to indicate the externally defined scheme, this scheme <span class=modal-keyword>may</span> be defined by an external organization.</li>
      <li>The <code>@value</code> attribute is optional and can be used to signal a sub-scheme or URI relating to the <code>@schemeIdUri</code></li>
      <li>The dispatch mode is defined by the scheme owner as part of the event scheme characteristics, the default is on-receive. The dispatch mode used by a DASH client is determined by the subscription of the client/player to an <code>@schemeIdUri</code>.</li>
      <li>The <code>@presentationTimeOffset</code> can be used to indicate the presentation time offset associated with the <code><b>Period</b>@start</code> time of the Period enclosing the EventStream element, if not present it defaults to 0</li>
    </ol>
  </li>
</ol>

[Table 7-1](#table-eventstream) recommends the values for the EventStream attributes.

<table class="data" id="table-eventstream">
  <caption>Recommended usage of optional EventStream attributes</caption>
  <tbody>
    <tr>
      <td><code>@xlink:href</code></td>
      <td><span class=modal-keyword>may</span> be used for remote element</td>
    </tr>
    <tr>
      <td><code>@xlink:actuate</code></td>
      <td><span class=modal-keyword>Shall</span> be set to <code>&#39;onLoad&#39;</code> or absent</td>
    </tr>
    <tr>
      <td><code>@schemeIdUri</code></td>
      <td><span class=modal-keyword>Shall</span> be set to scheme type of the event stream.</td>
    </tr>
    <tr>
      <td><code>@value</code></td>
      <td><span class=modal-keyword>May</span> be absent, if present it <span class=modal-keyword>shall</span> be set according to guidelines of the scheme.</td>
    </tr>
    <tr>
      <td><code>@timescale</code></td>
      <td><span class=modal-keyword>Shall</span> be set to the timescale of the <code><b>Event</b>@presentationTime</code> and <code><b>Event</b>@duration</code></td>
    </tr>
    <tr>
      <td><code>@presentationTimeOffset</code></td>
      <td><span class=modal-keyword>Shall</span> be set to a value that would align the <code>@presentationTime</code> of an <code><b>Event</b></code> element to the <code><b>Period</b>@start</code></td>
    </tr>
  </tbody>
</table>

<ol start="2">
  <li>The Event Elements are then enclosed in the EventStream Element and <span class=modal-keyword>may</span> be added/removed on MPD updates
    <ol type="a">
      <li>The <code>@duration</code> attribute signals the duration of the Event</li>
      <li>The <code>@presentationTime</code> signals the start time of the Event on the media presentation timeline based on the <code><b>EventStream</b>@timescale</code> and <code><b>EventStream</b>@presentationTimeOffset</code> attributes</li>
      <li>The <code>@id</code> attribute is a unique identifier, it can be used to detect duplicates</li>
      <li>The <code>@contentEncoding</code> <span class=modal-keyword>may</span> be present, and if present and set to <code>base64</code> can be used to indicate that the data in the value space of the element is base64 encoded binary data. This is useful for encoding binary data that <span class=modal-keyword>may</span> include characters that would break the xml utf-8 schema</li>
      <li>Data in the value space of the Event element needs to be character escaped in case characters occur that <span class=modal-keyword>may</span> break the schema, an alternative way to do that is to use the <code>&lt;![CDATA[ ... ]]&gt;</code> escaping mechanism available in XML</li>
      <li>The timing of events is relative to the Period’s start time adjusted for <code><b>EventStream</b>@presentationTimeOffset</code>.</li>
      <li>Event Elements of <code><b>EventStream</b></code> Elements <span class=modal-keyword>may</span> be updated (added/removed) by an update to the MPD.</li>
      <li>The value space of the Event element is recommended to be used for carriage of event’s payload rather than the use of <code>@messageData</code>.</li>
      <li>The Latest Arrival Time (LAT) of an MPD Event <span class=modal-keyword>may</span> vary depending on whether the period is played from the beginning or random accessed, or if the event is added during an MPD update.</li>
    </ol>
  </li>
</ol>

## Authoring guidelines for MPD events ## {#mpd-events-authoring-guidelines}

### Dispatch mode selection ### {#mpd-events-dispatch-mode}

Same as [[#inband-dispatch-mode]].

### Event instances order ### {#mpd-events-order}

Event elements in an <code><b>EventStream</b></code> element <span class=modal-keyword>should</span> be listed from top to bottom in MPD by increasing presentation time.

### Event instances without @id ### {#mpd-events-without-id}

The DASH client dispatches any event instances without <code>@id</code>, since it can not use the equivalency rules to find the repeated event. Therefore, repeating such events without use of <code>@id</code> <span class=modal-keyword>should</span> be avoided.

### Repeating events ### {#mpd-events-repeating}

#### Repeating event instances in one Period #### {#mpd-events-repeating-one-period}

Events in the same Period <span class=modal-keyword>should not</span> be repeated. Since the player sees all events of a Period, there is no benefit for repeating events in that Period.

#### Repeating the event across Periods #### {#mpd-events-repeating-cross-period}

Events of the previous Period that continue into the next Period (i.e. are still active) <span class=modal-keyword>should</span> be repeated at the next Period. The next Period <span class=modal-keyword>should</span> include a corresponding EventStream and Event elements. The EventStream element of an event continuation <span class=modal-keyword>should</span> include an <code>@presentationTimeOffset</code> attribute.

### Event timing considerations ### {#mpd-events-timing}

The considerations are as follows:

1. An EventStream element <span class=modal-keyword>may</span> have an <code>@presentationTimeOffset</code>, an Event with a presentation time matching the value of the <code>@presentationTimeOffset</code> will align to the <code><b>Period</b>@start</code>. By setting an event’s presentation time to a value smaller than the <code>@presentationTimeOffset</code>, an event that starts before Period start time can be signalled.
2. In some common cases, the <code>@presentationTimeOffset</code> of an <code><b>EventStream</b></code> Element matches the <code>@presentationTimeOffset</code> of the Adaptation Sets the events apply to (after timescale conversion). It is recommended to use such common timeline for events and media.

### Announcement and removal of Events in the MPD ### {#mpd-events-announcement-removal}

The event scheme owner <span class=modal-keyword>should</span> define and publish the minimum in-advance offset to insert an Event from the event start time, such that the DASH client has enough time to dispatch and the application has enough time to process the event and take the required operations before event’s start time.

In case this offset is not defined, it is recommended to publish Events in the MPD at least 4 seconds before their target corresponding presentation time, or as early as possible.

In case the <code><b>MPD</b>@type</code>=<code>"dynamic"</code> the offset is relative to the <code><b>MPD</b>@publishTime</code>. An MPD Event targeting a media time corresponding to a wall-clock time ‘W’ <span class=modal-keyword>should</span> be available in a manifest with <code><b>MPD</b>@publishTime</code> ‘W- the advance offset’ or earlier. For the case when <code><b>MPD</b>@type</code> = <code>"static"</code> this restriction does not hold, as all MPD events will be available upon first download of the MPD.

MPD Events <span class=modal-keyword>may</span> be removed from an <code><b>EventStream</b></code> element in the MPD, when segments overlapping the event active duration are no longer available. Events with indefinite duration <span class=modal-keyword>may</span> be removed at any MPD update.

### Event payload size constraints ### {#mpd-events-payload-size}

MPD Events <span class=modal-keyword>should</span> only be used to carry metadata with small payloads and limited overhead on the MPD Size. Players usually have limits in the size of the MPD that they can handle e.g. 256 kb – 1MB have been reported, thus using MPD Events <span class=modal-keyword>should not</span> lead to violating such player limitations.

NOTE: If use of larger size metadata is required including them by reference or by means of a timed metadata track is preferred over including them as MPD Events.

### Event payload character coding constraints ### {#mpd-events-character-coding}

Restrictions apply when inserting characters in the value space of an Event. Events containing a payload that can break the XML encoding syntax of an MPD, e.g., unescaped characters <code>"&lt;>,/ tab, newline …"</code>, <span class=modal-keyword>should</span> either use <code>&lt;![CDATA[ ... ]]&gt;</code> or use the <code>@contentEncoding</code> set to <code>base64</code> and apply a base64 encoding to the message data or value of the MPD event before setting it in the value or <code>message_data</code> fields of the MPD.

Event schemes that embed XML directly in the Event element must signal the namespace of this introduced XML schema.

### Event and EventStream MPD update constraints ### {#mpd-events-update-constraints}

In an MPD update, the following attributes <span class=modal-keyword>should not</span> be changed for a previously existing <code><b>EventStream</b></code> in a period:

<ol type="a">
  <li><code><b>EventStream</b>@timescale</code></li>
  <li><code><b>EventStream</b>@presentationTimeOffset</code></li>
  <li><code><b>EventStream</b>@schemeIdUri</code></li>
  <li><code><b>EventStream</b>@value</code></li>
</ol>

In an MPD update, the following attributes <span class=modal-keyword>should not</span> be changed for a previously existing <code><b>Event</b></code>:

<ol type="a">
  <li><code><b>Event</b>@presentationTime</code></li>
  <li><code><b>Event</b>@contentEncoding</code></li>
  <li><code><b>Event</b>@messageData</code></li>
  <li><code><b>Event</b>@duration</code></li>
</ol>

### MPD Event Efficiency and Deployment recommendations ### {#mpd-events-efficiency}

The following recommendations apply to enable efficient MPD Event usage:

<ol>
  <li>MPD Events <span class=modal-keyword>should</span> only have limited impact on the size of the MPD.</li>
  <li>To achieve the above and limit the size of the MPD one or more of the following techniques are recommended:
    <ol type="a">
      <li>Use a smaller <code>@timeShiftBufferDepth</code>, thereby reducing the number of Periods in the MPD update</li>
      <li>Use of remote period or remote EventStream for the periods of the time shift buffer that are older in MPD update</li>
      <li>Use of MPD patching in MPD update</li>
    </ol>
  </li>
  <li>Since MPD events are included in the MPD, the frequency of updating the MPD depends on the frequency of generating new MPD events. Therefore, MPD events are not suited for high-frequency events when the minimum update period is high; inband events or timed metadata tracks <span class=modal-keyword>should</span> be used instead in that case or a smaller minimum update period must be used.</li>
</ol>

## Common use-cases ## {#mpd-events-use-cases}

Common use cases of MPD Events include:

* Programme metadata such as programme information
* Ad slots and splice points signalling using SCTE-35 [[SCTE35]]

# Combination of MPD events and Inband events # {#combination}

The same event stream, i.e. (schemeIdUri, value) pair <span class=modal-keyword>may</span> be present in both MPD (<code><b>EventStream</b></code>) and inband events (<code><b>InbandEventStream</b></code>) at the same time. In the case of the existence of the same <code>@schemeIdUri</code> and <code>@value</code> in <code><b>EventStream</b></code> and <code><b>InbandEventStream</b></code>, a DASH client <span class=modal-keyword>may</span> apply the equivalency rules between both.

# Timed Metadata Representations # {#timed-metadata}

## Characteristics of timed metadata Representations ## {#timed-metadata-general}

Timed metadata representation carry tracks that are ISOBMFF metadata tracks (ISOBMFF [[!ISOBMFF]] clause 12.3) where metadata is carried in samples similarly (i.e. as in media).

Metadata Representations are delivered in a similar fashion as media segments.

## Authoring guidelines ## {#timed-metadata-authoring-guidelines}

### Dispatch mode selection ### {#timed-metadata-dispatch-mode}

The default dispatch mode for timed metadata representations is on-start, i.e. at the presentation time of the metadata samples. However, in-advance fetching and buffering of metadata samples in tracks, and dispatching them using on-receive dispatch mode is possible for the client.

### Metadata sample timing considerations ### {#timed-metadata-timing}

All samples are sync-samples, thus no knowledge of prior samples is required.

Timed metadata track used in a Representation <span class=modal-keyword>may</span> use an edit list and/or composition time offsets.

Timed metadata track representation timing is relative to the <code><b>Period</b>@start</code> adjusted with the <code><b>SegmentBase</b>@presentationTimeOffset</code> or <code><b>SegmentTemplate</b>@presentationTimeOffset</code>.

### Payload considerations ### {#timed-metadata-payload}

Metadata samples <span class=modal-keyword>shall</span> contain all metadata active or relevant for the time interval their duration spans, for the given scheme of the metadata track.

### Scheme signaling and Sample Entry Requirements ### {#timed-metadata-sample-entry}

Custom metadata schemes can be signalled in a metadata track using <code><b>URIMetaSampleEntry</b></code>. Other sampleEntries derived from <code><b>MetaDataSampleEntry</b></code> <span class=modal-keyword>may</span> also be used.

### MPD signaling ### {#timed-metadata-signalling}

Timed metadata tracks <span class=modal-keyword>shall</span> be signalled as follows:

<ol>
  <li>A single representation in a single adaptation set <span class=modal-keyword>shall</span> be used.</li>
  <li>Language <span class=modal-keyword>may</span> be defined by @lang if language is relevant for the timed metadata</li>
  <li>An additional descriptor at the adaptation set or representation, in a supplemental or essential property, with the following attributes:
    <ol type="a">
      <li><code>@schemeIdUri</code> set to “urn:dashif:events:metadataconfiguration:2022”</li>
      <li><code>@value</code> set to the list of white space separated metadata scheme id URI and value pairs</li>
    </ol>
  </li>
  <li>The <code>@mimeType</code> attribute set to application/mp4</li>
  <li>The <code>@contentType</code> attribute set to "application"</li>
  <li>The <code>@codecs</code> attribute set to the four-character code of the Sample entry of the timed metadata tracks, e.g. in the case of URIMetaSampleEntry this would be “urim”.</li>
  <li>The <code>@timescale</code> attribute that matches the timescale in the mdhd box in the initialization segment</li>
  <li>The timed metadata track <span class=modal-keyword>should</span> be continuous, i.e. not have gaps on the timeline.</li>
  <li>A Role element is optional, if present it <span class=modal-keyword>shall not</span> be set to main</li>
  <li>The @bandwidth attribute set to a value higher than the maximum bandwidth of any timed metadata segment</li>
  <li>The <code>@associationId</code> attribute <span class=modal-keyword>may</span> be set to the list of <code><b>Representation</b>@id</code>s to which the metadata track applies.</li>
</ol>

[Example 9-1](#example-metadata-track) shows an example of a metadata track AdaptationSet element for a track using URIMetaSampleEntry.

<div class="example" id="example-metadata-track">
<p><strong>Example for describing of a metadata track in MPD</strong></p>

<xmp highlight="xml">
<AdaptationSet codecs="urim" contentType="application" mimeType="application/mp4" id="1"
lang="en" startWithSAP="1">
             <SupplementalProperty
        schemeIdUri="urn:dashif:events:metadataconfiguration:2022"
        value="urn:scte:scte35:2013:bin  urn:mpeg:dash:event:2012 " />
            <Representation bandwidth="8000" id="meta-track" associationId="1 2 4" >
                <SegmentTemplate initialization="segments-$RepresentationID$.dash"
media="segments-$RepresentationID$-$Time$.dash" timescale="1000">
                    <SegmentTimeline>
                        <S d="2000" t="0" r="29"/>
                    </SegmentTimeline>
                </SegmentTemplate>
            </Representation>
</AdaptationSet>
</xmp>
</div>

### Metadata samples carrying the same event instances ### {#timed-metadata-duplicates}

In an ISOBMFF metadata track each sample carries the active metadata for that timespan. In case metadata is repeated in samples, ISO-BMFF metadata tracks typically do not carry ids for the events that they carry to detect duplicate samples. To implement such, it <span class=modal-keyword>may</span> be covered by the specific scheme that is used in the timed metadata track.

MPEG-B part 18 [[!MPEGB18]] defines a metadata track format that can be used to carry additional ids to detect duplicated ISO/IEC 23001-18 spanning multiple samples. In case duplicate event detection is required, metadata track based on MPEG-B part 18 <span class=modal-keyword>may</span> be considered.

MPEG-B part 18 [[!MPEGB18]] based timed metadata track uses the event message instance box (<code>EventMessageInstanceBox</code>) (emib) to carry event messages in samples, and the EventMessageEmtpyBox (emeb) for durations of samples when no event metadata is active. The emib box has fields that correspond to DASHEventMessageBox, namely scheme_id_uri, id, value, event_duration and presentation_time_delta, and can therefore be used directly for carriage of DASH events in timed metadata tracks.

In an EventMessageInstanceBox the timing is relative to the presentation time of the sample carrying the EventMessageInstanceBox. As the presentation_time_delta is a 64 bit signed integer both advance and past events can be signalled.

[Example 9-2](#example-event-message-track) demonstrates an example of a metadata track AdaptationSet Element for a metadata track using Event Message Track based on MPEG-B part 18 [[!MPEGB18]].

<div class="example" id="example-event-message-track">
<p><strong>Example for describing of Event Message Track in MPD</strong></p>

<xmp highlight="xml">
<AdaptationSet codecs="evte" contentType="application" mimeType="application/mp4" id="1"
startWithSAP="1">
             <SupplementalProperty
schemeIdUri="urn:dashif:events:metadataconfiguration:2022"
        value="urn:scte:scte35:2013:bin  "/>
            <Representation bandwidth="8000" id="meta-track">
                <SegmentTemplate initialization="segments-$RepresentationID$.dash"
media="segments-$RepresentationID$-$Time$.dash" timescale="1000">
                    <SegmentTimeline>
                        <S d="2000" t="0" r="29"/>
                    </SegmentTimeline>
                </SegmentTemplate>
            </Representation>
</AdaptationSet>
</xmp>
</div>

### Application processing considerations ### {#timed-metadata-application-processing}

Timed metadata track segments <span class=modal-keyword>should</span> be available before the audio and video content with similar presentation time.

## Common use-cases ## {#timed-metadata-use-cases}

As mentioned, timed metadata tracks are beneficial for frequent metadata (e.g. positional coordinates for each frame based on capture location) or media related metrics.

# Support of DASH events # {#dash-events-support}

[Table 10-1](#table-dash-events) shows the DASH events [[!MPEGDASH]] which <span class=modal-keyword>shall</span> be supported by the client.

<table class="data" id="table-dash-events">
  <caption>DASH events supported by the DASH client</caption>
  <thead><tr><th>Event scheme</th><th>Reference in MPEG-DASH [[!MPEGDASH]]</th><th>Dispatch mode</th></tr></thead>
  <tbody>
    <tr><td><code>urn:mpeg:dash:event:2012</code></td><td>5.10.4</td><td>on-receive</td></tr>
    <tr><td><code>urn:mpeg:dash:event:callback:2015</code></td><td>5.10.4.5</td><td>on-start</td></tr>
    <tr><td><code>urn:mpeg:dash:event:ttfn:2016</code></td><td>5.10.4.6</td><td>on-start</td></tr>
  </tbody>
</table>

# Externally defined event schemes # {#external-event-schemes}

These event schemes are cataloged at [https://dashif.org/identifiers/event_schemes/](https://dashif.org/identifiers/event_schemes/).

<h2 class="no-num" id="change-history">Annex A (Informative): Change History</h2>

<table class="data">
  <thead><tr><th>Date</th><th>Version</th><th>Information about changes</th></tr></thead>
  <tbody>
    <tr><td>2022-05</td><td>0.9</td><td>Initial version for community review</td></tr>
    <tr><td>2022-12</td><td>0.91</td><td>Submitted for final approval and publication</td></tr>
    <tr><td>2023-01</td><td>5.0.0</td><td>Published version on January 26, 2023</td></tr>
    <tr><td>(candidate)</td><td>5.0.1-draft.1</td><td>Editorial corrections, no change to any requirement (candidate, not approved):
      <ul>
        <li>“DASH-IF” instead of “ETSI” in the note on hyperlinks in 2.2; quotation marks of references [1] and [4] in 2.1,
        <li>Introduction: Part 8 no longer marked as “this document”,
        <li>names of HTTP, ISO and MPEG in 3.3,
        <li>“clause” added before an ISO/IEC 23009-1 clause number in 6.1; field names in Table 6-2; CDATA syntax in 7.1 and 7.2.8,
        <li>typing, spelling and grammar errors in 1, 4, 6.1, 6.2.1, 6.2.3.1, 6.2.6, 7.1, 7.2.4.2, 7.2.6, 7.2.10, 9.2.1, 9.2.2 and 10
      </ul></td></tr>
    <tr><td>(candidate)</td><td>5.0.1-draft.2</td><td>As 5.0.1-draft.1. The editorial corrections are approved by the editor (Campaign 12). No text change. The <code>@contentType</code> value of timed metadata Adaptation Sets (9.2.5) is a technical correction and is not part of this editorial candidate</td></tr>
    <tr><td>(candidate)</td><td>5.1.0-draft.1</td><td>Technical correction (editor decision Q3, approved separately from the editorial corrections; version 5.1.0 under the versioning rule of the publication architecture: MINOR for technical changes): in 9.2.5, timed metadata Adaptation Sets have <code>@contentType</code> set to "application" instead of "meta", which is not a value of <code>@contentType</code> in the MPD schema of ISO/IEC 23009-1; Examples 9-1 and 9-2 changed accordingly</td></tr>
  </tbody>
</table>
