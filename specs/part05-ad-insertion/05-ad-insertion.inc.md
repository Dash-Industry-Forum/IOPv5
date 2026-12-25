<!--
  Part 5: Ad Insertion in DASH.
  Bikeshed edition of DASH-IF IOP-5 v5.0.0, published 2021-11:
  https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part5-v5.0.0.pdf
  The text follows the published document word for word, including its errors,
  except the editorial errata corrected by candidate 5.0.1-draft.1 (unchanged in 5.0.1-draft.2)
  (docs/editor-candidate/c10/errata-part05-changes.md).
  Differences, defects and proposals: docs/reconciliation/part05/.
  Figures: the original drawings from the PDF, in images/.
-->

<h2 class="no-num" id="part5-executive-summary">Executive summary</h2>

Part 5 of DASH-IF IOP v5 provides guidelines for advertisement insertion in a MPEG CMAF based content serving workflow utilizing MPEG DASH as the delivery protocol. This part details the general architecture of an ad enabled content serving workflow along with the conditioning, packaging, and signalling requirements to enable both SSAI and SGAI insertion forms. This part defines guidelines for the creation, storage, and serving of ad content. In addition, this part provides informative references and recommendations for auxiliary content and ad systems involved in the ad insertion architecture.

<h2 class="no-num" id="part5-introduction">Introduction</h2>

This document is Part 5 of a multipart set of documents, collectively called “IOP V5.0.0”. All the parts are:

1. Overview, architectures and interfaces
2. Core principles and CMAF mapping
3. On-demand services
4. Live and low-latency live services
5. Ad insertion (this document)
6. Content protection
7. Video
8. Audio
9. Text
10. Events
11. Additional functionalities
12. Conformance and reference tools

# Scope # {#scope}

This document supersedes clause 5 “Ad Insertion in DASH” of the DASH-IF IOP Guidelines version 4.3. The scope remains the same, providing recommendations and guidelines for implementing ad insertion in DASH. To enable greater industry utilization and align better with MPEG CMAF content authoring, the following updates and additions have been made:

* Ad insertion terminology has been aligned with industry standard terminology. The architectures have been updated to better detail and support Server-Side Ad Insertion and Server-Guided Ad Insertion.
* Client-Side Ad Insertion has been explicitly excluded from the scope of the architecture.
* Content conditioning has been aligned with MPEG CMAF requirements.
* Information has been organized around interfaces and functionality within the architecture for readability.

# References # {#doc-references}

## Normative references ## {#normative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

The following referenced documents are necessary for the application of the present document.

