# Part 8: errors in the published version 5.1.0

The errors are kept in the specification text as published. They are listed here for the Working Group. Page, clause and table numbers are those of the PDF. "Probably" marks our reading; it is not checked against the referenced standard.

## Wrong or missing references

| No. | Place | Published text | Problem |
|---|---|---|---|
| D01 | Table 5-1, p. 13 | "ISO/IEC 14496-14 [12]" | [12] is ISO/IEC TR 23009-3. ISO/IEC 14496-14 is [14], as in Table 5-2. |
| D02 | 5.2.2, p. 14 | "RFC6381 [11]" | [11] is ISO/IEC 23003-1 (MPEG Surround). RFC 6381 is [10]. |
| D03 | 5.5.1, p. 19 | "Annex P1 of ISO/IEC 23008-3 [7]" | [7] is ETSI TS 103 491 (DTS-UHD). ISO/IEC 23008-3 is [8]. |
| D04 | Table 5-8, `@audioSamplingRate`, p. 20 | "ISO/IEC 23003-3 [8]" | [8] is ISO/IEC 23008-3. ISO/IEC 23003-3 is not in the list of references. |
| D05 | Table 5-10, p. 24 | MPEG-D USAC, codec defined in "ISO/IEC 23008-3 [8]" | This is the MPEG-H 3D Audio standard. Probably ISO/IEC 23003-3, which is not in the list of references. |
| D06 | 5.1.1, p. 13 | "MPEG-4 High Efficiency AAC v2 Profile, level 2 [17]" | [17] is DASH-IF IOP v4.3. The profile is defined in ISO/IEC 14496-3 [13]. |
| D07 | Introduction, p. 6 | "(ISO/IEC 2300-19 [16]." | Must be ISO/IEC 23000-19. The closing bracket is missing. |
| D08 | 2.1 | [11] ISO/IEC 23003-1 | Cited only by mistake (D02). MPEG Surround in Table 4-2 has no reference to it. |
| D09 | 5.3.2, first item, p. 15 | "ETSI TS 103 190-2 which" | The reference number [5] is missing. |
| D10 | Table 5-8, `@codecs`, p. 19 | "See Table 5-9 for more details" | Table 5-9 has no `@codecs` values. They are in Table 4-1. |

## Contradictions and unclear requirements

| No. | Place | Problem |
|---|---|---|
| D11 | Table 4-1 and 5.6.2 | Table 4-1 gives the compatibility brand `casu` for xHE-AAC; clause 5.6.2 requires the CMAF media profile `'cxha'` and recommends `'cxha'` in the profiles parameter. The text does not explain the relation. |
| D12 | Table 4-1, 5.3.3 and Scope | The scope lists Enhanced AC-3 with Joint Object Coding, and 5.3.3 recommends the brand `'ceao'`. Table 4-1 is called "a comprehensive list" but does not have this profile or brand. |
| D13 | Tables 4-3 and 4-4 | The codes M, O and 0..N are not explained. "M, O" for `@lang` is only partly explained by the text in the same row. |
| D14 | Table 4-3, `@codecs` | The row requires a value from Table 4-1. By this rule the formats of Table 4-2 cannot be used, but 4.1 says they "may still be viable for CMAF adaptation sets". |
| D15 | Table 4-3, `@codecs` | "If `@mimeType` is set to "audio/mp4"" is a condition, but the row above allows no other value. `@codecs` is called an element; it is an attribute. |
| D16 | Table 4-4 | The rows `EssentialProperty` (M) and `SupplementalProperty` (O) describe the `AdaptationSet`, not the Preselection. It is not clear where the "M" applies. |
| D17 | 5.2.2, second item | "the ChannelConfiguration element in the MPD". The MPD element is `AudioChannelConfiguration`. |
| D18 | 5.1.2 and 5.2.2, first item | The same condition (segments start with SAP type 1) is "should" for stereo and "shall" for multichannel. |
| D19 | 5.1.1 and 5.2.2 | Explicit backward compatible signalling is "should" for all HE-AAC and HE-AACv2 bitstreams in 5.1.1, and "shall" for "all HE-AAC bitstreams" in 5.2.2. |
| D20 | 5.2.2, note | The note names HE-AAC and HE-AACv2, but gives only the line for mp4a.40.5. The form differs from the note in 5.1.2 (AOT numbers instead of codec strings). |
| D21 | 4.1 | [18] is called "Audio Amendment" and "DASH-IF Audio Addendum". |
| D22 | 5.2.1 | "DASH-AVC/264 baseline interoperability point" is a term of older IOP versions and is not defined here. |
| D23 | 3.2 | The clause "Symbols" is empty after "the following symbols apply:". |

## Names that are not used consistently

| No. | Place | Published text |
|---|---|---|
| D24 | Tables 4-1 and 4-2 | Column title "@codec"; the attribute is `@codecs`. |
| D25 | Table 5-4 | `mdcompat` and `md_compat`; "AC_4 audio" and "AC-4". |
| D26 | Table 5-4 | "AdaptationsSets" |
| D27 | Table 5-7 | "preselection@tag" with a small p; "one of the following schema". |
| D28 | Table 5-8 | `mae_groupDefinition()` and `mae_GroupDefinition()`; `mae_audioSceneInfo()` and `AudioSceneInformation()`. |
| D29 | 5.6.2 | `@mimetype`; elsewhere `@mimeType`. |
| D30 | 5.5.4 | "MPEG H Audio Scene"; elsewhere "MPEG-H". |
| D31 | 3.3 | HEVC, PCM and URL are explained but not used in the document. NGA, DRC, IPF and BL/LC are used but not listed. |

## Typing errors

| No. | Place | Published text |
|---|---|---|
| D32 | Disclaimer, p. 6 | "extent pe mitted" |
| D33 | 4.2 | "on the usage if the listed Elements" (of) |
| D34 | 5.1.3.2 | "component type.in section" |
| D35 | 5.3.4.2 | Two dashes before "b_language_indicator" |
| D36 | 5.3.4.3 | Title "ISO Based Media File Format"; the text has "ISO Base Media File Format". |
| D37 | 5.4.3.1 | Title "Sink frames"; "Playback can on start on a sync frame" (only) |
| D38 | Table 5-8 | "as defined in in ISO/IEC 23008-3" |
| D39 | 5.5.4 | "starts with a Stream Access Points (SAP)" |
| D40 | 5.6.2 | "The profiles mime sub- parameter" |
| D41 | 6, item 4 | "the ones with the highest value ... is chosen" |

## Other observations

* The change history lists only the client recommendations for 5.1.0. Version 5.1.0 also changed the reference for AAC in Table 4-1 from "Annex A.3" to "clause 10.3" and added reference [19].
* The title in the file properties of the PDF is "DASH-IF IOP-8 V5.0.1 (2023-11)".
