<!--
  Part 1, clauses 5 to 7, Annex A and Annex X of the published version 5.0.0.
  Figures 1 and 2 are the original vector drawings, taken from the published PDF.
-->

# Architecture and interfaces # {#architecture}

## DASH-IF baseline architecture ## {#baseline-architecture}

A baseline architecture for DASH content distribution is provided in <a href="#fig-architecture">Figure 1</a>. Content is provided in any format and then assumed to be encoded and prepared following the DASH Segment Formats as defined in ISO/IEC 23009-1 [[!MPEGDASH]], in particular based on ISO BMFF as defined in ISO/IEC 14496-12 [[!ISOBMFF]] and CMAF as defined in ISO/IEC 23000-19 [[!MPEGCMAF]].

<figure id="fig-architecture">
<img src="figures/part01-distribution-architecture.svg" width="900" alt="Block diagram. A Content Provider sends content over a Contribution Link to the ABR encoder and ISO BMFF/CMAF Packager (Encryption). This sends Metadata and Media over Ingest 1-IF to the MPD Generator and DASH Packager (Encryption), which sends the MPD and DASH Segments over Ingest2-IF to the MPD Server and the Segment Server in the CDN. These deliver the MPD and DASH Segments over DASH-IOP-IF to the DASH Access Client in the DASH Player. The DASH Access Client is connected with the Reference Playback Platform in the DASH Player for Content Decryption and Media Playback over the Playback-API. An Application Server and an Application Client are connected by the Application Interface (Application-IF). The Application Client is connected with the DASH Access Client by an API (Client-API). The Application Server sends the Service Configuration to both packagers over the Service-Config-API. A DRM System sends CPIX to both packagers over the CPIX-IF.">
<figcaption>DASH-based distribution architecture</figcaption>
</figure>

The following major components are identified:

