# Part 1: proposals for the Working Group

The text below was in the earlier Bikeshed draft (commit 637da81, versions 0.1 to 0.4) and is not in the published version 5.0.0. It was taken out of the specification. The quotes are word for word. The draft names no Working Group decision for any of them.

Where a clause of Annex Y or Z says "A proposal ... is with the Working Group", it means P1, P2, P3, P4 or P5. They still have to be put on the agenda of the Working Group.

## A. New requirements

### P1. Only registered identifiers and codec strings

Earlier draft: DASH-IF Registries, Overview (`#registries-overview`, now Y.1).

> Services and clients shall use only identifiers and codec strings that are registered in the respective DASH-IF registry or explicitly defined in the applicable IOP v5 part.

This affects all services and clients. The published clause 7 only encourages the use of the catalogue.

### P2. Use of the Identifier Registry

Earlier draft: Using Identifiers in IOP v5 (`#identifier-usage`, now Y.2.3).

> When an IOP v5 part requires a specific `@schemeIdUri` value, it shall reference the DASH-IF Identifier Registry as the authoritative source. Services shall use only registered `@schemeIdUri` values for the applicable scheme. Clients shall ignore descriptors with unrecognised `@schemeIdUri` values unless the descriptor is marked as `EssentialProperty`.
>
> Note: The DASH-IF Identifier Registry is a living document. Services and clients should consult the current version of the registry rather than relying solely on the static tables in individual IOP v5 parts.

To check: whether the rule for clients agrees with ISO/IEC 23009-1.

### P3. Conditions for a new codec

Earlier draft: Registering a New Codec, item 2 (`#register-codec`, now Y.4.3).

> 2. The registration requires: a defined `@codecs` string, a CMAF media profile or equivalent container format specification, demonstrated interoperability with at least one DASH client and one DASH packager, and alignment with the DASH-IF IOP v5 framework.

### P4. One issue tracker for all parts

Earlier draft: Issue Reporting (`#issue-reporting`, now Z.4).

> All issues, bugs, and feature requests for DASH-IF IOP v5 shall be submitted through the single DASH-IF IOPv5 issue tracker at [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues).

Earlier draft: DASH-IF IOP Parts, last note (`#part-descriptions`, clause 5.4).

