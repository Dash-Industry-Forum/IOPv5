<!--
  Part 8: Audio.
  Bikeshed edition of DASH-IF IOP-8 v5.1.0 (2024-03), taken over sentence by sentence from
  https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part8-v5.1.0.pdf
  Errors of the published text are kept; see docs/reconciliation/part08/defects.md.
  References to tables are links with the table title, because table numbers are generated.
-->

<h2 class="no-num" id="foreword">Foreword</h2>

This Technical Specification (TS) has been produced by the DASH-IF Technical Working Group.

<h2 class="no-num" id="exec_summary">Executive Summary</h2>

Part 8 of DASH-IOP v5 describes the audio interoperability points for the DASH-IF ecosystem. Audio coding profiles, ISOBMFF packaging and MPD parameters are defined for these points of interoperability. Also defined is the application of audio Preselections as applied to object-based audio. Preselections <span class=modal-keyword>may</span> include audio components from one or more streams.

<h2 class="no-num" id="intro">Introduction</h2>

The present document is Part 8 of a multipart set of documents, collectively called “DASH-IF Interoperability Points, V5.0” (IOP V5) and effectively extends IOP v5 Part 2 [[!DASHIF-IOP5_2]] with the CMAF audio extensions. Version 5 of the DASH-IF IOP is defined for usage with the MPEG DASH specification (ISO/IEC 23009-1 [[!MPEGDASH]]) and further constrained to deliver media formatted according to the MPEG CMAF Specification (ISO/IEC 2300-19 [[!MPEGCMAF]].

It is worth noting here that the DASH-IF IOP V4.3 is still available for DASH delivery of media tracks that are not constrained to CMAF.

The goal of the DASH-IF IOP specifications is facilitating a common interoperability of media and media services at key points of the delivery chain from the server to the client.

The following is a list of the parts of IOP V5 at the time of publication of the present document:

1. Overview, architecture and interfaces
2. Core principles and CMAF mapping
3. On-demand services
4. Live and low-latency live services
5. Ad insertion
6. Content protection
7. Video
8. Audio (this document)
9. Text
10. Events
11. Additional functionalities
12. Conformance and reference tools

# Scope # {#scope}

The present document describes the audio interoperability points for the DASH-IF ecosystem. Audio coding profiles, ISOBMFF packaging and MPD parameters are defined for these points of interoperability. Also defined is the application of audio Preselections as applied to object-based audio. Preselections <span class=modal-keyword>may</span> include audio components from one or more streams.

The audio interoperability points include formats from MPEG, Dolby and DTS as follows:

* The MPEG profiles defined include MPEG-4 AAC profiles: AAC-LC, HE-AAC, HE-AACv2 and xHE-AAC. The MPEG-H Audio profiles include both LC and BL profiles for both single stream and multi-stream delivery.

* The Dolby profiles defined include Enhanced AC-3, Enhanced AC-3 with Joint Object Coding, and AC-4 for both single stream and multi-stream delivery.

* The DTS profiles defined include DTS core, DTS-HD core + extension, DTS-HD LBR, DTS-UHD Profile 2 and DTS-UHD Profile 3 for both single and multi-stream delivery.

# References # {#doc-references}

## Normative references ## {#normative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

The following referenced documents are necessary for the application of the present document.

1. ISO/IEC 23009-1 "Information technology - Dynamic adaptive streaming over HTTP (DASH) - Part 1: Media presentation description and segment formats” [[!MPEGDASH]]

2. DASH-IF IOP-2, V5.0.0 "DASH-IF Interoperability Points: Guidelines for Implementation; Part 2: Core principles and CMAF mapping" [[!DASHIF-IOP5_2]]

3. ISO/IEC 23091-3:2018, "Information technology - Coding-independent code points - Part 3: Audio" [[!MPEGCICP_3]]

4. ETSI TS 102 366 v1.4.1, "Digital Audio Compression (AC-3, Enhanced AC-3) Standard" [[!ETSI_102_366]]

5. ETSI TS 103 190-2 V1.2.1, "Digital Audio Compression (AC-4) Standard; Part 2: Immersive and personalized audio" [[!ETSI_103_190-2]]

6. ETSI TS 102 114 v1.6.1, "DTS Coherent Acoustics; Core and Extensions with Additional Profiles" [[!ETSI_102_114]]

7. ETSI TS 103 491 v 1.2.1, "DTS-UHD Audio Format; Delivery of Channels, Objects and Ambisonic Sound Fields" [[!ETSI_103_491]]

8. ISO/IEC 23008-3:2019, "Information technology - High efficiency coding and media delivery in heterogeneous environments - Part 3: 3D Audio, Second Edition" [[!MPEGH_3DA]]

9. ETSI TS 103 420 v1.2.1, "Backwards-compatible object audio carriage using Enhanced AC-3" [[!ETSI_103_420]]

10. IETF RFC 6381, "The &#39;Codecs&#39; and &#39;Profiles&#39; Parameters for "Bucket" Media Types, August 2011". [[!RFC6381]]

11. ISO/IEC 23003-1:2007, "Information technology - MPEG audio technologies - Part 1: MPEG Surround" [[!MPEGSURROUND]]

12. ISO/IEC TR 23009-3:2015, "Information technology - Dynamic adaptive streaming over HTTP (DASH) - Part 3: Implementation Guidelines" [[!MPEGDASH_3]]

13. ISO/IEC 14496-3:2019, "Information technology &#45;&#45; Coding of audio-visual objects - Part 3: Audio" [[!MPEG4AUDIO]]

14. ISO/IEC 14496-14:2020, "Information technology - Coding of audio-visual objects - Part 14: MP4 file format" [[!MPEG4MP4]]

15. ISO/IEC 23003-4:2020, "Information technology - MPEG audio technologies - Part 4: Dynamic range control" [[!MPEGD_DRC]]

16. ISO/IEC 23000-19, "Information technology - Multimedia application format (MPEG-A) - Part 19: Common media application format (CMAF) for segmented media" [[!MPEGCMAF]]

17. DASH-IF, "Guidelines for Implementation: DASH-IF Interoperability Points", Version 4.3 [[!DASHIF-IOP4_3]]

18. DASH-IF, "Audio Amendment to Guidelines for Implementation: DASH-IF Interoperability Points", Version 1.1 [[!DASHIF-IOP4_3_AUDIO]]

19. IETF: BCP 47, “Tags for Identifying Languages,” Internet Engineering Task Force, Reston, VA, September 2009. [[!BCP47]]

## Informative references ## {#informative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are not necessary for the application of the present document, but they assist the user regarding a particular subject area.

1. ETSI TS 103 285 v.1.3.1: "Digital Video Broadcasting (DVB); MPEG-DASH Profile for Transport of ISO BMFF Based DVB Services over IP Based Networks" [[DVBDASH]]

# Definition of terms, symbols and abbreviations # {#definitions}

## Terms ## {#terms}

For the purposes of the present document, the following terms apply:

: <dfn export>Audio Component</dfn>
:: Media Component as defined in ISO/IEC 23009-1 [[!MPEGDASH]]
: <dfn export>Preselection</dfn>
:: A subset of Audio Components as defined in ISO/IEC 23009-1 [[!MPEGDASH]]

## Symbols ## {#symbols}

For the purposes of the present document, the following symbols apply:

## Abbreviations ## {#abbreviations}

For the purposes of the present document, the following abbreviations apply:

: <dfn export>AAC</dfn>
:: Advanced Audio Coding
: <dfn export>AC-3</dfn>
:: Dolby AC-3 audio coding system
: <dfn export>AC-4</dfn>
:: Dolby AC-4 audio coding system
: <dfn export>DRM</dfn>
:: Digital Rights Management
: <dfn export>DTS-HD</dfn>
:: Extended DTS audio coding system
: <dfn export>DTS-UHD</dfn>
:: DTS-UHD Audio coding system
: <dfn export>E-AC-3</dfn>
:: Enhanced AC-3
: <dfn export>DVB</dfn>
:: Digital Video Broadcasting
: <dfn export>HE-AAC</dfn>
:: High Efficiency AAC
: <dfn export>HEVC</dfn>
:: High-Efficiency Video Coding
: <dfn export>HTTP</dfn>
:: HyperText Transport Protocol
: <dfn export>IOP</dfn>
:: InterOperability Point
: <dfn export>ISO</dfn>
:: International Standards Organization
: <dfn export>JOC</dfn>
:: Joint Object Coding
: <dfn export>MHA</dfn>
:: Encapsulation of raw MPEG-H 3D Audio frames into ISO BMFF
: <dfn export>MHAS</dfn>
:: MPEG-H 3D Audio Stream
: <dfn export>MHM</dfn>
:: Encapsulation of MHAS packets into ISO BMFF
: <dfn export>MPEG</dfn>
:: Moving Pictures Experts Group
: <dfn export>PCM</dfn>
:: Pulse Code Modulation
: <dfn export>PS</dfn>
:: Parametric Stereo
: <dfn export>SAP</dfn>
:: Stream Access Point
: <dfn export>SBR</dfn>
:: Spectral Band Replication
: <dfn export>URL</dfn>
:: Universal Resource Location
: <dfn export>USAC</dfn>
:: Unified Speech and Audio Coding
: <dfn export>xHE-AAC</dfn>
:: Extended High Efficiency AAC: a specific USAC profile

# CMAF Media Profiles # {#cmaf-media-profiles}

## Media Profiles ## {#media-profiles}

The CMAF Audio Profiles described in the present specification and their properties are shown in [Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles). It <span class=modal-keyword>should</span> be noted that the present specification does not deprecate Version 4.3 of the DASH Industry Forum Guidelines for Implementation [[!DASHIF-IOP4_3]] nor the Audio Amendment [[!DASHIF-IOP4_3_AUDIO]] that accompanies it.

[Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles) is a comprehensive list of the audio media profiles that support CMAF packaging along with some important parameters. These codecs, along with any additional codecs added since this publication can be found in the online DASH-IF specification repository found here: [https://dashif.org/codecs/audio/](https://dashif.org/codecs/audio/).

<table id="t-cmaf-audio-profiles" class="data">
  <caption>CMAF Audio Profiles</caption>
  <thead><tr><th>Audio Profiles<th>compatibility brand<th>@codec<th>Media Profile<th>Profile Details (clause)
  <tbody>
    <tr><td>MPEG-4 AAC Profile<td rowspan=3>`caac`<td>`mp4a.40.2`<td rowspan=3>ISO/IEC 23000-19 [[!MPEGCMAF]] clause 10.3<td rowspan=3>[[#codecs-heaacv2]] (stereo)<br>[[#codecs-heaacv2-multichannel]] (multichannel)
    <tr><td>MPEG-4 HE-AAC Profile<td>`mp4a.40.5`
    <tr><td>MPEG-4 HE-AAC v2 Profile<td>`mp4a.40.29`
    <tr><td>Enhanced AC-3<td>`ceac`<td>`ec-3`<td>ETSI TS 102 366 [[!ETSI_102_366]] Annex J<td rowspan=3>[[#codecs-dolby]]
    <tr><td>AC-4 single stream<td>`ca4s`<td rowspan=2>`ac-4.x.y.z`<td rowspan=2>ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex H
    <tr><td>AC-4 main<td>`ca4m`
    <tr><td>DTS core<td rowspan=3>`dts1`<td>`dtsc`<td rowspan=3>ETSI TS 102 114 [[!ETSI_102_114]] Annex H<td rowspan=5>[[#codecs-dts-hd]]
    <tr><td>DTS-HD core + extension<td>`dtsh`
    <tr><td>DTS-HD LBR<td>`dtse`
    <tr><td>DTS-UHD Profile 2<td>`dts2`<td>`dtsx`<td rowspan=2>ETSI TS 103 491 [[!ETSI_103_491]] Annex E
    <tr><td>DTS-UHD Profile 3<td>`dts3`<td>`dtsy`
    <tr><td>MPEG-H Audio LC Profile Level [1, 2, 3]<td rowspan=2>`cmhs`<td>`mhm1.[0x0B, 0x0C, 0x0D]`<td rowspan=4>ISO/IEC 23000-19 [[!MPEGCMAF]] Annex J<td rowspan=4>[[#codecs-mpegh-3d]]
    <tr><td>MPEG-H Audio BL Profile Level [1, 2, 3]<td>`mhm1.[0x10, 0x11, 0x12]`
    <tr><td>MPEG-H Audio LC Profile Level [1, 2, 3] multistream<td rowspan=2>`cmhm`<td>`mhm2.[0x0B, 0x0C, 0x0D]`
    <tr><td>MPEG-H Audio BL Profile Level [1, 2, 3] multistream<td>`mhm2.[0x10, 0x11, 0x12]`
    <tr><td>MPEG-D USAC (xHE-AAC)<td>`casu`<td>`mp4a.40.42`<td>ISO/IEC 23000-19 [[!MPEGCMAF]] Annex K<td>[[#codecs-mpegd-speech-and-audio]]
</table>

[Table “Additional Audio Profiles”](#t-additional-audio-profiles) lists the additional audio formats defined in Version 4.3 of the DASH-IF Guidelines [[!DASHIF-IOP4_3]]. Depending on the use case, these profiles <span class=modal-keyword>may</span> still be viable for CMAF adaptation sets. Such suitability is left to the implementer to determine. Please refer to the DASH-IF Audio Addendum [[!DASHIF-IOP4_3_AUDIO]] on specific guidance regarding the DASH specific issues.

<table id="t-additional-audio-profiles" class="data">
  <caption>Additional Audio Profiles</caption>
  <thead><tr><th>Media Profiles<th>@codec<th>Profile Details
  <tbody>
    <tr><td>Dolby TrueHD<td>`mlpa`<td rowspan=9>Please refer to DASH-IF Audio Amendment [[!DASHIF-IOP4_3_AUDIO]]
    <tr><td>DTS-HD Lossless (no core)<td>`dtsl`
    <tr><td>MPEG Surround<td>`mp4a.40.30`
    <tr><td>MPEG-H 3D Audio LC Profile Level 1<td>`mha[1, 2].0x0B`
    <tr><td>MPEG-H 3D Audio LC Profile Level 2<td>`mha[1, 2].0x0C`
    <tr><td>MPEG-H 3D Audio LC Profile Level 3<td>`mha[1, 2].0x0D`
    <tr><td>MPEG-H 3D Audio BL Profile Level 1<td>`mha[1, 2].0x10`
    <tr><td>MPEG-H 3D Audio BL Profile Level 2<td>`mha[1, 2].0x11`
    <tr><td>MPEG-H 3D Audio BL Profile Level 3<td>`mha[1, 2].0x12`
</table>

## CMAF Audio Adaptation Sets ## {#audio-constraints}

In addition to the general provisions defined in 23009-1 [[!MPEGDASH]] Adaptation Sets <span class=modal-keyword>shall</span> comply with the provisions of [Table “Audio MPD elements and attributes”](#t-audio-mpd). Additional information on the usage if the listed Elements and Attributes <span class=modal-keyword>may</span> be provided in the codec specific clauses.

<table id="t-audio-mpd" class="data">
  <caption>Audio MPD elements and attributes</caption>
  <thead><tr><th>Element or Attribute<th>Use<th>Value
  <tbody>
    <tr><td>`@mimeType`<td>M<td>`audio/mp4`
    <tr><td>`@codecs`<td>M<td>The value of the codecs attribute <span class=modal-keyword>shall</span> be created according to the syntax described in RFC 6381 [[!RFC6381]]. If `@mimeType` is set to `"audio/mp4"`, then this element <span class=modal-keyword>shall</span> be present and set to one of the `@codecs` values defined in [Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles).
    <tr><td><code><b>Role</b></code><td>M<td><span class=modal-keyword>shall</span> use the schema `"urn:mpeg:dash:role:2011"` which is defined in 23009-1 [[!MPEGDASH]]
    <tr><td><code><b>AudioChannelConfiguration</b></code><td>0..N<td>the default schema for all audio codecs is `urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined in ISO/IEC 23091-3 [[!MPEGCICP_3]]. Alternate namespaces are described in the codec specific clauses
    <tr><td>`@audioSamplingRate`<td>O<td>use as defined in 23009-1 [[!MPEGDASH]]
    <tr><td>`@lang`<td>M, O<td>use as defined in 23009-1 [[!MPEGDASH]], Optional for AdaptationSets referenced by Preselections
    <tr><td>`@startWithSAP`<td>O<td>If this attribute is present it <span class=modal-keyword>shall</span> be set to 1
    <tr><td><code><b>Accessibility</b></code><td>O<td><span class=modal-keyword>shall</span> use the schema `"urn:mpeg:dash:role:2011"` which is defined in 23009-1 [[!MPEGDASH]]
</table>

## NGA and Preselections ## {#nga-preselections}

### Overview ### {#nga-overview}

Next Generation Audio (NGA) codecs include AC-4, defined in ETSI TS 103 190-2 [[!ETSI_103_190-2]], MPEG-H 3D Audio, defined in ISO/IEC 23008-3 [[!MPEGH_3DA]], and DTS-UHD defined in ETSI TS 103 491 [[!ETSI_103_491]].

New concepts and signalling mechanisms have been introduced as part of ISO/IEC 23009-1 [[!MPEGDASH]] in order to support the variety of new use-cases that Next Generation Audio enables. In particular, the concept of Preselections has been introduced as a method for defining and signalling audio personalization options.

### Signalling of Preselections ### {#preselection-signalling}

The NGA codecs support the concept of component-based audio, i.e. the audio program can be constructed from a set of separate Audio Components (i.e. media content components containing audio). Examples of Audio Components are dialogues (in potentially different languages), ambient background sound, music or effects. The Audio Components <span class=modal-keyword>may</span> be delivered in a single stream or in multiple streams.

The concept of Preselections as defined in ISO/IEC 23009-1 [[!MPEGDASH]], allows the codec to offer different combinations of those Audio Components, either for automatic selection based on user preferences or for manual selection by the user.

Two different methods are defined to signal Preselections in the MPD: The Preselection Descriptor and the Preselection Element. The Preselection descriptor, defined in ISO/IEC 23009-1 [[!MPEGDASH]] clause 5.3.11.2, enables simple setups and backward compatibility but <span class=modal-keyword>may</span> not be suitable for advanced use cases. See codec-specific details below.

The Preselection Element is defined in ISO/IEC 23009-1 [[!MPEGDASH]] clauses 5.3.11.3 and 5.3.11.4. The `@lang` attribute, the Role and Accessibility descriptors in the Preselection Element, as well as other parameters, such as a profile &amp; level indication on the `@codecs` attribute are related only to that Preselection and not to the stream(s) referenced by the Preselection element.

Additional MPD Elements and Attributes are recommended for use when describing an NGA Preselection. These are listed in [Table “Elements and attributes for NGA Preselections”](#t-nga-preselections). Note that additional guidance in applying these parameters to specific NGA Audio codecs <span class=modal-keyword>may</span> be included in their respective clauses.

<table id="t-nga-preselections" class="data">
  <caption>Elements and attributes for NGA Preselections</caption>
  <thead><tr><th>Element or Attribute<th>Use<th>Usage or value
  <tbody>
    <tr><td><code><b>Accessibility</b></code><td>0..N<td>Indicate whether a Preselection or a Component has accessibility considerations.
    <tr><td><code><b>AudioChannelConfiguration</b></code><td>0..N<td>the default schema for all audio codecs is `urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined in ISO/IEC 23091-3 [[!MPEGCICP_3]]. Alternate namespaces are described in the codec specific clauses
    <tr><td><code><b>EssentialProperty</b></code><td>M<td>An <code><b>AdaptationSet</b></code> referring to Auxiliary audio streams <span class=modal-keyword>shall</span> include a <code><b>Preselection</b></code> <code><b>EssentialProperty</b></code> descriptor as specified in MPEG-DASH
    <tr><td><code><b>Label</b></code><td>0..N<td>If there are multiple Preselections, this label <span class=modal-keyword>should</span> be set by the content author.
    <tr><td><code><b>Role</b></code><td>O<td>DASH role scheme, `urn:mpeg:dash:role:2011`, <span class=modal-keyword>may</span> be used to indicate a key attribute of the Preselection.
    <tr><td><code><b>SupplementalProperty</b></code><td>O<td>If an <code><b>AdaptationSet</b></code> referring to the Main Audio stream is referenced by one or more <code><b>Preselection</b></code> elements, the <code><b>AdaptationSet</b></code> <span class=modal-keyword>should</span> include a Preselection <code><b>SupplementalProperty</b></code> descriptor as specified in MPEG-DASH
    <tr><td>`@lang`<td>M<td>as defined in 23009-1 [[!MPEGDASH]] when dialog is present
    <tr><td>`@preselectionComponents`<td>O<td>as defined in 23009-1 [[!MPEGDASH]]
    <tr><td>`@selectionPriority`<td>O<td>as defined in 23009-1 [[!MPEGDASH]]
    <tr><td>`@tag`<td>O<td>as defined in 23009-1 [[!MPEGDASH]]
</table>

For NGA Preselections, the type of audio experience <span class=modal-keyword>should</span> be signalled by utilizing the descriptors as provided in [Table “NGA Preselection experience signalling”](#t-nga-experience). Note that additional guidance in applying these parameters to specific NGA Audio codecs <span class=modal-keyword>may</span> be included in their respective clauses.

<table id="t-nga-experience" class="data">
  <caption>NGA Preselection experience signalling</caption>
  <thead><tr><th>Experience Description<th>Role Descriptor @value<th>Accessibility descriptor @value
  <tbody>
    <tr><td>Normal Audio<td>`main`<td><code><b>Accessibility</b></code> is not present in this use case
    <tr><td>Secondary Language<br>(dubbed audio)<td>`dub`<td><code><b>Accessibility</b></code> is not present in this use case
    <tr><td>Audio Description<br>(Visual Description Service)<td>`alternate`<td>`description`
    <tr><td>Enhanced Intelligibility<td>`alternate`<td>`enhanced-audio-intelligibility`
    <tr><td>Emergency Information<br>(for the hard of viewing)<td>`alternate`<td>`emergency`
</table>

# Media Profile Specific Information # {#codecs}

## MPEG High Efficiency AAC, Stereo ## {#codecs-heaacv2}

### General ### {#heaacv2-general}

To support interoperability, presentations conforming to the DASH-IF Interoperability Guidelines that contain audio <span class=modal-keyword>shall</span> contain at least one basic stereo audio adaptation set.

The codec for basic stereo audio support <span class=modal-keyword>shall</span> conform to MPEG-4 High Efficiency AAC v2 Profile, level 2 [[!DASHIF-IOP4_3]].

For all HE-AAC and HE-AACv2 bitstreams, explicit backwards compatible signalling <span class=modal-keyword>should</span> be used to indicate the use of the SBR and PS coding tools.

Note: Explicit backwards compatible signalling is mandatory in DVB DASH [[DVBDASH]] and is necessary to remain compatible.

### DASH-specific aspects for HE-AACv2 audio Level 2 ### {#heaacv2-dash}

In the context of DASH, the following applies for the High Efficiency AAC v2 Profile

* The content <span class=modal-keyword>should</span> be prepared according to ISO/IEC TR 23009-3 [[!MPEGDASH_3]] to make sure each (Sub)Segment starts with a SAP of type 1.

* The signalling of MPEG-4 High Efficiency AAC v2 for the codecs parameters is according to IETF RFC6381 [[!RFC6381]] and is documented in [Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles). [Table “MPEG 4 AAC stereo profiles and ISO BMFF encapsulation”](#t-aac-stereo) provides information on the ISO BMFF encapsulation.

* For content with SBR, i.e. `@codecs = mp4a.40.5` or `@codecs=mp4a.40.29`, `@audioSamplingRate` signals the resulting sampling rate after SBR is applied, e.g. 48 kHz even if the AAC-LC core operates at 24 kHz. For content with PS, i.e. `@codecs=mp4a.40.29`, <code><b>AudioChannelConfiguration</b></code> signals the resulting channel configuration after PS is applied, e.g. stereo even if the AAC-LC core operates at mono.

<table id="t-aac-stereo" class="data">
  <caption>MPEG 4 AAC stereo profiles and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>MPEG-4 AAC Profile<td rowspan=3>ISO/IEC 14496-3 [[!MPEG4AUDIO]]<td rowspan=3>ISO/IEC 14496-14 [[!MPEGDASH_3]]
    <tr><td>MPEG-4 HE-AAC Profile
    <tr><td>MPEG-4 HE-AAC v2 Profile
</table>

<div class="note" role="note">
<p>Note: Since both, HE-AAC and HE-AACv2 are based on AAC-LC, for the above-mentioned “Codec Parameter” the following is implied:</p>
<ul>
<li>mp4a.40.5 = mp4a.40.2 + mp4a.40.5
<li>mp4a.40.29 = mp4a.40.2 + mp4a.40.5 + mp4a.40.29
</ul>
</div>

### AAC Audio Metadata ### {#aac-metadata}

#### General #### {#aac-metadata-general}

Metadata for audio services is defined in ISO/IEC 23009-1 [[!MPEGDASH]].

#### ISO/IEC 23009-1 audio data #### {#aac-metadata-dash}

With respect to the audio metadata, the following elements and attributes from ISO/IEC 23009-1 [[!MPEGDASH]] are relevant:

* the `@audioSamplingRate` attribute for signalling the sampling rate of the audio media component type in section 5.3.7 of ISO/IEC 23009-1 [[!MPEGDASH]]

* the <code><b>AudioChannelConfiguration</b></code> element for signalling audio channel configuration of the audio media component type.in section 5.3.7 of ISO/IEC 23009-1 [[!MPEGDASH]]. For this element the scheme and values defined in ISO/IEC 23091-3 [[!MPEGCICP_3]] for the <code><b>ChannelConfiguration</b></code> <span class=modal-keyword>should</span> be used.

## MPEG-4 High Efficiency AAC Profile v2, Multichannel ## {#codecs-heaacv2-multichannel}

### Overview ### {#heaacv2-multichannel-overview}

Support for multichannel content is available in the HE-AACv2 Profile, starting with level 4 for 5.1 and level 6 for 7.1. All MPEG-4 HE-AAC multichannel profiles are fully compatible with the DASH-AVC/264 baseline interoperability point for stereo audio, i.e. all multichannel decoders can decode DASH-IF IOPS stereo content.

### DASH-specific issues ### {#heaacv2-multichannel-dash}

In the context of DASH, the following applies for the High Efficiency AAC v2 Profile

* The content <span class=modal-keyword>shall</span> be prepared according to ISO/IEC TR 23009-3 [[!MPEGDASH_3]] to make sure each (sub)segment starts with a SAP of type 1.

* Signalling of profile levels is not supported in RFC 6381 but the channel configuration <span class=modal-keyword>shall</span> be signalled by means of the <code><b>ChannelConfiguration</b></code> element in the MPD.

* The signalling of MPEG-4 High Efficiency AAC v2 for the codecs parameters is according to RFC6381 [[!MPEGSURROUND]] and is documented in [Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles). [Table “MPEG-4 AAC multichannel profiles and ISO BMFF encapsulation”](#t-aac-multichannel) provides information on the ISO BMFF encapsulation.

* For all HE-AAC bitstreams, explicit backward-compatible signalling of SBR <span class=modal-keyword>shall</span> be used.

* The content <span class=modal-keyword>should</span> be prepared incorporating loudness and dynamic range information into the bitstream also considering DRC Presentation Mode in ISO/IEC 14496-3 [[!MPEG4AUDIO]].

* Decoders <span class=modal-keyword>shall</span> support decoding of loudness and dynamic range related information, i.e. `dynamic_range_info()` and `MPEG4_ancillary_data()` in the bitstream.

<table id="t-aac-multichannel" class="data">
  <caption>MPEG-4 AAC multichannel profiles and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>MPEG-4 AAC Profile [[!MPEG4AUDIO]]<td rowspan=3>ISO/IEC 14496-3 [[!MPEG4AUDIO]]<td rowspan=3>ISO/IEC 14496-14 [[!MPEG4MP4]]
    <tr><td>MPEG-4 HE-AAC Profile [[!MPEG4AUDIO]]
    <tr><td>MPEG-4 HE-AAC v2 Profile [[!MPEG4AUDIO]]
</table>

Note: Since both, HE-AAC and HE-AACv2 are based on AAC-LC, for the above mentioned “Codec Parameters” the following is implied:<br>mp4a.40.5 = AOT 2 + AOT 5

## Dolby Multichannel Technologies ## {#codecs-dolby}

### Overview ### {#dolby-overview}

The considered technologies from Dolby for advanced audio support are:

* Enhanced AC-3 (Dolby Digital Plus), ETSI TS 102 366 [[!ETSI_102_366]]

* AC-4, ETSI TS 103 190-2 [[!ETSI_103_190-2]]

The references to the codec definition and file encapsulation are listed in [Table “Dolby profiles and ISO BMFF encapsulation”](#t-dolby).

<table id="t-dolby" class="data">
  <caption>Dolby profiles and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>Enhanced AC-3<td>ETSI TS 102 366 [[!ETSI_102_366]]<td>ETSI TS 102 366 Annex F [[!ETSI_102_366]]
    <tr><td>AC-4<td>ETSI TS 103 190-2 [[!ETSI_103_190-2]]<td>ETSI TS 103 190-2 Annex E [[!ETSI_103_190-2]]
</table>

### DASH-specific issues ### {#dolby-dash}

In the context of DASH, the following applies:

* The signalling of the different audio codecs for the codecs parameters is documented in ETSI TS 102 366 [[!ETSI_102_366]] and ETSI TS 103 190-2 which also provides information on ISO BMFF encapsulation.

* For E-AC-3 the Audio Channel Configuration <span class=modal-keyword>may</span> use any of the following:

    * `urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined by <code><b>ChannelConfiguration</b></code> in ISO/IEC 23091-3 [[!MPEGCICP_3]]

    * `tag:dolby.com,2014:dash:audio_channel_configuration:2011` as defined in TS 102 366 [[!ETSI_102_366]] clause I.1.2.1.

* For AC-4, the Audio Channel Configuration <span class=modal-keyword>may</span> use any of the following used as further specified in TS 103 190-2 [[!ETSI_103_190-2]] clause G.3.1:

    * `urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined by <code><b>ChannelConfiguration</b></code> in ISO/IEC 23091-3 [[!MPEGCICP_3]]

    * `tag:dolby.com,2015:dash:audio_channel_configuration:2015` as defined in TS 103 190-2 [[!ETSI_103_190-2]] clause G.3.1

* For E-AC-3, the presence of JOC enhanced AC-3 extension information is signalled using the following supplemental descriptors as specified in ETSI TS 103 420 [[!ETSI_103_420]] clause D.2

    * `tag:dolby.com,2018:dash:EC3_ExtensionType:2018`

    * `tag:dolby.com,2018:dash:EC3_ExtensionComplexityIndex:2018`

### Dolby Enhanced AC-3 specific issues ### {#codecs-eac3}

Dolby Enhanced AC-3 tracks <span class=modal-keyword>shall</span> be constrained according to the CMAF specific constraints as provided in ETSI TS 102 366 [[!ETSI_102_366]] Annex J.

If the backward-compatible object audio carriage using Enhanced AC-3 according to ETSI TS 103 420 [[!ETSI_103_420]] is used, these tracks <span class=modal-keyword>shall</span> be constrained according to the CMAF specific requirements as provided in ETSI TS 103 420 [[!ETSI_103_420]] Annex E. Additionally, a compatibility brand of `'ceao'` <span class=modal-keyword>should</span> be used.

### Dolby AC-4 specific issues ### {#codecs-ac4}

#### AC-4 CMAF Media Profiles #### {#ac4-media-profiles}

Constraints on CMAF tracks carrying Dolby AC-4 are specified in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex H.

CMAF audio adaptation sets carrying Dolby AC-4 <span class=modal-keyword>shall</span> comply with the AC-4 single-stream Media Profile or, if advanced multi-stream presentations are used, the AC-4 main Media Profile, as further constrained in the following sections.

#### AC-4 Elementary stream constraints for the use of DASH #### {#ac4-es-constraints}

For the use of DASH with the ISOBMFF, the following additional constraints <span class=modal-keyword>shall</span> apply when packaging AC-4 audio into DASH Representations:

* The following parameters <span class=modal-keyword>shall</span> remain constant within each Representation:

    * `frame_rate_index`

    * `fs_index` and, if present, `b_sf_multiplier` and `sf_multiplier`

    * `presentation_config`

    * `channel_mode`

    * `content_classifier`

    * `b_language_indicator` and, if present, the `language_tag_bytes` or the concatenated version of data from all `language_tag_chunk`.

* AC-4 access units <span class=modal-keyword>should</span> be encoded with the same frame rate as the associated video frame rate.

* AC-4 access units <span class=modal-keyword>should</span> be encoded temporally aligned with the video access units from the corresponding video to ensure continuous alignment of video and audio access units in order to utilize the features of A/V alignment.

* AC-4 I-Frames <span class=modal-keyword>should</span> be placed temporally aligned with the I-Frames of the video to enable synchronous switching.

#### ISO Based Media File Format Packaging #### {#ac4-isobmff}

ISO Base Media File Format Packaging Rules for Dolby AC-4 are described in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex E.

#### Random Access Points, Stream Access Points and CMAF Switching Sets #### {#ac4-random-access}

Random Access and Stream Access Points for AC-4 Audio are described in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex H.2, referring to the AC-4 sync sample requirements in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex E.3.

If a CMAF switching set contains more than one CMAF track, the requirements given in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex H.3 <span class=modal-keyword>shall</span> apply.

#### Dynamic Range Control and Loudness #### {#ac4-drc-loudness}

The requirements from ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex H.1.5 <span class=modal-keyword>shall</span> be applied with parameters set in accordance with the applicable regional loudness regulation.

### AC-4 MPD Element and Attribute Settings ### {#ac4-mpd}

[Table “AC-4 element and attribute settings”](#t-ac4-mpd) summarizes the mapping of relevant MPD elements and attributes to AC-4 Audio.

Most of the elements can be derived from the AC-4 `ac4_dsi_v1` structure as described in ETSI TS 103 190-2 [[!ETSI_103_190-2]] Annex E.

Note that usage of the elements and attributes listed below depends on the employed DASH profile.

<table id="t-ac4-mpd" class="data">
  <caption>AC-4 element and attribute settings</caption>
  <thead><tr><th>Element or Attribute<th>Usage or value
  <tbody>
    <tr>
      <td>`@codecs`
      <td>For AC-4 the value of the codecs attribute <span class=modal-keyword>shall</span> be created according to the syntax described in RFC 6381 [[!RFC6381]].<br>
        The value <span class=modal-keyword>shall</span> consist of the dot-separated list of the 4 following parts of which the latter three are represented by two-digit hexadecimal numbers:<br>
        The fourCC `'ac-4'`<br>
        The bitstream_version as indicated in the <code><b>ac4_dsi_v1</b></code> structure.<br>
        The presentation_version as indicated for the referenced presentation in the <code><b>ac4_dsi_v1</b></code> structure.<br>
        The mdcompat parameter, indicating the compatibility level for the referenced presentation.<br>
        Example: `ac-4.02.01.03`, signalling AC_4 audio with `bitstream_version=2`, `presentation_version=1` and `md_compat=3`.<br>
        In case of <code><b>AdaptationsSets</b></code>, the term referenced presentation <span class=modal-keyword>shall</span> refer to that presentation with the lowest `mdcompat` value amongst all presentations with `presentation_version` &lt; 2 and that are fully contained in this <code><b>AdaptationSet</b></code>.
    <tr>
      <td><code><b>Preselection</b>@tag</code>
      <td>This field <span class=modal-keyword>shall</span> correspond to the value of the <code><b>presentation_id</b></code> in the <code><b>ac4_presentation_v1_dsi</b></code> associated with the referenced AC-4 presentation.
    <tr>
      <td><code><b>AudioChannelConfiguration</b></code>
      <td>For AC-4 the Audio Channel Configuration descriptor <span class=modal-keyword>shall</span> use one of the following schemes
        <ul>
          <li>`urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined by <code><b>ChannelConfiguration</b></code> in ISO/IEC 23091-3 [[!MPEGCICP_3]]
          <li>`tag:dolby.com,2015:dash:audio_channel_configuration:2015` as defined in TS 103 190-2 Annex G.3.1 [[!ETSI_103_190-2]].
        </ul>
        `urn:mpeg:mpegB:cicp:ChannelConfiguration` is the preferred scheme.
    <tr>
      <td>`@audioSamplingRate`
      <td>The value <span class=modal-keyword>shall</span> be set to the sampling frequency as specified in TS 103 190-2 [[!ETSI_103_190-2]] Annex G.2.6.<br>
        Example: For `fs_index = 1` and `dsi_fs_multiplier = 0`, the value is 48000.
    <tr>
      <td>`@lang`
      <td>The language indicated by the lang attribute <span class=modal-keyword>should</span> correspond to that language signalled in the `language_tag_bytes`, which is tagged as `"dialogue"` or `"complete main"` in the corresponding <code><b>content_classifier</b></code>.<br>
        NOTE: The `language_tag_bytes` are contained in the <code><b>ac4_substream_group_dsi</b></code> structure, within the <code><b>ac4_dsi_v1 structure</b></code>.<br>
        For <code><b>AdaptationSets</b></code> that are referenced by Preselection elements, the lang attribute <span class=modal-keyword>should not</span> be present on the <code><b>AdaptationSet</b></code> element. In cases where it is present, the indicated language <span class=modal-keyword>should</span> correspond to that presentation with the lowest `mdcompat` value amongst all presentations with `presentation_version` &lt; 2 and that are fully contained in this <code><b>AdaptationSet</b></code>.
    <tr>
      <td><code><b>Role</b></code>
      <td>The <code><b>Role</b></code> for a <code><b>Preselection</b></code> <span class=modal-keyword>should</span> be set by the content author.<br>
        Note: The indication of the `content_classifier` from the <code><b>ac4_substream_group_dsi</b></code> structure is not sufficient to enable setting of an accurate indication for the <code><b>Role</b></code> descriptor in context of <code><b>Preselections</b></code>, describing entire experiences rather than individual audio elements.
    <tr>
      <td><code><b>Accessibility</b></code>
      <td>In case one or more audio elements contained in a Presentation indicate a content type visually impaired, an Accessibility descriptor <span class=modal-keyword>shall</span> indicate description according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]].<br>
        If one or more audio elements contained in a Presentation indicate a content type other than music and effects, an Accessibility descriptor indicating enhanced-audio-intelligibility according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]] <span class=modal-keyword>may</span> be used.<br>
        In case one or more audio elements contained in a Presentation indicate Associated service: emergency (E), an Accessibility descriptor <span class=modal-keyword>may</span> indicate emergency according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]].
    <tr>
      <td><code><b>SupplementalProperty</b></code>
      <td>If the content of a Presentation has been tailored for consumption via headphones, an Immersive Audio for Headphones SupplementalProperty descriptor <span class=modal-keyword>should</span> be used as specified in ETSI TS 103 190-2 [[!ETSI_103_190-2]] clause G.2.12.1.<br>
        An audio framerate SupplementalProperty descriptor <span class=modal-keyword>should</span> be used as specified in ETSI TS 103 190-2 [[!ETSI_103_190-2]] clause G.2.12.2.
</table>

## DTS Audio Technologies ## {#codecs-dts-hd}

### Overview ### {#dts-overview}

The considered technologies from Xperi (DTS) for advanced audio support are:

* DTS-HD, TS 102 114 [[!ETSI_102_114]]

* DTS-UHD, TS 103 491 [[!ETSI_103_491]]

### DASH specific issues ### {#dts-dash}

[Table “DTS profiles and ISO BMFF encapsulation”](#t-dts) provides a list of the relevant codecs and their reference for ISOBMFF encapsulation.

<table id="t-dts" class="data">
  <caption>DTS profiles and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>DTS core<td rowspan=3>ETSI TS 102 114 [[!ETSI_102_114]]<td rowspan=3>ETSI TS 102 114 [[!ETSI_102_114]] Annex E
    <tr><td>DTS-HD core + extension
    <tr><td>DTS-HD LBR extension
    <tr><td>DTS-UHD Profile 2<td rowspan=2>ETSI TS 103 491 [[!ETSI_103_491]]<td rowspan=2>ETSI TS 103 491 [[!ETSI_103_491]] Annex B
    <tr><td>DTS-UHD Profile 3
</table>

A summary of MPD elements and attributes specific to DTS-HD are found in [Table “DTS-HD element and attribute settings”](#t-dts-hd-mpd).

<table id="t-dts-hd-mpd" class="data">
  <caption>DTS-HD element and attribute settings</caption>
  <thead><tr><th>Element or Attribute<th>Description
  <tbody>
    <tr>
      <td>`@codecs`
      <td>This attribute specifies the codecs used to encode all representations within the adaptation set and the value <span class=modal-keyword>shall</span> be one of "dtsc", "dtsh", or "dtse" corresponding to the composition of the elementary stream. This value <span class=modal-keyword>shall</span> match the AudioSampleEntry
    <tr>
      <td><code><b>AudioChannelConfiguration</b></code>
      <td>`urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined by <code><b>ChannelConfiguration</b></code> in ISO/IEC 23091-3 [[!MPEGCICP_3]] is the preferred schema for <code><b>AudioChannelConfiguration</b></code>.<br>
        `tag:dts.com,2014:dash:audio_channel_configuration:2012` where the `@value` is set to the number of output channels, as defined in ETSI TS 102 114 [[!ETSI_102_114]] Annex G can also be used.
</table>

Additional requirements for delivering DTS-HD using DASH are discussed in TS 102 114 [[!ETSI_102_114]] Annex G.

Additional information for MPD elements and attributes specific to DTS-UHD are found in [Table “DTS-UHD element and attribute settings”](#t-dts-uhd-mpd).

<table id="t-dts-uhd-mpd" class="data">
  <caption>DTS-UHD element and attribute settings</caption>
  <thead><tr><th>Element or Attribute<th>Description
  <tbody>
    <tr>
      <td>`@codecs`
      <td>For DTS-UHD, @codecs is the associated 4cc with no additional suffix.<br>
        if DecoderProfile = 2 then `@codecs = 'dtsx'`<br>
        if DecoderProfile = 3 then `@codecs = 'dtsy'`<br>
        This value <span class=modal-keyword>shall</span> match that used for the AudioSampleEntry
    <tr>
      <td><code><b>preselection</b>@tag</code>
      <td>DTS-UHD bitstreams carry two levels of organization that can be signalled with the `preselectionComponents` value. When a Component is identified by an Audio Presentation Index, the tag value <span class=modal-keyword>shall</span> be formatted as “Px” where x is the presentation ID within the elementary stream. When discrete audio objects are being selected from the elementary stream, the `@tag` parameter is a space delimited string of the desired Object IDs. (See TS 103 491 [[!ETSI_103_491]])
    <tr>
      <td><code><b>AudioChannelConfiguration</b></code>
      <td>When RepresentationType (defined in DTS-UHD Annex B) is set to 0, 1 or 2, then DTS-UHD <span class=modal-keyword>shall</span> use one of the following schema to describe the channel layout:<br>
        `urn:mpeg:mpegB:cicp:ChannelConfiguration` as defined by <code><b>ChannelConfiguration</b></code> in ISO/IEC 23091-3 [[!MPEGCICP_3]].<br>
        `tag:dts.com,2018:uhd:audio_channel_configuration` where the value is according to TS 103 491 Annex D [[!ETSI_103_491]]
    <tr>
      <td><code><b>Accessibility</b></code>
      <td>A DTS-UHD elementary stream carries accessibility information in the object property `m_ucAssociatedAssetType` as described in ETSI TS 103 491 [[!ETSI_103_491]].
</table>

Additional requirements for delivering DTS-UHD using DASH are discussed in TS 103 491 Annex D [[!ETSI_103_491]].

Other mandatory and recommended elements and attributes for delivery of audio tracks are according to this specification and ISO/IEC 23009-1 [[!MPEGDASH]].

### DTS-UHD specific issues ### {#dts-uhd-issues}

#### Sink frames and non-sync frames #### {#dts-uhd-sync-frames}

DTS-UHD elementary streams are organized in groups of frames (GoF) that begin with a sync frame. Following the sync frame are non-sync frames. Playback can on start on a sync frame, therefore any random-access point requires sync frame alignment.

#### DTS-UHD Profiles #### {#dts-uhd-profiles}

Two DTS-UHD profiles are currently defined, described in TS 103 491 [[!ETSI_103_491]] Annex F.

#### Multi-stream support #### {#dts-uhd-multi-stream}

DTS-UHD can be used with the Preselection Descriptor to facilitate multi-stream playback. Additional considerations for multi-stream are discussed in TS 103 491 [[!ETSI_103_491]] Annex G.

## MPEG-H 3D Audio ## {#codecs-mpegh-3d}

### Overview ### {#mpegh-overview}

MPEG-H 3D Audio is defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] and is a Next Generation Audio (NGA) codec. MPEG-H 3D Audio encoded content <span class=modal-keyword>shall</span> comply with Level 1, 2 or 3 of the MPEG-H Low Complexity (LC) Profile or the MPEG-H Baseline (BL) profile as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 4.8.

MPEG-H 3D Audio content might comply with both Profiles (BL and LC) as defined in Annex P1 of ISO/IEC 23008-3 [[!ETSI_103_491]]. If a bitstream is compatible to both profiles, the service provider can choose the Codecs Parameter based on the service requirements. The same audio content might be referenced from different Adaptation Sets with different Codec Parameters.

The clauses to follow clarify DASH specific requirements for MPEG-H 3D Audio, such as:

* Codec parameters settings and signalling

* Usage of MPD elements and attributes

* File format encapsulation modes and requirements

* Loudness and Dynamic Range Control requirements

### DASH-specific Issues ### {#mpegh-dash}

The carriage of MPEG-H 3D Audio in the ISO BMFF is specified in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20. Storage of MHAS streams is specified in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20.6. The MPEG-H Audio Stream (MHAS) format is defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14. Clause [[#mpegh-mhm]] provides more information on this encapsulation.

### Element and Attribute Settings ### {#mpegh-mpd}

[Table “MPEG-H Audio elements and attributes settings”](#t-mpegh-mpd) summarizes the mapping of relevant MPD elements and attributes to MPEG-H Audio.

<table id="t-mpegh-mpd" class="data">
  <caption>MPEG-H Audio elements and attributes settings</caption>
  <thead><tr><th>Element Name or Attribute<th>Description
  <tbody>
    <tr>
      <td>`@codecs`
      <td><p>The signalling of the codecs parameters is according to RFC6381 [[!RFC6381]] and ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 21. The value consists of the following two parts separated by a dot:</p>
        <ul>
          <li>the sample entry 4CC code (`'mhm1','mhm2'`)
          <li>`'0x'` followed by the hex value of the profile-level-id, as defined in in ISO/IEC 23008-3 [[!MPEGH_3DA]]
        </ul>
        <p>See [Table “MPEG-H profiles and ISO BMFF encapsulation”](#t-mpegh) for more details.</p>
    <tr>
      <td><code><b>AdaptationSet</b>@tag</code>
      <td>This field lists the `mae_groupIDs` as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] that are contained in the Adaptation Set separated by white spaces.
    <tr>
      <td><code><b>Preselection</b>@tag</code>
      <td>This field indicates the `mae_groupPresetID` as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] that refers to a Preset in the scope of MPEG-H Audio.
    <tr>
      <td><code><b>ContentComponent</b>@tag</code>
      <td>This field indicates the `mae_groupID` as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] which contains the Media Content Component.
    <tr>
      <td><code><b>AudioChannelConfiguration</b></code>
      <td>For MPEG-H Audio, the Audio Channel Configuration descriptor <span class=modal-keyword>shall</span> use the scheme URI `"urn:mpeg:mpegB:cicp:ChannelConfiguration"`. The value <span class=modal-keyword>shall</span> be taken from the <code><b>ChannelConfiguration</b></code> table as defined in ISO/IEC 23091-3 [[!MPEGCICP_3]]. Valid numbers for value are 0-7, 9-12, 14-17 or 19. The value 0 <span class=modal-keyword>should</span> only be used if the exact Audio Channel Configuration cannot be determined, e.g. a live service with in-band configuration changes within a period, or for object only audio scenes.
    <tr>
      <td>`@audioSamplingRate`
      <td><p>Example: `"48000"` for 48 kHz</p>
        <p>The indication <span class=modal-keyword>shall</span> correspond to the sampling frequency derived from the `usacSamplingFrequencyIndex` or `usacSamplingFrequency` as defined in ISO/IEC 23003-3 [[!MPEGH_3DA]].</p>
    <tr>
      <td>`@lang`
      <td><p>The language indicated <span class=modal-keyword>should</span> correspond to the information conveyed in `mae_contentLanguage` of the default dialog element. The default dialog corresponds to the Group (`mae_groupDefinition()`) which is marked as default in `mae_switchGroupDefaultGroupID` and is tagged in `mae_contentKind` as dialogue. This information is carried in the `mae_audioSceneInfo()` of the MPEG-H Audio stream as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]].</p>
        <p>The language of a Preselection <span class=modal-keyword>should</span> correspond to the information conveyed in `mae_contentLanguage` of the selected dialog. The selected dialog corresponds to the Group (`mae_groupDefinition()`) which is marked as on (`mae_groupPresetConditionOnOff == 1`) for the given <code><b>Preselection</b>@tag</code> and is tagged in `mae_contentKind` as `dialogue`. This information is carried in the `mae_audioSceneInfo()` of the MPEG-H Audio stream as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]].</p>
    <tr>
      <td><code><b>Accessibility</b></code>
      <td><p>If the `mae_contentKind` value of at least one Audio Element is set to ‘9’ (“audio-description/visually impaired”), an Accessibility descriptor <span class=modal-keyword>shall</span> indicate `"description"` according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]].</p>
        <p>If at least the Audio Elements with a `mae_contentKind` value of ‘2’ (“dialogue”) have `mae_allowGainInteractivity` set to ‘1’ and `mae_interactivityMaxGain` set to a non-zero value in the corresponding `mae_GroupDefinition()` structure, an Accessibility descriptor with the value `"enhanced-audio-intelligibility"` according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]] <span class=modal-keyword>may</span> be used to indicate that the Preselection enables the ability for a receiver to change the relative level of dialog to enhance dialog intelligibility.</p>
        <p>If the `mae_contentKind` value of at least one Audio Element is set to ‘12’ (“emergency”), an Accessibility descriptor <span class=modal-keyword>may</span> indicate `“emergency”` according to the Role scheme defined in ISO/IEC 23009-1 [[!MPEGDASH]].</p>
        <p>The accessibility information indicated for a Preselection <span class=modal-keyword>should</span> also correspond to the `mae_groupPresetKind`.</p>
        <p>The `mae_contentKind` field and all other fields mentioned above that start with a “`mae_`” prefix are carried in the `AudioSceneInformation()` of the MPEG-H Audio stream as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]].</p>
</table>

If present, the Preselection Tag value of the Preselection Descriptor, <span class=modal-keyword>shall</span> be set to the corresponding `mae_groupPresetID` as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]].

### MHM Encapsulation ### {#mpegh-mhm}

Storage of MHAS into ISO BMFF <span class=modal-keyword>shall</span> be according to ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20 with the additional constraints described below.

The sample entry `'mhm1'` <span class=modal-keyword>shall</span> be used for encapsulation of MHAS packets into ISO BMFF files, according to ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20.6. The sample entry `'mhm2'` <span class=modal-keyword>shall</span> be used in cases of multi-stream delivery, i.e. the MPEG H Audio Scene is split into two or more streams for delivery as described in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14.6.

All MHAS packet types defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14, <span class=modal-keyword>may</span> be present in the stream, except the following packet types that <span class=modal-keyword>shall not</span> be present:

* `PACTYP_CRC16`

* `PACTYP_CRC32`

* `PACTYP_GLOBAL_CRC16`

* `PACTYP_GLOBAL_CRC32`

If Audio Scene Information, defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 15 is present, it <span class=modal-keyword>shall</span> be always encapsulated in an MHAS packet of type `PACTYP_AUDIOSCENEINFO`. Audio Scene Information <span class=modal-keyword>shall not</span> be included in the `mpegh3daConfig()` structure carried in the MHAS packet of type `PACTYP_MPEGH3DACFG`.

The `MHAConfigurationBox()`, defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20.6, is optional for MHM.

Note: In case of in-band configuration changes within a period, the `MHAConfigurationBox()` <span class=modal-keyword>should not</span> be present in the corresponding sample entry.

The content is expected to be prepared according to the ISO/IEC TR 23009-3 [[!MPEGDASH_3]] to make sure each (sub-)segment starts with a Stream Access Points (SAP) of type 1 (i.e. a sync sample). For MHM encapsulation in particular, a sync sample <span class=modal-keyword>shall</span> consist of the following MHAS packets, in the following order:

* `PACTYP_MPEGH3DACFG`

* `PACTYP_AUDIOSCENEINFO` (if Audio Scene Information is present)

* `PACTYP_BUFFERINFO`

* `PACTYP_MPEGH3DAFRAME`

MPEG-H Audio sync samples contain Immediate Playout Frames (IPFs), as specified in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20.2, thus the audio data encapsulated in the MHAS packet `PACTYP_MPEGH3DAFRAME` <span class=modal-keyword>shall</span> contain the `AudioPreRoll()` syntax element, as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 5.5.6, and <span class=modal-keyword>shall</span> follow the requirements for stream access points as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 5.7.

The audio configuration is delivered as part of the MHAS packet `PACTYP_MPEGH3DACFG` and, therefore, the `AudioPreRoll()` structure carried in the MHAS packet `PACTYP_MPEGH3DAFRAME` <span class=modal-keyword>shall not</span> contain the `Config()` structure, i.e. the `configLen` field of the `AudioPreRoll()` <span class=modal-keyword>shall</span> be 0. All rules defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 20.6.1 regarding sync samples <span class=modal-keyword>shall</span> also apply.

The `MHASPacketLabel` <span class=modal-keyword>shall</span> have different values for all representations that comprise an experience.

Additional MHAS packets <span class=modal-keyword>may</span> be present between the MHAS packets listed above or after the MHAS packet `PACTYP_MPEGH3DAFRAME`, with one exception: when present, the `PACTYP_AUDIOSCENEINFO` packet <span class=modal-keyword>shall</span> directly follow the `PACTYP_MPEGH3DACFG` packet, as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14.4.

<table id="t-mpegh" class="data">
  <caption>MPEG-H profiles and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>MPEG-H 3D Audio LC Profile Level [1, 2, 3]<td rowspan=2>ISO/IEC 23008-3 [[!MPEGH_3DA]]<td rowspan=2>ISO/IEC 23008-3 [[!MPEGH_3DA]]
    <tr><td>MPEG-H 3D Audio BL Profile Level [1, 2, 3]
</table>

### MHM Configuration Change Constraints ### {#mpegh-config-change}

A configuration change takes place in an audio stream when the content setup or the Audio Scene Information changes (e.g., when changes occur in the channel layout, the number of objects etc.) and, therefore, new `PACTYP_MPEGH3DACFG` and `PACTYP_AUDIOSCENEINFO` packets are required upon such occurrences. A configuration change usually happens at program boundaries, but it <span class=modal-keyword>may</span> also occur within a program.

The following constraints apply:

* At each configuration change, the `MHASPacketLabel` <span class=modal-keyword>shall</span> be changed to a different value from the `MHASPacketLabel` in use before the configuration change occurred. A configuration change <span class=modal-keyword>may</span> happen at the beginning of a new ISO BMFF file or at any position within the file. In the latter case, the File Format sample that contains a configuration change <span class=modal-keyword>shall</span> be encoded as a sync sample (i.e. an IPF) as defined above. Note, that also after a configuration change the `MHASPacketLabel` needs to have different values for all representations comprising an experience.

* A sync sample that contains a configuration change and the last sample before such a sync sample <span class=modal-keyword>may</span> contain a truncation message (i.e., a `PACTYP_AUDIOTRUNCATION` packet in the MHAS stream) as defined in ISO/IEC 23008-3 clause 14.4 [[!MPEGH_3DA]]. If MHAS packets of type `PACTYP_AUDIOTRUNCATION` are present, they <span class=modal-keyword>shall</span> be used as described in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14.4.

### MPEG-H Audio Multi-Stream Constraints ### {#mpegh-multi-stream}

The multi-stream-enabled MPEG-H Audio System is capable of handling Audio Components delivered in several different elementary streams (e.g., the main MHAS stream containing one complete audio main, and one or more auxiliary MHAS streams, containing different languages and audio description). The MPEG-H Audio Metadata information (MAE) allows the MPEG-H Audio Decoder to correctly decode several MHAS streams.

The following constraints apply when using the sample entry `'mhm2'`:

* One MHAS stream <span class=modal-keyword>shall</span> be the main stream (Main Adaptation Set), i.e., in exactly one MHAS stream the Audio Scene Information <span class=modal-keyword>shall</span> have the `mae_isMainStream` field set to 1. In all other MHAS streams the `mae_isMainStream` <span class=modal-keyword>shall</span> be set to 0. All Representations of an MHAS stream with `mae_isMainStream` set to 1 form the Main Adaptation Set.

* In each auxiliary MHAS stream (i.e., streams with `mae_isMainStream` field set to 0) the `mae_bsMetaDataElementIDoffset` field in the Audio Scene Information <span class=modal-keyword>shall</span> be set to the index of the first metadata element in the auxiliary MHAS stream minus one. Each auxiliary Stream (and all its representations) form(s) a Partial Adaptation Set.

* For the main and the auxiliary MHAS stream(s), the `MHASPacketLabel` <span class=modal-keyword>shall</span> be set according to ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 14.6.

* All MHAS elementary streams that carry Audio Components of one complete experience <span class=modal-keyword>shall</span> be time aligned.

* In each auxiliary MHAS elementary stream (i.e., streams with `mae_isMainStream` field set to 0), IPFs <span class=modal-keyword>shall</span> be aligned to the IPFs present in the main stream (i.e., the stream with `mae_isMainStream` field set to 1).

### Loudness and Dynamic Range Control ### {#mpegh-loudness-drc}

Loudness metadata <span class=modal-keyword>shall</span> be embedded within the `mpegh3daLoudnessInfoSet()` structure as defined in ISO/IEC 23008-3 clause 6.3 [[!MPEGH_3DA]]. Such loudness metadata <span class=modal-keyword>shall</span> include at least the loudness of the content rendered to the default rendering layout as indicated by the `referenceLayout` field (see ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 5.3.2). More precisely, the `mpegh3daLoudnessInfoSet()` structure <span class=modal-keyword>shall</span> include at least one `loudnessInfo()` structure with `loudnessInfoType` set to 0, whose `drcSetId` and `downmixId` fields are set to 0 and which includes at least one `methodValue` field with `methodDefinition` set to 1 or 2 (see ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 6.3.1 and ISO/IEC 23003-4 [[!MPEGD_DRC]] clause 7.3). The indicated loudness value <span class=modal-keyword>shall</span> be measured according to applicable regional loudness regulations.

DRC metadata <span class=modal-keyword>shall</span> be embedded in the `mpegh3daUniDrcConfig()` and `uniDrcGain()` structures as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 6.3. For each included DRC set the `drcSetTargetLoudnessPresent` field as defined in ISO/IEC 23003-4 clause 7 [[!MPEGD_DRC]] <span class=modal-keyword>shall</span> be set to 1. The `bsDrcSetTargetLoudnessValueUpper` and `bsDrcSetTargetLoudnessValueLower` fields <span class=modal-keyword>shall</span> be configured to continuously cover the range of target loudness levels between -31 dB and 0 dB. The embedded DRC metadata <span class=modal-keyword>should</span> allow for a decoder output loudness of at least -16 LKFS.

Loudness compensation information (`mae_LoudnessCompensationData()`), as defined in ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 15.5, <span class=modal-keyword>shall</span> be present in the Audio Scene Information if the `mae_allowGainInteractivity` field (according to ISO/IEC 23008-3 [[!MPEGH_3DA]] clause 15.3) is set to 1 for at least one group of audio elements.

## MPEG-D Unified Speech and Audio Coding ## {#codecs-mpegd-speech-and-audio}

### Overview ### {#usac-overview}

MPEG-D Unified Speech and Audio Coding (USAC) has been designed to provide consistently high audio quality with a variety of content that comprises a mixture of audio and speech signals. Using such a codec in a DASH streaming environment enables adaptive switching capability from 12 kbps stereo up to transparency.

ISO/IEC 23000-19 [[!MPEGCMAF]] defines a media profile for MPEG-D USAC that is suitable for streaming applications and therefore can be referenced here.

### DASH-specific issues ### {#usac-dash}

In the context of DASH-IF IOPs, the following applies to the xHE-AAC profile:

* Content representations encoded with MPEG-D USAC <span class=modal-keyword>shall</span> comply with the Extended High Efficiency AAC (xHE-AAC) CMAF media profile `'cxha'`, as defined in ISO/IEC 23000-19 [[!MPEGCMAF]], providing support up to 5.1 multichannel coding.

* All representations of an adaptation set <span class=modal-keyword>shall</span> conform to the CMAF switching set constraints.

* The codec signalling is according to RFC6381 [[!RFC6381]] and documented in [Table “CMAF Audio Profiles”](#t-cmaf-audio-profiles).

* The profiles mime sub- parameter of the `@mimetype` attribute <span class=modal-keyword>should</span> include `'cxha'`.

* If the `ChannelConfiguration` parameter is present in the Movie header, then the identical channel configuration <span class=modal-keyword>shall</span> be signalled by means of the <code><b>AudioChannelConfiguration</b></code> element in the MPD, according to the values specified in ISO/IEC 23000-19 [[!MPEGCMAF]] Table K.2.

* The CMAF xHE-AAC media profile defined in ISO/IEC 23000-19 [[!MPEGCMAF]] requires each CMAF Fragment to start with an SAP of type 1.

<table id="t-usac" class="data">
  <caption>MPEG-D USAC profile and ISO BMFF encapsulation</caption>
  <thead><tr><th>Codec<th>Codec Defined<th>ISO BMFF Encapsulation
  <tbody>
    <tr><td>MPEG-D USAC<td>ISO/IEC 23008-3 [[!MPEGH_3DA]]<td>ISO/IEC 23000-19 [[!MPEGCMAF]]
</table>

# Client recommendations # {#client-recommendations}

It is expected that DASH clients conforming to this IOP recognize the descriptors, elements, and attributes and their values as documented in clauses [[#cmaf-media-profiles]] and [[#codecs]].

Based on the audio Adaptation Sets or Preselections the client selects one from the signalling as follows:

<ol>
  <li>Any audio Adaptation Set or Preselection for which
    <ol type="a">
      <li>the client does not have a decoder (based on the `@codecs` string), or
      <li>an <code><b>EssentialProperty</b></code> descriptor is present for which the scheme or value is not understood by the DASH client, or
      <li>the DRM system in the <code><b>ContentProtection</b></code> element string is not supported
    </ol>
    is excluded from the selection.
  <li>If audio language preference settings are provided to the client by the system, any Adaptation Set or Preselection from the selection where `@lang` matches the language preferences according to the filters defined by BCP 47 [[!BCP47]] is prioritized.
  <li>If multiple audio Adaptation Sets or Preselections remain, the client prioritizes them based on the following descriptors, elements and attributes:
    <ol type="a">
      <li><code><b>Viewpoint</b></code>
      <li><code><b>Role</b></code>
      <li><code><b>Accessibility</b></code>
      <li><code><b>AudioChannelConfiguration</b></code>
      <li><code><b>SupplementalProperty</b></code> and <code><b>EssentialProperty</b></code>
      <li>Others
    </ol>
    If accessibility preferences (audio description or enhanced audio intelligibility) are provided to the client by the system, any Adaptation Set or Preselection from the selection where the <code><b>Accessibility</b></code> descriptor matches the accessibility preferences is prioritized. Otherwise, if no accessibility preferences are provided to the client by the system, any Adaptation Set or Preselection from the selection where no <code><b>Accessibility</b></code> descriptor is present is prioritized.
  <li>If multiple audio Adaptation Sets or Preselections remain, then the ones with the highest value of `@selectionPriority` is chosen.
  <li>If multiple audio Adaptation Sets or Preselections remain, then the DASH client makes a choice for itself, possibly on a random basis.
</ol>

<h2 class="no-num" id="legacy-interoperability-points">Annex A (Informative): Legacy DASH-IF interoperability points for audio</h2>

<table id="t-legacy" class="data">
  <thead><tr><th>Extension<th>Identifier
  <tbody>
    <tr><td>DASH-IF multichannel audio extension with Enhanced AC-3<td>`http://dashif.org/guidelines/dashif#ec-3`
    <tr><td>DASH-IF multichannel audio extension with Dolby TrueHD<td>`http://dashif.org/guidelines/dashif#mlpa`
    <tr><td>DASH-IF multichannel audio extension with AC-4<td>`http://dashif.org/guidelines/dashif#ac-4`
    <tr><td>DASH-IF multichannel audio extension with DTS Digital Surround<td>`http://dashif.org/guidelines/dashif#dtsc`
    <tr><td>DASH-IF multichannel audio extension with DTS-HD High Resolution Audio and DTS-HD Master Audio<td>`http://dashif.org/guidelines/dashif#dtsh`
    <tr><td>DASH-IF multichannel audio extension with DTS Express<td>`http://dashif.org/guidelines/dashif#dtse`
    <tr><td>DASH-IF multichannel audio extension with DTS-HD Lossless (no core)<td>`http://dashif.org/guidelines/dashif#dtsl`
    <tr><td>DASH-IF multichannel audio extension with DTS-UHD Profile 2<td>`http://dashif.org/guidelines/dashif#dtsx`
    <tr><td>DASH-IF multichannel audio extension with DTS-UHD Profile 3<td>`http://dashif.org/guidelines/dashif#dtsy`
    <tr><td>DASH-IF multichannel audio extension with MPEG Surround<td>`http://dashif.org/guidelines/dashif#mps`
    <tr><td>DASH-IF multichannel audio extension with HE-AACv2 level 4<td>`http://dashif.org/guidelines/dashif#heaac-mc51`
    <tr><td>DASH-IF multichannel audio extension with HE-AACv2 level 6<td>`http://dashif.org/guidelines/dashif#heaac-mc71`
    <tr><td>DASH-IF multichannel audio extension with MPEG-H 3D Audio<td>`http://dashif.org/guidelines/dashif#mpeg-h-3da`
    <tr><td>DASH-IF audio extension with USAC<td>`http://dashif.org/guidelines/dashif#cxha`
</table>

<h2 class="no-num" id="change-history">Annex B (Informative): Change History</h2>

<table id="t-change-history" class="data">
  <thead><tr><th>Date<th>Version<th>Information about changes
  <tbody>
    <tr><td>2021-12<td>5.0.0<td>Initial publication
    <tr><td>2024-03<td>5.1.0<td>Added Client recommendations in clause [[#client-recommendations]]
</table>
