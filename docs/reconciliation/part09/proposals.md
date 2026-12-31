# Part 9: text that is not in the published version

This text was in the draft at commit 637da81 but is not in version 5.0.0. It is copied word for word, with its markup. It is not part of the specification. The Working Group decides whether any of it becomes a change proposal.

Sentences that only said the same as the published text in other words are not listed. They were replaced by the published sentences.

## P9-1 Note on DVB-DASH in the Scope

Place in the draft: Scope. Source: No source named beyond ETSI TS 103 285.

~~~~text
Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" profile) defines its own
subtitle constraints based on EBU-TT-D, a profile of TTML distinct from the
IMSC1 profile used in this part. Alignment notes with DVB-DASH are provided in
the relevant clauses below.
~~~~

## P9-2 Definition of "text adaptation set"

Place in the draft: 5.1 General. Source: No source named.

~~~~text
Terms and definitions are inherited from ISO/IEC 23009-1, ISO/IEC 23000-19, and
Part 2 unless defined in this part.

A <dfn export>text adaptation set</dfn> is an Adaptation Set that contains visual
overlay information to be rendered as auxiliary or accessibility information.
Such an Adaptation Set is identified by one of:

* `@mimeType="application/mp4"` and a `@codecs` parameter of a text coding technology defined in this part.
* `@mimeType="application/ttml+xml"` with no `@codecs` parameter.
~~~~

**Contradicts v5.0.0:** the published version has no `application/ttml+xml`. Table 1 lists only `application/mp4`.

## P9-3 Note on EBU-TT-D and IMSC1

Place in the draft: CMAF Media Profiles. Source: No source named beyond ETSI TS 103 285 and EBU Tech 3380. Contains a new "should".

~~~~text
Note: DVB-DASH [[DVBDASH]] mandates EBU-TT-D (a constrained TTML profile
defined in ETSI TS 103 285 clause 7, related to EBU Tech 3380) rather than
IMSC1 for closed subtitles, and requires the `@mimeType="application/ttml+xml"`
signalling without segmentation into CMAF media segments in some deployment
modes. Services that need to serve both DVB-DASH and IMSC1-only players should
provide separate Adaptation Sets using each profile, since a DVB-DASH client is
not guaranteed to support the IMSC1 profiles defined in this clause.
~~~~

## P9-4 Descriptors on text Adaptation Sets

Place in the draft: Adaptation Set requirements and recommendations. Source: No source named. New "should".

~~~~text
Text adaptation sets <span class=modal-keyword>should</span> be annotated using
descriptors defined by DASH, specifically <b>Role</b>, <b>Accessibility</b>,
<b>EssentialProperty</b>, and <b>SupplementalProperty</b> descriptors.
~~~~

## P9-5 Note on downloadable fonts

Place in the draft: Text tracks. Source: No source named beyond ETSI TS 103 285. Contains a new "should".

~~~~text
Note: DVB-DASH [[DVBDASH]] additionally requires downloadable-font signalling
for EBU-TT-D subtitle tracks using the DVB-DASH-specific
`urn:dvb:dash:fontdownload:2014` Supplemental/Essential Property descriptor,
which has no direct equivalent in the IMSC1/WebVTT-based signalling defined in
this part. Services offering EBU-TT-D subtitles with embedded fonts for
DVB-DASH compatibility should consult ETSI TS 103 285 clause 7 for the
complete font-download signalling requirements.
~~~~

## P9-6 Clause "CEA-608/708 Digital Television (DTV) Closed Captioning"

Place in the draft: clause 9 in the earlier draft. Source: The draft change history names "DASH-IF-IOP v5-old-draft".

~~~~text
# CEA-608/708 Digital Television (DTV) Closed Captioning # {#codecs-cea608}

This clause defines requirements for interoperable use of CEA-608/708 Digital
Television (DTV) Closed Captioning in DASH presentations.

Note: This clause is compatible with SCTE specification DVS 1208 and therefore
SCTE URNs are used for the descriptor `@schemeIdUri`.

CEA-608/708 captions <span class=modal-keyword>shall</span> be carried in SEI
messages embedded in Representations of a video Adaptation Set, with the
encapsulation as defined in SCTE 128-1, section 8.1.