> Note: Issues for any part should be filed at the single IOPv5 issue tracker: [https://github.com/Dash-Industry-Forum/IOPv5/issues](https://github.com/Dash-Industry-Forum/IOPv5/issues). Use the label `Part N` or the title prefix `[Part N]:` to identify the relevant part (e.g. `[Part 2]: Clarify @timescale requirement`).

The published clause 1 says "may" and names another tracker: https://github.com/Dash-Industry-Forum/DASH-IF-IOP/issues.

### P5. Pull requests name their issue

Earlier draft: During the Working Draft Phase (`#contributing-wd`, now Z.5.2). Z.5.2 does not mention this proposal; the clause is complete without it.

> Pull requests should reference the issue they address.

## B. Newer references

The published version cites the documents on the left. RFC 9110, 9111, 9112, 8446 and 6265 were in the reference list of the draft until 2026-07-29 (commit 5b2c0eb), but no clause cited them. At commit 637da81 they were only in a source comment of the `.bs` file, which is now removed.

| Published | Newer | Remark |
|---|---|---|
| RFC 7230, 7231, 7232, 7233 (HTTP/1.1) | RFC 9110 "HTTP Semantics", RFC 9112 "HTTP/1.1" | |
| RFC 7234 (Caching) | RFC 9111 "HTTP Caching" | |
| RFC 5246 (TLS 1.2) | RFC 8446 (TLS 1.3) | The draft said "TLS 1.2 retained as minimum" in a source comment. That would be a new requirement |
| ISO/IEC 14496-12:2021 | Draft: date "2024" | Edition not checked, see D22 in `defects.md` |
| ISO/IEC 23000-19:2022 | Draft: date "2024" | Part 7 v5.1.0 cites ISO/IEC 23000-19:2024 |
| `http://dashif.org/identifiers/` | `https://dashif.org/identifiers/introduction/` | |

If the HTTP references change, the note in 5.5.1 about RFC 2616 needs a new text too.

## C. Text that conflicts with a published part

### P6. Which part defines codec requirements

Earlier draft: DASH-IF Codec Registry, General (`#codec-registry-general`, now Y.3.1).

> Detailed codec requirements are defined in:
>
> - <b>[Part 7 — Video](https://dashif.org/Guidelines/iop-v5/part07-video.html)</b>: H.264/AVC, H.265/HEVC, and other video codecs.
> - <b>[Part 8 — Audio](https://dashif.org/Guidelines/iop-v5/part08-audio.html)</b>: HE-AACv2, E-AC-3, AC-4, MPEG-H 3D Audio, and other audio codecs.
> - <b>[Part 9 — Text](https://dashif.org/Guidelines/iop-v5/part09-text.html)</b>: IMSC1, WebVTT, and other text/subtitle codecs.

Part 7 v5.1.0 does not define requirements for H.264 or H.265 any more (issue [#115](https://github.com/Dash-Industry-Forum/IOPv5/issues/115)).

## D. Other additions, without requirements

### P7. Scope

> and describes how the multi-part IOP document set fits together.

> Note: DASH-IF IOP v5 is published as a multi-part document set. The parts and their summaries are described in [[#part-descriptions]].

### P8. Terms and symbols

The published clauses 3.1 and 3.2 are empty (D8 in `defects.md`). The draft had:

> For the purposes of the present document, the terms and definitions given in ISO/IEC 23009-1 [[!MPEGDASH]] and the other referenced parts of DASH-IF IOP v5 apply.

> For the purposes of the present document, the symbols defined in the individual parts apply where used.

### P9. Abbreviations

New entries: CMAF "Common Media Application Format", MPD "Media Presentation Description", TLS "Transport Layer Security".

Other words: HTTP "HyperText Transfer Protocol", ISO "International Organization for Standardization", MPEG "Moving Picture Experts Group", XML "Extensible Markup Language". They repair D9 in `defects.md`.

### P10. Conformance and style

> - **List** values, XML data types, and conditions follow the conventions of ISO/IEC 23009-1 [[!MPEGDASH]].

### P11. Descriptions of the parts

The draft linked each part to its page under https://dashif.org/Guidelines/iop-v5/. New content in the descriptions:

> - <b>[Part 7 — Video](https://dashif.org/Guidelines/iop-v5/part07-video.html)</b>: the CMAF media profiles and DASH signalling for video tracks, with reference to the [DASH-IF Codec Registry](https://dashif.org/codecs/).
> - <b>[Part 8 — Audio](https://dashif.org/Guidelines/iop-v5/part08-audio.html)</b>: audio interoperability points, coding profiles, ISO BMFF packaging, and MPD parameters, with reference to the [DASH-IF Codec Registry](https://dashif.org/codecs/).
> - <b>[Part 10 — Events](https://dashif.org/Guidelines/iop-v5/part10-events.html)</b>: event signalling and processing, including MPD events, inband events, and timed metadata tracks.
> - <b>[Part 12 — Conformance and reference tools](https://dashif.org/Guidelines/iop-v5/part12-conformance-reference-tools.html)</b>: the conformance validator, reference player ([dash.js](https://github.com/Dash-Industry-Forum/dash.js)), live source simulator ([livesim2](https://github.com/Dash-Industry-Forum/livesim2)), and test assets.
> - <b>[Part 13 — Feature inventory](https://dashif.org/Guidelines/iop-v5/part13-feature-inventory.html)</b>: an editorial feature inventory linking DASH interoperability features to IOPv5 parts, DASH-IF-IOP extension specifications, signalling, reference tools, and executable examples.

Part 13 is not one of the 12 parts of the published version.

### P12. Change history of the earlier draft

The published history has one entry, 5.0.0. The draft had these four:

> - 0.1
> - Initial
> - Migrated from DASH-IF IOP-1 v5.0.0 (2022-06); references modernised (HTTP RFC 9110/9111/9112, TLS 1.3 RFC 8446); issue-tracker URL updated to the IOPv5 repository.
> - 0.2
> - Initial
> - Ported clause 5 (Architecture and Interfaces: baseline architecture, interfaces, reference client, part descriptions); added editors, contributors, and shared IPR boilerplate.
> - 0.3
> - Enhancement
> - Added Document Status section explaining Living Document status, Working Draft versioning, publication workflow (Working Draft → WG Review → Community Review → Approved), and issue reporting guidance (single IOPv5 tracker with Part N labels). Added hyperlinks to all part descriptions. Added Codec Registry links for Parts 7 and 8.
> - 0.4
> - Enhancement
> - Added DASH-IF Registries section covering the Identifier Registry (schemeIdUri values, profile URIs, ISO/IEC 23009-1 identifier types) and Codec Registry, with registration workflow (Google Forms, GitHub issues). Added DASHIF-IDENTIFIERS and DASHIF-CODECS biblio entries. Updated all 12 .bs files: replaced Repository: with !Repository:, added !Issue Tracking: and !Document Status: custom metadata entries.