- <i><dfn export>ABR Encoder</dfn></i>: Adaptive Bitrate Encoder providing multiple equivalent versions of the same content in different qualities.
- <i><dfn export>ISO BMFF/CMAF Packager</dfn></i>: An encapsulation and packaging that creates segmented media content that can be distributed through DASH and can be played back on a reference platform through well-defined APIs. In the context of the specification, an ISO BMFF/CMAF Packager is assumed. For details, refer to clause [[#interfaces]].
- <dfn export><i>DASH Packager</i> and <i>MPD Generator</i></dfn>: An operation to add DASH formats and MPD signaling to create a DASH Media Presentation.
- <i><dfn export>CDN</dfn></i>: A scalable distribution network supporting the delivery and caching DASH Resources.
- <i><dfn export>DASH Access Client</dfn></i>: A client uses the MPD and the referenced resources to create a streaming experience to a user by using a reference playback platform
- <i><dfn export>Application</dfn></i>: An application that controls the DASH access client by a set of well-defined APIs.

## Interfaces ## {#interfaces}

<a href="#fig-architecture">Figure 1</a> provides a set of interfaces which are explained in more details in <a href="#table-interfaces">Table 1</a>.

<table class="data" id="table-interfaces">
  <caption>Reference points of the DASH-based distribution architecture</caption>
  <thead>
    <tr><th>Reference Point<th>Explanation
  <tbody>
    <tr>
      <td>Ingest 1-IF
      <td><p>This interface is defined in the DASH-IF Live Media Ingest Specification. Ingest 1-IF present the first, interface 1, CMAF ingest, is based on fragmented MPEG-4 as defined in the common media application track format (CMAF). The interface uses the HTTP POST Method to transmit media objects from the ingest source to the receiving entity. Examples of live streaming workflows using these protocol interfaces are also presented. The protocol interfaces also support carriage of timed metadata and timed text. Guidelines for redundancy and failover are also included.</p>
        <p>For details, please check here: <a href="https://dashif.org/guidelines#dash-if-technical-specification-live-media-ingest">https://dashif.org/guidelines#dash-if-technical-specification-live-media-ingest</a></p>
    <tr>
      <td>Ingest 2-IF
      <td><p>The second interface of the DASH-IF Live Media Ingest Specification is based on MPEG DASH and HLS as defined by ISO SC29 WG 11 and IETF.</p>
        <p>The interface uses the HTTP POST Method to transmit media objects from the ingest source to the receiving entity. Examples of live streaming workflows using these protocol interfaces are also presented. The protocol interfaces also support carriage of timed metadata and timed text. Guidelines for redundancy and failover are also included.</p>
        <p>For details, please check here: <a href="https://dashif.org/guidelines#dash-if-technical-specification-live-media-ingest">https://dashif.org/guidelines#dash-if-technical-specification-live-media-ingest</a></p>
    <tr>
      <td>CPIX-IF
      <td><p>Details on the CPIX-IF are provided in a separate specification. The scope of this document is to define a Content Protection Information Exchange Format (CPIX). The CPIX document contains keys and DRM information used for encrypting and protecting content and can be used for exchanging this information among entities needing it in many possibly different workflows for preparing, for example DASH content or HLS content. The CPIX document itself can be encrypted, signed, and authenticated so that its receivers can be sure that its confidentiality, source, and integrity are also protected.</p>
        <p>For details, please check here: <a href="https://dashif.org/guidelines#dash-if-content-protection-information-exchange-format">https://dashif.org/guidelines#dash-if-content-protection-information-exchange-format</a></p>
    <tr>
      <td>DASH-IOP-IF
      <td>The main interface defined in the DASH-IF IOP guidelines in order to provide interoperability between a content provider offering DASH-based services on a CDN and a DASH client.
    <tr>
      <td>Application-IF
      <td>An interface typically available in an application that provides for example the entry point to the DASH service by providing a URL to an MPD.
    <tr>
      <td>Playback-IF
      <td>A reference interface between a DASH access client and a playback and decryption platform. This API is modelled against the HTML-5 video element and the Media Source Extensions with the restrictions in the CTA WAVE device playback API.
    <tr>
      <td>Service-Config-API
      <td>A network side API that allows an application provider to configure certain parameters of DASH-based streaming service. This configuration is used to statically and dynamically create the MPDs and updates thereof as well as manages the Segment data generation and distribution.
    <tr>
      <td>Client-API
      <td>An API between the application and the DASH client (both DASH access client and playback platform) in order to configure, control and monitor the service.
</table>

## DASH reference client ## {#reference-client}

In order to develop the interoperability guidelines, a reference client for playback is assumed as shown in <a href="#fig-reference-client">Figure 2</a>. The reference client is not a mandatory implementation, but is considered as a reference for developing the IOP guidelines as well as for service offerings.

The following basic workflow procedures are assumed:

- The DASH Reference client downloads, processes and presents a DASH Media Presentation by instruction of an application.
- The application can, in addition, configure the presentation of the media, can receive notifications on events, or can query the internal status of the DASH Player and Access Client.
- Several functions are provided in the DASH Access client that are typically necessary to process a DASH Media Presentation, including MPD processing, selection of Adaptation Sets and Download functions. More details are provided in the following
- A Media Playback Platform and content decryption module are used for secure decoding and presentation of the streamed media.

<figure id="fig-reference-client">
<img src="figures/part01-reference-client.svg" width="900" alt="Block diagram. The DASH Player contains the DASH Access Client and the Media Playback Platform and Content Decryption Module. An Application is connected over the Client-API with the Management block of the DASH Access Client, for Methods, Settings Configuration API, Notifications Errors, and Status. The DASH Access Client contains the blocks Management, MPD Processing, Adaptation Set Selection, ABR Controller and Dynamic Switching, Request Scheduling, Download, Media Playback Management and Protection Controller, Event Processing, Throughput Estimation, Client Metadata and Metrics, joined by lines. The Media Playback Management and Protection Controller is connected with the Media Playback Platform and Content Decryption Module over the Playback-API, for Capabilities, Playback, Status, and Subscriptions and Notifications. The Download block is connected with an MPD Server and a Segment Server over the DASH-Interface.">
<figcaption>DASH reference client</figcaption>
</figure>

The following functions are part of a reference client along with the key functionalities:

- <i>Application</i>: makes use of the DASH/Media Player to playback a DASH Media Presentation provided by an MPD. The application typically provides the MPD or a URL of the MPD to the DASH client.
- <i>DASH Player</i>: A complete player for the playback of a Media Presentation, including media playback platform and content decryption module.
- <i>DASH Access Client</i>: A part of the DASH Player that accesses and downloads the media from the network and makes use of Media Playback Platform and content decryption module for decoding and playback of DASH content.
- <i>Management</i>: Controls all internal processes and the communication with the application.
- <i>MPD Processing</i>: parses and processes the MPD and extracts the relevant information
- <i>Adaptation Set Selection</i>: selects the Adaptation Set based on user, environment and capability information
- <i>Dynamic Switching and Request Scheduling</i>: runs adaptive bitrate logic and triggers dynamic switching across Representations
- <i>Throughput Estimation</i>: estimates the throughput from a specific network/application server
- <i>Metrics Collection</i>: collects metrics in the streaming process and offers those to application in order to process and potentially also report to network entities.
- <i>Media Playback Management</i>: manages the media playback by moving downloaded information into media playback platform and also addresses handling of content protection and DRM related information
- <i>Media Playback Platform</i>: Plays back CMAF-based media content using well defined playback instructions.
- <i>Event Processing</i>: Processes DASH events and provides information to application.

Detailed APIs and methods to communicate with a DASH Reference client are implemented in the DASH-IF reference client. For a detailed description refer to part 12 of DASH-IF IOP [[!DASHIF-IOP5-PART12]].

Typically, DASH Players are not using specific media playback platforms, but rely on implementations of CMAF-capable playback platforms and decryption modules. More details on a CMAF capable playback platform are provided in DASH-IF IOP Part 2 [[!DASHIF-IOP5-PART2]]. Content security is accomplished in a device by two functions:

1. Key management by a digital rights management system (DRM), which authenticates a user or their device and authorizes decryption and playback of a media track on that device under control of the DRM client and under specific conditions, e.g. output protection, rental period, hardware root of trust, etc.
2. Decryption of an encrypted track using a specific decryption scheme.

Details on decryption functionalities are provided in DASH-IF IOP Part 6 [[!DASHIF-IOP5-PART6]].

Events received in DASH media need to be processed for client consumptions. For details, refer to DASH-IF IOP Part 10 [[!DASHIF-IOP5-PART10]].

## DASH-IF IOP Parts ## {#part-descriptions}

### Part 1: Overview, Architecture and Interfaces ### {#part-1-overview}

Part 1 (this document) provides an overview of the different features in DASH-IF Interoperability Guidelines. In particular, it provides a reference architecture together with relevant interfaces and functional blocks.

### Part 2: Core principles and CMAF mapping ### {#part-2-core}

Part 2 provides the core principles of DASH including the data and timing model, as well as the mapping of CMAF data structures to DASH Media Presentations.

### Part 3: On-demand services ### {#part-3-on-demand}

Part 3 provides relevant requirements and recommendations when using DASH for On-Demand services.

### Part 4: Live and low-latency services ### {#part-4-live}

Part 4 provides details on live service offerings, including low-latency services.

### Part 5: Ad insertion and content replacement ### {#part-5-ad-insertion}

Part 5 of DASH-IF IOP v5 provides guidelines for advertisement insertion in a MPEG CMAF based content serving workflow utilizing MPEG DASH as the delivery protocol. This part details the general architecture of an ad enabled content serving workflow along with the conditioning, packaging, and signalling requirements to enable both SSAI and SGAI insertion forms. This part defines guidelines for the creation, storage, and serving of ad content. In addition, this part provides informative references and recommendations for auxiliary content and ad systems involved in the ad insertion architecture.

### Part 6: Content protection and security ### {#part-6-content-protection}

Part 6 provides guidelines for encrypted content delivered in MPEG CMAF format protected by MPEG CENC. As MPEG DASH is used as the delivery protocol, this part makes the links between signaling that is within content and within the MPD. In addition to this, this part describes mechanisms for supporting key rotation. It defines the Enhanced Clear Key Content Protection (ECCP), a content protection mechanism for DASH content which provides greater protection than TLS delivery, token authentication or Clear Key used individually. It also defines the DASH-IF XML schema with elements related to content protection.

### Part 7: Video ### {#part-7-video}

Part 7 defines the CMAF Media Profiles and the DASH signalling for video tracks.

### Part 8: Audio ### {#part-8-audio}

Part 8 of DASH-IF IOP v5 describes the audio interoperability points for the DASH-IF ecosystem. Audio coding profiles, ISOBMFF packaging and MPD parameters are defined for these points of interoperability. Also defined is the application of audio Preselections as applied to object-based audio. Preselections <span class=modal-keyword>may</span> include audio components from one or more streams.

### Part 9: Text ### {#part-9-text}

Part 9 defines the CMAF Media Profiles and the DASH signalling for text tracks, including subtitles and captions as well as open captions and subtitles in video tracks. This work was derived from IOP v4.3 but does not contain non-CMAF profiles. The use of “sidecar” files is not covered in Part 9.

### Part 10: Events ### {#part-10-events}

Part 10 includes requirements and guidelines for Event stream offerings and processing.

### Part 11: Additional Functionalities ### {#part-11-additional}

Part 11 includes additional functionalities relevant for interoperability, among others:

- Thumbnail tracks
- Query and Token Mechanisms
- Metadata Tracks

### Part 12: Conformance and reference tools ### {#part-12-conformance}

Part 12 provides an overview of DASH-IF Reference and Conformance Tools. In particular the conformance software to verify service offerings, the dash.js reference client and the DASH-IF test assets are introduced.

## Protocols ## {#protocols}

### General ### {#protocols-general}

Servers and clients operating on the DASH interface defined in this document <span class=modal-keyword>shall</span> support the normative parts of HTTP/1.1 as defined in IETF RFC 7230 [[!RFC7230]], IETF RFC 7231 [[!RFC7231]], IETF RFC 7232 [[!RFC7232]], IETF RFC 7233 [[!RFC7233]], and IETF RFC 7234 [[!RFC7234]].

Specific requirements and recommendations are provided in the clauses that follow.

Note: IETF recently obsoleted RFC 2616 [[RFC2616]] and replaced it with the five RFCs referred above. The changes are generally text clarifications, but in some cases additional constraints to address security or interoperability issues. Each new RFC contains details of the changes compared to RFC 2616. The IETF strongly recommends to reference and use the new RFCs that collectively replace RFC 2616. This version of DASH-IF IOP addresses this aspect.

MPEG-DASH explicitly permits the use of HTTPS as a scheme and hence, HTTP over TLS as a transport protocol as defined in RFC 5246 [[!RFC5246]]. For more details refer to DASH-IF IOP Part 6 [[!DASHIF-IOP5-PART6]].

While DASH is inherently designed to operate on top of an HTTP-based network connection, the distribution of DASH formats and DASH Media Presentations is not limited to HTTP/TCP connections.

For example, the delivery over HTTP3/QUIC/UDP has gained significant interest recently. Secondly, the delivery of DASH formats over multicast and broadcast networks is quite common nowadays. Examples include the delivery of DASH via ATSC3.0 broadcast networks [[DASHIF-ATSC3-I9]], DASH over 3GPP MBMS [[3GPP26346]], or DVB-DASH over multicast ABR [[ETSI103769]].

### Server requirements and guidelines ### {#protocols-server}

HTTP Servers serving segments <span class=modal-keyword>should</span> support suitable responses to byte range requests (partial GETs).

If an MPD is offered that contains Representations conforming to the ISO BMFF On-Demand profile, then the HTTP servers offering these Representations <span class=modal-keyword>shall</span> support suitable responses to byte range requests (partial GETs).

HTTP Servers <span class=modal-keyword>may</span> also support the syntax using Annex E of 23009-1 [[!MPEGDASH]] using the syntax of the second example in Annex E.3,

<pre>
<b>BaseURL</b>@byteRange="$base$?$query$&amp;range=$first$-$last$"
</pre>

### Client requirements and guidelines ### {#protocols-client}

Clients <span class=modal-keyword>shall</span> support byte range requests, i.e. issue partial GETs to subsegments as defined in RFC 7233 [[!RFC7233]]. Range requests <span class=modal-keyword>may</span> also be issued by using Annex E of 23009-1 using the syntax of the second example in Annex E.3,

<pre>
<b>BaseURL</b>@byteRange="$base$?$query$&amp;range=$first$-$last$"
</pre>

Clients <span class=modal-keyword>shall</span> follow the reaction to HTTP status and error codes as defined in clause A.7 of ISO/IEC 23009-1 [[!MPEGDASH]].

Clients <span class=modal-keyword>should</span> support the normative aspects of the HTTP state management mechanisms (also known as Cookies) as defined in IETF RFC 6265 [[!RFC6265]] for first-party cookies.

### Transforming proxies and other adaptation middleboxes ### {#protocols-middleboxes}

A number of video transcoding proxies (aka "middleboxes") are already deployed on the wider Internet <span class=modal-keyword>may</span> silently transcode Representations. Specifically: a middlebox <span class=modal-keyword>may</span> see a video/mp4 response, transcode that video into a different format (perhaps using a lower bitrate or a different codec), then forward the transcoded video to the DASH client. This will break MPD and/or Segment Index based byte range operations, as those ranges are generally not valid in the transcoded video.

If such a threat is possible, one of the following approaches <span class=modal-keyword>may</span> be considered in order to prevent proxies from transcoding DASH Representations:

1. serve Media Presentations using encryption (e.g., HTTP over TLS, segment encryption or content protection),
2. serve Representations with Cache-Control: “<code>no-transform</code>"

In all cases the operational impacts on caching and implementations <span class=modal-keyword>should</span> be considered when using any of the above technologies.

In order to prevent middleboxes to manipulate the MPD, e.g. removing certain Representations or Adaptation Sets, the MPD <span class=modal-keyword>may</span> be securely transported by appropriate means, e.g. HTTPS.

## Features ## {#features}

MPEG-DASH is defined as an extensible framework to support different deployment scenarios. Over time, additional functionalities were added. In addition, MPEG-DASH defines optional functionalities that <span class=modal-keyword>may</span> be relevant only for certain deployment scenarios. Based on this, DASH permits different deployment features.

In the context of the DASH-IF Interoperability specifications, such features are introduced. A feature typically consists of different aspects:

- the feature description, i.e. what it is used for and how can it be used
- the signalling of the feature in the MPD, i.e. how can the feature be enabled
- the content authoring requirements, i.e. what needs to be provided by the content authoring such that the DASH media presentation conforms to the feature
- the requirements for the client to support the feature

Features in a DASH media presentation <span class=modal-keyword>may</span> be optional for the DASH client, for example it can ignore the feature if it does not support it. A typical example is, if the same media is provided with two different codecs, but the client only supports one of those, it can ignore the media provided with the other codec. There are other cases, for which the feature is mandatory to be supported by the DASH client in order to present the media presentation. Hence, it is expected that DASH clients support a certain set of features, if they want to consume a Media Presentation.

This logic leads to the definition of Interoperability Points, which presents a set of required features for the client in order to present a Media Presentation.

# DASH-IF interoperability points # {#interoperability-points}

MPEG DASH defines formats for MPDs and Segments. In addition, MPEG provides the ability to further restrict the applied formats by the definition of <i>Profiles</i> as defined in clause 8 of ISO/IEC 23009-1 [[!MPEGDASH]]. Profiles of DASH are defined to enable interoperability and the signaling of the use of features.

Such a profile can also be understood as permission for DASH clients that implement the features required by the profile to process the Media Presentation (MPD document and Segments).

Furthermore, ISO/IEC 23009-1 permits external organizations or individuals to define restrictions, permissions and extensions by using this profile mechanism. It is recommended that such external definitions be not referred to as profiles, but as <i>Interoperability Points</i>. Such an interoperability point <span class=modal-keyword>may</span> be signalled in the <code>@profiles</code> parameter once a URI is defined. The owner of the URI is responsible to provide sufficient semantics on the restrictions and permission of this interoperability point.

Earlier DASH-IF Interoperability specifications made use of this functionality and provided a set of Interoperability Points. Based on the interoperability point definition, DASH-IF interoperability points <span class=modal-keyword>may</span> have been understood in two ways:

- a collection of content conforming points, i.e. as long as the content conforms to the restrictions as specified by the IOP, clients implementing the features can consume the content.
- client capability points that enable content and service providers for flexible service provisioning to clients conforming to these client capabilities.

DASH-IF Interoperability Points defined in earlier versions than v4.3 are maintained in <a href="#annex-interoperability-points">Annex A</a>.

However, in this version of the DASH-IF interoperability specifications, the concept of DASH-IF interoperability points is down-prioritized. The reason is that vertical client deployments are not in the scope of DASH-IF, but DASH-IF rather supports the introduction of features and provides interoperability for features.

Hence, the focus of this DASH-IF Interoperability specification is on features, the signalling of features and providing all relevant interoperability aspects for features. The definition of interoperability points is left to deployments and other organizations that <span class=modal-keyword>may</span> combine features for specific vertical deployments.

Newly defined Profiles and Interoperability Points are encouraged to be listed as part of the DASH-IF Identifiers as introduced in clause [[#dash-if-identifiers]].

# DASH-IF Identifiers # {#dash-if-identifiers}

The DASH-IF hosts and manages an online cataloguing of identifiers for MPEG-DASH profiles, interoperability points, content protection metadata and other DASH related specific schemes. DASH-IF responsibilities include:

1. hosting the online catalogue on its website, listing all defined URIs along with short descriptions of their schemes and names of their owners,
2. providing a simple online mechanism to request the addition of new URIs and associated information, and finally
3. managing the administration and maintenance of the online catalogue.

It is believed that maintaining such a proper online catalogue helps the industry to increase the interoperability between various industry and consortia specifications, which are utilizing the MPEG-DASH standard.

DASH Identifiers for different categories can be found at [http://dashif.org/identifiers/](http://dashif.org/identifiers/). DASH-IF supporters are encouraged to submit identifiers for documentation. In order to exploit synergies, individuals and organizations are encouraged to check the catalogue here prior to defining new identifiers. The DASH-IF will do its best to support individuals and organizations in this matter. Note also that DASH-IF typically tries to avoid defining identifiers. The website provides procedures how to request cataloguing the identifier in the DASH Identifier Repository and it defines a set of available descriptors and schemes identifiers.

<h2 class="no-num" id="annex-interoperability-points">Annex A: DASH-IF Interoperability Points</h2>

This Annex defines the IOPs in Table A.1 and Extensions in A.2 from previous versions of DASH-IF IOP. The Implementation Guideline’s version in which each IOP or Extension was added is also provided in the tables.

Note that all version 1 IOPs are also defined in version 2 and therefore referencing version 2 is sufficient.

<table class="data">
  <caption>DASH-IF Interoperability Points</caption>
  <thead>
    <tr><th>Interoperability Point<th>Identifier<th>Version
  <tbody>
    <tr><td><b>DASH-AVC/264</b><td><a href="http://dashif.org/guidelines/dash264"><code>http://dashif.org/guidelines/dash264</code></a><td>1.0
    <tr><td><b>DASH-AVC/264 SD</b><td><a href="http://dashif.org/guidelines/dash264#sd"><code>http://dashif.org/guidelines/dash264#sd</code></a><td>1.0
    <tr><td><b>DASH-AVC/264 HD</b><td><code>http://dashif.org/guidelines/dash264#hd</code><td>2.0
    <tr><td><b>DASH-AVC/264 main</b><td><code>http://dashif.org/guidelines/dash264main</code><td>3.0
    <tr><td><b>DASH-AVC/264 high</b><td><code>http://dashif.org/guidelines/dash264high</code><td>3.0
    <tr><td><b>DASH-IF IOP simple</b><td><code>http://dashif.org/guidelines/dash-if-simple</code><td>3.0
    <tr><td><b>DASH-IF IOP main</b><td><code>http://dashif.org/guidelines/dash-if-main</code><td>3.0
    <tr><td><b>DASH-IF IOP on-demand</b><td><code>http://dashif.org/guidelines/dash-if-ondemand</code><td>4.3
    <tr><td><b>DASH-IF IOP mixed on-demand</b><td><code>http://dashif.org/guidelines/dash-if-mixed</code><td>4.3
</table>

<h2 class="no-num" id="change-history">Annex X (informative): Change History</h2>

<table class="data">
  <caption>Part 1 change history</caption>
  <thead>
    <tr><th>Date<th>Version<th>Information about changes
  <tbody>
    <tr><td>2022-06-23<td>5.0.0<td>Initial version
    <tr><td>(candidate)<td>5.0.1-draft.1<td>Editorial corrections, no change to any requirement (candidate, not approved):
      <ul>
        <li>name of the interoperability point DASH-IF IOP main in Annex A instead of a field error text,
        <li>reference to Part 10 instead of Part 6 in 5.3, with the Part 10 reference added to 2.1,
        <li>“DASH-IF” instead of “ETSI” in the note on hyperlinks in 2.2,
        <li>ISO/IEC 23000-19 in the Introduction; names of HTTP, ISO, MPEG and XML in 3.3,
        <li>description of Part 9 in 5.4.9 no longer says “the present document”,
        <li>typing and grammar errors in 5.1, 5.3, 5.4.6, 5.4.8, 6 and Annex A
      </ul>
    <tr><td>(candidate)<td>5.0.1-draft.2<td>As 5.0.1-draft.1. The editorial corrections are approved by the editor (Campaign 12). No text change
    <tr><td>(candidate)<td>5.0.1-draft.3<td>As 5.0.1-draft.2, without Annexes Y and Z of earlier drafts, which are not part of the published version 5.0.0 (editor decision D3, Campaign 12); they are kept in the next technical edition of Part 1. No change to the published clauses
</table>
