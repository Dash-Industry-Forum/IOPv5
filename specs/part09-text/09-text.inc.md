<!--
  Part 9: Text.
  Bikeshed edition of DASH-IF IOP-9 V5.0.0, published 2022-01-04:
  https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part9-v5.0.0.pdf
  The words are those of the published document, including its errors. The errors are
  listed in docs/reconciliation/part09/defects.md. Executive Summary, Introduction and
  the annex are unnumbered, as published. Without the publication template the shared
  IPR clause is numbered, so headings are then one higher than in the PDF.
-->

<h2 class="no-num" id="exec_summary">Executive Summary</h2>

The present document defines the CMAF Media Profiles and the DASH signalling for text tracks, including subtitles and captions as well as open captions and subtitles in video tracks. This work was derived from IOP v4.3 [[DASHIF-IOP43]], but does not contain non-CMAF profiles.

<h2 class="no-num" id="part9-introduction">Introduction</h2>

The present document is Part 9 of a multipart set of documents, collectively called “IOP V5.0.0”. All the parts are:

1. Overview, architectures, and interfaces
2. Core principles and CMAF mapping
3. On-demand services
4. Live and low-latency live services
5. Ad insertion
6. Content protection
7. Video
8. Audio
9. Text
10. Events
11. Additional functionalities
12. Conformance and reference tools

# Scope # {#scope}

The present document defines the CMAF Media Profiles and the DASH signalling for text tracks, including subtitles and captions as well as open captions and subtitles in video tracks. This work was derived from IOP v4.3 [[DASHIF-IOP43]], but does not contain non-CMAF profiles. The use of “sidecar” files is not covered in the present document.

# References # {#doc-references}

## Normative references ## {#normative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are necessary for the application of the present document.

1. DASH-IF IOP v5.0.0, Part 2, “Core principles and core mapping” [[!DASHIF-IOP5-PART2]]
2. ISO/IEC 23009-1: “Information technology -- Dynamic adaptive streaming over HTTP (DASH) – Part 1: Media presentation description and segment formats” [[!MPEGDASH]]
3. ISO/IEC 14496-30 “Information technology -- Coding of audio-visual objects -- Part 30: Timed text and other visual overlays in ISO base media file format” [[!ISO14496-30]]
4. ISO/IEC 23000-19 “Information technology -- Multimedia application format (MPEG-A) — Part 19: Common media application format (CMAF) for segmented media” [[!MPEGCMAF]]
5. SCTE 214-1, “MPEG DASH for IP-Based Cable Services Part 1: MPD Constraints and Extensions” [[!SCTE214-1]]

## Informative references ## {#informative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are not necessary for the application of the present document, but they assist the user with regard to a particular subject area.

1. CTA 608-E, “Line 21 Data Services” [[CTA608-E]]
2. CTA 708-E, “Digital Television (DTV) Closed Captioning” [[CTA708-E]]
3. DASH-IF IOP v4.3, “Guidelines for Implementation: DASH-IF Interoperability Points” [[DASHIF-IOP43]]
4. DASH-IF IOP v5.0.0, Part 7, “Video” [[DASHIF-IOP5-PART7]]
5. SCTE 128-1:2020, “AVC Video Constraints for Cable Television Part 1- Coding” [[SCTE128-1]]
6. W3C, “TTML Profiles for Internet Media Subtitles and Captions 1.0.1 (IMSC1)” [[IMSC1]]
7. W3C, “WebVTT: The Web Video Text Tracks Format” [[WEBVTT]]

# Definition of terms, symbols and abbreviations # {#definitions}

## Terms ## {#terms}

For the purposes of the present document, the following terms apply:

<dfn export id="caption">captions</dfn> - text that transcribes the audio dialogue, often includes non-verbal sounds, and primarily for accessibility

<dfn export id="closed-caption">closed captions</dfn> – captions encoded in a separate text track or encoded in the video track SEI

<dfn export id="closed-subtitle">closed subtitles</dfn> – subtitles encoded in a separate text track or encoded in the video track SEI

<dfn export id="open-caption">open captions</dfn> - captions encoded in the video track pixels

