<!--
  Part 1: Overview, Architecture and Interfaces.
  Bikeshed edition of DASH-IF IOP-1 v5.0.0, published 2022-06-23:
  https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part1-v5.0.0.pdf
  The words, the clause order and the clause numbers are those of the published document.
  Candidate 5.0.1-draft.1 (unchanged in draft.2 and draft.3) corrects the editorial errata listed in
  docs/editor-candidate/c10/errata-part01-changes.md; the other known errors of the
  published text are kept, see docs/reconciliation/part01/defects.md.
  Clause numbers are generated. They match the published numbers in the build with the
  template, where the shared IPR clause has no number.
-->

<h2 class="no-num" id="exec_summary">Executive summary</h2>

This part of DASH-IF Guidelines provides an overview of DASH services, the architecture and introduces interfaces. It also provides an overview of basic functions and introduces the remaining parts of DASH-IF Guidelines.

<h2 class="no-num" id="intro">Introduction</h2>

The present document is Part 1 of a multipart set of documents, collectively called “DASH-IF Interoperability Points, V5.0” (IOP V5). Version 5 of the DASH-IF IOP is defined for usage with the MPEG DASH specification (ISO/IEC 23009-1 [[!MPEGDASH]]) and further constrained to deliver media formatted according to the MPEG CMAF Specification (ISO/IEC 23000-19 [[!MPEGCMAF]]).

The goal of the DASH-IF IOP specifications is facilitating a common interoperability of media and media services at key points of the delivery chain from the server to the client.

The following is a list of the parts of IOP V5 at the time of publication of the present document:

1. Overview, architecture and interfaces (this document)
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

The present document provides an overview of the different features in DASH-IF Interoperability Guidelines. In particular, this document provides a reference architecture together with relevant interfaces and functional blocks.

