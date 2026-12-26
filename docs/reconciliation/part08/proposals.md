# Part 8: text of the earlier draft that is not in the published version

The draft 0.3 came from the DASH-IF-IOP branch `v5-old-draft` (`80-Codecs.inc.md`, `27-AdaptationSets.inc.md`). The clause on the codec registry was added on 2026-07-28 from https://dashif.org/codecs/introduction/ and https://github.com/Dash-Industry-Forum/Codecs. The draft named no other source for its notes on DVB-DASH.

The text is copied word for word, with its markup. It is not part of the specification. The Working Group can propose any of it again. "Table 4-3" and similar numbers are the numbers of the published PDF.

Several items contradict the published version. In these cases the published version applies; the reason is given before the text.

## P01 Scope

The published scope lists the formats by name and does not mention the codec registry.

~~~text
This document specifies DASH-IF IOP v5 Part 8: <b>Audio</b>. It defines audio
interoperability points, coding profiles, ISO BMFF packaging, MPD parameters,
and audio-specific constraints for DASH-IF compliant services and clients.

The primary normative reference for supported audio codecs is the
<b>DASH-IF Codec Registry</b> at [https://dashif.org/codecs/](https://dashif.org/codecs/).
This part defines the general requirements for audio adaptation sets and provides
normative baseline requirements for the most widely deployed audio codecs. For
the complete and up-to-date list of registered codecs, services and clients
<span class=modal-keyword>shall</span> consult the DASH-IF Codec Registry.

Services <span class=modal-keyword>shall</span> use only media codecs that are registered in the DASH-IF Codec
Registry or explicitly defined in this part. Clients <span class=modal-keyword>may</span> support any set of
codecs registered in the DASH-IF Codec Registry and <span class=modal-keyword>shall not</span> attempt to play
back Representations for which they do not have codec support.

Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" profile) defines its own
mandatory and optional audio codec set (HE-AACv2, AC-4, MPEG-H 3D Audio,
DTS-UHD, and AVS3-P3) and NGA preselection signalling requirements that are
narrower than the DASH-IF Codec Registry. Alignment notes with DVB-DASH are
provided in the relevant clauses below.
~~~

## P02 References

The published lists of references are complete in the specification. The draft had these references that the published version does not have, or has in another form (IOP Part 12, Codec Registry, Identifier Registry).

~~~text
The following referenced documents are necessary for the application of this
part:

- ISO/IEC 23009-1 [[!MPEGDASH]].
- ISO/IEC 23000-19 [[!MPEGCMAF]].
- ISO/IEC 14496-3, *Coding of audio-visual objects — Part 3: Audio* (MPEG-4 AAC family).
- ISO/IEC 23003-1, *MPEG Surround*.
- ISO/IEC 23008-3, *MPEG-H 3D Audio*.
- DASH-IF IOP v5 Part 2, *Core Principles and CMAF Mapping*.
- DASH-IF IOP v5 Part 12, *Conformance and Reference Tools*.
- DASH-IF Codec Registry, *https://dashif.org/codecs/introduction/* [[DASHIF-CODECS]].
- DASH-IF Identifier Registry, *https://dashif.org/identifiers/audio_source_metadata/* [[DASHIF-IDENTIFIERS]].
~~~

## P03 Terms and definitions

The published version defines "Audio Component" and "Preselection" only.

~~~text
Terms and definitions are inherited from ISO/IEC 23009-1, ISO/IEC 23000-19, and
Part 2 unless defined in this part.

: <dfn export>audio adaptation set</dfn>
:: An Adaptation Set that contains sound information to be rendered to the user,
    identified by `@mimeType="audio/mp4"`.

: <dfn export>DASH-IF Codec Registry</dfn>
:: The DASH-IF maintained registry of video and audio codecs supported for use
    in DASH-IF compliant services, available at
    [https://dashif.org/codecs/](https://dashif.org/codecs/).
~~~

## P04 DASH-IF Codec Registry

The published version has no such clause. It names the page https://dashif.org/codecs/audio/ in clause 4.1, without a requirement to use it.

~~~text
# DASH-IF Codec Registry # {#codec-registry}

## Overview ## {#codec-registry-overview}

DASH-IF maintains a <b>Codec Registry</b> that serves as the authoritative and
continuously updated reference for codecs supported in DASH-IF compliant
services. The registry is available at:

- <b>Web interface:</b> [https://dashif.org/codecs/introduction/](https://dashif.org/codecs/introduction/)
- <b>Source data:</b> [https://github.com/Dash-Industry-Forum/Codecs](https://github.com/Dash-Industry-Forum/Codecs)

For audio codecs, the registry provides:

- A structured list of supported audio codecs with their DASH MPD `@codecs`
    strings, CMAF profiles, and interoperability notes.
- Codec-specific requirements for `@mimeType`, `@codecs`, <b>AudioChannelConfiguration</b>,
    and SAP type.
- Guidance on codec selection for different service scenarios (stereo, multichannel,
    immersive audio, speech, etc.).
- A machine-readable dataset that can be integrated into validator tools and
    reference implementations.

Note: The DASH-IF Identifier Registry at
[https://dashif.org/identifiers/audio_source_metadata/](https://dashif.org/identifiers/audio_source_metadata/)
provides the `@schemeIdUri` values for <b>AudioChannelConfiguration</b> elements.
This is a separate registry from the Codec Registry.

## Using the Codec Registry ## {#codec-registry-usage}

Services <span class=modal-keyword>shall</span> use `@codecs` strings that are registered in the DASH-IF Codec
Registry for the codec and profile being used. The registry defines the
canonical `@codecs` string format for each supported audio codec.

Clients <span class=modal-keyword>should</span> use the DASH-IF Codec Registry to determine which audio codecs
they are expected to support for a given service scenario. The registry indicates
which codecs are mandatory, recommended, or optional for different client
categories.

Note: The DASH-IF Codec Registry is a living document that is updated as new
codecs are registered and existing codec requirements are refined. Services and
clients <span class=modal-keyword>should</span> consult the current version of the registry rather than relying
solely on the static codec tables in this part.
~~~

## P05 Audio Adaptation Set constraints

Contradicts Table 4-3 of the published version: there `@lang` is "M, O" (optional for Adaptation Sets referenced by Preselections), `@audioSamplingRate` is "O", `AudioChannelConfiguration` is "0..N", and the scheme is from ISO/IEC 23091-3, not ISO/IEC 23001-8. `Role` is "M" in the published version and is not mentioned in the draft.

~~~text
<code><b>AdaptationSet</b>@lang</code> <span class=modal-keyword>shall</span> be present on every audio adaptation set.

`@audioSamplingRate` <span class=modal-keyword>shall</span> be present either on the adaptation set or
Representation level (but not both).

The <b>AudioChannelConfiguration</b> element <span class=modal-keyword>shall</span> be present either on the
adaptation set or Representation level (but not both). The scheme and value
<span class=modal-keyword>shall</span> conform to `ChannelConfiguration` as defined in ISO/IEC 23001-8.
~~~

## P06 Audio codecs, general

Not in the published version.

~~~text
The following clauses define normative baseline requirements for the audio codecs
supported in DASH-IF compliant services. For the complete and up-to-date list of
registered audio codecs, consult the [[DASHIF-CODECS|DASH-IF Codec Registry]].
~~~

## P07 HE-AACv2 (stereo)

Published clause 5.1. The text on SBR and PS is in both versions and is not repeated here. The published version gives the `@codecs` values in Table 4-1. It recommends ("should") segments that start with SAP type 1 where the draft has "shall".

~~~text
The codec for basic stereo audio support is MPEG-4 High Efficiency AAC v2
Profile, level 2.

Note: HE-AACv2 is also standardized as Enhanced aacPlus in 3GPP TS 26.401.

An HE-AACv2 Profile decoder can also decode any content that conforms to MPEG-4
AAC Profile or MPEG-4 HE-AAC Profile. Therefore, services are free to use any
AAC version. Typical clients are expected to play AAC-LC, HE-AAC and HE-AACv2
encoded content.
~~~

~~~text
SAP type <span class=modal-keyword>shall</span> be 1. The `@codecs` string <span class=modal-keyword>shall</span> have a value from the below
table.

<table class="data">
  <caption>Permitted HE-AACv2 `@codecs` values.</caption>
  <thead><tr><th>Profile<th>`@codecs`
  <tbody>
    <tr><td>MPEG-4 AAC Profile<td>`mp4a.40.2`
    <tr><td>MPEG-4 HE-AAC Profile<td>`mp4a.40.5`
    <tr><td>MPEG-4 HE-AAC v2 Profile<td>`mp4a.40.29`
</table>

Note: DVB-DASH [[DVBDASH]] mandates HE-AACv2 support as a baseline audio codec,
consistent with the requirements in this clause. DVB-DASH additionally
constrains permitted sampling rates and channel configurations for its base
audio profile; services should consult ETSI TS 103 285 clause 6 for the
complete set of DVB-DASH audio constraints.
~~~

## P08 HE-AACv2 (multichannel)

Published clause 5.2. The requirement on decoders ("shall support decoding of loudness ...") and the sentence on levels 4 and 6 are in both versions.

~~~text
This clause extends HE-AACv2 requirements with multichannel scenarios. All
constraints defined for the stereo scenario also apply here.
~~~

~~~text
Decoders implementing MPEG-4 HE-AACv2
multichannel profiles are fully compatible with content encoded in conformance to
the HE-AACv2 stereo requirements defined above.
~~~

## P09 Enhanced AC-3

Contradicts published clause 5.3.2, which allows two schemes ("may use any of the following").

~~~text
The `@codecs` parameter <span class=modal-keyword>shall</span> be `ec-3`. SAP type <span class=modal-keyword>shall</span> be `1`.

The <b>AudioChannelConfiguration</b> element <span class=modal-keyword>shall</span> use
`@schemeIdUri="tag:dolby.com,2014:dash:audio_channel_configuration:2011"` with
`@value` as defined in the [[DASHIF-IDENTIFIERS|DASH-IF Identifier Registry]].
~~~

## P10 Dolby TrueHD

The published version lists TrueHD only in Table 4-2 (additional audio profiles) and refers to the DASH-IF Audio Amendment.

~~~text
The `@codecs` parameter <span class=modal-keyword>shall</span> be `mlpa`. SAP type <span class=modal-keyword>shall</span> be `1`.
~~~

## P11 AC-4

Contradicts published clause 5.3.5: there the value of `@codecs` has four parts (`ac-4.02.01.03`), and the schemes are `urn:mpeg:mpegB:cicp:ChannelConfiguration` (preferred) and `tag:dolby.com,2015:dash:audio_channel_configuration:2015`.

~~~text
The `@codecs` parameter <span class=modal-keyword>shall</span> be `ac-4`. SAP type <span class=modal-keyword>shall</span> be `1`.

The <b>AudioChannelConfiguration</b> element <span class=modal-keyword>shall</span> use
`@schemeIdUri="tag:dolby.com,2014:dash:audio_channel_configuration:2011"` with
`@value` as defined in the [[DASHIF-IDENTIFIERS|DASH-IF Identifier Registry]].
~~~

## P12 DTS-HD

Published clause 5.4 does not state a SAP type and also covers DTS-UHD. DTS-HD Lossless is only in Table 4-2 (additional audio profiles).

~~~text
DTS-HD comprises a number of profiles optimized for specific applications. For
all DTS formats, SAP is always 1.

<table class="data">
  <caption>DTS `@codecs` values.</caption>
  <thead><tr><th>Codec<th>`@codecs`
  <tbody>
    <tr><td>DTS Digital Surround<td>`dtsc`
    <tr><td>DTS-HD High Resolution and DTS-HD Master Audio<td>`dtsh`
    <tr><td>DTS Express<td>`dtse`
    <tr><td>DTS-HD Lossless (no core)<td>`dtsl`
</table>
~~~

## P13 MPEG Surround

The published version lists MPEG Surround only in Table 4-2 (additional audio profiles) and refers to the DASH-IF Audio Amendment.

~~~text
MPEG Surround is a scheme for coding multichannel signals based on a down-mixed
signal of the original multichannel signal, and associated spatial parameters.
The down-mix <span class=modal-keyword>shall</span> be coded with MPEG-4 High Efficiency AAC v2.

MPEG Surround used in DASH <span class=modal-keyword>shall</span> comply with level 4 of the Baseline MPEG
Surround profile. SAP type <span class=modal-keyword>shall</span> be `1`. `@codecs` <span class=modal-keyword>shall</span> be `mp4a.40.30`.
~~~

## P14 MPEG-H 3D Audio

Published clause 5.5 also allows the Baseline (BL) profile and requires encapsulation of MHAS packets (`mhm1`, `mhm2`). The draft describes raw audio frames. The `mha1` and `mha2` values are only in Table 4-2 of the published version.

~~~text
MPEG-H 3D Audio encoded content <span class=modal-keyword>shall</span> comply with Level 1, 2 or 3 of the
MPEG-H Low Complexity (LC) Profile.

In addition to ISO/IEC 23008-3, the following constraints <span class=modal-keyword>shall</span> apply to storage
of raw MPEG-H audio frames in DASH containers:

* One audio ISO BMFF sample <span class=modal-keyword>shall</span> consist of a single `mpegh3daFrame()` structure.
* The parameters carried in the `MHADecoderConfigurationRecord()` <span class=modal-keyword>shall</span> be
    consistent with the configuration of the audio bitstream. In particular,
    `mpegh3daProfileLevelIndication` <span class=modal-keyword>shall</span> be set to `0x0B`, `0x0C`, or `0x0D`
    for MPEG-H Audio LC Profile Level 1, Level 2, or Level 3, respectively.
* The `referenceChannelLayout` field carried in the
    `MHADecoderConfigurationRecord()` <span class=modal-keyword>shall</span> be equivalent to what is signaled by
    `ChannelConfiguration` according to ISO/IEC 23001-8.
* Each Media Segment <span class=modal-keyword>shall</span> start with a SAP of type 1 (e.g. a sync sample).

Note: DVB-DASH [[DVBDASH]] specifies MPEG-H 3D Audio and NGA (Next Generation
Audio) support using <b>Preselection</b> elements and DASH-IF-aligned
`@schemeIdUri` values for describing audio presets, consistent with the
`mhm1` codec strings in this clause. Services offering MPEG-H content for
DVB-DASH compatibility should verify Preselection signalling against ETSI TS
103 285 clause 6.

<table class="data">
  <caption>Permitted MPEG-H 3D Audio `@codecs` values.</caption>
  <thead><tr><th>Codec<th>`@codecs`
  <tbody>
    <tr><td>MPEG-H 3D audio LC profile level 1<td>`mhm1.0x0B`
    <tr><td>MPEG-H 3D audio LC profile level 2<td>`mhm1.0x0C`
    <tr><td>MPEG-H 3D audio LC profile level 3<td>`mhm1.0x0D`
</table>
~~~

## P15 MPEG-D USAC

Published clause 5.6 names the CMAF media profile 'cxha' and does not have these sentences.

~~~text
Usage of USAC in DASH presentations <span class=modal-keyword>shall</span> conform to the `xHE-AAC` media
profile, providing support up to 5.1 multichannel coding.

SAP type <span class=modal-keyword>shall</span> be `1`. `@codecs` <span class=modal-keyword>shall</span> be `mp4a.40.42`.

Note: DVB-DASH [[DVBDASH]] does not currently mandate USAC/xHE-AAC support;
services relying on this codec for DVB-DASH compatibility should provide an
alternative codec (e.g. HE-AACv2 or AC-4) as a fallback Adaptation Set.
~~~

## P16 Open issues and work items

Work list of the draft, not specification text.

~~~text
<table class="data">
  <caption>Part 8 open issues and topics to progress.</caption>
  <thead><tr><th>Topic<th>Status<th>Next action
  <tbody>
    <tr><td>Codec Registry integration<td>Open<td>Embed or link the DASH-IF Codec Registry audio table from https://github.com/Dash-Industry-Forum/Codecs into this part, either via a build-time include or a live reference.
    <tr><td>Codec string verification<td>Open<td>Re-verify `@codecs` values and normative references against current codec registration authorities and the DASH-IF Identifier Registry before this part is finalized.
    <tr><td>Cross-part alignment<td>Open<td>Align terminology and references with Parts 1, 2, and 12.
    <tr><td>Conformance mapping<td>Open<td>Add Part 12 conformance mapping for Part 8 (codec signalling, adaptation set constraints, AudioChannelConfiguration).
    <tr><td>Validator-start tool<td>Open<td>Create `tools/validation/validate_part8_audio_mpd.py` covering codec signalling, adaptation set constraints, and Codec Registry compliance.
</table>
~~~

## P17 Change history of the draft

The specification now has the published change history.

~~~text
<table class="data">
  <caption>Part 8 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 8.
    <tr><td>0.2<td>Migration<td>Migrated audio codec and audio adaptation set constraints from DASH-IF-IOP v5-old-draft.
    <tr><td>0.3<td>Restructure<td>Added DASH-IF Codec Registry section (dashif.org/codecs, GitHub Codecs repo). Updated scope to reference registry as authoritative source. Added DASHIF-IDENTIFIERS reference for AudioChannelConfiguration. Updated open issues.
</table>
~~~