1. ISO/IEC 23009-1, "Information technology - Dynamic adaptive streaming over HTTP (DASH) - Part 1: Media presentation description and segment formats " [[!MPEGDASH]]
2. DASH-IF IOP-1, "DASH-IF Interoperability Points; Part 1: Overview, Architectures and Interfaces" [[!DASHIF-IOP5-PART1]]
3. ANSI/SCTE 35 2015, "Digital Program Insertion Cueing Message for Cable" [[!SCTE35]]
4. ANSI/SCTE 104 2019A, "Automation System to Compression System Communications Applications Programming Interface (API)" [[!SCTE104]]
5. ISO/IEC 23000-19, "Information technology — Multimedia application format (MPEG-A) — Part 19: Common media application format (CMAF) for segmented media" [[!MPEGCMAF]]
6. "DASH-IF Live Media Ingest Protocol", [https://dashif-documents.azurewebsites.net/Ingest/master/DASH-IF-Ingest.html](https://dashif-documents.azurewebsites.net/Ingest/master/DASH-IF-Ingest.html) [[!DASHIF-INGEST]]
7. CTA-5003, "Web Application Video Ecosystem – Device Playback Capabilities" [[!CTA5003]]
8. SMPTE RP 2079-2013, "Digital Object Identifier (DOI) Name and Entertainment ID Registry (EIDR) Identifier Representations", Society of Motion Picture and Television Engineers [[!SMPTE-RP2079]]
9. EIDR ID Format – EIDR: ID Format, v1.2, March 2014, [http://eidr.org/documents/EIDR_ID_Format_v1.2.pdf](http://eidr.org/documents/EIDR_ID_Format_v1.2.pdf) [[!EIDR-FORMAT]]
10. ANSI/SCTE 214-1, "MPEG DASH for IP-Based Cable Services, Part 1: MPD Constraints and Extensions" [[!SCTE214-1]]
11. ANSI/SCTE 214-3, "MPEG DASH for IP-Based Cable Services, Part 3: DASH/FF Profile" [[!SCTE214-3]]
12. ANSI/SCTE 130-3 2013, "Digital Program Insertion-Advertising Systems Interface Part 3" [[!SCTE130-3]]
13. SMPTE RP 2092-1-2015, "Advertising Digital Identifier (AD-ID<sup>®</sup>) Representations", Society of Motion Picture and Television Engineers [[!SMPTE-RP2092-1]]

## Informative references ## {#informative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are not necessary for the application of the present document, but they assist the user with regard to a particular subject area.

1. CableLabs Video-On-Demand Content Specification, Version 1.1, available at [https://specification-search.cablelabs.com/cablelabs-video-on-demand-content-specification-version-1-1](https://specification-search.cablelabs.com/cablelabs-video-on-demand-content-specification-version-1-1) [[CABLELABS-VOD]]
2. ISO/IEC 13818-1, MPEG-2 Part 1, Systems [[MPEG2-SYSTEMS]]
3. Reliable Internet Stream Transport (RIST), TR-06-1, October 17, 2018, available at [https://www.videoservicesforum.org/download/technical_recommendations/VSF_TR-06-1_2018_10_17.pdf](https://www.videoservicesforum.org/download/technical_recommendations/VSF_TR-06-1_2018_10_17.pdf) [[RIST]]
4. W3C Media Source Extensions, available at [https://www.w3.org/TR/media-source/](https://www.w3.org/TR/media-source/) [[MSE]]
5. W3C Encrypted Media Extensions, available at [https://www.w3.org/TR/encrypted-media/](https://www.w3.org/TR/encrypted-media/) [[EME]]
6. IAB Video Ad Serving Template (VAST), available at [https://www.iab.com/guidelines/digital-video-ad-serving-template-vast/](https://www.iab.com/guidelines/digital-video-ad-serving-template-vast/) [[VAST]]
7. IAB Lab Tech Open Measurement SDK, available at [https://iabtechlab.com/standards/open-measurement-sdk/](https://iabtechlab.com/standards/open-measurement-sdk/) [[OPENMEASUREMENT]]
8. ITU-R BS.1770-4, Algorithms to measure audio programme loudness and true-peak audio level [[ITU-R-BS1770-4]]

# Definition of terms, symbols and abbreviations # {#definitions}

## Terms ## {#terms}

For the purposes of the present document, the following terms apply:

: <dfn export>ABR encoder</dfn>
:: live encoder that converts a broadcast stream or mezzanine into a ladder of different bit-rate tracks

: <dfn export>ad avail processor</dfn>
:: logical service that, given cue data, determines the placement of advertisement content within a stream and describes the necessary ad decision service communications

: <dfn export>ad content server</dfn>
:: server storing the ad content and serving it on a per request basis

: <dfn export>ad creative</dfn>
:: linear visual and auditory asset that represents the content of an advertisement

: <dfn export>ad decision service</dfn>
:: functional entity that decides which ad(s) will be shown to the user

: <dfn export>ad insertion MPD manipulator</dfn>
:: functional entity that proxies a DASH MPD and <span class=modal-keyword>may</span> change it to insert the ad creative in the streaming presentation. It <span class=modal-keyword>may</span> also embed other ad related metadata, or remove ad related metadata in the MPD

: <dfn export>ad pod</dfn>
:: location or point in time where one or more ad slots <span class=modal-keyword>may</span> be scheduled for delivery; same as ad break, avail, and placement opportunity; pre-, mid-, and post- prefix <span class=modal-keyword>may</span> be used to denote pod location relative to content as before, during, and after respectively

: <dfn export>ad reporting server</dfn>
:: functional entity for collecting viewer impressions of advertisement content

: <dfn export>ad slot</dfn>
:: single ad creative that is one of possibly many others that make up an ad pod

: <dfn export>CDN node</dfn>
:: functional entity returning a segment on request from DASH client. There are no assumptions on location of the node

: <dfn export>client-side ad insertion</dfn>
:: ad serving architecture which has the client application load advertisements in a secondary player at externally described ad opportunity points

: <dfn export>CMAF packager</dfn>
:: functional entity, often residing with the ABR Encoder, which packages the adaptive bit-rate tracks into CMAF tracks

: <dfn export>DASH ad resolver</dfn>
:: functional entity which returns one or more remote elements on request from DASH client

: <dfn export>DASH access client</dfn>
:: client consuming the DASH stream, possibly also contains functionality for client-side ad insertion and viewer impression reporting.

: <b>DASH ad resolver</b>
:: functional entity which returns one or more ad creatives in a dash formatted construct on request from a DASH Access client

: <dfn export>DASH packager</dfn>
:: functional entity that processes conditioned content and produces media segments suitable for consumption by a DASH client. This entity is also known as fragmenter, encapsulater, or segmenter

: <dfn export>DASH-IF ad content</dfn>
:: Content that follows specific restrictions and requirements according to this specification to be independently produced and inserted into well-formated main content by simple MPD manipulation processes

: <dfn export>default content</dfn>
:: placeholder content within main content that is shown when a paid placement is not inserted

: <dfn export>MPD generator</dfn>
:: functional entity returning an MPD on request from DASH client. It <span class=modal-keyword>may</span> be generating an MPD on the fly or returning a cached one.

: <dfn export>origin</dfn>
:: functional entity that contains all media segments indicated in the MPD, and is the fallback if CDN nodes are unable to provide a cached version of the segment on client request

: <dfn export>placement opportunity</dfn>
:: marker within content that denotes where paid placements <span class=modal-keyword>may</span> be inserted

: <dfn export>reference playback platform</dfn>
:: reference platform for playback (e.g. HTML-5 MSE/EME)

: <dfn export>server-side ad insertion</dfn>
:: ad serving architecture that interleaves content and ad assets prior to the stream reaching the client

: <dfn export>server-guided ad insertion</dfn>
:: ad serving architecture that fully describes ad opportunities within content prior to the stream reaching the client, but has the client resolve opportunities as needed

: <dfn export>service provider</dfn>
:: entity that actively distributes a streaming service to an end consumer

: <dfn export>splice point</dfn>
:: point in media content where its stream <span class=modal-keyword>may</span> be switched to the stream of another content, e.g. to an ad

: <dfn export>tracking event</dfn>
:: data payload associated with an ad creative that is emitted by an application when a specific time point or criteria is met during the creative playout

## Symbols ## {#symbols}

For the purposes of the present document, the following symbols apply:

## Abbreviations ## {#symbols-abbreviations}

For the purposes of the present document, the following abbreviations apply:

: <dfn export>ABR</dfn>
:: Adaptive Bit Rate

: <dfn export>ADS</dfn>
:: Ad Decision Service

: <dfn export>CSAI</dfn>
:: Client Side Ad Insertion

: <dfn export>CDN</dfn>
:: Content Delivery Network

: <dfn export>CMAF</dfn>
:: Common Media Application Format

: <dfn export>CTA</dfn>
:: Consume Technology Association

: <dfn export>DASH</dfn>
:: Dynamic Adaptive Streaming over HTTP

: <dfn export>DASH-IF</dfn>
:: DASH Industry Forum

: <dfn export>EIDR</dfn>
:: Entertainment ID Registry

: <dfn export>HTTP</dfn>
:: HyperText Transport Protocol

: <dfn export>IAB</dfn>
:: Interactive Advertising Bureau

: <dfn export>IF</dfn>
:: Interface

: <dfn export>IOP</dfn>
:: InterOperability Point

: <dfn export>ISO</dfn>
:: International Standards Organization

: <dfn export>MPD</dfn>
:: Media Presentation Description

: <dfn export>MPEG</dfn>
:: Motion Pictures Experts Group

: <dfn export>RIST</dfn>
:: Reliable Internet Stream Transport

: <dfn export>SCTE</dfn>
:: Society of Cable Telecommunications Engineers

: <dfn export>SGAI</dfn>
:: Server-Guided Ad Insertion

: <dfn export>SMPTE</dfn>
:: Society of Motion Picture and Television Engineers

: <dfn export>SSAI</dfn>
:: Server-Side Ad Insertion

: <dfn export>TS</dfn>
:: Transport Stream

: <dfn export>VAST</dfn>
:: Video Ad Serving Template

: <dfn export>VOD</dfn>
:: Video On-Demand

: <dfn export>WAVE</dfn>
:: Web Application Video Ecosystem

# Introduction # {#ad-introduction}

## Use Cases and Scenarios ## {#ad-use-cases-scenarios}

### Overview ### {#ad-use-cases-overview}

This clause provides an overview of guiding use cases considered in the context of ad insertion for DASH. The initial focus is on live use cases addressed in clause [[#ad-use-cases-live]] together with the transition issues in clause [[#ad-transition-changes]].

In future version of this document, the remaining use cases will be addressed. However, the tools documented in this clause <span class=modal-keyword>may</span> very well be used for ad insertion for all documented use cases.

### VoD ### {#ad-use-cases-vod}

In this case content is statically defined and made available on demand to clients. Ad insertion takes place at pre-defined placement opportunities within the content. Opportunities are located at conventional pre-, mid-, and post-roll positions within the content.

No restriction is placed on the duration of the inserted ads. Service providers <span class=modal-keyword>may</span> choose to fill the opportunities when the client first requests content and/or when the client playout approaches the opportunity location. Service providers <span class=modal-keyword>may</span> also choose to skip an opportunity, in which case content will seamlessly continue.

If possible, content <span class=modal-keyword>should</span> be preconditioned such that segment boundaries are created at placement opportunities.

### Live ### {#ad-use-cases-live}

In this case content is being made periodically available to clients as part of a live event. Placement opportunities are signalled by the content author via in-band cues such as SCTE-35. Service providers <span class=modal-keyword>may</span> have the right to replace a subset or all of the placement opportunities that occur.

Opportunities will have an explicit expected duration announced with them and <span class=modal-keyword>may</span> come with little to no pre-warning. Inserted advertisements will replace in stream content and <span class=modal-keyword>should</span> exactly match the expected opportunity duration to avoid delaying the main content.

While opportunities are generally expected to match the announced duration, in practice opportunities <span class=modal-keyword>may</span> be terminated early by the content author in response to the occurring event. In this case, the main content will take priority and the inserted advertisement will be cut short at the point of in-stream opportunity termination.

In addition to early termination, opportunities <span class=modal-keyword>may</span> be extended by the content author in response to the occurring event. In this case, the service provider <span class=modal-keyword>may</span> elect to return to the main stream and use the original in stream content for the remainder of the break or treat the extension as a new opportunity and fill the announced extended duration.

Service providers <span class=modal-keyword>may</span> choose to skip a replacement opportunity entirely, in which case the original in stream content will be played instead.

If in-band cues are used to signal opportunities, the content encoding <span class=modal-keyword>should</span> produce exact segment boundaries at the cue points.

### Recorded Live ### {#ad-use-cases-recorded-live}

In this case content is a capture of a live stream that is made available on demand to clients. Placement opportunities are the same that occurred during the original live event. Service providers <span class=modal-keyword>may</span> have the right to replace a subset or all of the placement opportunities that occur.

Opportunities have an explicit duration and default content associated with them. Inserted advertisements will replace the default content and <span class=modal-keyword>may</span> vary in duration from the original content.

Service providers <span class=modal-keyword>may</span> choose to skip a replacement opportunity, in which case the default content will be played instead. Service providers <span class=modal-keyword>may</span> also choose to remove a placement opportunity, in which case the content before the opportunity will seamlessly transition to the content after the opportunity.

### Pre-Roll into Live ### {#ad-use-cases-preroll-live}

In this case a service provider desires to present an advertisement prior to entering a live stream. The advertisement is a static asset that is available on demand to clients and the live stream is being made periodically available to clients as part of a live event.

The advertisement <span class=modal-keyword>may</span> be of any duration desired and is not associated with any conditioning or markers in the live stream.

Following the playout of the advertisement, the client will join the live stream and no longer be able to access the original advertisement.

### Obfuscation of Inserted Ads ### {#ad-use-cases-obfuscation}

In this case a service provider wishes to present an advertisement with a content stream but does not wish for the advertisement to be detectable by the client. To accomplish this the advertisement <span class=modal-keyword>may</span> be stitched into content prior to packaging and manifest generation such that there is a single asset produced containing the stitched assets.

This use case is not currently in the scope of this document as the single asset will result in less interoperability challenges. However, the DASH-IF Working Group is continuing to study effective obfuscation methods and practices within DASH and will provide information in future editions of this document.

### Changes that may happen at Transitions of Main Content and Ads ### {#ad-transition-changes}

A complex issue in the playback of ad content in combination with main content is the transition between the two contents. This transition <span class=modal-keyword>should</span> happen in a smooth and seamless manner such that the user does not observe discontinuities, quality changes, audio glitches, rebuffering or other artefacts. DASH provides different signaling mechanisms to indicate how content is offered. In many times, it is then a question on the capability of the underlying playback platform, whether it can handle such content in a smooth and seamless manner or if issues and problems are expected to occur. At such splice points, different issues <span class=modal-keyword>may</span> happen in general, some of them listed below:

* Timeline discontinuities: in order to avoid rewriting content, the inserted content <span class=modal-keyword>may</span> not follow the timeline of the main content. However, this can be handled in DASH at Period boundaries.
* Overlaps or possibly even gaps or of content on the main media timeline: The content <span class=modal-keyword>may</span> not exactly be matching the envisaged insertion instructions and hence content <span class=modal-keyword>may</span> be overlapping at the splice points or there <span class=modal-keyword>may</span> be gaps. DASH permits signalling of such properties and playback platforms can handle the playback of content with such properties.
* Encryption and key changes: In case of DRM protected content, changes of the encryption or of keys <span class=modal-keyword>may</span> happen at splice points. DASH permits signalling of such properties and playback platforms can handle the playback of content with such properties.
* Codecs changes: Ads <span class=modal-keyword>may</span> be prepared with different codecs than the main content. This <span class=modal-keyword>may</span> result in complex codec change operations and not all platforms can handle such operations. DASH permits signalling of such changes, but also allows playback platforms to identify their capabilities, whether they can handle such changes or not.
* Codec profile/level changes: Similarly, to the above, ads <span class=modal-keyword>may</span> be prepared with different codec profiles or levels. Again, DASH permits signalling of such changes, but also allows playback platforms to identify their capabilities, whether they can handle such changes or not.
* Signal changes (HDR/SDR, 4K/HD, Stereo/5.1): Ad content <span class=modal-keyword>may</span> be offered with different signal properties, for example the resolution of the video <span class=modal-keyword>may</span> changes, the color space or transfer characteristics <span class=modal-keyword>may</span> changes, or in audio, the channel configuration <span class=modal-keyword>may</span> change. Again, DASH permits signalling of such changes, but also allows playback platforms to identify their capabilities, whether they can handle such changes or not.
* Addition or removal of a track (e.g. a language, subtitle): At ad or program boundaries, certain tracks or sub-assets <span class=modal-keyword>may</span> not be available, for example a specific language <span class=modal-keyword>may</span> not be available, the content <span class=modal-keyword>may</span> not provide subtitles, or even the offering in a certain format or codec <span class=modal-keyword>may</span> not be available. Again, DASH permits signalling of such changes, but also allows playback platforms to identify their capabilities, whether they can handle such changes or not.
* Audio volumes <span class=modal-keyword>may</span> change. Audio volume <span class=modal-keyword>may</span> be measured in units such as K-weighted relative to full scale [[ITU-R-BS1770-4]] Regulations <span class=modal-keyword>may</span> determine that certain volumes <span class=modal-keyword>may</span> not be exceeded for broadcast. In addition, transitions in loudness <span class=modal-keyword>may</span> affect the overall user experience. These aspects <span class=modal-keyword>should</span> be accounted for when inserting advertisement content and at period boundaries.

This specification addresses three aspects in the context of the above:

1. The signalling of the DASH formatted content at splice points on what changes <span class=modal-keyword>may</span> happen
2. Certain requirements on DASH formatted content in order to support playback on a majority of devices
3. The ability of signalling the required capabilities for a playback platform in order to seamlessly playback the content.

## Architectures ## {#ad-architectures}

In the context of DASH-IF guidelines, primarily two architectures are considered. In the Server-Side Ad Insertion (SSAI) architecture, the ad is inserted in the network before reaching the DASH Client. In the Server-Guided Ad Insertion (SGAI) architecture, information about ad placement and resolution is inserted in the network, but final resolution is done on demand by the DASH client. The architectures share a significant amount of the functions and interfaces documented in <a href="#fig-ad-insertion-architecture">Figure 1</a>.

NOTE: Client-Side Ad Insertion (CSAI) is a third architecture for ad insertion which has the ad opportunities described and loaded external from the main player in a secondary player. These guidelines will not cover this architecture as the operations in it occur completely outside of the DASH Client.

<figure id="fig-ad-insertion-architecture">
  <img src="images/part05-figure1.svg" width="900" height="500" style="max-width:100%;height:auto" alt="Block diagram of the ad insertion architecture. A contribution link feeds an ABR encoder and ISO BMFF/CMAF packager over IF-0. Service configuration (IF-1c) goes to the ABR encoder and to the MPD generator and DASH packager. The encoder sends metadata (IF-1b) and ad prepared media (IF-1a) to the MPD generator and DASH packager. That packager sends ad avails, SCTE-35 (IF-3), and ad prepared segments and the ad prepared MPD (IF-2) to the ad insertion MPD manipulator (proxy), which contains the ad avail processor. The manipulator sends ad metadata (IF-6), and segments and the MPD with ad avails (IF-5) to the DASH access client, and gets ad feedback from it (IF-7a,b,c). The manipulator sends ad decision parameters (IF-4a) to the ad decision server and content conditioning parameters (IF-4b) to ad selection or dynamic ad transcoding, which returns dynamic ad content (IF-4c). The ad decision server sends the ad selection (IF-4e) to the ad content server, which sends ad content (IF-4d) to ad selection or dynamic ad transcoding. Slate content (IF-4f) connects the manipulator and the slate content server. The DASH access client uses the reference playback platform for content decryption and media playback (IF-9) and sends ad tracking (IF-8) to the ad reporting server.">
  <figcaption>DASH-IF Ad Insertion Architecture</figcaption>
</figure>

In this document, requirements and recommendations are provided for different interfaces. The main focus of the work are the interfaces to and from the DASH client. However, network interfaces and functions are also discussed as they impact the processing in certain functions.

An overview of the functions and interfaces are provided in clause [[#ad-interfaces-overview]].

## Overview on Interfaces and Functions ## {#ad-interfaces-overview}

The Ad Insertion architectures start with the ingest of an input stream over IF-0 which is processed by an ABR Encoder and output as well-formed CMAF content over the IF-1 interface. A DASH Packager / MPD Generator uses IF-1 input to generate a conformant DASH content presentation that is sent over IF-2 and additional opportunity metadata that is sent (IF-3).

An Ad Insertion MPD Manipulator uses the inputs of IF-2 and IF-3 to generate a DASH presentation that is a mixture of content and advertisements. In the SSAI architecture, the manipulator uses IF-4 to ask an Ad Decisioning / Content Server to provide advertisement placements for the content stream, possibly utilizing client sourced parameters from IF-7, before generating the final DASH MPD for IF-5 which contains metadata about the inserted ads via IF-6. In the SGAI architecture, the manipulator does not immediately use IF-4, instead it embeds opportunity information from IF-3 into the DASH MPD IF-5 output so that the DASH Client <span class=modal-keyword>may</span> later use IF-7 to retrieve the proper ad placements by sending this opportunity information along with client source parameters to the manipulator.

The DASH Client utilizes the reference media pipeline provided by IF-9 to perform seamless playout of the mixed content and ad presentation obtained via IF-5. Ad measurement and tracking is enabled in the client by IF-8 utilizing the ad metadata embedded as part of IF-6.

In <a href="#tab-interfaces">Table 1</a> the interfaces defined are detailed with clause references and some example instantiations. Each interface clause will provide an informative overview of said interface and where aspects of the interface fall within the scope of this document, normative requirements will be provided.

<table class="data" id="tab-interfaces">
  <caption>Interfaces identified in the ad insertion architecture, example instantiations and references within the document</caption>
  <thead><tr><th>Interface<th>Function<th>Example Instantiations<th>Reference
  <tbody>
    <tr><td>IF-0<td>ABR Stream Source<td>MPEG-2 TS, RIST<td>[[#ad-if0-abr-stream-source]]
    <tr><td>IF-1a<td>Packager Ingest Media<td>DASH Ingest interface 1, azure smooth ingest, CMAF<td>[[#ad-if1-packager-ingest]]
    <tr><td>IF-1b<td>Packager Ingest Metadata<td>DASH Ingest interface 1 metadata, azure smooth ingest metadata<td>[[#ad-if1-packager-ingest]]
    <tr><td>IF-1c<td>Configuration Parameters<td>See for example DASH-IF IOP v4.3 and LL-DASH extensions<td>[[#ad-if1-packager-ingest]]
    <tr><td>IF-2<td>Content Preparation<td>MPEG DASH, IOP v4.3.<td>[[#ad-if2-content-preparation]]
    <tr><td>IF-3<td>Ad Avail Signalling<td>SCTE-214.X, CableLabs<td>[[#ad-if3-ad-avail-signalling]]
    <tr><td>IF-4a<td>Ad Decisioning Parameters<td>This specification<td>[[#ad-if4a-decision-request-parameters]]
    <tr><td>IF-4b<td>Ad Content Conditioning Parameters<td>This specification<td>[[#ad-if4b-content-conditioning-parameters]]
    <tr><td>IF-4c<td>Dynamic Ad Content Format<td>This specification<td>[[#ad-if4c-dynamic-ad-content-response]]
    <tr><td>IF-4d<td>Ad Storage Format<td>This specification<td>[[#ad-if4d-ad-content-storage]]
    <tr><td>IF-4e<td>Ad Selection Result<td>VAST, SCTE-130<td>[[#ad-if4e-ad-selection-result]]
    <tr><td>IF-4f<td>Slate Content<td>This specification<td>[[#ad-if4f-slate-content]]
    <tr><td>IF-5<td>MPD and Segments with Ad Placement<td>MPEG DASH, IOP v4.3, this specification<td>[[#ad-if5-mpd-segments]]
    <tr><td>IF-6<td>Ad Metadata Signalling<td>MPEG DASH, IOP v4.3<td>[[#ad-if6-ad-metadata]]
    <tr><td>IF-7a<td>Client Sourced Ad Decisioning Parameters<td>MPEG DASH, IOP v4.3<td>[[#ad-if7a-decisioning-url-parameters]]
    <tr><td>IF-7b<td>Client Sourced Content Conditioning Parameters<td>Request Headers/Queries, undefined<td>[[#ad-if7b-conditioning-url-parameters]]
    <tr><td>IF-7c<td>Late Bound Remote Resolution<td>MPEG DASH, IOP v4.3<td>[[#ad-if7c-remote-periods]]
    <tr><td>IF-8<td>Ad Tracking and Measurement<td>VAST, Open Measurement SDK<td>[[#ad-if8-tracking-measurement]]
    <tr><td>IF-9<td>Reference Media Playback and Content Decryption<td>HTML-5 video, MSE, EME, CTA WAVE Device Playback Platform<td>[[#ad-if9-reference-playback-decryption]]
</table>

# Interfaces # {#ad-interfaces}

## IF-0: ABR Stream Source ## {#ad-if0-abr-stream-source}

### General ### {#ad-if0-general}

The formatting and delivery of media input to the ABR encoder is described by IF-0. The ad insertion architectures in this document are agnostic to the choice of this interface instantiation and as such information in this clause <span class=modal-keyword>shall</span> be considered informational.

Example interface instantiations <span class=modal-keyword>may</span> differ depending on the type of media input being supplied to the architecture. For example, a VOD workflow <span class=modal-keyword>may</span> utilize a mezzanine delivery format such as the CableLabs Video-On-Demand Content Specification [[CABLELABS-VOD]], while a Live workflow <span class=modal-keyword>may</span> utilize a contribution feed delivery format such as MPEG-2 TS [[MPEG2-SYSTEMS]], RIST [[RIST]].

For any instantiation, it is usually beneficial for the media input to contain descriptive metadata about the media input such that the ABR encoder <span class=modal-keyword>may</span> provide conditioning of the encoded output and pass-through said information to components later in the ad insertion streaming architecture. As the format of descriptive metadata <span class=modal-keyword>may</span> be workflow specific, the examples provided below <span class=modal-keyword>should</span> be considered informational only.

### Live Workflow Descriptive Metadata ### {#ad-if0-live-metadata}

In a Live workflow, the descriptive metadata <span class=modal-keyword>may</span> consist of program, segmentation, and splicing information, we will refer to this information as <i>broadcast events</i>. Examples of what <i>broadcast events</i> signal are program start/end, chapter start/end, interstitial, distributor start/end, provider break start/end, content identification, and many others. SCTE-35 [[!SCTE35]] and/or SCTE-104 [[!SCTE104]] are examples of standards used to insert such broadcast events aligned with the media presentation in IF-0. In <a href="#fig-segmented-live-broadcast">Figure 2</a>, we show a segmentation of a live input based on SCTE-104/35.

<a href="#fig-segmented-live-broadcast">Figure 2</a> shows a live broadcast with segmented broadcast information based on broadcast events. In this case broadcast events are used to segment and can optionally be used to signal ad breaks. Nevertheless, more information is carried about the broadcast streams. The placement opportunities are shown in green. For more information relating to the commands supported we refer to SCTE-35 [[!SCTE35]].

<figure id="fig-segmented-live-broadcast">
  <img src="images/part05-figure2.png" width="630" height="773" style="max-width:100%;height:auto" alt="Time chart with the times t1 to t12 from top to bottom and one column for each kind of event: program, chapter, break, three placement columns, and advertisement. The program (1/1) runs from t1 to t12. Chapter 1/3 runs from t1 to t2, chapter 2/3 from t6 to t7 and chapter 3/3 from t11 to t12. Break 1/2 runs from t2 to t6 and break 2/2 from t7 to t11. In break 1/2, a provider placement opportunity (PPO, 1/4) runs from t3 to t6 and distributor placement opportunities (DPO) run from t3 to t4 (2/4), t3 to t5 (3/4) and t4 to t6 (4/4). In break 2/2, a PPO runs from t7 to t8 (1/5), DPOs from t8 to t9 (2/5) and t8 to t11 (3/5), a PPO from t9 to t11 (4/5), and a DPO from t9 to t10 (5/5). In each break, four advertisements 1/4 to 4/4 follow each other, one per time interval. Blue labels show segment_num/segments_expected and orange labels show sub_segment_num/sub_segments_expected.">
  <figcaption>Segmented Live Broadcast with Broadcast Events from SCTE-35 [[!SCTE35]]</figcaption>
</figure>

### VOD Workflow Descriptive Metadata ### {#ad-if0-vod-metadata}

In a VOD workflow, content is delivered to a service provider by a content provider as a package of various assets and metadata that make up the full description of the content. This package contains mezzanine assets that streamable assets <span class=modal-keyword>may</span> be produced from, but <span class=modal-keyword>may</span> also contain still image cover art, promotional assets, and preview trailer assets. The metadata provided alongside assets include basic information such as title, genre, and rating, but also includes advanced metadata such as chapter locations, distribution subscriber requirements, and distributor ad preservation requirements.

One format of this package is described by the CableLabs Video-On-Demand Content Specification [[CABLELABS-VOD]], which we defer to for further information about package structure and data.

### Abstracted Model ### {#ad-if0-abstracted-model}

Media provided in mezzanine or ingest is assumed to have a continuous media time and the timestamp of the media carries through the ABR encoder for each media type as shown in <a href="#fig-abstracted-media-model">Figure 3</a>. In addition, splice points are defined and at these splice points, at a specific media time <var ignore>t<sub>splice</sub></var>, the ABR encoder is expected to prepare the content accordingly in order to permit splicing. The reason and details of each splice point and the conditions <span class=modal-keyword>may</span> be carried through but are irrelevant for the media preparation.

<figure id="fig-abstracted-media-model">
  <img src="images/part05-figure3.svg" width="870" height="396" style="max-width:100%;height:auto" alt="Horizontal lines show media over time. Main video, main audio and subtitles run over the whole time. One auxiliary audio runs from the start until splice point t splice,2, and another auxiliary audio starts at t splice,3 and runs until the end. Four vertical lines mark the splice points t splice,1 to t splice,4.">
  <figcaption>Abstracted Media Model with Splice Points</figcaption>
</figure>

## IF-1: Packager Ingest ## {#ad-if1-packager-ingest}

The ABR encoder provides encoded variants of the media input and prepares CMAF conforming headers, chunks and fragments as defined in ISO/IEC 23000-19 [[!MPEGCMAF]], organized in CMAF structures such as CMAF Tracks and Switching Sets. The content <span class=modal-keyword>may</span> also be provided together with an MPD that follows the DASH Core Profile for CMAF content as defined in ISO/IEC 23009-1 [[!MPEGDASH]]. This reflects what is documented with IF-1a in <a href="#fig-ad-insertion-architecture">Figure 1</a>.

Those CMAF prepared content is assumed to be properly annotated through metadata. The metadata carries information that can be used by the DASH packager for specific information. This reflects what is documented with IF-1a in <a href="#fig-ad-insertion-architecture">Figure 1</a>. A recommended protocol for the combination of the two, IF-1a and IF-1b interface, is the DASH-IF Ingest Spec [[!DASHIF-INGEST]] (CMAF ingest interface).

In addition, the service follows certain service configuration options that are provided by external means. The configuration <span class=modal-keyword>may</span> include information such as the nominal CMAF fragment duration (DASH segment duration), CMAF chunk duration, number and bitrates in a CMAF Switching Set, codec configurations and media profiles, etc. This reflects what is documented with IF-1c in <a href="#fig-ad-insertion-architecture">Figure 1</a>.

The definition of this interface IF-1 is outside of the scope of this document, but in the following clauses several assumptions on the generated media being provided to the DASH packager are taken, pre-dominantly that the encoder produces well-formatted CMAF ISO/IEC 23000-19 [[!MPEGCMAF]] conforming content. Note that these assumptions are not a requirement for this specification, but a service provider <span class=modal-keyword>should</span> understand the downstream system effects if the packager ingest does not follow these assumptions. For example, a transcoding or timeline corrections needs to be done in the DASH packager to meet the output requirements for following interfaces, or a specific addressing scheme <span class=modal-keyword>may</span> have to be used.

The following assumptions are taken:

<ul>
  <li>The ABR encoder produces continuous content with a single CMAF Header for each CMAF Track. There <span class=modal-keyword>may</span> be instances that in between two potential splice points at media times <var ignore>t<sub>splice,i</sub></var> and <var ignore>t<sub>splice,i+1</sub></var> not all Tracks/Switching Sets are provided. However, at least a minimum set of Switching Sets are always present.
  <li>For those CMAF tracks that are present for the entire program, the media time is continuous, also across splice points. This means that the subset of continuously present CMAF Switching sets of the entire program conforms to a CMAF presentation as defined in ISO/IEC 23000-19, clause 7.3.6.
    <p class=note><span class=marker>NOTE:</span> This assumption <span class=modal-keyword>may</span> be relaxed, but if done, there needs to be a signalling for such a discontinuity. Input on this subject would be welcome. Discontinuities <span class=modal-keyword>may</span> be signalled in DASH.</p>
  <li>There are three options for content in between two potential splice points at media times <var ignore>t<sub>splice,i</sub></var> and <var ignore>t<sub>splice,i+1</sub></var>.
    <ul>
      <li>For Option 1 referred to as <i>"Splice-Conditioned Packaging"</i>, the following holds:
        <ul>
          <li>The output of the ABR encoder in between two potential splice points at media times <var ignore>t<sub>splice,i</sub></var> and <var ignore>t<sub>splice,i+1</sub></var> is CMAF conforming, i.e. it conforms to a CMAF presentation as defined in ISO/IEC 23000-19 [[!MPEGCMAF]], clause 7.3.6.
          <li>The first splice point at <var ignore>t<sub>splice,i</sub></var> is the <i>timeline origin</i> of all CMAF tracks in the CMAF presentation as defined in ISO/IEC 23000-19 [[!MPEGCMAF]], clause 7.3.6.
            <p class=note><span class=marker>NOTE:</span> This does not imply that each splice point resets the timeline. Indeed this would contradict the first assumption above that media is time-continuous.</p>
          <li>The ABR encoder provides content that can be converted to conforming DASH content, for example consistent CMAF Fragment duration to enable proper usage of DASH Segment duration signalling, bitrate characteristics for signalling in the MPD, event messages, etc.
          <li>The ABR encoder creates a CMAF Fragment boundary for all CMAF Tracks at <var ignore>t<sub>splice,i</sub></var> and resets the CMAF Fragment duration from here on.
            <p class=note><span class=marker>NOTE:</span> This permits Period boundary insertion at <var ignore>t<sub>splice,i</sub></var> without modification of the CMAF content.</p>
          <li>The ABR encoder creates media for <i>all</i> samples of <i>all</i> CMAF tracks in between <var ignore>t<sub>splice,i</sub></var> and <var ignore>t<sub>splice,i+1</sub></var> with <var ignore>t<sub>splice,i</sub></var> being included and <var ignore>t<sub>splice,i+1</sub></var> being excluded.
            <p class=note><span class=marker>NOTE:</span> This permits to create a Period that is fully covered by content.</p>
          <li>The ABR encoder creates a CMAF Fragment boundary for all CMAF Tracks at <var ignore>t<sub>splice,i+1</sub></var> and resets the CMAF Fragment duration from here on.
            <p class=note><span class=marker>NOTE:</span> This permits Period boundary insertion at <var ignore>t<sub>splice,i+1</sub></var> without modification of the CMAF content.</p>
        </ul>
      <li>For Option 2 referred to as <i>"Splice-Conditioned Encoding"</i>, the following holds:
        <ul>
          <li>The ABR encoder creates a SAP type 1 or 2 at <var ignore>t<sub>splice,i</sub></var> with <var ignore>T<sub>SAP</sub></var> set to <var ignore>t<sub>splice,i</sub></var>. The placement of the SAP type 1 or 2 <span class=modal-keyword>may</span> not and typically does not coincide with a CMAF Fragment boundary.
          <li>The ABR encoder creates a SAP type 1 or 2 at <var ignore>t<sub>splice,i+1</sub></var> with <var ignore>T<sub>SAP</sub></var> set to <var ignore>t<sub>splice,i+1</sub></var>. The placement of the SAP type 1 or 2 typically does not coincide with a CMAF Fragment boundary.
        </ul>
      <li>For Option 3 referred to as <i>"Splice Point Signalling"</i>, no specific encoding and packaging is done at the splice points.
        <ul>
          <li>It <span class=modal-keyword>may</span> be the case that an exact alignment of a SAP type with the splice point <span class=modal-keyword>may</span> not be possible, for example due to the codec or format properties. However, additional SAP types <span class=modal-keyword>may</span> be available, or the media can be accessed quickly by other means, for example by accelerated decoding.
        </ul>
    </ul>
  <li>The ABR encoder passes through timed metadata (from contribution/production feed IF-0) related to the provided descriptive metadata and content conditioning. The following information is needed by the MPD proxy for each splice point:
    <ul>
      <li>The media time of the splice point <var ignore>t<sub>splice,i</sub></var>.
      <li>For each Switching Set that is available in the media stream after the splice point, i.e. it continues or is newly added.
        <ul>
          <li>The type of the splice point
        </ul>
      <li>The presentation time offset of the splice point, i.e. the media time that aligns with the splice point in scale of the value of the <code>@timescale</code> of the Adaptation Set.
      <li>The segment address (number, time) of the Segment that contains the media time of at the splice point.
    </ul>
  <li>The content <span class=modal-keyword>may</span> be provided at once, for example as part of a VoD Asset generation, or the content <span class=modal-keyword>may</span> be provided by the ABR encoder on a continuous timeline, for which real-time and media time advance in concurrently.
</ul>

NOTE: Splice points are defined independent whether you enter or exit the content. It <span class=modal-keyword>may</span> be also the case that within one content generation workflow, certain media encoding follows option 1 whereas others <span class=modal-keyword>may</span> follow option 2 or option 3. For example, video <span class=modal-keyword>may</span> follow option 1, and audio <span class=modal-keyword>may</span> be encoded based on option 3.

The three options for encoder and packager configuration are shown in <a href="#fig-encoder-packager-options">Figure 4</a>. In option 1, CMAF Fragment boundaries are aligned with splice points, and in option 2, splice points <span class=modal-keyword>may</span> occur in the middle of a CMAF Fragment, but are supported by a SAP type 1/2 for random access. In option 3, no SAP type 1 or 2 is necessarily provided at the splice point.

NOTE: As an example, please note that CMAF Fragment #3 in Option 1 <span class=modal-keyword>may</span> be shorter, or it <span class=modal-keyword>may</span> be even longer than CMAF Fragment #2 in order to align Splice Points with CMAF Fragment Boundaries.

<figure id="fig-encoder-packager-options">
  <img src="images/part05-figure4.svg" width="890" height="300" style="max-width:100%;height:auto" alt="Three rows of CMAF Fragments with three splice points as vertical lines and green marks for SAP type 1/2. Encoder output option 1: eight fragments; splice points 1, 2 and 3 are at the start of fragments 1, 4 and 7, and fragments 3 and 6 are shorter. Encoder output option 2: seven fragments of equal length; splice points 2 and 3 are inside fragments 3 and 6, and there is a SAP type 1/2 at each splice point. Encoder output option 3: seven fragments of equal length; splice points 2 and 3 are inside fragments 3 and 6, and the SAP marks are not aligned with the splice points.">
  <figcaption>CMAF Encoder and Packager Options</figcaption>
</figure>

## IF-9: Reference Media Playback and Decryption ## {#ad-if9-reference-playback-decryption}

Another important assumption in the context of this specification is the availability of a reference playback platform that enables a DASH client to use for media playback and decryption. Without limiting the usage of any DASH player, this assumption permits that content is authored such that platforms with certain restrictions can be used.

The DASH Client interacts with the media pipeline on the reference platform via the IF-9 interface. The definition of this interface is out of the scope of this document, but the general assumption of the DASH-IF IOP is an MSE [[MSE]] / EME [[EME]] reference pipeline.

Furthermore, it is assumed, for interoperability and/or robustness of this interface, that the reference playback platform supports the playback requirements defined by the Consumer Technology Association Web Application Video Ecosystem Project (CTA Wave) Device playback specification [[!CTA5003]].

Specifically, in the context of this specification, a playback platform is expected to support playback requirements as documented in clause 8 of CTA-WAVE 5003 [[!CTA5003]] for any content conforming to a CMAF Switching Set according to CMAF media profile included in an MPD, namely:

* 8.2 Sequential Track Playback
* 8.3 Random Access to Fragment
* 8.4 Random Access to Time
* 8.5 Switching Set Playback
* 8.8 Playback over WAVE Baseline Splice Constraints
* 8.13 Restricted Splicing of Encrypted Content
* 8.14 Sequential Playback of Encrypted and Non-Encrypted Baseline Content

If a playback platform wants to consume content authored according to encoding and packaging option 2 or 3, ("Splice-Conditioned Encoding" and "Splice Signalling", respectively) as defined in clause 8.2.2 for content conforming to a CMAF Switching Set according to CMAF media profile included in an MPD, is expected to support the following playback requirements as documented in clause 8 of CTA-WAVE 5003 [[!CTA5003]].

* 8.9 Out-Of-Order Loading
* 8.10 Overlapping Fragments

Finally, it is assumed that the reference playback platform can be used in order to query proper capabilities such that MPD information can be transformed into capability queries, e.g. if a codec is supported. Device Capability queries is discussed in clause 6.4 of CTA-WAVE 5003 [[!CTA5003]].

## IF-2: Content Preparation ## {#ad-if2-content-preparation}

The format and requirements of the DASH manifests and segments output by the DASH Packager / MPD Generator for use later in the ad insertion architecture is described by IF-2. The DASH IOP Guidelines provide the general normative requirements on the DASH output and we assume those as a baseline set of requirements. Here we provide further normative requirements for the ad insertion architectures.

Generally, for each known ad splice point, the DASH Packager/MPD Generator <span class=modal-keyword>should</span> either:

1. Insert a Period boundary at point <var ignore>t<sub>splice,i</sub></var>. and provide the properties of the splice point for each splice point.
2. Insert sufficient signalling, for example in an Event stream, such that the splice point with its properties is identified and a Period can be easily added at the splice point without reading the Segments. The signalling semantics are provided in clause [[#ad-if1-packager-ingest]].

The recommendation of providing a Period boundary at splice points within the DASH Packager / MPD Generator is made such that the downstream Ad Insertion MPD Manipulator can perform replacements and insertions on the MPD-level only without accessing the content segments.

<span class=modal-keyword>Should</span> the DASH Packager / MPD Generator not be aware of what splice points are appropriate for ad insertion, the Period boundaries <span class=modal-keyword>may</span> be omitted and instead be created by the downstream Ad Insertion MPD Manipulator, further details of this operation are provided as part of IF-5.

In the following it assumed that at least one media type (typically video) follows the content generation according to clause [[#ad-if1-packager-ingest]], option 1 ("Splice-Conditioned Packaging") as defined in the CMAF Profile for DASH and furthermore it is assumed:

Each CMAF Fragment generates one DASH Segment

* The content is provided in a live session, i.e. CMAF fragments or CMAF chunks are made available to the DASH packager once completed.
* The minimum splice point advance notice time is known, i.e. the DASH packager gets a pre-notification or ad avail for a splice point that will be added to the media. This allows the DASH Packager to configure the minimum update period of the MPD properly. By this, the DASH client or MPD proxy requests the MPD in high enough frequency such that none of the announced Periods in the MPD are missed. Other workflows are possible, for example MPDs are regularly pushed to the MPD Proxy. For example, in SCTE-35 [[!SCTE35]], the advance notice is recommended to provide an advance notice of at least 4s.

Then a DASH packager produces content by (i) generating an initial MPD, and (ii) dynamic operation of the packager including MPD processing/updates and Segment offering.

The initial MPD is generated as follows:

<ul>
  <li>The CMAF data is mapped to the MPD using the DASH core profile for CMAF content as defined in ISO/IEC 23009-1 [[!MPEGDASH]]. Note that quite many details are defined in this profile.
  <li>For every CMAF Switching Set that is known to be offered in the MPD, an Initialization Set as defined in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 6.3.3) <span class=modal-keyword>should</span> be added that describes all known static parameters for the CMAF Switching Set, preferably based on the information in the CMAF Master Header (i.e. a CMAF Header that is sufficient to initialize the media pipeline for continuous playback, see CTA WAVE 5003 [[!CTA5003]] for details) for this CMAF Switching Set.
    <ul>
      <li>Every Initialization Set gets assigned a unique id.
      <li>For every CMAF Switching Set that is not known to be offered on a continuous basis, the <code>@inAllPeriods</code> of the Initialization Set is set to <code>false</code>.
      <li>For every CMAF Switching Set that is known to be offered on a continuous basis, the <code>@inAllPeriods</code> of the Initialization Set is set to <code>true</code> or the attributed is omitted. This is typically the case for a live content that a main audio and video CMAF switching set is provided in a continuous basis.
    </ul>
  <li>The <code><b>MPD</b>@availabilityStartTime</code> is set to an arbitrary value, for example to 01/01/1970.
  <li>The <code>@minimumUpdatePeriod</code> is set sufficiently small such that DASH clients and MPD proxies do not miss Periods created for announced splice points taking into account the minimum splice point advance notice time.
  <li>For each Period, a unique ID for the main content <span class=modal-keyword>should</span> be carried in an <code><b>AssetIdentifier</b></code> descriptor. Examples for identification schemes are as follows:
    <ul>
      <li>An EIDR identification scheme, defined by SMPTE RP 2079-2013 [[!SMPTE-RP2079]], is signalled by setting:
        <ul>
          <li><code>@schemeIdUri</code> to <code>"urn:eidr"</code>
          <li><code>@value</code> to a valid canonical EIDR entry as defined in SMPTE RP 2079-2013 [[!SMPTE-RP2079]]
        </ul>
      <li>In the absence of other identification schemes, the DASH-IF scheme <span class=modal-keyword>may</span> be used defined as follows:
        <ul>
          <li><code>http://dashif.org/guidelines/v5/asset-id</code> (previously <code>@schemeIdUri</code> to <code>"urn:org:dashif:asset-id:2014"</code>)
          <li><code>@value</code> to a MovieLabs ContentID URN ([[!EIDR-FORMAT]], 2.2.1)
        </ul>
    </ul>
    <p class=note><span class=marker>NOTE:</span> Based on the MPEG MPD restrictions, at most a single Asset Identifier <span class=modal-keyword>may</span> be added per Period.</p>
  <li>The initial MPD follows the main content in <a href="#tab-main-live-content-mpd">Table 2</a>.
</ul>

For every splice point <i>i</i> at time <var ignore>t<sub>splice,i</sub></var>, if a Period is generated, the following applies:

<ul>
  <li>If it is the first Period in the presentation and the media is "starting" to be produced:
    <ul>
      <li><code>@start</code> of the Period is set to <i>NOW</i> - <code>@availabilityStartTime</code> with some possible margins to address different Segment availability times, for example due to publication delay on a CDN.
    </ul>
  <li>If it is not the first Period in the presentation:
    <ul>
      <li><code>@start</code> of the Period is set to the sum of the value of <code><b>Period</b>@start</code> of the previous period and the interval between the two splice points (<var ignore>t<sub>splice,i</sub></var> - <var ignore>t<sub>splice,i-1</sub></var>)
      <li>Period continuity is signaled across all Adaptation Sets that are continuing across the Period boundary. Preferably the same signaling and track structure is used.
    </ul>
  <li>Every available CMAF Switching Set in the CMAF Presentation is mapped to one Adaptation Set using the DASH Core Profile for CMAF content as defined in ISO/IEC 23009-1 [[!MPEGDASH]]. In addition, the following restrictions apply for each Adaptation Set:
    <ul>
      <li>The <code>@presentationTimeOffset</code> is set to <var ignore>t<sub>splice,i</sub></var> normalized by the <code>timescale</code>.
      <li>For Option 1 <i>"Splice-Conditioned Packaging"</i>:
        <ul>
          <li>The value of <code>@eptDelta</code> is 0 and <span class=modal-keyword>should</span> therefore be absent.
          <li>The <code>@startNumber</code> or <code><b>SegmentTimeline</b></code> is set such that it references the first Segment in the Period after the splice point.
        </ul>
      <li>For Option 2 and 3 (which is basically a generalization to option 1), all details are provided in the DASH Core Profile for CMAF content.
      <li>Period continuity <span class=modal-keyword>should</span> be signaled to indicate, which Adaptation Set follows continuously the previous one and for Representations with the same <code>@id</code> within continuous Adaptation Sets, the continuity is signaled.
      <li>If the CMAF Switching Set is identical to one for which an Initialization Set was set, then all parameters from the Initialization Set are copied into this Adaptation Set and the <code>@initializationRefId</code> is set to the one referred to.
    </ul>
</ul>

NOTE: This operation does not consider aspects such as inconsistent/variable segment durations within a CMAF Presentation, upstream losses or errors, etc. Any of such occurrences <span class=modal-keyword>may</span> result in additional Periods that <span class=modal-keyword>may</span> be added according to the DASH-IF IOP guidelines.

The mapping is shown in <a href="#fig-fragment-dash-mapping">Figure 5</a>.

<figure id="fig-fragment-dash-mapping">
  <img src="images/part05-figure5.svg" width="978" height="428" style="max-width:100%;height:auto" alt="Mapping of CMAF Fragments to DASH Segments in one MPD with three Periods and two Initialization Sets. Top, option 1, Initialization Set 1: eight CMAF Fragments with boundaries at the Period starts; DASH Segments 1.1.1 to 1.1.3 are in Period 1, 2.1.1 to 2.1.3 in Period 2, and 3.1.1 and 3.1.2 in Period 3; each segment points to one fragment. Bottom, option 3, Initialization Set 2: CMAF Fragments of equal length that are not aligned with the Period starts; DASH Segments 1.2.1 to 1.2.3 belong to Period 1, 2.2.1 to 2.2.4 to Period 2, and 3.2.1 and 3.2.2 to Period 3; the segments overlap at the Period boundaries, so a fragment that contains a Period boundary is referenced from both Periods.">
  <figcaption>CMAF Fragment to DASH Mapping for Option 1 and 3</figcaption>
</figure>

<a href="#tab-main-live-content-mpd">Table 2</a> defines the relevant parameters for the main content MPD.

<table class="data" id="tab-main-live-content-mpd">
  <caption>DASH-IF Main live content MPD</caption>
  <thead><tr><th>Element or Attribute Name<th>Use<th>Description
  <tbody>
    <tr><td><code><b>MPD</b></code><td><td>Provides the requirements for DASH-IF main content. Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.1).
    <tr><td style="padding-left:2.2em"><code><b>ServiceDescription</b></code><td>0 … N<td>
    <tr><td style="padding-left:3.7em"><code><b>Latency</b>@target</code><td>O<td>A target latency <span class=modal-keyword>may</span> be provided
    <tr><td style="padding-left:2.2em"><code>@profiles</code><td>M<td><span class=modal-keyword>should</span> include a profile indicator for the DASH CMAF profile <code>"urn:mpeg:dash:profile:cmaf:2019"</code>.
    <tr><td style="padding-left:2.2em"><code><b>InitializationSet</b></code><td>0 … N<td><span class=modal-keyword>may</span> be present and the <code>@inAllPeriods</code> <span class=modal-keyword>may</span> be set to true in order to express the continuity of content across Period boundaries.
    <tr><td style="padding-left:2.2em"><code><b>ProgramInformation</b></code><td>0…N<td>This <span class=modal-keyword>should</span> be used to describe information about the main content. More details <span class=modal-keyword>may</span> be provided.
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code><td>1 … N<td>One or more Periods <span class=modal-keyword>shall</span> be present. Provides the requirements for main live content. Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.2).
    <tr><td style="padding-left:3.7em"><code>@xlink:href</code><td>R<td><span class=modal-keyword>Shall</span> be absent.
    <tr><td style="padding-left:3.7em"><code>@xlink:actuate</code><td>R<td><span class=modal-keyword>Shall</span> be absent.
    <tr><td style="padding-left:3.7em"><code>@start</code><td>M<td><span class=modal-keyword>Shall</span> be present.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>This <span class=modal-keyword>should</span> be used to provide an explicit main content identifier
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>specifies an event stream.<br>
      There are two types of Events:<ul><li>Event Streams terminating in MPD Proxy/Ad processor.<li>Events Streams continuing even if an ad is inserted.</ul>The handling of these Events is decided by the proxy, for more details see below.
    <tr><td style="padding-left:5.2em"><code>@presentationTimeOffset</code><td>OD<td>is needed for multi-period split events across Period boundaries. For details refer to ISO/IEC 23009-1 [[!MPEGDASH]].
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>At least one Adaptation Set <span class=modal-keyword>shall</span> be present.
    <tr><td style="padding-left:5.2em"><code>@xlink:href</code><td>R<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:5.2em"><code>@xlink:actuate</code><td>R<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:6.7em"><code><b>SegmentBase</b>@presentationTimeOffset</code><td>OD default: 0<td><span class=modal-keyword>shall</span> be set to the correct value of the presentation time of the Adaptation Set at the start of the Period, if the presentation time is not equal to 0.
    <tr><td style="padding-left:5.2em"><code>@contentType</code><td>M<td><span class=modal-keyword>Shall</span> be present
    <tr><td style="padding-left:5.2em"><code><b>SegmentList</b></code><td>0<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:5.2em"><code><b>Representation</b></code><td>1 … N<td>specifies a Representation. At least one Representation element <span class=modal-keyword>shall</span> be present in each Adaptation Set.<br>
      Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.3).
    <tr><td style="padding-left:3.7em"><code><b>EmptyAdaptationSet</b></code><td>0<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:2.2em"><code><b>UTCTiming</b></code><td>1 … N<td>At least one <span class=modal-keyword>shall</span> be present
    <tr><td colspan=3><b>Key</b><br>
      
      For attributes: M=mandatory, O=optional, R=removed<br>
      For elements: &lt;minOccurs&gt;…&lt;maxOccurs&gt; (N=unbounded)<br>
      Elements are <code><b>bold</b></code>; attributes are <code>non-bold</code> and preceded with an <code>@</code>.
</table>

## IF-3: Ad Avail Signalling ## {#ad-if3-ad-avail-signalling}

### Introduction ### {#ad-if3-ad-avail-signalling-general}

<i>Opportunity metadata</i> is made up of the original descriptive metadata of the input media related to signalling of ad opportunities and the content segmentation information generated by the DASH Packager. Carriage of opportunity metadata in the presentation output by the DASH Packager / MPD Generator is done via IF-3.

The following normative statements on opportunity metadata carriage are made:

* Opportunity metadata <span class=modal-keyword>shall</span> be carried through DASH MPD Events.

The requirement of MPD Events over other carriage mechanisms is made such that the downstream Ad Insertion MPD Manipulator can perform insertions without accessing the content segments.

NOTE: This does not exclude the option that equivalent metadata is present inband, but it is not expected that the MPD Proxy make use of such inband information.

While the carriage method is considered normative, the format of the metadata is workflow dependent. Examples of known schemes are provided in the subsequent sub-clauses of this interface. For the purposes of this document, we will assume the carriage of opportunity metadata via SCTE-35 signalling in DASH MPD Events. Other methods and formats <span class=modal-keyword>may</span> be used, but a service provider <span class=modal-keyword>should</span> understand the downstream system effects if the packager does not follow this assumption.

Any opportunity metadata used in the context of this specification MUST provide:

<ul>
  <li>the presentation time (in media time) of the splice point that corresponds to the start of an opportunity.
  <li>either:
    <ul>
      <li>the guaranteed accurate duration of the opportunity, or
      <li>an expected duration of the opportunity, if known, and
      <li>the identifier of a later metadata event that will signal the accurate end of the opportunity
    </ul>
</ul>

As an example, clause [[#ad-if3-scte35-opportunity-signalling]] provides an overview how SCTE-35 can be used to fulfil the requirements of a DASH-IF external opportunity signalling.

### Opportunity Signalling via SCTE-35 ### {#ad-if3-scte35-opportunity-signalling}

SCTE-35 describes a set of command messages that can be utilized to describe ad opportunities within a presentation. Typically, the broadcast events for a LIVE presentation are already signaled as SCTE-35 commands which <span class=modal-keyword>may</span> be directly used, but a VOD workflow <span class=modal-keyword>may</span> optionally synthesis a series of SCTE-35 commands to describe the conditioning and opportunities in a VOD presentation as well.

The SCTE 214-1 [[!SCTE214-1]] / 214-3 [[!SCTE214-3]] specification defines a set of event schemes for carrying SCTE-35. The appropriate event scheme to use depends on the utilized DASH mechanism, DASH MPD Events <span class=modal-keyword>may</span> use either <code>urn:scte:scte35:2013:xml</code> or <code>urn:scte:scte35:2014:xml+bin</code>.

An example of carrying SCTE-35 with MPD Events using the <code>urn:scte:scte35:2014:xml+bin</code> scheme is shown in <a href="#tab-scte35-example">Table 3</a>. The timing described within the SCTE-35 payload provide the <code><b>Event</b></code> properties <code>@id</code>, <code>@presentationTime</code>, and <code>@duration</code> properties. The id <span class=modal-keyword>may</span> be used to filter out duplicate events. In this example the payload is encoded using Base64 enclosed in the <code><b>Binary</b></code> element per SCTE 35.

For signalling opportunity metadata, it is common place to use a SCTE-35 <code>time_signal()</code> splice command that carries a <code>segmentation_descriptor()</code> splice descriptor. Alternatively the legacy <code>splice_insert()</code> command <span class=modal-keyword>may</span> be used. In this case the Event duration equals the break duration in the splice, which is the expected duration of the ad break. The <code>out_of_network</code> indicator is set to <code>true</code> when the splice into an advertisement slot occurs. A break can be terminated early by an additional MPD Event carrying a <code>splice_insert()</code> command with the <code>out_of_network</code> indicator set to 0 and the splice immediate flag set.

The presentation time of the splice point is provided by the <code>splice_time()</code> structure present within the command and is represented in the Event Stream as the value of the <code>@presentationTime</code> attribute of the Event.

Opportunity boundaries are signalled by pairs of <code>segmentation_descriptor() segment_type_id</code> values, for full details on valid pairings see SCTE-35 [[!SCTE35]], clause 10.3.3.5. The <code>segmentation_descriptor()</code> pair will contain the same value for the <code>segmentation_event_id</code> field allowing for them to be properly matched.

If an expected opportunity duration is known, the segment start <code>segmentation_descriptor()</code> <span class=modal-keyword>may</span> provide the expected duration in the <code>segmentation_duration</code> field which <span class=modal-keyword>may</span> be represented in the Event Stream as the value of the <code>@duration</code> attribute of the <code><b>Event</b></code> until the final duration is known.

With SCTE-35, the final accurate duration is only established when the segment end <code>segmentation_descriptor()</code>, identified by the matching <code>segmentation_event_id</code>, is encountered. The segment end descriptor <span class=modal-keyword>may</span> occur at, before, or after the duration specified by the segment start descriptor. The final duration of the opportunity is calculated as the difference between the splice times of the segmentation pairs and is represented in the Event Stream as the value of the <code>@duration</code> attribute of the Event.

<table class="data" id="tab-scte35-example">
  <caption>Example of a SCTE-35 message embedded as an MPD event using SCTE 214</caption>
  <tbody>
    <tr><td>
<xmp>
<EventStream
  schemeIdUri="urn:scte:scte35:2014:xml+bin"
  timescale="1">
  <Event presentationTime="1540809120" duration="24" id="1999">
    <scte35:Signal>
       <scte35:Binary>
           /DAhAAAAAAAAAP/wEAUAAAfPf+9/fgAg9YDAAAAAAAA/APOv
       </scte35:Binary>
    </scte35:Signal>
  </Event>
</EventStream>
</xmp>
</table>

NOTE: While the presentation time is 48 years, the presentation time <span class=modal-keyword>may</span> and typically is adjusted by the <code>@presentationTimeOffset</code> to align with the Period start time.

## IF-4: Ad Decisioning and Exchange Interfaces ## {#ad-if4-decisioning-exchange}

### Introduction ### {#ad-if4-decisioning-exchange-general}

Information about ad content to insert into a presentation is retrieved from the Ad Decision and Ad Content server(s) via the IF-4 interfaces. The request from the Ad Insertion MPD Manipulator for ad content provides all the information needed to perform ad decisioning, including content metadata and opportunity descriptions. The response is then translated by the Ad Insertion MPD Manipulator into the DASH structures detailed in IF-5.

There are many details corresponding to the functions of ad requests and ad decisioning, as such this document identifies 6 different sub-interfaces that outline primary interactions of ad requests and decisioning.

The identified 6 sub-interfaces are:

* Interface IF-4a: Ad Decision request parameters. For details see [[#ad-if4a-decision-request-parameters]].
* Interface IF-4b: Content Conditioning request parameters. For details see [[#ad-if4b-content-conditioning-parameters]].
* Interface IF-4c: Recommended Dynamic Ad Content response format. For details see [[#ad-if4c-dynamic-ad-content-response]].
* Interface IF-4d: Recommended Ad Content Storage format. For details see [[#ad-if4d-ad-content-storage]].
* Interface IF-4e: Ad Selection Result format. For details see [[#ad-if4e-ad-selection-result]].
* Interface IF-4f: Slate Content. For details see [[#ad-if4f-slate-content]].

These sub-interfaces are described independently to better define the data and interactions that occur as part of an ad insertion architecture, but no assumption is made about the actual architecture and deployment form of the Ad Decision and Ad Content server(s). Instead, this document assumes the following:

<ul>
  <li>There exists an Ad Decision entity that accepts request parameters of the form described by IF-4a and provides a decision of the form described by IF-4e.
  <li>There exists an Ad Content entity that accepts conditioning parameters of the form described by IF-4b and:
    <ul>
      <li>Provides the ad content of the form described by IF-4c
      <li><span class=modal-keyword>May</span> also provide filler slate content of the form described by IF-4f
    </ul>
  <li>The Ad Decision and Ad Content entity <span class=modal-keyword>may</span> be the same system or independent systems.
  <li>The ad content server <span class=modal-keyword>may</span> or <span class=modal-keyword>may</span> not be stored in the storage format described by IF-4d. However, this document defines a recommended storage format to interop with CMAF workflows.
</ul>

### IF-4a: Ad Decision request parameters ### {#ad-if4a-decision-request-parameters}

#### Decisioning Parameters #### {#ad-if4a-decisioning-parameters}

This document does not specify a specific format, but only discusses some principle approaches. Additional details on specific formats are for further study.

A <i>decisioning parameter</i> is a piece of information about the content stream, consumption medium, or end user that is used by the Ad Decisioning Server as part of the advertisement qualification and selection process. The Ad Insertion MPD Manipulator collects and sends this information to the Ad Decisioning Server as part of IF-4a.

The transmission of decisioning parameters is highly integration dependent, but examples of commonly used industry parameters are:

* Content Unique Identifier
* Content Genre
* Content Language
* Service Provider Identifier
* Device Type (TV, SetTop, Mobile, Computer, etc)
* Device Manufacturer
* Device Model
* End User IP Address
* End User Zip Code

The methods for carrying decisioning parameters in the request from the Ad Insertion MPD Manipulator to the Ad Content Server <span class=modal-keyword>may</span> follow the same guidelines as methods used on requests between the DASH Client and the Ad Insertion MPD Manipulator. Refer to interface IF-7a for further details on these methods.

#### Decisioning Modes #### {#ad-if4a-decisioning-modes}

The <i>decisioning mode</i> of an Ad Decisioning Server dictates how the server chooses to fulfil ad requests made by a caller. The Ad Insertion MPD Manipulator must specify the decisioning mode for the Ad Decisioning Server to use via IF-4a based on the implemented ad insertion architecture. There are two general modes of ad decisioning that the SSAI and SGAI architectures respectively enable: <i>stream level decisioning</i> and <i>pod level decisioning</i>.

With <i>stream level decisioning</i>, all advertisement opportunities are decided prior to DASH client receiving the stream. A SSAI architecture accomplishes this by having the Ad Insertion MPD Manipulator send the IF-3 supplied opportunity metadata to the Ad Decision server via IF-4a. The result of the ad decision request will contain advertisements for the entirety of the stream which the Ad Insertion MPD Manipulator transforms into an IF-5 manifest a mixture of content and advertisements.

After a DASH client receives a stream produced from an SSAI architecture, the stream will remain fixed for the duration of the playback session, e.g. the same advertisements will play again <span class=modal-keyword>should</span> the user choose to rewind the stream.

With <i>pod level decisioning</i>, advertisement opportunities are decided just as the DASH client reaches the opportunity within the stream. A SGAI architecture accomplishes by having the Ad Insertion MPD Manipulator use the IF-3 supplied opportunity metadata to generate an IF-5 manifest with a mixture of content and remote entities that represent opportunities. As the client reaches remote entities during playout, the client utilizes IF-7 to return the opportunity metadata to the Ad Insertion MPD Manipulator which then sends the data to the Ad Decision server via IF-4a. The result of the ad decision request will contain advertisements for this single opportunity which the Ad Insertion MPD Manipulator transforms into an IF-7 response for the client to consume.

After a DASH client receives a stream produced from an SGAI architecture, the stream can continue to change for the duration of the playback session, e.g. the advertisements can be re-decisioned <span class=modal-keyword>should</span> the user choose to rewind the stream.

### IF-4b: Content Conditioning request parameters ### {#ad-if4b-content-conditioning-parameters}

A <i>conditioning parameter</i> is a piece of information about the encoding/packaging of the content stream or a client player capability that is used by the Ad Content Server to ensure an ad creative is compatibly encoded for inclusion in the generated presentation. The Ad Insertion MPD Manipulator collects and sends this information to the Ad Content Server as part of IF-4b.

The transmission of conditioning parameters is highly integration dependent, but examples of commonly used industry parameters are:

* Video / Audio Codecs
* Player Splice Condition Robustness
* Encryption Schemes

NOTE: The information that <span class=modal-keyword>should</span> be added is the one that was used to initialize the playback for the main content. We review the CMAF/DASH Core Profile. Examples are: CMAF Master Headers, width and height, etc.

It is expected that an Ad Content Server will use a best effort approach to utilize the provided conditioning parameters, but no requirement for real-time transcoding of ad content to fit all parameters is made by this document. Further recommendations on the usage of conditioning parameters by the Ad Content Server are made by interface IF-4c.

The methods for carrying conditioning parameters in the request from the Ad Insertion MPD Manipulator to the Ad Content Server <span class=modal-keyword>may</span> follow the same guidelines as methods used on requests between the DASH Client and the Ad Insertion MPD Manipulator. Refer to interface IF-7b for further details on these methods.

### IF-4e: Ad Selection Result format ### {#ad-if4e-ad-selection-result}

#### Overview #### {#ad-if4e-overview}

The response of the Ad Decision Server identifies the advertisements decisioned by the server and provides information associated with the advertisement such as general metadata, viewability requirements, media files, mezzanines, and tracking events. The actual ad content is provided by the Ad Content Server, preferably following the DASH-IF Ad Content format as defined in clause [[#ad-if4c-dynamic-ad-content-response]]. Depending on the decisioning mode, the decision response <span class=modal-keyword>may</span> optionally contain the placement and ordering of advertisements as well.

While the general information carried in the response is described in this interface, the explicit format of this response is workflow dependent. Examples of known industry formats are given in the subsequent sub-clauses of this interface.

For an ad selection result format to be used in the context of this specification, the result format MUST include the following information:

* A reference to one or multiple well-defined ad content, each with a well-defined duration.

The result format <span class=modal-keyword>may</span> include:

* Tracking beacons
* Identifiers
* Campaign information
* Tracking information

For the purposes of this document we only assume the existence of this described information, but make no requirement or recommendation on the format used to specify this information.

The following sub-clauses provide an informational overview of well-known industry formats for ad decisioning and how each format can be utilized to carry the described information.

#### IAB VAST #### {#ad-if4e-vast}

An instantiation of IF-4e is standardized by the Interactive Advertising Bureau (IAB) as the Digital Video Ad Serving Template (VAST) [[VAST]] specification.

The VAST specification provides structure definitions for representing a variety of ad types, including linear, non-linear, and companion. A single VAST response <span class=modal-keyword>may</span> contain a stand-alone ad slot or a whole pod of ad slots, and each ad structure can provide general metadata, viewability requirements, media files, mezzanines, and tracking events.

In VAST, a reference to DASH-IF ad content (as defined in clause [[#ad-if4c-dynamic-ad-content-response]]) <span class=modal-keyword>may</span> be provided for each of the Ad element contained in the response. Specifically, each <code>Ad</code> element <span class=modal-keyword>may</span> contain a <code><b>MediaFile</b></code> element, under the path <code><b>Ad.InLine.Creatives.Linear.MediaFiles</b></code>, where:

* <code>@type</code> is compatible to <code>"application/dash+xml profiles=&#39; http://dashif.org/guidelines/dashif-ad-content&#39;"</code>
* The value of <code><b>MediaFile</b></code> is a URI that resolves to the DASH-IF ad content MPD.

#### SCTE-130 #### {#ad-if4e-scte130}

Another instantiation of IF-4e is standardized by the Society of Cable Telecommunications Engineers (SCTE) as the response of the Ad Decision Service (ADS). The ADS is responsible for determining how advertising content is combined with non-advertising content. The exact format and schema of the ADS response is normatively defined within SCTE-130 Part 3 [[!SCTE130-3]], which we defer to for detailed information.

In SCTE-130, a reference to DASH-IF ad content (as defined in clause [[#ad-if4c-dynamic-ad-content-response]]) <span class=modal-keyword>may</span> be derived for each <code><b>Placement</b></code> element contained in the <code><b>PlacementResponse</b></code> structure. Specifically, each <code><b>Placement</b></code> <span class=modal-keyword>may</span> contain a <code><b>core:AssetRef</b></code> element, under the path(s) <code><b>Placement.coreContent</b></code> or <code><b>Placement.CoreRotationList.core:Content</b></code>, where the supplied <code>@assetID</code> <span class=modal-keyword>may</span> be used to retrieve the content from the Ad Content Server specified by <code>@providerID</code>.

NOTE: The description above is provided by a basic understanding of SCTE 130-3, <span class=modal-keyword>should</span> an expert have corrections or additional examples please feel free to provide feedback.

### IF-4d: DASH-IF Ad Content Storage format ### {#ad-if4d-ad-content-storage}

This interface provides a recommended content format for ad content that is expected to be dynamically inserted into a DASH Live or On-Demand Media Presentation.

Ad content is recommended to follow the DASH-IF Ad content format as defined in the following. This specification does not exclude the use of other content, but the content author <span class=modal-keyword>should</span> be aware of any differences to the DASH-IF Ad Content format.

DASH-IF Ad follows the restrictions and requirements according of this specification and <span class=modal-keyword>may</span> be produced independently of the main content for insertion into well-formatted main content by simple MPD manipulation processes.

If content is offered conforming to the DASH-IF Ad content format and follows the following requirements and recommendations, then it <span class=modal-keyword>may</span> be annotated with a <code>@profiles</code> parameter: <code>"http://dashif.org/guidelines/dashif-ad-content"</code>.

The following requirements for DASH-IF Ad Content apply:

The content <span class=modal-keyword>shall</span> be provided as a DASH Media Presentation, i.e. a complete MPD with referenced Segments and <span class=modal-keyword>shall</span> follow the semantics in

<ul>
  <li><a href="#tab-ad-content-mpd">Table 4</a>.
  <li>The DASH Media Presentation <span class=modal-keyword>shall</span> conform to the DASH Core Profile for CMAF content as defined in ISO/IEC 23009-1 [[!MPEGDASH]].
  <li>The presentation time <span class=modal-keyword>shall</span> be anchored to 0. Specifically, this means:
    <ul>
      <li>The <code>@presentationTimeOffset</code> <span class=modal-keyword>shall</span> be absent, i.e. it is assumed to be zero.
      <li>The <code>@eptDelta</code> <span class=modal-keyword>shall</span> be absent, i.e. the earliest presentation time of each Segment is 0.
    </ul>
    <p class=note><span class=marker>NOTE:</span> An important assumption for the above profile is the availability of content for CMAF Tracks over the entire Period. Content <span class=modal-keyword>may</span> be overlapping at the end of the Period.</p>
  <li>The DASH Media Presentation <span class=modal-keyword>shall</span> contain exactly one Period.
  <li>The <code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be set to <code>&#39;static&#39;</code>.
</ul>

The following recommendations for DASH Ad Content apply:

<ul>
  <li>The MPD <span class=modal-keyword>should</span> contain a profile indicator signalling <code>"http://dashif.org/guidelines/dashif-ad-content"</code>
  <li>The content <span class=modal-keyword>should</span> be offered in segmented format using the Segment timeline.
  <li>The Segment durations within one Adaptation Set <span class=modal-keyword>should</span> be approximately identical.
  <li>The content <span class=modal-keyword>may</span> and typically <span class=modal-keyword>should</span> include multiple variants for the same ad, for example different codecs, formats and resolutions in order for the Dynamic Conditioning, the MPD proxy or a DASH client to adjust the ad to the current playback conditions.
  <li>An <code><b>AssetIdentifier</b></code> descriptor <span class=modal-keyword>should</span> be present to carry a globally unique content ID for the ad content. Examples for asset identifier schemes are:
    <ul>
      <li>An Ad-ID identification scheme, defined by SMPTE 2092-1 [[!SMPTE-RP2092-1]], is signalled by setting:
        <ul>
          <li><code>@schemeIdUri</code> to <code>"urn:smpte:ul:060E2B34.01040101.01200900.00000000"</code>
          <li><code>@value</code> to the canonical full Ad-ID identifier as defined in SMPTE RP 2092-1 [[!SMPTE-RP2092-1]].
        </ul>
      <li>In the absence of other identification schemes, DASH-IF defines scheme <span class=modal-keyword>may</span> be signalled by setting:
        <ul>
          <li><code>@schemeIdUri</code> to <code>"http://dashif.org/guidelines/v5/asset-id"</code>
          <li><code>@value</code> to a MovieLabs ContentID URN ([[!EIDR-FORMAT]], 2.2.1)
        </ul>
    </ul>
</ul>

<table class="data" id="tab-ad-content-mpd">
  <caption>DASH-IF Ad content MPD</caption>
  <thead><tr><th>Element or Attribute Name<th>Use<th>Description
  <tbody>
    <tr><td><code><b>MPD</b></code><td><td>Provides the requirements for ad insertion content. Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.1).
    <tr><td style="padding-left:2.2em"><code>@profiles</code><td>M<td><span class=modal-keyword>should</span> include a profile indicator signalling <code>http://dashif.org/guidelines/dashif-ad-content</code> and <span class=modal-keyword>shall</span> include a profile identifier for the DASH CMAF profile <code>“urn:mpeg:dash:profile:cmaf:2019”</code> profile. This also means that the content follows the CMAF Profile.
    <tr><td style="padding-left:2.2em"><code>@type</code><td>M<td><span class=modal-keyword>Shall</span> be set to <code>static</code>
    <tr><td style="padding-left:2.2em"><code>@mediaPresentationDuration</code><td>R<td><span class=modal-keyword>Shall not</span> be present.
    <tr><td style="padding-left:2.2em"><code>@minimumUpdatePeriod</code><td>R<td><span class=modal-keyword>Shall not</span> be present, implied by type static.
    <tr><td style="padding-left:2.2em"><code>@minBufferTime</code><td>M<td><span class=modal-keyword>Shall</span> be present
    <tr><td style="padding-left:2.2em"><code>@timeShiftBufferDepth</code><td>R<td><span class=modal-keyword>Shall not</span> be present
    <tr><td style="padding-left:2.2em"><code>@suggestedPresentationDelay</code><td>R<td><span class=modal-keyword>Shall not</span> be present
    <tr><td style="padding-left:2.2em"><code>@maxSegmentDuration</code><td>R<td><span class=modal-keyword>Shall not</span> be present
    <tr><td style="padding-left:2.2em"><code>@maxSubsegmentDuration</code><td>R<td><span class=modal-keyword>Shall not</span> be present
    <tr><td style="padding-left:2.2em"><code><b>ProgramInformation</b></code><td>0…N<td>This <span class=modal-keyword>should</span> be used to describe information about the ad.
    <tr><td style="padding-left:2.2em"><code><b>BaseURL</b></code><td>0<td><span class=modal-keyword>Shall not</span> be present. If a Base URL is present, then it is as part of the Period.
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code><td>1<td>Exactly one Period <span class=modal-keyword>shall</span> be present. Provides the requirements for ad insertion content. Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.2).
    <tr><td style="padding-left:3.7em"><code>@xlink:href</code><td>R<td><span class=modal-keyword>Shall</span> be absent.
    <tr><td style="padding-left:3.7em"><code>@xlink:actuate</code><td>R<td><span class=modal-keyword>Shall</span> be absent.
    <tr><td style="padding-left:3.7em"><code>@start</code><td>R<td><span class=modal-keyword>Shall</span> be absent, i.e. assumed to be <code>0</code>.
    <tr><td style="padding-left:3.7em"><code>@duration</code><td>M<td><span class=modal-keyword>Shall</span> be present and provide the duration of the ad content
    <tr><td style="padding-left:3.7em"><code><b>BaseURL</b></code><td>1…N<td>At least one <span class=modal-keyword>shall</span> be present and refer to the BaseURL of the ad content.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>This <span class=modal-keyword>should</span> be used to provide an explicit identifier for the ad content. For details see above.
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>Event Streams are permitted in ad content, for example for beaconing.
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>At least one Adaptation Set <span class=modal-keyword>shall</span> be present.
    <tr><td style="padding-left:5.2em"><code>@xlink:href</code><td>R<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:5.2em"><code>@xlink:actuate</code><td>R<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:5.2em"><code><b>InbandEventStream</b></code><td>0...N<td>Inband Event Streams are permitted in ad content, for example for beaconing.
    <tr><td style="padding-left:5.2em"><code><b>CommonAttributesElements</b></code><td>—<td>specifies the common attributes and elements (attributes and elements from base type <code><b>RepresentationBaseType</b></code>). For details, see subclause
    <tr><td style="padding-left:6.7em"><code><b>SegmentBase</b>@presentationTimeOffset</code><td>OD default: 0<td><span class=modal-keyword>shall</span> be absent.
    <tr><td style="padding-left:6.7em"><code><b>SegmentBase</b>@eptDelta</code><td>O<td><span class=modal-keyword>shall</span> be absent.
    <tr><td style="padding-left:6.7em"><code><b>SegmentBase</b>@pdDelta</code><td>O<td><span class=modal-keyword>May</span> be present for non-video tracks, and if present, it <span class=modal-keyword>shall</span> be non-negative and <span class=modal-keyword>should</span> be as small as possible.
    <tr><td style="padding-left:5.2em"><code>@contentType</code><td>M<td><span class=modal-keyword>Shall</span> be present
    <tr><td style="padding-left:5.2em"><code><b>SegmentList</b></code><td>0<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:5.2em"><code><b>Representation</b></code><td>1 … N<td>specifies a Representation. At least one Representation element <span class=modal-keyword>shall</span> be present in each Adaptation Set.<br>
      Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.3).
    <tr><td style="padding-left:3.7em"><code><b>EmptyAdaptationSet</b></code><td>0<td><span class=modal-keyword>Shall</span> be absent
    <tr><td style="padding-left:2.2em"><code><b>UTCTiming</b></code><td>0<td><span class=modal-keyword>Shall not</span> be present
    <tr><td style="padding-left:2.2em"><code><b>LeapSecondInformation</b></code><td>0<td><span class=modal-keyword>Shall not</span> be present
    <tr><td colspan=3><b>Key</b><br>
      
      For attributes: M=mandatory, O=optional, R=removed<br>
      For elements: &lt;minOccurs&gt;…&lt;maxOccurs&gt; (N=unbounded)<br>
      Elements are <code><b>bold</b></code>; attributes are <code>non-bold</code> and preceded with an <code>@</code>.
</table>

<a href="#fig-ad-content-format">Figure 6</a> provides an overview of the DASH-IF Ad content format.

<figure id="fig-ad-content-format">
  <img src="images/part05-figure6.svg" width="610" height="560" style="max-width:100%;height:auto" alt="A static MPD with one Period. Video: DASH Segments 1.v.1 to 1.v.3 point to CMAF Video Fragments 1 to 3, which end exactly at the end of the Period. Audio: DASH Segments 1.a.1 to 1.a.3 point to CMAF Audio Fragments 1 to 3; the last audio fragment extends beyond the end of the Period.">
  <figcaption>Recommended Ad Content Format</figcaption>
</figure>

### IF-4f: DASH-IF Recommended Slate Content ### {#ad-if4f-slate-content}

This interface provides a recommended content format for slate content that is expected to be dynamically inserted into a DASH Live or On-Demand Media Presentation by an Ad Insertion Proxy to fill timeline gaps introduced by ad durations that do not exactly match the placement opportunity duration.

Slate content is recommended to follow the requirements and recommendations of DASH-IF ad content format as defined in this clause [[#ad-if4d-ad-content-storage]]. In addition, the following recommendations apply:

* The Segment durations <span class=modal-keyword>should</span> be short for Live presentations, preferably in the range not exceeding one second. Short segments aid in small acquisition time and cutback accuracy.
* The slate content <span class=modal-keyword>should</span> be of low complexity, but not represent a still image. Movement is important in order to avoid perception of stalling.
* When no sound is desired or necessary, the slate content <span class=modal-keyword>should</span> still provide a silent audio track. Providing both video and audio is important to ensure seamless playout by clients.

### IF-4c: Recommended Dynamic Ad Content Response format based on conditioning parameters ### {#ad-if4c-dynamic-ad-content-response}

The response format <span class=modal-keyword>should</span> follow the DASH-IF Ad Content format as defined in clause [[#ad-if4d-ad-content-storage]].

If <b>no</b> conditioning parameters are provided, the response <span class=modal-keyword>should</span> include multiple content variants, e.g. multiple codecs, resolutions, etc..

If codec conditioning parameters are provided, the response <span class=modal-keyword>should</span> include content options including at least one of the codecs.

If format conditioning parameters are provided, the response <span class=modal-keyword>should</span> include content options including at least one of the supported formats.

If encryption conditioning parameters are provided, the response <span class=modal-keyword>should</span> include content options including at least one of the supported encryption modes.

If the content needs to be obfuscated/blocked, then the response <span class=modal-keyword>should</span> be adjusted to the main content.

If the content needs to be served through xlink with Period, then only the Period of the main content is extracted.

If the content is used on live and especially low-latency live services, then the content in the Period <span class=modal-keyword>should</span> be adjusted to enable consistent playback including consistent join times.

## IF-5: MPD and Segments with Ad Placements ## {#ad-if5-mpd-segments}

### Overview ### {#ad-if5-mpd-segments-general}

The format and requirements of the DASH manifest output by the Ad Insertion MPD Manipulator is described by IF-5 as shown in <a href="#fig-mpd-manipulator-operation">Figure 7</a>. The Ad Insertion MPD Manipulator operates under the following assumptions:

<ul>
  <li>It takes the DASH content provided by IF-2 as defined in clause [[#ad-if2-content-preparation]].
  <li>Opportunity metadata is provided by IF-3 as defined in clause [[#ad-if3-ad-avail-signalling]].
    <ul>
      <li>The splice point timing is known as <var ignore>t<sub>splice-out</sub></var> when the opportunity starts on media time. <var ignore>t<sub>splice-out</sub></var> matches the <code><b>Period</b>@start</code> of the main content at the opportunity
      <li>The end of the ad insertion opportunity, <var ignore>t<sub>splice-in</sub></var>, is either
        <ul>
          <li>known at the time when <var ignore>t<sub>splice-out</sub></var> occurs and the ad decision can be accurately made, or
          <li>unknown at the time when <var ignore>t<sub>splice-out</sub></var> occurs and the ad decision <span class=modal-keyword>may</span> either assume a duration or use a signalled planned duration and will adjust the inserted content when <var ignore>t<sub>splice-in</sub></var> actually occurs
        </ul>
    </ul>
  <li>Based on the above, the MPD proxy requests an ad pod for a certain duration and the MPDs of the ad content are returned. The content is properly conditioned ad content and is received via communication on IF-4 as defined in clause [[#ad-if4-decisioning-exchange]].
  <li>The MPD proxy inserts the ad content into the MPD and makes it part of the media presentation timeline. For details on the operation, refer to clause [[#ad-if5-mpd-proxy-guidelines]]. The <code><b>MPD</b>@minimumUpdatePeriod</code> is set such that clients return to the proxy at the end of the ad pod at the very latest. If the end point of the opportunity, <var ignore>t<sub>splice-in</sub></var>, is unknown, <code><b>MPD</b>@minimumUpdatePeriod</code> needs to be set such that the client checks back regularly.
  <li>While serving the ad, three options exist
    <ul>
      <li>The duration of the selected ad content matches the ad opportunity duration in the main content. The return to the main Period is simple.
      <li>The duration of the select ad content exceeds the ad opportunity duration in the main content. In this case, the ad content needs to be cut short by adding the main Period again. Typically, the ad content overlaps at the start of the main Period, this <span class=modal-keyword>may</span> cause the removal and/or truncation of multiple ad content Periods.
      <li>The duration of the select ad content is shorter than the ad opportunity duration in the main content. In this case, additional content can be added, either a new ad (if the ad slot is long enough) or a slate, i.e. short piece of content.
    </ul>
  <li>At <var ignore>t<sub>splice-in</sub></var>, another splice point exists in the main media to rejoin the main content and <var ignore>t<sub>splice-in</sub></var> matches the <code><b>Period</b>@start</code> of the main content when transitioning back.
  <li>Each splice point is signalled with a Period boundary (or at least sufficient information is available that the MPD Proxy can add a Period).
</ul>

Based on this input, the MPD manipulator produces a Media Presentation such that the content on IF-5 can be played back by the DASH client. The transport of additional ad metadata along with linear ad creatives is described as part of IF-6.

<figure id="fig-mpd-manipulator-operation">
  <img src="images/part05-figure7.svg" width="844" height="368" style="max-width:100%;height:auto" alt="Block diagram of the ad insertion MPD manipulator (proxy) with the ad avail processor. Inputs: ad avails, SCTE-35 (IF-3), ad prepared MPD and ad prepared segments (IF-2). Outputs to the DASH client: ad metadata (IF-6), MPD with ad avails and segments (IF-5). The DASH client returns ad decision parameters (IF-7). Below, the manipulator sends ad decision parameters (IF-4a) and content conditioning parameters (IF-4b), and receives dynamic ad content (IF-4c) and slate content (IF-4f).">
  <figcaption>MPD Manipulator Operation: Conforming IF-5 output</figcaption>
</figure>

In this first version of the document the following requirements are made for a DASH-IF content in the context of ad insertion:

<ol start=3>
  <li>The main content on IF-2 follows the definitions in clause [[#ad-if2-content-preparation]] with the assumption of using option 1 for at least one continuous video Switching set and option 3 for the remaining ones on IF-1. The main content <span class=modal-keyword>shall</span> follow the DASH Core Profile for CMAF content, i.e. video is aligned with Period boundaries.
  <li>The ad content on IF-4c <span class=modal-keyword>should</span> follow the DASH Ad insertion content as defined in clause [[#ad-if4c-dynamic-ad-content-response]]. In addition, the content <span class=modal-keyword>may</span> be conditioned, for example such that for any Initialization/Adaptation Set present in the MPD on IF-2, at least one Adaptation Set is provided in the ad content on IF-4b.
  <li>Ad content is available that is properly formatted
  <li>Slate content is available that can used in case the ad content does not match the pod.
</ol>

NOTE: The above assumptions are not a requirement for this specification, but recommended practices. However, MPD proxy implementation/implementer <span class=modal-keyword>should</span> be aware that if the content is not following the above requirements on what the consequences are for the operation of the service.

### Media Presentation Requirements on IF-5 ### {#ad-if5-media-presentation-requirements}

The DASH IOP Guidelines are built on to of the DASH Profiles for CMAF content.

In particular, the content on IF-5 <span class=modal-keyword>shall</span> conform to the DASH Extended Profile for CMAF content taking into account the multi-period requirements.

If used in the context of Ad Insertion, this document provides further normative requirements for the ad insertion architectures for multi-Period content from inserted ads. However, in general the client <span class=modal-keyword>should not</span> be able to differentiate between the main content Periods and ad content Periods.

The ad content is spliced into the main content following what is documented in a Period following <a href="#tab-spliced-content-mpd">Table 5</a>.

<table class="data" id="tab-spliced-content-mpd">
  <caption>Ad Content spliced into main content</caption>
  <thead><tr><th>Element or Attribute Name<th>Use<th>Description
  <tbody>
    <tr><td><code><b>MPD</b></code><td><td>Provides the requirements for content that is combined between main content and ad content. Any not specified value is identical to what is provided in ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.3.1).
    <tr><td style="padding-left:2.2em"><code><b>ServiceDescription</b></code><td><td>
    <tr><td style="padding-left:3.7em"><code><b>Latency</b>@target</code><td>0<td>Target Latency is provided
    <tr><td style="padding-left:2.2em"><code>@profiles</code><td>M<td>Set to <code>"urn:mpeg:dash:profile:cmaf-extended:2019"</code> or <code>"urn:mpeg:dash:profile:cmaf:2019"</code><br>
      The proxy can change to <code>"urn:mpeg:dash:profile:cmaf-extended:2019"</code> if it cannot exactly condition the ads to the Period durations.
    <tr><td style="padding-left:2.2em"><code>@minimumUpdatePeriod</code><td><td>Is adjusted accordingly to the operation. For details see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:2.2em"><code><b>InitializationSet</b></code><td>0 … N<td>The MPD proxy is expected to check the <code><b>InitializationSet</b></code> parameters if the <code>@inAllPeriods</code> of the Initialization Set is set to <code>true</code>:<ul><li>If it can provide ad content conditioned to the <code><b>InitializationSet</b></code> parameters it <span class=modal-keyword>should</span> leave the Initialization Set included.<li>If it can not provide ad content conditioned to the <code><b>InitializationSet</b></code> parameters, it must set the <code>@inAllPeriods</code> of the Initialization Set is set to <code>false</code> or remove the Initialization Set from the MPD.</ul>
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code> (Main content)<td><td>specifies the information of a Period. The information from the main content Period is reused except specified differently
    <tr><td style="padding-left:3.7em"><code>@duration</code><td>R<td><span class=modal-keyword>Shall not</span> be present, the duration is determined by the <code>@start</code> of the Ad Period.
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>re-used from the main content.
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>re-used from the main content.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>re-used from the main content
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code> (Ad Content)<td>0 … N<td>specifies the information of a Period. The information from the Ad content Period is reused except specified differently
    <tr><td style="padding-left:3.7em"><code>@id</code><td>M<td>A unique identifier, preferably re-used the one already present in the main content.
    <tr><td style="padding-left:3.7em"><code>@start</code><td>M<td>is set to <var ignore>t<sub>splice-out</sub></var> from the main content
    <tr><td style="padding-left:3.7em"><code>@duration</code><td>O (remove)<td>is typically removed. For detailed operations see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:3.7em"><code><b>BaseURL</b></code><td>1…N<td>re-used from the remote Ad content Period unless the ad content is moved elsewhere.
    <tr><td style="padding-left:5.2em"><code>@availabilityTimeOffset</code><td>M<td>is set such that the client can download content according to the schedule of the live service. For detailed operations see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>re-used from the remote Ad content Period unless proxy decides to remove based on business rules.
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>re-used from the remote Ad content Period, but only a subset <span class=modal-keyword>may</span> be picked based on the main content or information from the client. For more details on how Adaptation Sets are added, please refer to Table 3.<br>
      In addition, if the Adaptation Set is compatible to an Initialization Set, it <span class=modal-keyword>should</span> include <code>@initializationSetRef</code> attribute with value referencing the compatible Initialization Set.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>re-used from the remote Ad content Period
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code> (Slate Content)<td>0 … N<td>specifies the information of a Period. The information from the slate content Period is reused except specified differently
    <tr><td style="padding-left:3.7em"><code>@id</code><td>M<td>A unique identifier, preferably using a unique slate content identifier.
    <tr><td style="padding-left:3.7em"><code>@start</code><td>M<td>is typically set to the sum of <var ignore>t<sub>splice-out</sub></var> and the duration of the previous ad. For detailed operations see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:3.7em"><code>@duration</code><td>O (remove)<td>is typically removed. For detailed operations see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:3.7em"><code><b>BaseURL</b></code><td>1…N<td>re-used from the remote slate content Period unless the slate content is moved elsewhere.
    <tr><td style="padding-left:5.2em"><code>@availabilityTimeOffset</code><td>M<td>is set such that the client can download content according to the schedule of the live service. For detailed operations see clause [[#ad-if5-mpd-proxy-guidelines]].
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>re-used from the remote slate content Period unless proxy decides to remove based on business rules. Slate content is not expected to carry Events.
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>re-used from the remote slate content Period, but only a subset <span class=modal-keyword>may</span> be picked based on the main content or information from the client. For more details on how Adaptation Sets are added, please refer to Table 3.<br>
      In addition, if the Adaptation Set is compatible to an Initialization Set, it <span class=modal-keyword>should</span> include <code>@initializationSetRef</code> attribute with value referencing the compatible Initialization Set.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>re-used from the slate content Period
    <tr><td style="padding-left:2.2em"><code><b>Period</b></code> (Main Content)<td><td>specifies the information of a Period. The information from the main content Period is reused except specified differently
    <tr><td style="padding-left:3.7em"><code>@start</code><td>M<td>is set to <var ignore>t<sub>splice-in</sub></var> from the main content
    <tr><td style="padding-left:3.7em"><code>@duration</code><td>R<td><span class=modal-keyword>shall not</span> be present
    <tr><td style="padding-left:3.7em"><code><b>EventStream</b></code><td>0...N<td>Re-used from main content.
    <tr><td style="padding-left:3.7em"><code><b>AdaptationSet</b></code><td>1...N<td>re-used from main content.
    <tr><td style="padding-left:3.7em"><code><b>AssetIdentifier</b></code><td>0…1<td>re-used from the main content
    <tr><td colspan=3><b>Key</b><br>
      
      For attributes: M=mandatory, O=optional<br>
      For elements: &lt;minOccurs&gt;...&lt;maxOccurs&gt; (N=unbounded)<br>
      The conditions only hold without using <code>xlink:href</code>. If linking is used, then all attributes are "optional" and &lt;minOccurs=0&gt;.<br>
      Elements are <code><b>bold</b></code>; attributes are <code>non-bold</code> and preceded with an <code>@</code>.
</table>

### MPD Proxy Operation Guidelines ### {#ad-if5-mpd-proxy-guidelines}

In a SSAI architecture the Ad Insertion MPD Manipulator <span class=modal-keyword>may</span> utilize IF-4 to request an advertisement decision for part or all of the content stream. For some embodiments, the ad placements provided by an ad decision will be represented as a set of ad pods positioned within the content stream with each pod containing a series of one or more ad slots. In this case, the manipulator will create a new Period for each ad slot with a sequence of Periods representing a complete ad pod. In other embodiments, the ad placements for a stream <span class=modal-keyword>may</span> have only one creative for the entire pod, in this case the manipulator will create a single new Period for each pod.

The manipulator inserts the Period element(s) representing the pod(s) at the content stream position specified by the ad decisioning response. If the content MPD provided to the manipulator already has Period boundaries created at the desired ad insertion points, it <span class=modal-keyword>may</span> directly insert the Period(s) representing the ad placements.

NOTE: The case when the manipulator is provided a content MPD without Period boundaries at the desired insertion points is not covered in the document. In the case, the manipulator would have to split the content Period(s). However, splitting operations <span class=modal-keyword>may</span> require the manipulator to access the content segments in addition to the content MPD and for this reason it is recommended that the content MPD is provided with Period boundaries already generated. Additional input on this case is welcome.

If the Ad Insertion MPD Manipulator does not perform an insertion at a conditioned Period boundary, and for all Adaptation Sets in the new Period exactly one Adaptation Set is referenced in the Supplemental descriptor for Period continuity, it <span class=modal-keyword>should</span> remove this Period element and recombine the Periods.

NOTE: This <span class=modal-keyword>may</span> also be done by the manipulator to provide responses to DASH clients that cannot handle Multi-Period responses.

For scenarios where original in-stream ads are being replaced by the Ad Insertion MPD Manipulator instead of inserted into a clean stream, the manipulator would create the same Period(s) for ad creatives and replace sections of the content stream. If the ads are already delineated in the content MPD then the in-stream Periods are replaced by the generated ones, if the ads are not delineated in the content MPD then the manipulator must perform splitting operations prior to replacement.

A possible detailed operation flow for the proxy is:

<ol>
  <li>The MPD proxy passes through the DASH content provided by IF-2 as defined in clause [[#ad-if2-content-preparation]] for Period that is not an Ad Period. The MPD proxy leaves the value of <code>@minimumUpdatePeriod</code> unchanged as it receives information from the main server.
  <li>When opportunity metadata is provided through IF-3 for a replacement content, the MPD proxy prepares for content replacement.
    <ol type=a>
      <li>The splice point timing is known as <var ignore>t<sub>splice-out</sub></var> when the opportunity starts on media time.
      <li><var ignore>t<sub>splice-out</sub></var> matches the <code><b>Period</b>@start</code> of the main content at the opportunity
      <li>the MPD proxy knows or estimates the duration of the opportunity and asks through IF-4a and IF-4b for an appropriate ad content.
    </ol>
  <li>One or more MPDs for the selected ad content selected are returned via IF-4e. Assuming the ad content follows the Ad content format as defined by IF-4d in clause [[#ad-if4d-ad-content-storage]], the MPD proxy inserts the ad into the MPD and makes it part of the media presentation timeline as follows:
    <ol type=a>
      <li>A sequence of insertion Periods is created by collecting all Periods from the selected set of ad content MPDs such that:
        <ol type=i>
          <li>The order of the Periods follows the order of the ads declared in the decisioning response.
          <li>The <code><b>Period</b>@start</code> for each Period is set such that:
            <ol>
              <li>The first inserted <code><b>Period</b>@start</code> is equal to <var ignore>t<sub>splice-out</sub></var>.
              <li>All subsequent <code><b>Period</b>@start</code> are equal to the previous <code><b>Period</b>@start +</code> <code><b>Period</b>@duration</code>.
            </ol>
          <li>The <code><b>Period</b>@duration</code> of each period is removed.
          <li>For presentations where early termination of opportunities will not occur, <code>@availabilityTimeOffset</code> for the <code><b>BaseURL</b></code> of each insertion Period is set to the duration of the ad opportunity (in order to signal to the client that the ad content is fully available)
          <li>Where the MPD Proxy has information that the client only needs a subset of Adaptation Sets, all Adaptation Sets unnecessary for client operation are removed from each insertion Period.
          <li>For all Adaptation Sets in each insertion Period, for which a compatible CMAF Header is available compared to the main content, period connectivity signalling is added.
        </ol>
      <li>All client targeted Event Streams that exist during the opportunity time in the main content are copied into the sequence of insertion Periods. Note that this <span class=modal-keyword>may</span> require splitting the Event Stream across multiple periods with appropriate signalling updates.
      <li>All Periods within the main content that span the opportunity are removed
      <li>The sequence of insertion Periods is inserted at <var ignore>t<sub>splice-out</sub></var> in the main content.
      <li>The <code><b>MPD</b>@minimumUpdatePeriod</code> is unmodified from the main content
    </ol>
  <li>The ad is served automatically to the client as the client will start requesting the Segments according to the information and timeline in the MPD from the Ad content server. While serving the ad, the MPD proxy continues to update from the main content server and so do the clients (following the <code>@minimumUpdatePeriod</code>). A few aspects <span class=modal-keyword>may</span> happen:
    <ol type=a>
      <li>The ad opportunity is terminated through opportunity metadata. This also means that a new Period is received in the main content with <code><b>Period</b>@start</code> set to <var ignore>t<sub>splice-in</sub></var>. If the difference of <var ignore>t<sub>splice-out</sub></var> and <var ignore>t<sub>splice-in</sub></var> is
        <ol type=i>
          <li>exactly identical to the duration of the inserted ad content. Then the MPD just takes the content directly from the main content. Period connectivity <span class=modal-keyword>may</span> be signalled if it applies for Adaptation Sets
          <li>smaller than the duration of the inserted ad content. In this case the ad needs to be early terminated and the following is done.
            <ol>
              <li>Each inserted Period with <code><b>Period</b>@start</code> greater than <var ignore>t<sub>splice-in</sub></var> <span class=modal-keyword>may</span> be removed.
              <li>For the inserted Period that contains <var ignore>t<sub>splice-in</sub></var>
                <ol type=a>
                  <li>The segment URLs that go beyond the new termination point of the Period <span class=modal-keyword>may</span> removed
                  <li>For each Adaptation Set, <code>@pdDelta</code> is set to indicate the overlap of the last signalled Segment over the Period boundary.
                </ol>
              <li>Period connectivity <span class=modal-keyword>may</span> be signalled in the main content if it applies for Adaptation Sets
            </ol>
          <li>larger than the duration of the ad content. Then a new decision is taken, see issue 4b.
        </ol>
      <li>The ad is running out of segments over time and no new splice back opportunity occurs. In this case, a new decision needs to be taken whether to serve a new ad or a slate. There is no difference if one or the other is served. The newly selected content is added following the same process as 3 where the insertion point is the end of the previously inserted content instead of <var ignore>t<sub>splice-out</sub></var>.
      <li>The process <span class=modal-keyword>may</span> continue with either a or b being doing repeatedly.
    </ol>
</ol>

In a SGAI architecture the Ad Insertion MPD Manipulator utilizes the opportunity metadata provided by IF-3 to embed signals into the MPD response that allow the DASH client to defer ad opportunity resolution until it is actively needed for the presentation.

NOTE: The DASH-IF Working Group is actively studying the DASH mechanisms appropriate for enabling these signals and will provide further information in future IOP updates.

### DASH Client Operation Requirements and Guidelines for Playback on Reference Platform ### {#ad-if5-client-playback-guidelines}

A DASH client is expected to be able to consume content offered with the DASH Extended Profile for CMAF Content and DASH-IF multi-period ad content. Specifically, this includes:

<ol>
  <li>For playback within a single Period the DASH client <span class=modal-keyword>shall</span> support playback of a single period of content according to DASH profile for CMAF content.
  <li>If (i) a Representation is selected for playback in the new Period, (ii) this Representation signals Period continuity, and (iii) this Representation is already loaded to the playback buffer, then the DASH client <span class=modal-keyword>should</span> continue to load the segments into the playback buffer w/o any timeline adjustment or CMAF Header switching.
  <li>If (i) a Representation is selected for playback in the new Period, (ii) the containing Adaptation Set signals Period continuity to an Adaptation Set in the previous Period, (iii) another Representation other than the one selected is already loaded to the playback buffer, then the DASH client <span class=modal-keyword>should</span>
    <ol type=a>
      <li>first append the Initialization Segment/CMAF Header for the new Representation and
      <li>then continue to load the segments of the new Representation into the playback buffer w/o any time adjustment, i.e. only CMAF Header <i>Switching</i> is applied.
    </ol>
  <li>If (i) a Representation is selected for playback in the new Period, (ii) this Representation signals Period connectivity, (iii) this Representation is already loaded to the playback buffer in the previous Period, (iv) the Period start time of the new Period is provided as <code>PST</code>, and (v) the presentation time offset normalized by the time scale in the new Representation is <code>PTO</code>, then the DASH client <span class=modal-keyword>should</span>
    <ol type=a>
      <li>Load all Segments/CMAF Fragments of the old Period into the playback buffer.
      <li>Once completed, <i>time adjust</i> the playback by setting the offset to <code>PST - PTO</code>.
      <li>continue to load the Segments of the new Representation into the playback buffer w/o CMAF Header <i>switching</i>.
    </ol>
  <li>If (i) a Representation is selected for playback in the new Period, (ii) this Representation signals Period connectivity, (iii) another Representation from the same Adaptation Set other than the one already loaded to the playback buffer in the previous Period, (iv) the Period start time of the new Period is provided as <code>PST</code>, and (v) the presentation time offset normalized by the time scale in the new Representation is <code>PTO</code>, then the DASH client <span class=modal-keyword>should</span>
    <ol type=a>
      <li>Load all Segments/CMAF Fragments of the old Period into the playback buffer.
      <li>Then append the CMAF header for the new Representation
      <li>Once completed, <i>time adjust</i> the playback by setting the offset to <code>PST - PTO</code>.
      <li>Continue to load the Segments of the new Representation into the playback buffer.
    </ol>
  <li>If (i) a Representation is selected for playback in the new Period with start time <code>PST</code> (ii) no specific signalling is provided on the relation of the current Period and the next one (iii) the presentation duration of the old Representation is provided as <code>PD</code>, and (iv) the presentation time offset in the new Representation is set to <code>PTO</code> signalled then the DASH client <span class=modal-keyword>should</span>
    <ol type=a>
      <li>either
        <ol type=i>
          <li>apply a <i>change type</i> call, if this method is supported, or if not
          <li>void the buffer presentation of the old Representation
        </ol>
      <li>Then append the CMAF header for the new Representation
      <li><i>Time adjust</i> the playback by setting the presentation time at time <code>PD</code> to <code>PST - PTO</code>.
      <li>Continue to load the segments into the playback buffer CMAF Header switching.
    </ol>
  <li>Playback of overlapping content at Period boundaries can be optimized by using <i>append window start</i> and <i>append window end</i> signalling in order to exactly define the portion of the segment that needs to be played. Media content outside this range is truncated and not played. More details are for further study.
</ol>

## IF-6: Ad Metadata Signalling ## {#ad-if6-ad-metadata}

### Introduction ### {#ad-if6-ad-metadata-general}

<i>Ad metadata</i>, such as creative descriptions, viewability requirements, and tracking events, is provided to the Ad Insertion MPD Manipulator as part of the IF-4 ad decisioning response. To enable client usage of this metadata, the manipulator <span class=modal-keyword>may</span> provide the metadata in the presentation via IF-6. Similar to IF-3, the following normative statements on ad metadata carriage are made:

<ul>
  <li>Ad metadata must be carried through one of the following mechanisms:
    <ul>
      <li>DASH MPD Events, see ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.10.2).
      <li>DASH Inband Event Messages see ISO/IEC 23009-1 ([[!MPEGDASH]], clause 5.10.3).
    </ul>
  <li>DASH MPD Events <span class=modal-keyword>should</span> be the preferred carriage mechanism
</ul>

The recommendation of MPD Events over other carriage mechanisms is made such that the Ad Insertion MPD Manipulator can provide ad metadata to the DASH client without modifying the ad segments.

For both mechanisms, the DASH client aligns the surfacing of the event data to the client application with the timed playout of the Period, see DASH-IF Event Processing in ISO/IEC 23009-1 [[!MPEGDASH]], Annex A for further information.

The format and usage of ad metadata is integration specific and is therefore out of the scope of this document. Known metadata event schemes are provided in the subsequent sub-clauses of this interface as informational examples.

### DASH Callback Event ### {#ad-if6-dash-callback-event}

MPEG-DASH devices a basic callback event scheme denoted by the scheme id <code>"urn:mpeg:dash:event:callback:2015"</code> and <code>value=1</code>. When a DASH client encounters this scheme it will treat the message data payload of each event as a URI and perform a GET request ignoring the response. This functionality was designed to directly facilitate the requirements of basic timed tracking events, such as those establish in the IAB VAST specification.

## IF-7: Ad Decisioning Parameters and Remote Resolution ## {#ad-if7-remote-resolution}

### Introduction ### {#ad-if7-remote-resolution-general}

In both an SSAI and SGAI architecture, the ad decisioning call of IF-4 requires decisioning parameters about the available opportunity and information about the client which will present the decisioned advertisement. The IF-7 interface can be utilized to directly carry information from clients to the MPD Proxy that is needed for the ad decisioning.

In a SGAI architecture, instead of providing ad placements directly, the MPD provided via IF-5 contains information on how to resolve the ad placements as the DASH client needs them for playout of the presentation. For this architecture, the IF-7 interface can additionally be utilized to perform this late resolution function.

The DASH-IF Working Group is actively studying the DASH mechanisms appropriate for enabling this interface and will provide normative information in a future update of the IOP. The subsequent sub-clauses of this interface detail initial thoughts on this interface and <span class=modal-keyword>should</span> be considered informational only.

### IF-7a: Decisioning Parameters via URL Parameters ### {#ad-if7a-decisioning-url-parameters}

Just as in a SSAI architecture, an SGAI architecture must provide the decisioning and conditioning parameters to the Ad Decisioning / Ad Content Server via IF-4, but unlike SSAI, the usage of IF-4 is done as needed instead of pre-emptively. This means that the service entity handling the late resolution of the ad opportunity must be made aware of the parameters that were previously known to the Ad Insertion MPD Manipulator.

MPEG-DASH defines the Flexible Insertion of URL Parameters mechanism to enable the dynamic creation of request parameters by the DASH client, combining information provided in the manifest and information available from other requests. As the Ad Insertion MPD Manipulator is constructing the MPD provided via IF-5, it <span class=modal-keyword>may</span> utilize the Flexible Insertion mechanism to embed the content decision and conditioning parameters known to it such that they are properly transmitted to the late resolution handler without the need for server-side state.

In addition to the parameters known at original MPD generation time, further investigation is being conducted by the DASH-IF Working Group to determine if player runtime conditions could be additionally included via this mechanism to provide greater detail around active seamless playout requirements.

### IF-7b: Content Conditioning via URL Parameters ### {#ad-if7b-conditioning-url-parameters}

This aspect is for further study.

### IF-7c: Late Binding via Remote Periods ### {#ad-if7c-remote-periods}

MPEG-DASH defines the XLink mechanism for enabling remote elements within an MPD. The Remote Period variant of remote elements can be used in a SGAI architecture to delay the resolution of ad opportunities. In particular a Remote Period with <code>@xlink:actuate="onRequest"</code> can be inserted into an MPD as an ad pod placeholder and the DASH client will perform resolution as the portion of the timeline containing the Remote Period is approached during presentation playout. The response for the resolution can contain one or more Periods to represent one or more ad slots within the ad pod.

Remote elements must be further studied for interoperability guidelines, in particular the usage of remote elements within a dynamic MPD has not been studied sufficiently to understand restrictions and constraints that such an MPD would impose on remote elements.

## IF-8: Ad Tracking and Measurement ## {#ad-if8-tracking-measurement}

### Introduction ### {#ad-if8-tracking-measurement-general}

It is common practice for advertisements to utilize impression tracking from the client to report and measure the number of times an ad is viewed. IF-6 provides the carriage of metadata to enable tracking scenarios that are described by IF-8. Ad tracking and measurement integrations can be very workflow and client platform dependent and are therefore out of the scope of this document. Known tracking mechanisms are provided as informational references.

### VAST View Tracking ### {#ad-if8-vast-view-tracking}

The IAB VAST specification [[VAST]] describes a <code><b>Tracking</b></code> element which provides a URI that <span class=modal-keyword>should</span> be requested when a named event occurs within a creative. A subset of these events describe progression through a linear creative by tracking points of time within the creative, such as start, end, first quartile, second quartile, etc. As these events are directly timed with the playout of the media, the DASH event mechanisms can be used to convey and align these events with the linear creative.

When translating these named events to timed events, the presentation time of the event <span class=modal-keyword>should</span> correlate to the same logical position as the VAST named event, for instance the start event <span class=modal-keyword>should</span> be a presentation time of 0 relative to the start of the Period containing the ad creative. If no client application processing is required of the event, the DASH Callback Event scheme <span class=modal-keyword>may</span> be used to have the DASH client directly perform requests, see clause [[#ad-if6-dash-callback-event]] for further details. <span class=modal-keyword>Should</span> a service provider wish to handle the request on their own, to further process the URI or provide it to a third-party library, a custom event scheme <span class=modal-keyword>may</span> be established by the provider and utilized by the client application. DASH-IF defined a scheme uri for VAST 3.0 https://dashif.org/identifiers/vast30.

NOTE: The https://dashif.org/identifiers/vast30 scheme was initially defined in DASH IOP v4.3 Section 5.3.3.7, describing the carriage of an entire VAST response as part of a single Event element which can then be picked up by a library within the application client that parses out and handles the eventing. As part of this document, we do not carry through the recommendation of full payload insertion, instead describing the breakdown of a VAST document into tracking events as part of IF-8 where we describe how a VAST tracking event can be mapped to timed presentation events.

### Open Measurement SDK ### {#ad-if8-open-measurement}

The IAB Tech Lab has produced the Open Measurement SDK [[OPENMEASUREMENT]] as a way of facilitating third-party viewability and verification measurements without requiring SDKs from individual measurement providers. Service providers integrate the Open Measurement SDK into their client applications and the SDK facilitates the execution of measurement provider defined tracking parameters for each ad creative.

For each ad creative played the SDK must be instantiated with ad metadata describing the measurement providers and their parameters for the creative. This metadata <span class=modal-keyword>may</span> be carried via IF-6 using a custom event scheme and surfaced to the client application which can then initialize the SDK for the creative.

### Alternative Tracking Methods ### {#ad-if8-alternative-tracking}

Other tracking services could be used to track viewer impressions, such as proprietary or open solutions, that enable reliable tracking of viewer impressions.

<h2 class="no-num" id="change-history">Annex A (Informative):<br>
Change History</h2>

<table class="data">
  <thead><tr><th>Date<th>Version<th>Information about changes
  <tbody>
    <tr><td>2021-11-30<td>5.0.0<td>Version published as part 5 v5.0.0
    <tr><td>(candidate)<td>5.0.1-draft.1<td>Editorial corrections, no change to any requirement (candidate, not approved):
      <ul>
        <li>Table 5: <code>@availabilityTimeOffset</code> shown under <b>BaseURL</b>; broken references (“clause 0”, field error text) replaced by a link to 5.7.3; “remote slate content Period” in the ad content Period and “Ad content Period” in the last main content Period corrected; <b>AssetIdentifier</b>,
        <li>field error text in Table 1 removed; “clause 0” in 5.7.1 linked to 5.7.3,
        <li>figure and table numbers in 5.1.2 and 5.5.2; ISO/IEC 23009-1 in 5.2; <code>@minimumUpdatePeriod</code> in 5.4,
        <li>reference data: ISO/IEC 13818-1, EIDR, ANSI, SMPTE name
      </ul>
    <tr><td>(candidate)<td>5.0.1-draft.2<td>As 5.0.1-draft.1. The editorial corrections are approved by the editor (Campaign 12), including <code>@availabilityTimeOffset</code> under <b>BaseURL</b> in Table 5 with its use “M” unchanged, and the ad/slate and ad/main corrections of Table 5. No text change. <code><b>Latency</b>@target</code> in Table 5 is not changed in this edition (next technical revision)
</table>