Every Representation in the video Adaptation Set <span class=modal-keyword>shall</span>
have identical CEA-608/708 captions. Both CEA-608 and CEA-708
<span class=modal-keyword>may</span> be present simultaneously in the same video
Adaptation Set.

The presence of CEA-608/708 captions <span class=modal-keyword>shall</span> be
signaled by an <b>Accessibility</b> descriptor on the Adaptation Set level, with
`@schemeIdUri="urn:scte:dash:cc:cea-608:2015"` or
`@schemeIdUri="urn:scte:dash:cc:cea-708:2015"`, with an optional `@value`.

When present for CEA-608 captions, the `@value` of this descriptor
<span class=modal-keyword>shall</span> describe the caption streams and languages
in conformance to the ABNF below.

```
@value          = (channel *3 [";" channel]) / (language *3[";" language])
channel         = channel-number "=" language
channel-number  = CC1 | CC2 | CC3 | CC4
language        = 3ALPHA ; language code per ISO 639.2/B
```

Two variants of `@value` syntax for CEA-608 are described above: a variant with
plain language codes and a variant with caption channel numbers. Services
<span class=modal-keyword>should</span> use the variant with channel numbers.

When there is only a single caption channel present, the language-only form
<span class=modal-keyword>may</span> be used.

When more than one caption channel is present, the language-only form
<span class=modal-keyword>should not</span> be used.

Note: This part does not provide the `@value` syntax for CEA-708.

<div class="example">
Signaling of presence of CEA-608 closed caption service in English and Spanish:

<xmp highlight="xml">
<Accessibility schemeIdUri="urn:scte:dash:cc:cea-608:2015" value="CC1=eng;CC3=spa"/>
</xmp>

</div>
~~~~

**Contradicts v5.0.0, clause 5.1.2.2:** it makes `@value` optional; the published text says that `Accessibility@value` "shall be present". It adds the scheme `urn:scte:dash:cc:cea-708:2015`; the published text says "Only CTA-608 is defined for use here".

New compared with v5.0.0: the ABNF for `@value`, the rule that every Representation has identical captions, and the reference to SCTE 128-1, section 8.1.

## P9-7 Clause "Timed Text (IMSC1)"

Place in the draft: clause 10 in the earlier draft. Source: The draft change history names "DASH-IF-IOP v5-old-draft".

~~~~text
# Timed Text (IMSC1) # {#codecs-imsc1}

This clause defines requirements for using IMSC1 text in DASH presentations.

W3C TTML and its various profiles — W3C IMSC1 text and image profiles, SMPTE
Timed Text, and EBU Timed Text — provide a rich feature set for text tracks.
Beyond basic subtitles and closed captioning, graphics-based subtitles and closed
captioning are also supported by IMSC1.

Advisement: Many clients only implement a subset of IMSC1. The exact feature
sets used by clients and services may need careful alignment to ensure mutual
compatibility. Do not assume that all of IMSC1 is supported by typical clients.

Conversion of CEA-608 and CEA-708 into IMSC1 <span class=modal-keyword>shall</span>
be done according to SMPTE 2052-10 [[SMPTE2052-10]] and SMPTE 2052-11 [[SMPTE2052-11]], respectively.

One of the following storage formats <span class=modal-keyword>shall</span> be
used for IMSC1 Representations:

* ISO BMFF media segments.
* Stand-alone XML file, one file per Representation.

The ISO BMFF encapsulated form <span class=modal-keyword>should</span> be used,
as stand-alone XML file storage has significant limitations.

The signaling in the MPD <span class=modal-keyword>shall</span> conform to the
below table.

<table class="data">
  <caption>IMSC1 signaling parameters.</caption>
  <thead><tr><th>Codec<th>Storage<th>`@mimeType`<th>`@codecs`
  <tbody>
    <tr><td>IMSC1 Timed Text<td>Stand-alone XML file<td>`application/ttml+xml`<td rowspan="2">See W3C TTML Profile Registry
    <tr><td>IMSC1 Timed Text<td>ISO BMFF encapsulation<td>`application/mp4`
</table>
~~~~