<dfn export id="open-subtitle">open subtitles</dfn> - subtitles encoded in the video track pixels

<dfn export id="subtitle">subtitles</dfn> – text that transcribes the audio dialogue, often in a language different from the audio, and primarily for translation

## Symbols ## {#symbols}

For the purposes of the present document, the following symbols apply:

## Abbreviations ## {#symbols-abbreviations}

For the purposes of the present document, the following abbreviations apply:

: CMAF
:: Common Media Application Format
: CTA
:: Consumer Technology Association
: DASH
:: Dynamic Adaptive Streaming over HTTP
: IEC
:: International Electrotechnical Commission
: IMSC
:: Internet Media Subtitles and Captions
: IOP
:: InterOperability Points
: ISO
:: International Standards Organization
: Kbps
:: Kilobits per second
: MPD
:: Media Presentation Description
: SEI
:: Supplemental Enhancement Information
: VTT
:: Video Text Tracks
: XML
:: eXtensible Markup Language

# CMAF Media Profiles # {#text-cmaf-media-profiles}

Text CMAF Media Profiles <span class=modal-keyword>shall</span> be as defined in ISO/IEC 23000-19 [[!MPEGCMAF]] clauses 11, A.4 and A.5, which includes IMSC, WebVTT and CTA 608/708. `@codecs` for WebVTT and IMSC1 <span class=modal-keyword>shall</span> be as defined in ISO/IEC 14496-30.

CTA 608/708 <span class=modal-keyword>may</span> be carried in a CMAF Video Track in SEI messages and does not have a separate `@mimeType` or `@codecs` value. The file brand is used with the video file brand to signal their presence. Only CTA-608 is defined for use here, but it is carried in a CTA-708 DTVCC wrapper, so is referred to “CTA-608/708”.

CTA 608/708 does not have a timing model but it is bound to video frames. To the extent the video is properly groomed for the Period, so will the CTA 608/708 data.

Open captions and open subtitles are addressed in DASH-IF IOP v5.0.0, Part 7, Video [[DASHIF-IOP5-PART7]].