Any identified bugs or missing features <span class=modal-keyword>may</span> be submitted through the DASH-IF issue tracker at [https://github.com/Dash-Industry-Forum/DASH-IF-IOP/issues](https://github.com/Dash-Industry-Forum/DASH-IF-IOP/issues).

# References # {#references_local}

## Normative references ## {#normative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are necessary for the application of the present document.

1. ISO/IEC 23009-1:2022 “Information technology -- Dynamic adaptive streaming over HTTP (DASH) – Part 1: Media presentation description and segment formats” [[!MPEGDASH]]
2. ISO/IEC 14496-12:2021 “Information technology -- Coding of audio-visual objects -- Part 12: ISO base media file format” [[!ISOBMFF]]
3. ISO/IEC 23000-19:2022 “Information technology -- Multimedia application format (MPEG-A) — Part 19: Common media application format (CMAF) for segmented media” [[!MPEGCMAF]]
4. DASH-IF IOP v5, Part 12 “DASH-IF IOP: Conformance and Test Tools” [[!DASHIF-IOP5-PART12]]
5. IETF RFC 5246 “The Transport Layer Security (TLS) Protocol, Version 1.2” [[!RFC5246]]
6. IETF RFC 6265 “HTTP State Management Mechanism” [[!RFC6265]]
7. IETF RFC 7230 “Hypertext Transfer Protocol (HTTP/1.1): Message Syntax and Routing” [[!RFC7230]]
8. IETF RFC 7231 “Hypertext Transfer Protocol (HTTP/1.1): Semantics and Content” [[!RFC7231]]
9. IETF RFC 7232 “Hypertext Transfer Protocol (HTTP/1.1): Conditional Requests” [[!RFC7232]]
10. IETF RFC 7233 “Hypertext Transfer Protocol (HTTP/1.1): Range Requests” [[!RFC7233]]
11. IETF RFC 7234 “Hypertext Transfer Protocol (HTTP/1.1): Caching” [[!RFC7234]]
12. DASH-IF IOP v5, Part 2 “DASH-IF IOP: Core Functionalities” [[!DASHIF-IOP5-PART2]]
13. DASH-IF IOP v5, Part 6 “DASH-IF IOP: Content Protection and Security” [[!DASHIF-IOP5-PART6]]
14. DASH-IF IOP v5, Part 10 “DASH-IF IOP: Events and Timed Metadata” [[!DASHIF-IOP5-PART10]]

## Informative references ## {#informative-references}

References are either specific (identified by date of publication and/or edition number or version number) or non-specific. For specific references, only the cited version applies. For non-specific references, the latest version of the referenced document (including any amendments) applies.

NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.

The following referenced documents are not necessary for the application of the present document, but they assist the user with regard to a particular subject area.

1. CTA 5003 “Device Playback Capabilities Specification” [[CTA5003]]
2. DASH-IF: Content Protection Information Exchange (CPIX) [[DASHIF-CPIX]]
3. DASH-IF Guidelines for Implementation: DASH-IF Interoperability Point for ATSC 3.0 [[DASHIF-ATSC3]]
4. DASH-IF Guidelines for Implementation: DASH-IF SAND Interoperability [[DASHIF-SAND]]
5. DASH-IF Implementation Guidelines: Token-based Access Control for DASH (TAC) [[DASHIF-TAC]]
6. DASH-IF Live Media Ingest Protocol [[DASHIF-INGEST]]
7. IETF RFC 2616 “Hypertext Transfer Protocol -- HTTP/1.1” [[RFC2616]]
8. 3GPP TS 26.346 "Multimedia Broadcast/Multicast Service (MBMS); Protocols and codecs" [[3GPP26346]]
9. Guidelines for Implementation: DASH-IF Interoperability Point for ATSC 3.0 [[DASHIF-ATSC3-I9]]
10. ETSI TS 103769 "Adaptive media streaming over IP multicast." [[ETSI103769]]

# Definition of terms, symbols and abbreviations # {#terms}

## Terms ## {#terms-definitions}

For the purposes of the present document, the following terms apply:

## Symbols ## {#symbols}

For the purposes of the present document, the following symbols apply:

## Abbreviations ## {#abbreviations}

For the purposes of the present document, the following abbreviations apply:

: <dfn export>BMFF</dfn>
:: Base Media File Format
: <dfn export>DASH</dfn>
:: Dynamic Adaptive Streaming over HTTP
: <dfn export>DRM</dfn>
:: Digital Rights Management
: <dfn export>HTTP</dfn>
:: HyperText Transfer Protocol
: <dfn export>IOP</dfn>
:: InterOperability Point
: <dfn export>ISO</dfn>
:: International Organization for Standardization
: <dfn export>MPEG</dfn>
:: Moving Picture Experts Group
: <dfn export>RFC</dfn>
:: Request for Comments
: <dfn export>URL</dfn>
:: Uniform Resource Locator
: <dfn export>XML</dfn>
:: Extensible Markup Language

# Conformance and style # {#conformance-style}

For more detailed guidance on conformance and additional interpretation of the conformance key words: “<span class=modal-keyword>shall</span>”, etc, please see DASH-IF IOP Part 12 [[!DASHIF-IOP5-PART12]] clause 4.

The following naming conventions apply in this document.

- Elements in an XML document are identified by an upper-case first letter and in bold face as <code><b>Element</b></code>. To express that an element <code><b>Element1</b></code> is contained in another element <code><b>Element2</b></code>, the following format is used: <code><b>Element2.Element1</b></code>. If an element's name consists of two or more combined words, camel-casing is typically used, e.g. <code><b>ImportantElement</b></code>. Elements <span class=modal-keyword>may</span> be present either exactly once, or the minimum and maximum occurrence is defined by &lt;<code>minOccurs</code>&gt; ... &lt;<code>maxOccurs</code>&gt;.
- Attributes in an XML document are identified by a lower-case first letter as well as they are preceded by an '@'-sign, e.g. <code>@attribute</code>. To point to a specific attribute <code>@attribute</code> contained in an element <code><b>Element</b></code>, one <span class=modal-keyword>may</span> write <code><b>Element</b>@attribute</code>. If an attribute's name consists of two or more combined words, camel-casing is typically used after the first word, e.g. <code>@veryImportantAttribute</code>. Attributes <span class=modal-keyword>may</span> have assigned a status in the XML as mandatory (M), optional (O), optional with default value (OD) and conditionally mandatory (CM).
- Namespace qualification of elements and attributes is used as per XML standards, in the form of <code><b>namespace:Element</b></code> or <code>@namespace:attribute</code>. The fully qualified namespace is provided in the schema fragment associated with the declaration. External specifications extending the namespace of DASH are expected to document the element name in the semantic table with an extension namespace prefix.
- Variables defined in the context of this document are specifically highlighted with <i>italics</i>, e.g. <i>InternalVariable</i>.
- Structures that are defined as part of the hierarchical data model are identified by an upper-case first letter, e.g. Period, Adaptation Set, Representation, Segment, etc.