**Contradicts v5.0.0:** it allows IMSC1 as a stand-alone XML file; the published version covers CMAF packaging only and excludes "sidecar" files in the Scope.

New compared with v5.0.0: conversion of CEA-608 and CEA-708 according to SMPTE 2052-10 and 2052-11.

## P9-8 Internal notes: introduction

Place in the draft: Introduction. Source: Internal work note.

~~~~text
Issue: This part is under reconciliation against the published DASH-IF IOP
v5.0.0 Part 9 FINAL document. See
`rag/reports/reconcile-part09-text.md` for the clause crosswalk and remaining
table/reference verification items.
~~~~

For information only. It can be dropped.

## P9-9 Internal notes: "Requirements and Recommendations", "Open Issues and Work Items"

Place in the draft: clauses 13 and 14 in the earlier draft. Source: Internal work notes.

~~~~text
# Requirements and Recommendations # {#requirements}

Issue: The above clauses reconcile the initial Part 9 Bikeshed source with the
published DASH-IF IOP v5.0.0 Part 9 FINAL structure. The CMAF media-profile,
text-track Adaptation Set, and video-track Adaptation Set table values have been
checked against the extracted published text. Remaining migration work is to
review generated HTML against the published DOCX/PDF for table formatting,
confirm final citation policy for local bibliography aliases, and link testable
requirements to Part 12 conformance mapping.
[GROUNDED_BY=rag/corpus/published/DASH-IF-IOPv5.0.0-Part9-FINAL.docx.extracted.txt]

# Open Issues and Work Items # {#open-issues}

<table class="data">
  <caption>Part 9 open issues and topics to progress.</caption>
  <thead><tr><th>Topic<th>Status<th>Next action
  <tbody>
    <tr><td>Published v5.0.0 reconciliation<td>Source-level check complete<td>Initial structure, core requirements, and extracted table values have been checked against `rag/reports/reconcile-part09-text.md`; generated HTML still needs visual review against the published DOCX/PDF.
    <tr><td>Reference mapping<td>In progress<td>Bibliographic aliases exist and SMPTE 2052 aliases are now cited. Confirm final citation policy for ISO/IEC 14496-30, SCTE 214-1, IMSC1/TTML, DASH-IF IOP v4.3, Part 7 Video, and SMPTE 2052 references.
    <tr><td>Cross-part alignment<td>Open<td>Align terminology and references with Parts 1, 2, 7, and 12.
    <tr><td>Conformance mapping<td>Open<td>Identify validator/test-asset/reference-player expectations and link them to Part 12.
</table>
~~~~

For information only. The topics "Cross-part alignment" and "Conformance mapping" are still open.

## P9-10 Change history of the draft

Place in the draft: Change History. Source: Rows 0.1 to 0.5 describe the earlier draft, not the published document.

~~~~text
    <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 9.
    <tr><td>0.2<td>Migration<td>Migrated CEA-608/708 and IMSC1 text codec clauses from DASH-IF-IOP v5-old-draft.
    <tr><td>0.3<td>Reconciliation<td>Added published DASH-IF IOP v5.0.0 Part 9 FINAL structure, CMAF media-profile table, adaptation-set requirements, chunks/gaps, and client recommendations.
    <tr><td>0.4<td>Reconciliation<td>Verified initial source against extracted published Part 9 text and connected SMPTE 2052 references used by the IMSC1 conversion requirement.
    <tr><td>0.5<td>Reconciliation<td>Completed source-level verification of extracted published table values for CMAF media profiles and text/video Adaptation Set signalling.
~~~~

For information only.

## Bibliography entries used only by this text

~~~~text
"SMPTE2052-10": "Conversion from CEA-608 Data to SMPTE-TT", SMPTE
"SMPTE2052-11": "Conversion from CEA-708 Caption Data to SMPTE-TT", SMPTE
"DVBDASH": "ETSI TS 103 285: MPEG-DASH Profile for Transport of ISO BMFF Based DVB Services over IP Based Networks", ETSI/DVB, 2024, https://www.etsi.org/standards-search
~~~~

The draft also listed, without a citation: "DASH-IF IOP v5 Part 12, *Conformance and Reference Tools*."