[Table 1](#t_text_media_profiles) is a comprehensive list of the text media profiles that support CMAF packaging along with some important parameters. These codecs, along with any additional codecs added since this publication can be found in the online DASH-IF specification repository found here: [https://dashif.org/codecs/text](https://dashif.org/codecs/text).

<table id="t_text_media_profiles" class="data">
  <caption>CMAF Media Profile parameters</caption>
  <thead><tr><th>Media Profile<th>File Brand<th>`@mimeType`<th>@codecs<th>Reference
  <tbody>
    <tr><td>IMSC1 Text<td>`im1t`<td>`application/mp4`<td>`stpp.ttml.im1t`<td>ISO/IEC 23000-19 [[!MPEGCMAF]]
    <tr><td>IMSC1 Image<td>`im1i`<td>`application/mp4`<td>`stpp.ttml.im1i`<td>ISO/IEC 23000-19 [[!MPEGCMAF]]
    <tr><td>&nbsp;<td><td><td><td>
    <tr><td>&nbsp;<td><td><td><td>
    <tr><td>WebVTT<td>`cwvt`<td>`application/mp4`<td>`wvtt`<td>ISO/IEC 23000-19 [[!MPEGCMAF]]
    <tr><td>CTA 608/708<td>`ccea`<td>`n/a`<td>`n/a`<td>ISO/IEC 23000-19 [[!MPEGCMAF]]
</table>

Additional non-CMAF text (“subtitle”) profiles can be found in DASH-IF IOP v4.3 [[DASHIF-IOP43]].

# Adaptation Set requirements and recommendations # {#adaptation-set-requirements}

## Content requirements ## {#content-requirements}

### Text tracks ### {#text-tracks}

In addition to the general provisions defined in IOP V5 part 2 [[!DASHIF-IOP5-PART2]], additionally Adaptation Sets <span class=modal-keyword>shall</span> comply with the provisions of [Table 2](#t_text_adaptationset_attr_elem).

<table id="t_text_adaptationset_attr_elem" class="data">
  <caption>Text track Adaptation Set attributes and elements</caption>
  <thead><tr><th>DASH Attribute or Element<th>Use for media type<th>Detailed Usage in DASH-IF IOPs
  <tbody>
    <tr>
      <td>`@mimeType`
      <td>M
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.7.2 Table 13. This <span class=modal-keyword>shall</span> be set to one of the `@mimeTypes` values defined in [Table 1](#t_text_media_profiles).
    <tr>
      <td>`@codecs`
      <td>M
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.7.2 Table 13.<br>
        If `@mimeType` is set to `"application/mp4"`, then this element <span class=modal-keyword>shall</span> be present and set to one of the `@codecs` values defined in [Table 1](#t_text_media_profiles). For CTA 608/708, this attribute is not applicable since it is signalled in a video Adaptation Set and an appropriate video value is used.
    <tr>
      <td>`@lang`
      <td>M
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.3.2 Table 5.<br>
        The `@lang` attribute <span class=modal-keyword>shall</span> be present, and <span class=modal-keyword>shall</span> be set according to DASH , clause 8.12.4.3, AdaptationSet Constraints, using the same settings when `@contentType` is `audio`. Language is used as the primary selection based on a user preference setting. .
    <tr>
      <td><code><b>Accessibility</b></code>
      <td>0 … N
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.3.2 Table 5.<br>
        If the text track is closed captions, then this element <span class=modal-keyword>shall</span> be present with the DASH role scheme as defined in ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], 5.8.5.5, with `@schemIdUri` set to: `"urn:mpeg:dash:role:2011"`; and the `@value` <span class=modal-keyword>shall</span> be set to `caption`.
    <tr>
      <td><code><b>Role</b></code>
      <td>0 … N
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.3.2 Table 5.<br>
        Role elements <span class=modal-keyword>may</span> be present depending on the nature of the text. In all cases Role <span class=modal-keyword>shall</span> be used as defined in ISO/IEC 23009-1, 5.8.5.5, with `@schemIdUri` set to: `"urn:mpeg:dash:role:2011"`. The cases are as follows:
        <ol>
          <li>If the text track contains subtitles then an instance of this element <span class=modal-keyword>should</span> be present with `@value` set to `"subtitle"`. Else if the text track contains closed captions, then an instance of Role <span class=modal-keyword>shall</span> be present with `@value` set to `"caption"`. If neither of these values is present, then then default is `"subtitle"`.</li>
          <li>If the text track contains text tailored to the needs of beginning readers, then an instance of Role <span class=modal-keyword>shall</span> be present with `@value` set to `"easyreader"`.</li>
        </ol>
</table>

Text Adaptation Sets containing alternative content <span class=modal-keyword>shall</span> differ by at least by one of the following annotation labels:

* `@codecs`: specifies the codecs present within the Representation.
* `@lang`: specifies the language of the subtitle with a non-null language code
* <code><b>Accessibility</b></code> descriptor with DASH role scheme as defined in ISO/IEC 23009-1, 5.8.5.5, `urn:mpeg:dash:role:2011`, with value set to `"caption"`.
* One or more <code><b>Role</b></code> descriptors with DASH role scheme as defined in ISO/IEC 23009-1, 5.8.5.5, `urn:mpeg:dash:role:2011`.

### Video tracks ### {#video-tracks}

#### General #### {#video-tracks-general}

In addition to text tracks, CTA 608/708 captions can be carried in video tracks. This can be done either by open subtitles or open captions where the text is coded into the video pixels, or by carrying them in the video SEI according to SCTE 128-1 [[SCTE128-1]]. This section addresses closed captions in the video SEI.

<table id="t_video_adaptationset_attr_elem" class="data">
  <caption>Video track Adaptation Set attributes and elements</caption>
  <thead><tr><th>DASH Attribute or Element<th>Use for media type<th>Detailed Usage in DASH-IF IOPs
  <tbody>
    <tr>
      <td><code><b>Accessibility</b></code>
      <td>0 … N
      <td>See ISO/IEC 23009-1 [[!DASHIF-IOP5-PART2]], clause 5.3.7.2 Table 13.<br>
        If the video Adaptation Set contains CTA 608/708 closed captions, then this element <span class=modal-keyword>shall</span> be present and used as defined in ISO/IEC 23009-1 [[!MPEGDASH]] 5.8.5.5 and see section [[#codecs-cea608]].<br>
        For other uses of <code><b>Accessibility</b></code> with a video track, including open captions and open subtitles, see IOP v5.0.0, Part 7, Video [[DASHIF-IOP5-PART7]].
</table>

Since this is a video Adaptation Set, the @mimeType and @codecs are set per the video codec.

#### CTA 608/708 #### {#codecs-cea608}

When the video track contains CTA 608/708 then the video Adaptation Set <b>Accessibility</b>`@value` <span class=modal-keyword>shall</span> be present and <span class=modal-keyword>shall</span> be as described in SCTE 214-1 [[!SCTE214-1]], section 7.2.3, “Signalling CEA-608 caption service metadata”. The forms where `@value` is present and contains both the caption channel and language <span class=modal-keyword>should</span> be used, e.g.:

<xmp highlight="xml">
<Accessibility schemeIdUri="urn:scte:dash:cc:cea-608:2015" value="CC1=eng;CC3=spa"/>
</xmp>

When there is only a single caption channel present, then just the language form <span class=modal-keyword>may</span> be used, e.g.:

<xmp highlight="xml">
<Accessibility schemeIdUri="urn:scte:dash:cc:cea-608:2015" value="eng"/>
</xmp>

When more than one caption channel is present, the language-only form <span class=modal-keyword>should not</span> be used.

### Chunks and gaps ### {#chunks-and-gaps}

Text is low bitrate, but has different characteristics compared to audio. In particular, for IMSC1 there is typically only one sample (document) in each segment. Text <span class=modal-keyword>should not</span> be chunked but delivered as separate segments (documents). Even a short segment duration, encoders still <span class=modal-keyword>shall</span> conform to the IMSC1 Hypothetical Render Model (HRM) in IMSC1 [[IMSC1]], and applied inter-segment.

When a text track contains a period of no content, continuous segments <span class=modal-keyword>shall</span> still be present and <span class=modal-keyword>shall</span> contain the “empty” document as defined in 14496-30 [[!ISO14496-30]].

## Client recommendations ## {#client-recommendations}

It is expected that DASH clients conforming to this IOP recognize the descriptors, elements, and attributes and their values as documented in [Table 2](#t_text_adaptationset_attr_elem) and [Table 3](#t_video_adaptationset_attr_elem).

If caption or subtitle text rendering is enabled, based on the text Adaptation Sets the client selects one from the signalling in clause [[#content-requirements]] as follows:

<ol>
  <li>Any text Adaptation Set for which an Essential Descriptor is present for which the scheme or value is not understood by the DASH client, is excluded from the selection.</li>
  <li>Any text Adaptation Set for which the client does not have a decoder (e.g. CTA 608/708, IMSC1, WebVTT), is excluded from the selection.</li>
  <li>If text language preference settings are provided to the client by the system:
    <ol type="a">
      <li>any Adaptation Set from the selection where `@lang` is absent, null or set to “und” is excluded from the selection; and</li>
      <li>any Adaptation Set from the selection that is not in the preferred text language, is excluded from the selection.</li>
    </ol>
  </li>
  <li>Any text Adaptation Set with one or more <code><b>Role</b>@schemeIdUri="urn:mpeg:dash:role:2011"</code> where none of the `@value` are described in the present document, is excluded from the selection.</li>
  <li>If multiple text Adaptation Sets remain, then the ones with the highest value of `@selectionPriority` is chosen.</li>
  <li>If multiple text Adaptation Sets remain, then the DASH client makes a choice for itself, possibly on a random basis.</li>
</ol>

NOTE: Text in video tracks does not affect video track selection.

<h2 class="no-num" id="change-history">Annex A (informative): Change History</h2>

<table class="data">
  <caption>Part 9 Text - Change History</caption>
  <thead><tr><th>Date<th>Version<th>Information about changes
  <tbody>
    <tr>
      <td>2022-01-04
      <td>5.0.0
      <td>Version published as part 9 v5.0.0.
</table>
