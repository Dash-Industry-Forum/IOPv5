# DASH-IF IOP v5, Campaign 11: final editor decision document

For the IOPv5 editor. Prepared on 2026-12-25 from the integration head `dc8c258` (draft PR #131).
This document is self-contained: every item can be decided from it alone, and it can be pasted
into another assistant. It replaces nothing: the detailed sources remain in the repository, but
you do not need them to decide.

Nothing described here has been merged, published, deployed or filed.

**Conventions.**

- "Part N" is the IOP v5 part. The candidate parts are 2, 3, 4, 11, 12 and the informative
  companion Part 13. Parts 1, 5, 6, 7, 8, 9 and 10 are published.
- Quotations of specification text are taken byte for byte from the Bikeshed sources under
  `specs/` at `dc8c258`. For the published parts they are also identical at the published-baseline
  commit `87e50e9`. Section 6 records the check. Markup such as
  `<span class=modal-keyword>shall</span>` is part of the source and is kept.
- An ISO clause number is given only where a source states it. Such a number is marked
  "unverified" unless it has been checked against the licensed text, and none has been.
- Labels such as T-09, OQ-06 or P-11 are the identifiers of the earlier campaign records. They are
  given only as secondary labels, always next to a description in words.
- Status words for a requirement: **agreed** (backed by an agreed DASH-IF or ISO text),
  **editor-resolved** (decided by the editor) and **open** (an interim rule). In the conformance
  catalogue of Part 12, a check is **normative** (agreed or editor-resolved) or **experimental**
  (it reports but never fails).

## 1. Overview

### 1.1 What you decide

| Block | Content | How to answer | What the answer triggers |
|---|---|---|---|
| Ten questions (section 2) | Q1 to Q10, each with alternatives and a recommendation | "Q1: B", "Q8: 1 approve, 2 confirm, 3 O-next, 4 2025-12-08", "Q9: approve except F-02" | Text, a branch commit, a settings change or an external action, as stated under each question |
| 38 recommendations (section 3) | Items 2.1 to 2.38, all with evidence | "Accept all", or "accept all except 2.8, 2.12" | Merge of branch `campaign11/recommendations-on-63acb09` into the integration branch (only for items with a text change); records for the others |
| Routine corrections | Four mechanical items (section 5, category 1) | Nothing to decide | Already applied, or contained in the errata candidates of Q8 |
| Five further items (section 7) | Found by the independent final review after the package was written: two cross-part conflicts, one Part 12 classification defect, one gap, one web-edition difference | "FR-01: b" and so on | Small text changes on the integration branch; none is merged without your answer |

### 1.2 Short answer sheet

The recommended answer is in the last column. You can reply by copying this table and changing
the cells you disagree with.

| Q | Subject | Alternatives | Blocks | Recommended |
|---|---|---|---|---|
| Q1 | Does the reused identifier `dash-if-ondemand` also bring the IOP v4.3 rules on which attributes must be present? | A clean break / B continuity | nothing | **B** |
| Q2 | MPD-level `Latency@referenceId` in a multi-Period low-latency service | A keep / B "should not" in multi-Period MPDs / C Period-level descriptions | nothing | **B** |
| Q3 | `@contentType` of timed metadata Adaptation Sets in Part 10 (`meta` is schema-invalid) | A `application` / B optional `application` / C keep `meta`, ask MPEG | errata of Part 10 | **A**, as a separate technical erratum |
| Q4 | Who checks the clauses that need the licensed ISO text, and when | A you, in two steps / B enable the standards library / C ask the WG | publication | **A** |
| Q5 | Series name on covers and home page | A "Interoperability Points" / B mixed / C ask the WG, B meanwhile | release | **C** |
| Q6 | First release: repository protection, approvers, scope | A published parts first / B drafts too | release | **A** |
| Q7 | Timing Model deprecation notice and forwarding | A notice, forwarding later / B notice only / C both together | nothing in IOP v5 | **A** |
| Q8 | Approval of the five errata candidates (Parts 1, 5, 6, 7, 10), plus three detail points | four sub-answers | errata | **1 approve; 2 confirm both; 3 "O" in the next Part 5 version; 4 2025-12-08** |
| Q9 | External filings and coordination (MPEG questions, tool defects, upstream errata, registry) | approve the list / strike items | nothing | **approve the list** |
| Q10 | Send the candidate to Working Group review | A now, after category 2 / B after Q4 | WG review | **A** |

"Blocks" means what the question holds up: **WG review** (sending the candidate to Working Group
review), **release** (the first release on the permanent site `https://dashif.org/IOPv5/`),
**publication** (publishing a candidate part as a DASH-IF specification), **errata** (an errata
version of a published part), or **nothing** (an interim rule stays in force and can be deferred).

### 1.3 Already decided and not reopened

Editor directions A to H; the settled questions of the open-question record; the owner's decision
register; and the decisions of 2026-12-25: the permanent base address is
`https://dashif.org/IOPv5/`, and each part is versioned independently. The architecture of
`docs/publication/architecture.md` (immutable published editions, stable clause links, separate
development candidates, HTML and PDF from one source) is also settled.

## 2. The ten questions

### Q1. Does the reused identifier `dash-if-ondemand` also bring the IOP v4.3 presence rules?

*Labels: decision T-09, open question OQ-06.*

**Issue.** Part 3 keeps the DASH-IF On-Demand Profile identifier
`http://dashif.org/guidelines/dash-if-ondemand` "with the meaning it has in IOP v4.3". In IOP v4.3
the identifier is defined in clause 3, and clause 3 also contains general rules, among them 3.2.4
"Presence of Attributes and Elements". These rules require, for example, `@maxWidth` or `@width`,
`@maxHeight` or `@height`, `@maxFrameRate` or `@frameRate` and `@par` on video Adaptation Sets, and
`@lang` and AudioChannelConfiguration for audio. Part 3 does not say whether these presence rules
come with the identifier. In IOP v5 the media signalling belongs to Parts 7, 8 and 9, and none of
them restates the 3.2.4 rules.

**Specification background.** Part 3, clause 4.7 "On-Demand Services Using the MPEG-DASH On-Demand
Profile" (`#ondemand-profile`):

<!-- quote: dc8c258:specs/part03-on-demand/01-on-demand.inc.md -->
```text
DASH-IF defines the DASH-IF On-Demand Profile, identified by
`http://dashif.org/guidelines/dash-if-ondemand`. IOP v5 keeps this identifier with
the meaning it has in IOP v4.3 [[DASHIF-IOP43]].
```

The sentence is followed by the constraints restated from IOP v4.3 3.10.3 (all agreed). IOP v4.3
(public text): 3.10.3.2 defines the identifier and its specific constraints without mentioning
3.2.4. 3.2.4 belongs to the common constraints of clause 3, and 8.4.2 says that the
interoperability points include "All DASH-related features as defined in section 3". So the natural
v4.3 reading includes 3.2.4, but v4.3 does not say so explicitly. No ISO clause is involved.

Implementation evidence: the DASH-IF Conformance Software (Schematron) and dashcheck both apply the
3.2.4 checks to every MPD whose `@profiles` contains the prefix `http://dashif.org/guidelines/dash`,
which includes `dash-if-ondemand`. Campaign 9 recorded 252 such tool findings for which IOP v5 has
no statement to map them to.

**Alternatives.**

- **A, clean break.** The identifier implies only the IOP v4.3 3.10.3 constraints restated in
  Part 3. The media signalling of Parts 7, 8 and 9 applies instead of 3.2.4.
- **B, continuity.** The identifier also implies the IOP v4.3 3.2.4 presence rules, unless a
  media-specific part of IOP v5 says otherwise for its media type.

**Recommendation: B.** Content that signals the identifier today meets the 3.2.4 rules, because
both tools check them. B loses no rule, gives the existing tool behaviour an IOP v5 basis and maps
the 252 findings to one statement. It was not put among the 38 recommendations because it imports a
block of v4.3 rules by reference. That is a policy choice about how far direction F ("keep the
identifier with its v4.3 meaning") reaches, and the editors of Parts 7 to 9 may prefer A.

**Proposed wording.** Part 3 `#ondemand-profile`, the second sentence quoted above.

Before:

> IOP v5 keeps this identifier with the meaning it has in IOP v4.3 [[DASHIF-IOP43]].

After, alternative B (taken from the Campaign 10 question record):

<!-- quote: dc8c258:docs/editor-candidate/c10/questions/OQ-06.md -->
```text
IOP v5 keeps this identifier with the meaning it has in IOP v4.3 [[DASHIF-IOP43]]: content that signals it meets the constraints listed below, which restate IOP v4.3 clause 3.10.3, and the rules of IOP v4.3 clause 3.2.4 on the presence of attributes and elements, unless a media-specific part of IOP v5 (Parts 7, 8 and 9) specifies otherwise for its media type.
```

After, alternative A (from the same record; its blockquote markers removed, so it is not part of
the byte check of section 6.1):

```text
IOP v5 keeps this identifier for the constraints of IOP v4.3 clause 3.10.3, restated below; the
general rules of IOP v4.3 clause 3 are not implied, and the media signalling of Parts 7, 8 and 9
applies instead.
```

**Consequences.**

| | B (recommended) | A |
|---|---|---|
| Content producers | No change: what is checked today stays required | Fewer rules; content that omits, for example, `@par` becomes conforming |
| Players | None | None |
| Conformance software | Tool behaviour becomes correct as it is; new Part 12 statement for the 3.2.4 rules (normative after the decision); the 252 campaign 9 findings re-mapped to it. The repository validators do not check 3.2.4 today | The Conformance Software and dashcheck would have to stop applying 3.2.4 to `dash-if-ondemand`: an upstream request to both maintainers |
| Other parts | The editors of Parts 7, 8 and 9 should confirm that 3.2.4 does not conflict with their tables | None |
| Requirement status | New sentence, editor-resolved | New sentence, editor-resolved |

**Blocks:** nothing. Can be deferred. Until it is decided, the current sentence stays and the tools
keep their behaviour.

### Q2. MPD-level `Latency@referenceId` in a multi-Period low-latency service

*Labels: decision T-11 item 3, open question OQ-08 item 3. Items 1 and 2 of the same question are
recommendation 2.9.*

**Issue.** In a low-latency service, the `Latency` element of a ServiceDescription can name, with
`@referenceId`, the ProducerReferenceTime element that the latency target is measured against.
ProducerReferenceTime `@id` must be unique in the whole MPD (a settled Part 2 rule). A
ServiceDescription at MPD level therefore names the producer reference of one Period only. In a
multi-Period live service, the later Periods have their own ProducerReferenceTime elements, so the
MPD-level target refers to a time mapping that they do not have, unless the mapping happens to be
continuous across Periods.

**Specification background.** Part 2, clause 6.3.10 "Producer Reference Time"
(`#producer-reference-time`, P2-R178, editor-resolved):

<!-- quote: dc8c258:specs/part02-core-cmaf/01-core-cmaf.inc.md -->
```text
The value of <code><b>ProducerReferenceTime</b>@id</code> <span class=modal-keyword>shall</span> be unique within the MPD.
```

Part 4, clause 5.5.2 "General Service Offering Requirements and Recommendations"
(`#ll-so-requirements`, P4-R251 and P4-R252):

<!-- quote: dc8c258:specs/part04-live-low-latency/02-low-latency.inc.md -->
```text
    If present, `Latency@referenceId` <span class=modal-keyword>shall</span> be the `@id` of a
    <b>ProducerReferenceTime</b> element of the MPD. If <b>ProducerReferenceTime</b>
    elements with different `@type` values are present, `Latency@referenceId`
    <span class=modal-keyword>should</span> be present.
```

Part 4, clause 5.6 "Low-Latency Client" (`#ll-client`). Recommendation 2.9 replaces the second
sentence:

<!-- quote: dc8c258:specs/part04-live-low-latency/02-low-latency.inc.md -->
```text
    - A <b>ServiceDescription</b> whose <b>Scope</b> the client does not recognize is
        ignored ([[#ll-so-requirements]]). Which <b>ServiceDescription</b> applies when
        both the MPD and the current Period contain one is not specified in this
        edition; a service that needs a defined behaviour uses the MPD level only.
```

External background: DVB-DASH (ETSI TS 103 285 V1.4.1, clause 10.20.3) places ServiceDescription in
the MPD (whole presentation) or in a Period (that Period). It refers to "Table 4 of ISO/IEC 23009-1"
for precedence (unverified; verification task V-11 in Q4). The DASH-IF low-latency change request
r8 and IOP v4.3 are silent. dash.js and Shaka Player read only the MPD level.

**Alternatives** (package labels i, ii, iii).

- **A (i), keep the text.** An MPD-level `Latency@referenceId` is meaningful in a multi-Period
  service only if the producer reference mapping is continuous. No new rule.
- **B (ii), recommend against it.** In a multi-Period MPD, an MPD-level `Latency@referenceId`
  should not be present. The client uses the ProducerReferenceTime of the current Period with the
  `@type` it selects.
- **C (iii), Period-level descriptions.** A multi-Period service puts a ServiceDescription with
  its own `Latency@referenceId` in each Period. Deployed clients read only the MPD level, so they
  would then see no ServiceDescription at all.

**Recommendation: B.** It keeps the MPD level, which dash.js and Shaka read, and avoids a reference
into one Period. It is a question and not a recommendation because no source or implementation
states it. It rests on a consequence argument only.

**Proposed wording.** Part 4 `#ll-so-requirements`, after the paragraph quoted above.

- A: no change.
- B, add:

  > In a Media Presentation with more than one Period, `Latency@referenceId`
  > <span class=modal-keyword>should not</span> be present in a <b>ServiceDescription</b> that is a
  > child of the <b>MPD</b> element, and the preceding recommendation does not apply to such a
  > <b>ServiceDescription</b>; the client then uses the <b>ProducerReferenceTime</b> of the current
  > Period with the `@type` it selects.

  The clause "and the preceding recommendation does not apply" is added by this document. Without
  it, B would conflict with P4-R252 ("should be present" when ProducerReferenceTime elements of
  different `@type` exist), which the Campaign 10 wording did not address.
- C, add:

  > In a Media Presentation with more than one Period whose producer reference mappings are not
  > continuous, the <b>ServiceDescription</b> <span class=modal-keyword>should</span> be a child of
  > each <b>Period</b> element, with a `Latency@referenceId` that is the `@id` of a
  > <b>ProducerReferenceTime</b> element of that Period.

  This contradicts P4-R250 ("should be a child of the MPD element") for such services, and that
  rule would need an exception.

**Consequences.**

- **Content.** B: a multi-Period low-latency MPD drops the MPD-level `@referenceId`. The low-latency
  examples have one Period and are not affected. C: services repeat the ServiceDescription per
  Period.
- **Players.** B: no change for dash.js or Shaka. C: deployed players ignore Period-level
  descriptions, so latency control would be lost.
- **Conformance.** B: new Part 4 sentence (editor-resolved); a repository validator warning for an
  MPD-level `Latency@referenceId` in a multi-Period MPD; a Part 12 statement, experimental. C: a new
  check of Period-level references. The DASH-IF Conformance Software reads only Period-level
  descriptions and dashcheck only the MPD level. Both are recorded tool gaps, not filed.
- **Other parts.** None.

**Blocks:** nothing. Can be deferred.

### Q3. Which `@contentType` for timed metadata Adaptation Sets in Part 10?

*Labels: decision T-03; enhancement ENH-P10-1, formerly erratum candidate E-P10-1.*

**Issue.** Published Part 10 v5.0.0 requires `@contentType` "meta" for timed metadata Adaptation
Sets, and both of its examples use it. In the MPD schemas of ISO/IEC 23009-1 (the 2022 edition that
Part 10 cites, and the later schema files), `@contentType` is an enumeration: `text`, `image`,
`audio`, `video`, `application`, `font`. An MPD that follows the requirement can therefore never be
schema-valid. Every correction changes a value that packagers write and that validators and clients
check. It is therefore a technical erratum, not an editorial one, and it was taken out of the
editorial Part 10 candidate.

**Specification background.** Part 10 v5.0.0, clause 9.2.5 "MPD signaling"
(`#timed-metadata-signalling`), item 5. The source has a right double quotation mark at the opening:

<!-- quote: dc8c258:specs/part10-events/10-events.inc.md -->
```text
  <li>The <code>@contentType</code> attribute set to ”meta”</li>
```

Example 9-1 (`#example-metadata-track`), first line, and Example 9-2 (`#example-event-message-track`):

<!-- quote: dc8c258:specs/part10-events/10-events.inc.md -->
```text
<AdaptationSet codecs="urim" contentType="meta" mimeType="application/mp4" id="1"
```

<!-- quote: dc8c258:specs/part10-events/10-events.inc.md -->
```text
<AdaptationSet codecs="evte" contentType="meta" mimeType="application/mp4" id="1"
```

Item 4 of the same list sets `@mimeType` to `application/mp4`. Part 11 carries an Issue on this
(`#specific-metadata-tracks`):

<!-- quote: dc8c258:specs/part11-additional-technologies/11-additional-technologies.inc.md -->
```text
Issue: Part 10 (clause 9, MPD signalling, and its examples) requires `@contentType`
set to `meta` for timed metadata Adaptation Sets. The MPD schemas of
ISO/IEC 23009-1, 2022 and 2026 editions (MPEGGroup/DASHSchema), allow only `text`,
`image`, `audio`, `video`, `application` and `font` for `@contentType`, so that
such an MPD is not schema-valid.
```

Evidence: the schema type `RFC6838ContentTypeType` in the schema files used by the DASH-IF
Conformance Software and the DASH-IF JSON MPD work, and IETF RFC 6838 (top-level media types, with
no `meta`).

**Alternatives** (from the Part 10 maintenance branch `maintenance/part10-5.0.1-candidate`, 62f2fa5).

- **A.** `application`, required, also in the examples.
- **B.** `application`, if present: the attribute becomes optional and is removed from the
  examples.
- **C.** Keep `meta` and ask MPEG to add it to the enumeration.

**Recommendation: A**, as a technical erratum approved separately from the editorial Part 10
candidate (Q8). Add an informative note that clients identify timed metadata Adaptation Sets by the
descriptor and `@codecs`, and ask MPEG the question anyway (with the MPEG package, Q9). `application`
matches the `@mimeType` of item 4, and it is the only value that makes conforming content
schema-valid now. With B, no client can rely on `@contentType` for timed metadata. With C, every
conforming MPD stays invalid until a new schema exists.

**Proposed wording.** Part 10 9.2.5, item 5 and the two examples. All alternatives also correct the
wrong opening quotation mark.

| | Item 5 | Examples 9-1, 9-2 |
|---|---|---|
| Before | `<li>The <code>@contentType</code> attribute set to ”meta”</li>` | `contentType="meta"` |
| After A | `<li>The <code>@contentType</code> attribute set to “application”</li>` | `contentType="application"` |
| After B | `<li>The <code>@contentType</code> attribute, if present, set to “application”</li>` | `contentType` removed |
| After C | unchanged apart from the quotation mark (`“meta”`) | unchanged |

Note for A and B, added after the list:

> NOTE: Clients identify timed metadata Adaptation Sets by the
> `urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs`.

In Part 11 `#specific-metadata-tracks`, the Issue is replaced by a sentence that cites the corrected
Part 10 value (A or B). Under C the Issue stays.

**Consequences.**

- **Content.** A: content made to 5.0.0 with `meta` must be regenerated to conform; it was
  schema-invalid anyway. B: `@contentType` may be omitted. C: none now.
- **Players.** A and B: a client that looks for `meta` literally should also accept `application`.
  Under A a client that selects Adaptation Sets by `@contentType` sees a type that is neither audio
  nor video.
- **Conformance.** A and B: schema validation of the examples becomes possible, and the schema gate
  can include them. C: the examples stay excluded.
- **Other parts.** Part 11: the Issue closes (A, B).
- **Process.** A or B: a separate technical-erratum change on the Part 10 maintenance branch, with
  its own approval and release.

**Blocks:** errata, for the Part 10 technical erratum only. The editorial Part 10 candidate (Q8) does
not depend on it.

### Q4. The checks that need the licensed ISO text

*Labels: decision T-19 (open questions OQ-02 and OQ-04), and verification tasks V-01 and V-08 to
V-11, which also serve recommendations 2.6, 2.8, 2.9 and 2.16.*

**Issue.** Several rules depend on what ISO/IEC 23009-1 (MPEG-DASH) or ISO/IEC 14496-12 (ISO base
media file format) actually says. No campaign stream could read them: the standards library
refused access with the project binding "none". Only you, with the licensed text, can do these
checks. The two that decide requirements are:

- **V-08.** Does ISO/IEC 23009-1 forbid `$Time$` and `$Number$` in one `SegmentTemplate@media`?
  dashcheck cites the URL-template clause as 5.3.9.4 (unverified). Does it forbid
  `SegmentTemplate@duration` together with a SegmentTimeline? The Timing Model cites 5.3.9.2
  (unverified). The first decides OQ-02 (P2-R211). The second supplies the ISO clause for
  recommendation 2.6.
- **V-09.** Is the subset relation of `@profiles` a "shall"? An Adaptation Set or Representation
  may list only identifiers that the higher level also lists. dashcheck cites 5.3.7 (unverified).
  This decides OQ-04 (P2-R215).

The others are:

- **V-10**, the meaning of the `prft` `flags` values in ISO/IEC 14496-12 (r8 cites 8.16.5,
  unverified). It backs recommendation 2.8.
- **V-11**, whether "Table 4 of ISO/IEC 23009-1" gives the precedence of MPD-level and Period-level
  ServiceDescription. It backs recommendation 2.9.
- **V-01 extended**, five Part 2 sentences that restate a specific ISO claim:
  - P2-R111: a static MPD has `@type` static;
  - P2-R112: the presentation duration is determinable;
  - P2-R189: no `$Time$`/`$Number$` in `@initialization`;
  - P2-R191: no Segment longer than `@maxSegmentDuration`;
  - P2-R197: `@availabilityStartTime` in a static MPD.
- **Lower priority, before publication:**
  - all clause numbers marked "number unchecked";
  - V-02 to V-07, V-12 and V-13: edition checks, the event `@value` codes, the DVB-DASH clause
    numbers, IOP v4.3 3.10.3.4.2, campaign 8 evidence rows, the element-level
    `@timeShiftBufferDepth` and the Part 11 references.

**Specification background.** Part 2, clause 6.4.2.5 "Template Variables" (`#template-variables`,
P2-R211, open):

<!-- quote: dc8c258:specs/part02-core-cmaf/01-core-cmaf.inc.md -->
```text
<code><b>SegmentTemplate</b>@media</code> <span class=modal-keyword>should not</span> contain both `$Time$` and `$Number$`.
```

Part 2, clause 7.7 "Multi-Period Content Profile Signalling" (`#multi-period-profile-signalling`,
P2-R215, open):

<!-- quote: dc8c258:specs/part02-core-cmaf/01-core-cmaf.inc.md -->
```text
Each identifier in the `@profiles` attribute of an Adaptation Set <span class=modal-keyword>should</span> also be contained in <code><b>MPD</b>@profiles</code>, and each identifier in the `@profiles` attribute of a Representation <span class=modal-keyword>should</span> also be contained in the `@profiles` attribute of its Adaptation Set, or in <code><b>MPD</b>@profiles</code> if the Adaptation Set has none.
```

**Alternatives** (package labels a, b, c).

- **A.** You do V-08, V-09 and the five V-01 restatements yourself: V-08 and V-09 before WG review,
  the rest before publication.
- **B.** You enable the standards library for the project, so that a stream can do the reading
  under your supervision.
- **C.** Send the candidate to WG review with the interim rules, and ask WG members with access to
  check.

**Recommendation: A.** V-08 and V-09 are two short clauses that decide two requirements. The
outcomes and their wording are prepared, so each answer is one small commit.

**Proposed wording (prepared outcomes).**

| Finding | P2-R211 (`$Time$` with `$Number$`) | P2-R215 (`@profiles` subset) |
|---|---|---|
| ISO forbids / requires | Replace with the "shall not" text below; delete the sentence "If both are used, …" and the Issue; status agreed | Replace with the "shall" text below; delete the second half of the Note; status agreed |
| ISO is silent | Keep "should not", class editor-resolved; replace the Issue with the Note below. The dashcheck error then becomes a tool defect | Keep "should", class editor-resolved (basis: IOP v4.3 2.4.2). The dashcheck error is too strict |

<!-- quote: dc8c258:docs/editor-candidate/c10/questions/OQ-02.md -->
```text
<code><b>SegmentTemplate</b>@media</code> <span class=modal-keyword>shall not</span> contain both `$Time$` and `$Number$` [[!MPEGDASH]].
```

<!-- quote: dc8c258:docs/editor-candidate/c10/questions/OQ-04.md -->
```text
Each identifier in the `@profiles` attribute of an Adaptation Set <span class=modal-keyword>shall</span> also be contained in <code><b>MPD</b>@profiles</code>, and each identifier in the `@profiles` attribute of a Representation <span class=modal-keyword>shall</span> also be contained in the `@profiles` attribute of its Adaptation Set, or in <code><b>MPD</b>@profiles</code> if the Adaptation Set has none [[!MPEGDASH]].
```

The Note for the "silent" case of P2-R211 reads: "Note: ISO/IEC 23009-1 does not forbid both
identifiers in one template; clients that substitute both obtain the same Media Segment. The
recommendation keeps URLs unambiguous for tools that accept only one of them."

**Consequences.**

- **Content.** Under a "shall" outcome, MPDs that combine `$Time$` and `$Number$`, or that list an
  identifier only at a lower level, fail instead of receiving a warning.
- **Players.** None.
- **Conformance.** The Part 12 statements P12-2-MPD-85 (`$Time$` with `$Number$`) and P12-2-MPD-89
  (`@profiles` subset) become normative or stay experimental. The dashcheck `$Time$`+`$Number$`
  error is confirmed or becomes a tool defect.
- **Other parts.** Part 3 `#mixed-on-demand` drops its "not checked" remark after V-09. If V-08 is
  unclear, MPEG question M-3 (Q9) is sent.

**Blocks:** publication, through the publication gate of recommendation 2.16. It does not block WG
review: the interim rules are marked as such.

### Q5. Series name on the covers and the home page

*Label: decision P-03; architecture question 5; publication review PR-05.*

**Issue.** The published PDFs carry the series name "DASH-IF Interoperability Points; Part N: …".
The template and the home page use "DASH-IF Interoperability Guidelines, Version 5". One name
should be used consistently. The choice belongs to DASH-IF.

**Background.** `docs/publication/architecture.md`, "Decisions needed":

<!-- quote: dc8c258:docs/publication/architecture.md -->
```text
5. Series name on the covers. The published PDFs say "DASH-IF Interoperability Points; Part N: …"; the template and the home page say "DASH-IF Interoperability Guidelines, Version 5". One of them should be used everywhere.
```

The value is set in one place, `publication/parts.yaml`:

<!-- quote: dc8c258:publication/parts.yaml -->
```text
series: DASH-IF Interoperability Guidelines, Version 5
```

No specification clause is affected. The name appears on the cover, in the running header of all 13
documents and on the home page.

**Alternatives.**

- **A.** "Interoperability Points" everywhere.
- **B.** "Interoperability Guidelines, Version 5" for new versions. Web editions of published
  versions keep their published name.
- **C.** Ask the WG and use B until it answers.

**Recommendation: C.** A web edition reproduces a published version, so it keeps its published
name, consistent with recommendations 2.30, 2.37 and 2.38. The name of new versions is a WG decision.

**Proposed change.** No specification text. Under B or C, the catalogue gets a per-version series
name for published versions and keeps `series` for new versions. Under A, `series` changes to the
published name.

**Consequences.** Covers and running headers of all 13 documents and the home page. The retirement
of the old layout (recommendation 2.31) waits for this decision. Implementers and conformance
software are not affected.

**Blocks:** release.

### Q6. First release on `https://dashif.org/IOPv5/`: settings, approvers and scope

*Labels: decision P-11; architecture questions 3 ("who approves a publication, who confirms the
deployment") and 4 ("which drafts may be public").*

**Issue.** Before the first release, four repository settings must be made, and only an
administrator can make them, because the organisation hides the environment settings from the API.
It is also open who approves a publication and who confirms the deployment, and which drafts may
appear at `/draft/`. Each draft needs its own approval. The release workflow has never run on
GitHub, because it runs only from `main`.

**Background.** `docs/publication/safety.md`, "Still to do":

<!-- quote: dc8c258:docs/publication/safety.md -->
```text
1. Environment `github-pages`, "Deployment branches and tags": selected branches, `main` only. Today's rule is unknown; the deployments of August came from `tstockhammer-rag-workflow`.
2. Same page: "Allow administrators to bypass configured protection rules" off. Until then an administrator can deploy without the reviewer.
3. Add a second reviewer, so that releases do not depend on one person.
4. Delete `mcp-bootstrap` and `workflow-bootstrap` after checking that nothing in them is needed.
```

No specification clause is affected.

**Alternatives.**

- **A.** Make the four settings, name the approver and the second reviewer, and release only the
  published parts as web editions first.
- **B.** Release the drafts at the same time.

**Recommendation: A.** Drafts go to `/draft/` only after WG review (Q10), each with its own approval.

**Consequences.** GitHub settings (no file change); `publication/approvals.yaml` entries at release
time; the release checklist (`docs/publication/PUBLICATION-READINESS.md`, "First release: step by
step"). Implementers and conformance software are not affected.

**Blocks:** release.

### Q7. Timing Model deprecation notice and forwarding

*Label: decision P-05; architecture question 7.*

**Issue.** Parts 2 and 4 now carry the content of the DASH-IF Timing Model. The migration record is
complete. Deprecating the Timing Model has two stages, each with its own approval:

1. a notice at the top of the Timing Model page, once DASH-IF approves a release that contains
   Parts 2 and 4;
2. later, a forwarding page that maps the 59 anchors of the Timing Model to IOP v5 clauses.

**Specification background.** Part 2, Introduction:

<!-- quote: dc8c258:specs/part02-core-cmaf/01-core-cmaf.inc.md -->
```text
This part incorporates the DASH-IF Timing Model [[DASHIF-TIMING]]. It is the
common technical reference of DASH-IF IOP v5 for the DASH timing model: provisions
of the Timing Model that apply to all services are specified in this part;
provisions that apply only to live services are specified in Part 4, which refers
to this part for the common model.
```

The forwarding map is prepared but not in effect (`publication/redirects/timing-model.yaml`, all
59 anchors, tested).

**Alternatives.**

- **A.** The notice after the release of Parts 2 and 4; the forwarding later, by a separate
  decision.
- **B.** The notice only, with no forwarding.
- **C.** Both together.

**Recommendation: A.** The notice is not issued without your approval, as you instructed.

**Consequences.** Nothing until Parts 2 and 4 are released. Then one change in the Timing Model
repository (the notice), and later the forwarding page. Implementers who follow Timing Model links
are forwarded to the matching IOP v5 clauses only under A (later) or C.

**Blocks:** nothing in IOP v5. Can be deferred.

### Q8. Approve the five errata candidates

*Labels: decisions R-01 (approval) and R-02 (Part 6 date); enhancement ENH-P5-11, formerly erratum
candidate E-P5-9.*

**Issue.** Five errata candidates contain only mechanical corrections: typing errors, wrong
cross-references and citations, the Word field residue "Error! Reference source not found.",
numbering, mistyped identifiers and template residue. There are 105 change rows in all. Each row is
shown with its previous and proposed wording in the consolidated errata review (branch
`campaign11/errata-review`).

| Part | Published | Candidate | Branch (head) | Rows |
|---|---|---|---|---|
| 1 Overview | 5.0.0 | 5.0.1-draft.1 | `maintenance/part01-5.0.1-candidate` (583a49b) | 19 |
| 5 Ad insertion | 5.0.0 | 5.0.1-draft.1 | `maintenance/part05-5.0.1-candidate` (e52aac2) | 18 |
| 6 Content protection | 5.1.0 | 5.1.1-draft.1 | `maintenance/part06-5.1.1-candidate` (5f6969d) | 21 |
| 7 Video | 5.1.0 | 5.1.1-draft.2 | `maintenance/part07-5.1.1-candidate` (57239b1) | 13 |
| 10 Events | 5.0.0 | 5.0.1-draft.1 | `maintenance/part10-5.0.1-candidate` (62f2fa5) | 34 |

You decide four points.

**8.1, approve the candidates.** Approving one means agreeing that none of its rows changes
normative meaning. Alternatives: approve now; first add the remaining language defects of Parts 1
and 5 as a draft.2; hold. **Recommended: approve the five as they are**, and put the language
defects into the next versions.

**8.2, confirm two items that were kept.**

(a) E-P5-1, Part 5 clause 5.7.2, Table 5 (`#ad-if5-media-presentation-requirements`). The row
`@availabilityTimeOffset` is indented as a Period attribute, but Period has no such attribute in
the MPD schema, and clause 5.7.3 of the same document places it on BaseURL. The candidate indents it
one level deeper, under BaseURL. The "M" then applies to `BaseURL@availabilityTimeOffset`. It
also replaces "clause 0" with the link. Current source, ad content Period row (the slate content
Period row is identical):

<!-- quote: dc8c258:specs/part05-ad-insertion/05-ad-insertion.inc.md -->
```text
    <tr><td style="padding-left:3.7em"><code>@availabilityTimeOffset</code><td>M<td>is set such that the client can download content according to the schedule of the live service. For detailed operations see clause 0.
```

The proposed text changes `padding-left:3.7em` to `5.2em` and "clause 0" to
`clause [[#ad-if5-mpd-proxy-guidelines]]`.

(b) E-P7-d1.9 and E-P7-d1.10, Part 7 clauses 6.3.1 (`#hdr-capability-general`) and 6.3.2
(`#video-metadata-parameter-mapping`). The old "clause 5.5.2" now points to the wrong clause
(Non-scalable LCEVC). The candidate links it by subject to 5.4.2 "HDR video source metadata", as
issue #111 proposes. The same old number in the hdr-dmi row (E-P7-d1.6) is linked to 5.4.3, and
6.3.2 speaks of "SDR and HDR" parameters, which could also mean 5.4 as a whole:

<!-- quote: dc8c258:specs/part07-video/07-video.inc.md -->
```text
This clause provides guidance on how HDR video source metadata parameters specified in clause 5.5.2 <span class=modal-keyword>should</span> be mapped to media capabilities API fields for capability discovery.
```

<!-- quote: dc8c258:specs/part07-video/07-video.inc.md -->
```text
descriptors as defined in clause 5.5.2 <span class=modal-keyword>may</span> be mapped to the corresponding media capabilities API fields
```

Alternatives: confirm both; or name another target (for E-P7-d1.10, 5.4 as a whole).
**Recommended: confirm both.** E-P5-1 follows the document's own 5.7.3, and 5.4.2 is the subject of
both sentences.

**8.3, `Latency@target` in Part 5 Table 5 (ENH-P5-11).** The Use value is the digit "0", and the
description says the target latency "is provided":

<!-- quote: dc8c258:specs/part05-ad-insertion/05-ad-insertion.inc.md -->
```text
    <tr><td style="padding-left:3.7em"><code><b>Latency</b>@target</code><td>0<td>Target Latency is provided
```

The evident intent is the letter "O" (optional). In the same column, however, "0" means "shall be
absent" for elements (SegmentList, EmptyAdaptationSet, UTCTiming), so the correction chooses
between absent, optional and mandatory. Alternatives:

- "O" as a technical erratum of Part 5 now;
- "O" in the next version of Part 5;
- "M".

**Recommended: "O" in the next version of Part 5.** The correction sets the strength of a
requirement, which the errata candidates exclude. A change now would be a technical erratum, like
Q3.

**8.4, publication date of Part 6 v5.1.0.** The change history of the published document says
2025-12-08. The catalogue `publication/parts.yaml` says 2025-12-09, the date on which the PDF file
was made. Part 6 Annex B (`#change-history`):

<!-- quote: dc8c258:specs/part06-content-protection/06-content-protection.inc.md -->
```text
      <td>2025-12-08
      <td>5.1.0
      <td>Publication of version 5.1.0
```

<!-- quote: dc8c258:publication/parts.yaml -->
```text
published: {version: 5.1.0, date: 2025-12-09,
```

**Recommended: 2025-12-08**, the document's own statement. Correct `publication/parts.yaml`.

**Consequences.** After approval, the errata stream sets the status, and each erratum is released
by the release procedure (Q6), one part at a time. Implementers see corrected links and text and no
changed requirement. The repository validators of Parts 5 and 10 are not affected. The four
unused Part 6 draft source files leave the published Part 6 folder (category 1 item 1.4). The Part
10 technical erratum (Q3) is a separate decision.

**Blocks:** errata.

### Q9. External filings and coordination: one approval

*Labels: decisions F-01 to F-05, R-03 and T-17 item 2.*

**Issue.** Nothing has been filed. Each item below needs your approval, and drafts exist for all of
them. Note: the list numbers T-03, T-05 and so on in row F-03 are entries of the *tool defect list*
(open-question record section 7). They are not the decisions T-03, T-05.

| Item | What it is, in words | Recommended |
|---|---|---|
| F-01, MPEG questions | Four questions to MPEG on ISO/IEC 23009-1 and 14496-12. **M-1:** is the `prft` `media_time` a time before or after the edit list of the track? (high priority; FFmpeg and GPAC disagree, by up to 85 ms.) **M-2:** which `prft` `flags` value corresponds to ProducerReferenceTime `@type` `application`? (low.) **M-3:** may `$Time$` and `$Number$` appear in one template? (only if V-08 of Q4 is unclear.) **M-4:** do the MPD update constraints apply to the update that makes a dynamic MPD static? (low.) Plus two Part 11 questions: `@contentType` "meta" (Q3), and the reference point of the `#t=` MPD anchor with `Period@start` | Send M-1 with the two Part 11 questions now; M-2 and M-4 at low priority; hold M-3 for V-08 |
| F-02, F-03, tool defects | Four Campaign 10 tool defects: a Conformance Software subsegment check that tests only the reference type; a dashcheck message error for `@availabilityTimeOffset`="0"; no dashcheck finding for Segments after the Period end; Schematron `@profiles` subset rules that use string containment. Eight coverage requests. The earlier unfiled drafts: SegmentTemplate merging, an empty-Period Schematron rule, a `Period@profiles` requirement, dashcheck not reading ProducerReferenceTime per Representation or Period-level ServiceDescription, FFmpeg `UTCTiming` escaping, Resync rules, `$Time$` with `@duration`, FFmpeg negative `prft` time, GPAC 64-bit truncation | Only within the existing coordination threads DASH-IF-Conformance #794 and dashcheck #26, after a reply there; FFmpeg and GPAC reports separately |
| F-04, upstream errata | E-L2V-1: the Period timing formula of the DASH-IF live-to-VoD guideline subtracts media times from MPD times. Its example gives 3690 s instead of 90 s. E-TM-1: the Timing Model names `tkhd` instead of `mdhd` for the timescale, and the largest time value is 2^53 − 1, together with the "exceeding 2^53" bound of recommendation 2.27 | File both; patches are ready |
| F-05, T-17 item 2, registry | DASH-IF registry entries for the three IOP v5 identifiers: low-latency `http://www.dashif.org/guidelines/low-latency-live-v5`, `dash-if-ondemand` and `dash-if-mixed`. None is listed (checked 2026-12-24) | Submit after you accept recommendation 2.15 |
| R-03, Part 7 author | Part 7 "subclause 5.1" and "subclause 5.2" do not name the document they refer to, and other cases of issue #111 | Ask the Part 7 author |

**Specification background.** Part 4, clause 5.5.1 (`#ll-so-general`), the identifier to register:

<!-- quote: dc8c258:specs/part04-live-low-latency/02-low-latency.inc.md -->
```text
A Media Presentation that follows a DASH-IF [=Low-Latency Service Offering=]
according to this specification <span class=modal-keyword>should</span> be signalled with the `@profiles`
identifier `http://www.dashif.org/guidelines/low-latency-live-v5`.
```

**Alternatives.** Approve the "Recommended" column as a whole, or strike items.

**Recommendation:** approve the column as a whole.

**Consequences.** None in the repository, apart from status lines in the open-question record after
filing. Answers from MPEG may later change the interim rules of Part 2 and Part 4, which are marked
as such. Tool maintainers may fix their tools. The registry entry makes the identifiers
discoverable.

**Blocks:** nothing. Can be deferred.

### Q10. Sending the candidate to Working Group review

*Labels: decision R-06, with P-09 (remove the "Open Issues and Work Items" clauses) and R-04
(revision numbers).*

**Issue.** The consolidated candidate is on draft PR #131, which supersedes PRs #125 and #127 to
#129. WG review needs three things:

1. your decision on the 38 recommendations (section 3);
2. the removal of the numbered "Open Issues and Work Items" clauses of Parts 2, 3 and 11, and their
   Issues Index (recommendation 2.32);
3. the revision bump of each candidate part (recommendation 2.35).

It does not need Q1 to Q9, except Q4 if you want V-08 and V-09 done first.

**Specification background.** Part 2, "Open Issues and Work Items" (`#open-issues`). Parts 3 and 11
carry the same comment:

<!-- quote: dc8c258:specs/part02-core-cmaf/01-core-cmaf.inc.md -->
```text
<!-- Publication (campaign 10, publication-review PR-10): this clause is a drafting aid and is removed before WG review; its open items are tracked in docs/editor-candidate/OPEN-QUESTIONS.md. -->
```

Current revisions at `dc8c258`: Part 2 0.5, Part 3 0.4, Part 4 0.7 (change history 0.7.1), Part 11
0.2, Part 12 0.11, Part 13 0.4.

**Alternatives.**

- **A.** Accept the recommendations, merge `campaign11/recommendations`, remove the clauses, bump
  the revisions, then mark PR #131 ready and request review.
- **B.** Wait for Q4 first.

**Recommendation: A.** The remaining interim rules are marked as such and can be reviewed as they
are:

- `$Time$` with `$Number$`;
- the `@profiles` subset;
- the multi-Period `Latency@referenceId` (Q2);
- the residual ISO update-constraint question of the live-to-VoD transition;
- edit lists with `prft`.

**Consequences.** One more commit on the integration branch: the clauses removed, and the revisions
of Parts 2, 3, 4 and 11 set to their review versions, with rows for Parts 12 and 13. PR #131 is
marked ready and closes #125 and #127 to #129. Nothing is merged into `main` and nothing is
deployed. Implementers and tool authors can then comment through the WG.

**Blocks:** WG review.

## 3. The 38 recommendations (approval table)

Each recommendation is backed by evidence, and you can accept them together. **Type** says what
accepting does to the specifications:

- **Editorial:** no normative change. Confirmations and deferrals are in this type, because they
  change nothing now.
- **Substantive technical:** changes or adds a requirement, a value or a checked behaviour.
- **Publication/process:** publication, legal or working procedure. No requirement on content or
  players.

**Kind** says whether there is a text change, and where it is:

- **Text change:** a commit on `campaign11/recommendations`.
- **Publication stream:** already in the integration branch through `campaign11/publication`
  d9d572b (merge 5596cff).
- **Confirmation:** no change.
- **Deferral:** no change now; it goes to a later version or step.

<!-- BEGIN RECOMMENDATIONS TABLE -->
| # | Title | Type | Kind | Part and clause | Change in one sentence | Evidence or source | Implemented in |
|---|---|---|---|---|---|---|---|
| 2.1 | Confirm the seven editor-resolved Part 11 requirements *(T-01)* | Editorial | Confirmation | Part 11: P11-R019 (thumbnail descriptor on each Representation), R023 (no Initialization Segment), R026 (tile timing), R030 (CMCD), R031, R032 (Content Steering), R033 (URL parameters) | No text change; the seven stay editor-resolved and are normative in Part 12. | Editor direction A and instruction B; IOP v4.3 thumbnail example; both validators and dash.js read the descriptor on the Representation | none needed |
| 2.2 | MPD Patch by reference to ISO/IEC 23009-1 only *(T-02)* | Editorial | Confirmation | Part 11 `#mpd-patch`, P11-R029 | No text change; P11-R029 (complete MPD also offered) stays open, and P12-11-MAN-07 stays experimental. | No published DASH-IF MPD Patch profile; the DASH-IF draft MPD Patch 0.1 is unpublished | none needed |
| 2.3 | Thumbnail Adaptation Sets may omit `@timescale` and `@codecs` *(T-04)* | Substantive technical | Text change | Part 2 5.3 `#cmaf-exceptions` item 4 (new P2-R216); Part 2 validator | Adds two "may" permissions (Segment duration then in seconds); the validator no longer reports P2_CODECS_MISSING or P2_TIMESCALE_MISSING for Thumbnail Tile Representations; new P12-2-MPD-91 (agreed, permission). | IOP v4.3 6.2.6 text and example; dashcheck exempts images from `@codecs` | cc58128 |
| 2.4 | Keep the class rule for the 2026-schema checks (CMCD, Content Steering) *(T-05)* | Editorial | Confirmation | Part 12 statements P12-11-CLI-03, P12-11-MPD-14, P12-11-CLI-04 | No change; the class stays editor-resolved, as applied. | Class rule of Part 12; no local validator check exists for them | none needed |
| 2.5 | Part 11 plausibility codes stay without a Part 12 statement *(T-06)* | Editorial | Confirmation | Part 11 validator information codes (image without descriptor, grid not divisible, JPEG size, unspecified scheme) | No change; same treatment as the plausibility codes of Parts 2 to 4. | `docs/reconciliation/part12/code-links.csv` | none needed |
| 2.6 | `SegmentTemplate@duration` with a SegmentTimeline: "should not" becomes "shall not" *(T-07)* | Substantive technical | Text change | Part 2 6.4.2.8 `#explicit-addressing`, P2-R212 | Keyword raised, class agreed; Issue replaced by a Note; validator code P2_TIMELINE_WITH_DURATION from warning to error; P12-2-MPD-86 normative (content that got an observation now fails). | DASH-IF Timing Model normative definition of explicit addressing; Conformance Software and dashcheck report an error; Shaka uses the timeline | 7eb986f |
| 2.7 | Mixed on-demand content lists `dash-if-mixed` on each Adaptation Set *(T-08)* | Substantive technical | Text change | Part 3 4.11 `#mixed-on-demand` (new P3-R041); Part 3 examples and validator | New "shall": the `@profiles` that carries the structure identifier also contains `http://dashif.org/guidelines/dash-if-mixed`; Note; open-question row removed; examples updated; new error P3_MIXED_IDENTIFIER_MISSING; new P12-3-MPD-23 (editor-resolved, error). | IOP v4.3 2.4.2 (without it every Adaptation Set drops out of the mixed check) | baa3b3c |
| 2.8 | `prft` flags correspond to `@type` as in r8 *(T-10)* | Substantive technical | Text change | Part 4 5.5.3.1 `#ll-prft-linkage` (meaning of P4-R258) | Flags 0 for `encoder` and 24 for `captured`; flags 1 no longer counts as `encoder`; the Issue is narrowed to `application`. The P4-R258 sentence is unchanged but its meaning changes; no validator reads the flags today. | DASH-IF CR r8 9.X.6.2.3 and 9.X.6.3.2 (agreed); FFmpeg, mp4ff and dash.js agree on 0 and 24 | 853c0e4 |
| 2.9 | ServiceDescription levels, and at most one per Scope *(T-11 items 1, 2)* | Substantive technical | Text change | Part 4 5.6 `#ll-client` and 5.5.2 `#ll-so-requirements` (new P4-R279) | States that an MPD-level description applies to the whole presentation and a Period-level one to that Period (ISO precedence: clause to be verified); new "should": at most one without Scope and one per Scope at each level; warning P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS; P12-4-MPD-87 experimental. | DVB-DASH TS 103 285 V1.4.1 10.20.3; dash.js takes the last, Shaka the first | 0af8a94, 6aa3268, 41c542b |
| 2.10 | `Latency@target` or `MPD@suggestedPresentationDelay` *(T-12)* | Substantive technical | Text change | Part 4 4.4.9 `#presentation-delay` (new P4-R277) | The Issue is replaced by a client "should"/"should not": in low-latency mode at the live edge follow `Latency@target`, otherwise the suggested presentation delay; Note; P12-4-CLI-76 experimental. | r8 9.X.5 points to DVB-DASH 10.20.4; DVB-DASH 10.9.2 and 10.20.1; dash.js precedence; Shaka converges to the target | fe092b9 |
| 2.11 | Live MPD becoming static at the same URL: cite IOP v4.3 4.6.4 *(T-13)* | Editorial | Text change | Part 4 4.10.4 `#live-to-vod-transition` (P4-R240) | One citation added and the Issue narrowed to the ISO/IEC 23009-1 update constraints; no requirement changes. | IOP v4.3 4.6.4 (agreed) and the live-to-VoD guideline permit the on-demand modifications at the type change | 381a058 |
| 2.12 | Availability time offset applied to a Segment only up to its own duration *(T-14)* | Substantive technical | Text change | Part 4 5.5.5 `#ll-chunked-as` (new P4-R278) | The Note becomes a client "should not": do not request a Segment shorter than the effective `@availabilityTimeOffset` before the wall-clock time of its earliest presentation time; shorter Note; P12-4-CLI-77 experimental. | r8 9.X.4.2 (P4-R260); DVB-DASH 4.2.9 limits the offset to the Segment duration; GPAC clamps | 7bac821 (commit subject wrong) |
| 2.13 | First Period of a dynamic MPD shall have `Period@start` *(T-15)* | Substantive technical | Text change | Part 4 4.4.6 `#live-so-requirements` (new P4-R276) | New "shall" (agreed); Note extended; new error P4_FIRST_PERIOD_START_MISSING with a per-rule example; P12-4-MPD-86 normative (agreed, error). | IOP v4.3 Table 8 ("Mandatory for the first Period") and Table 13; dash.js skips such a Period; the Conformance Software rule exists but is commented out | 31bf770 |
| 2.14 | Latency control across Period boundaries *(T-16)* | Substantive technical | Text change | Part 4 5.5.2 (new P4-R280) and 5.6 (new P4-R281, P4-R282) | Client "should" continue latency control and "may" apply the new Period's parameters from its start; service "should" keep the ServiceDescription parameters equal across a seamless boundary; P12-4-CLI-78, -79 and P12-4-XV-48 experimental. | DVB-DASH 10.20.4 and 11.18.3; dash.js and Shaka behave so | 32fcbd8 |
| 2.15 | Low-latency identifier used exactly as written, with `www.` *(T-17 items 1, 4)* | Editorial | Text change | Part 4 5.5.1 `#ll-so-general`; Part 13 record `profile-dashif-low-latency` | Sentence without a keyword: the identifier is used exactly as in r8, compared as a string, and no variant without `www.` is defined; Part 13 records that it is not registered. | livesim2, GPAC and the Conformance Software use the exact string; the DASH-IF registry lists none of the three IOP v5 identifiers (checked 2026-12-24) | f479130, 0a122f2 |
| 2.16 | ISO restatements stay "agreed"; their specific claims are checked before publication *(T-18)* | Publication/process | Text change | Part 12 `#conformance-check-classes`; verification task V-01 | Sentence without a keyword on the basis of the agreed class; checking the five restatements P2-R111, R112, R189, R191, R197 against the cited edition becomes a publication gate (the check itself is Q4). | Definition of "agreed" in the editor directions | 51a3d9c |
| 2.17 | Part 12 follow-ups of the accepted answers *(T-20)* | Substantive technical | Text change | Part 12 catalogue, crosswalk, ledger and generated tables | Ten new Part 12 statements and P12-2-MPD-86 at revision 2, generated by `part12_catalogue.py` sync and generate with IDs from the append-only ledger. | Handoff list of the Campaign 10 questions report | in each commit of 2.3 to 2.16 |
| 2.18 | Eight features marked "not supported in IOP v5" *(T-21)* | Editorial | Confirmation | Part 13 (revision 0.4): mpd-metrics, period-subset, switching-signalling, media-stream-structure, content-popularity-rate, index-range-exact, mpd-chaining, nonlinear-playback | No change; each already has a one-line rationale. | Campaign 10 feature-coverage report, section 2 | none needed |
| 2.19 | `group` is external (ISO/IEC 23009-1 meaning) *(T-22)* | Editorial | Confirmation | Part 13 record `group` | No change. | Same report, section 7 | none needed |
| 2.20 | Part 13 status rule: "should" is constrained, delegation is supported *(T-23)* | Editorial | Confirmation | Part 13 (21 statuses) | No change. | Same report, section 7 | none needed |
| 2.21 | Keep the Part 13 records `varsub` and `request-params` separate *(T-24)* | Editorial | Confirmation | Part 13 | No change, so that their identifiers stay stable. | Stable-identifier rule of Part 13 | none needed |
| 2.22 | Part 2 coverage gaps go to the next Part 2 revision *(T-25)* | Editorial | Deferral | Part 2 (switching-set alignment once, xlink rules, bitstream switching, `ExtendedBandwidth`) | No change now; kept as work item OQ-22. | No DASH-IF text or interoperability problem known | none needed |
| 2.23 | Part 5 ad content identifier wording and Part 6 ContentProtection placement: next editions *(T-26)* | Editorial | Deferral | Published Parts 5 and 6 | No change now. | Published parts; enhancement lists of the errata stream | none needed |
| 2.24 | Part 7 "should conform to CMAF media profiles" to "shall": next Part 7 version *(T-27)* | Editorial | Deferral | Published Part 7 (ENH-P7-1) | No change now; a changed requirement cannot be an erratum. | Errata principle | none needed |
| 2.25 | Part 1 description of Part 11 (5.4.11): next Part 1 version *(T-29)* | Editorial | Deferral | Published Part 1 (ENH-P1-3) | No change now; the published sentence is correct, because Part 11 0.2 covers query and token mechanisms. | Part 11 0.2 (D-P11-11); erratum candidate E-P1-5 closed | none needed |
| 2.26 | Part 1 Annex A (missing Table A.2, identifiers): next Part 1 version *(T-30)* | Editorial | Deferral | Published Part 1 Annex A | No change now; new content goes into the next version with the registry entry (Q9). | New content cannot go into an erratum | none needed |
| 2.27 | Timing Model "exceeding 2^53" bound: for the Timing Model editor *(T-31)* | Editorial | Deferral | DASH-IF Timing Model (external) | No IOP v5 change; Part 2 already uses 2^53 - 1; it travels with the Timing Model erratum (Q9). | Part 2 `#timing-model-differences` | none needed |
| 2.28 | Permanent base address `https://dashif.org/IOPv5/` *(P-01)* | Publication/process | Confirmation | `publication/parts.yaml` `site` | Records your decision of 2026-12-25. | Decided by the editor | already in `dc8c258` |
| 2.29 | Independent versioning per part; drafts named `5.x.y-draft.N` *(P-02)* | Publication/process | Publication stream | `docs/publication/architecture.md` "Status and version"; catalogue and template | Records the decision of 2026-12-25 and the draft naming; Part 1 Annex Z.3 still describes the old scheme and needs WG agreement in the next Part 1 version. | Semantic versions of the published parts; one counter per part | `campaign11/publication` d9d572b (merge 5596cff) |
| 2.30 | Web editions carry the title of the version they reproduce *(P-04)* | Publication/process | Publication stream | Catalogue titles of Parts 5 and 6; home page | "Ad Insertion in DASH" and "Content Protection" on the web editions; the new titles come with the next versions. | Published PDF covers; Part 6 differences record, row 10 | `campaign11/publication` d9d572b (merge 5596cff) |
| 2.31 | Retire the old layout once the template is approved *(P-08)* | Publication/process | Deferral | CI `dist` build; `!Document Status` lines | Step after Q5 and 2.30; the old layout is still built in CI until then. | Publication review PR-16, PR-17 | later step |
| 2.32 | Remove the "Open Issues and Work Items" clauses at WG review *(P-09)* | Publication/process | Deferral | Parts 2, 3, 11 `#open-issues` and the Issues Index | Done as a step of Q10. | Publication review PR-10; each clause carries the comment | step of Q10 |
| 2.33 | Part 13 is an informative companion, not a numbered part *(P-10)* | Publication/process | Confirmation | `publication/parts.yaml`; Part 13 | No change. | Scope, References and Terms clauses already added on that basis | none needed |
| 2.34 | Rerun the dashcheck comparison after its dependency update in the next campaign *(F-06)* | Publication/process | Deferral | Part 12 evidence | No change now. | The Campaign 10 comparison stays valid for its pinned revision | none needed |
| 2.35 | Keep the revision numbers; bump them at WG review *(R-04)* | Publication/process | Confirmation | Change histories of Parts 2, 3, 4, 12, 13 | No change now; the recommendations are listed with "(campaign 11)" under the current revision. The bump is a step of Q10. Part 12 is now 0.11 in `dc8c258`. | Revision numbers mark review states, not campaigns | step of Q10 |
| 2.36 | Do not re-import the campaign 9 snapshot *(R-05)* | Publication/process | Confirmation | Part 12 evidence snapshots | No change; snapshots are imported, never edited. | Campaign 10 Part 12 media report, open item 2 | none needed |
| 2.37 | IPR policy address: each web edition prints the address of its published PDF *(P-06)* | Publication/process | Publication stream | Legal notice of the web editions; `parts.yaml` `legal` | `http://dashif.org/` for Parts 1, 5, 7, 8, 9, 10 and `https://www.dashif.org/` for Part 6; drafts and new versions keep the shared address; DASH-IF confirms before the first release. | Text of the 10 published PDFs (text extraction) | `campaign11/publication` d9d572b (merge 5596cff) |
| 2.38 | Web editions reproduce the cover elements of their published PDF *(P-07)* | Publication/process | Publication stream | Cover and page 2 of the web editions; `specs/_boilerplate/cover-notice.html` | "TECHNICAL SPECIFICATION", postal address and "Important notice" word for word; nothing added to drafts and new versions; Part 10 shows no designation (visual check of its PDF pending). | Page 2 of the 10 published PDFs, word for word | `campaign11/publication` d9d572b (merge 5596cff) |

**Counts.**

| Type | Text change | Publication stream | Confirmation | Deferral | Total |
|---|---|---|---|---|---|
| Editorial | 2 | 0 | 8 | 6 | **16** |
| Substantive technical | 10 | 0 | 0 | 0 | **10** |
| Publication/process | 1 | 4 | 4 | 3 | **12** |
| Total | 13 | 4 | 12 | 9 | **38** |

Substantive technical items: 2.3, 2.6, 2.7, 2.8, 2.9, 2.10, 2.12, 2.13, 2.14, 2.17. Text changes on `campaign11/recommendations`: 2.3, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 2.16, 2.17.

**En-bloc acceptance.**

> "I accept the recommendations 2.1 to 2.38 of the Campaign 11 editor decision document as
> written, and their implementation on branch `campaign11/recommendations` (head 41c542b).
> Excluded: (none / list the numbers)."

**Striking items.** You can exclude any number. An excluded item with a text change is reverted
before the merge: each item has its own commit (column "Implemented in"). 2.17 then follows the
remaining items, and the Part 12 files are regenerated. An excluded confirmation or deferral
becomes an open point again. Excluding 2.29, 2.30, 2.37 or 2.38 means changing the publication
setting concerned (for 2.37 and 2.38, the `legal` switch in `publication/parts.yaml`).

**What merging the branch does.** The coordinator merges `campaign11/recommendations-on-63acb09` (bb3dad5: the reviewed branch `campaign11/recommendations` 41c542b, merged onto the current integration head with the generated files regenerated; it merges without conflicts, see section 6.3) into the
integration branch `integration/editor-candidate-p2-p3-p4-p12`. Nothing goes to `main`, and nothing
is deployed.

- **Requirements.** New requirements P2-R216, P3-R041 and P4-R276 to P4-R282; P2-R212 raised to
  "shall not".
- **Part 12.** Ten new statements and P12-2-MPD-86 normative.
- **Validator codes.** Three new codes (P3_MIXED_IDENTIFIER_MISSING and
  P4_FIRST_PERIOD_START_MISSING, errors; P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS, warning).
  P2_TIMELINE_WITH_DURATION becomes an error.
- **Examples.** Three new per-rule examples, and the Part 3 mixed examples are updated.
- **Change histories.** Rows "(campaign 11)" in Parts 2, 3, 4 and 12.
- **Open questions closed.** OQ-03, OQ-05, OQ-07 (except `application`), OQ-08 items 1 and 2,
  OQ-09 to OQ-14, OQ-18 (policy) and OQ-21.
- **Merge work.** The merge has five conflicts against `dc8c258`, four of them in generated files
  (see the verification notes of the decision document). They are resolved by regenerating with the
  tools, followed by the 15 gates.
<!-- END RECOMMENDATIONS TABLE -->

## 4. Annex: mapping of the 55 original decision identifiers

Category 1 is routine corrections (no decision; section 5). Category 2 is the 38 recommendations
(section 3). Category 3 is the questions (section 2). Four identifiers are split. They are counted
under their main category and listed once: R-01, R-02, T-11 and T-17.

| ID | Subject in words | Cat. | Place in this document |
|---|---|---|---|
| T-01 | Confirm the seven editor-resolved Part 11 requirements (thumbnail descriptor, no initialization, tile timing, CMCD, Content Steering, URL parameters) | 2 | 2.1 |
| T-02 | MPD Patch only by reference to ISO/IEC 23009-1; complete-MPD rule stays open | 2 | 2.2 |
| T-03 | Part 10 `@contentType` "meta" is not schema-valid; which value for timed metadata | 3 | Q3 |
| T-04 | Thumbnail Adaptation Sets may omit `@timescale` and `@codecs` | 2 | 2.3 |
| T-05 | Class of the 2026-schema checks (CMCD, Content Steering) stays editor-resolved | 2 | 2.4 |
| T-06 | Part 11 plausibility codes without Part 12 statements | 2 | 2.5 |
| T-07 | `SegmentTemplate@duration` with a SegmentTimeline becomes "shall not" | 2 | 2.6 |
| T-08 | Mixed on-demand content lists `dash-if-mixed` on each Adaptation Set | 2 | 2.7 |
| T-09 | Whether `dash-if-ondemand` implies the IOP v4.3 3.2.4 presence rules | 3 | Q1 |
| T-10 | `prft` flags correspond to `@type` as in r8 (0 encoder, 24 captured) | 2 | 2.8 |
| T-11 | ServiceDescription levels and multiplicity (items 1, 2); MPD-level `Latency@referenceId` in multi-Period services (item 3); ISO precedence check | 2 + 3 | 2.9 (items 1, 2); Q2 (item 3); Q4 (V-11) |
| T-12 | `Latency@target` or suggested presentation delay | 2 | 2.10 |
| T-13 | Live MPD becoming static at the same URL: IOP v4.3 4.6.4 as source | 2 | 2.11 |
| T-14 | Availability time offset applied to a Segment only up to its own duration | 2 | 2.12 |
| T-15 | First Period of a dynamic MPD shall have `Period@start` | 2 | 2.13 |
| T-16 | Latency control across Period boundaries | 2 | 2.14 |
| T-17 | Low-latency identifier used exactly, with `www.` (items 1, 4); registry submission (item 2) | 2 + 3 | 2.15; Q9 (registry) |
| T-18 | ISO restatements stay "agreed"; a check against the cited edition becomes a publication gate | 2 | 2.16 (policy); Q4 (the check) |
| T-19 | `$Time$` with `$Number$`, and the `@profiles` subset, decided after the ISO reading | 3 | Q4 |
| T-20 | Part 12 follow-ups of the accepted answers | 2 | 2.17 |
| T-21 | Eight features "not supported in IOP v5" | 2 | 2.18 |
| T-22 | `group` is external (ISO/IEC 23009-1 meaning) | 2 | 2.19 |
| T-23 | Part 13 status rule: "should" means constrained, delegation means supported | 2 | 2.20 |
| T-24 | Keep the Part 13 records `varsub` and `request-params` separate | 2 | 2.21 |
| T-25 | Part 2 coverage gaps go to the next Part 2 revision | 2 | 2.22 |
| T-26 | Part 5 ad content identifier wording and Part 6 ContentProtection placement go to the next editions | 2 | 2.23 |
| T-27 | Part 7 "should conform to CMAF media profiles" → "shall" goes to the next Part 7 version | 2 | 2.24 |
| T-28 | Part 4 live-to-VoD: sentence stating the `Period@start` values that follow from the durations | 1 | Section 5, item 1.1 |
| T-29 | Part 1 description of Part 11 updated in the next Part 1 version | 2 | 2.25 |
| T-30 | Part 1 Annex A (missing Table A.2, identifiers) in the next Part 1 version | 2 | 2.26 |
| T-31 | Timing Model "exceeding 2^53" bound left to the Timing Model editor | 2 | 2.27 |
| P-01 | Permanent base address `https://dashif.org/IOPv5/` (decided 2026-12-25) | 2 | 2.28 |
| P-02 | Independent versioning per part (decided 2026-12-25); draft naming `5.x.y-draft.N` | 2 | 2.29 |
| P-03 | Series name on covers | 3 | Q5 |
| P-04 | Web editions carry the title of the version they reproduce | 2 | 2.30 |
| P-05 | Timing Model deprecation notice and forwarding | 3 | Q7 |
| P-06 | IPR policy address in the legal notice of web editions | 2 | 2.37 |
| P-07 | Cover elements of published PDFs reproduced in web editions | 2 | 2.38 |
| P-08 | Retire the old layout after the template is approved | 2 | 2.31 |
| P-09 | Remove the "Open Issues and Work Items" clauses at WG review | 2 | 2.32 (step of Q10) |
| P-10 | Part 13 is an informative companion, not a numbered part | 2 | 2.33 |
| P-11 | Repository protection, approvers and scope of the first release | 3 | Q6 |
| F-01 | MPEG clarification questions M-1 to M-4 and two Part 11 questions | 3 | Q9 |
| F-02 | Campaign 10 tool defects and coverage requests | 3 | Q9 |
| F-03 | Earlier unfiled tool-defect drafts | 3 | Q9 |
| F-04 | Upstream errata of the live-to-VoD guideline and the Timing Model | 3 | Q9 |
| F-05 | DASH-IF registry entries for the three IOP v5 identifiers | 3 | Q9 |
| F-06 | Rerun the dashcheck comparison after its dependency update, next campaign | 2 | 2.34 |
| R-01 | Errata candidates: the mechanical corrections (category 1) and their approval (category 3) | 1 + 3 | Section 5, item 1.3; Q8 |
| R-02 | Part 6: unused draft files moved (category 1) and the publication date (category 3) | 1 + 3 | Section 5, item 1.4; Q8 (8.4) |
| R-03 | Ask the Part 7 author about references without a document | 3 | Q9 |
| R-04 | Keep the revision numbers; bump them at WG review | 2 | 2.35 (bump in Q10) |
| R-05 | Do not re-import the campaign 9 snapshot | 2 | 2.36 |
| R-06 | Send the candidate to WG review | 3 | Q10 |
| R-07 | Release rehearsal checks the home-page row of each unreleased draft | 1 | Section 5, item 1.2 |

Count by main category: 4 in category 1 (T-28, R-07, R-01, R-02), 38 in category 2, and 13 in
category 3 (T-03, T-09, T-19, P-03, P-05, P-11, F-01 to F-05, R-03, R-06) in 10 questions.
4 + 38 + 13 = 55. These are the counts of the Campaign 11 review package. The diff review below
changed no category.

## 5. Routine corrections (category 1, for information)

| # | What | State |
|---|---|---|
| 1.1 | Part 4 `#live-to-vod-offering`: a sentence without a keyword states the `Period@start` values that follow from the corrected Period durations (decision T-28) | Applied (f33e194, in `dc8c258`) |
| 1.2 | Release rehearsal: the check of unreleased drafts reads the home-page row of each draft, not a status string that two documents share (decision R-07) | Applied (d4b2b7a, in `dc8c258`) |
| 1.3 | The 105 mechanical corrections of the five errata candidates (decision R-01, corrections) | On the maintenance branches; approval is Q8 |
| 1.4 | The four unused Part 6 draft source files leave `specs/part06-content-protection/` (decision R-02, files) | On the Part 6 maintenance branch; approval is Q8 |

## 6. Verification and review notes

### 6.1 Quotation check

<!-- BEGIN VERIFICATION -->
25 quotations of specification and repository text were extracted by a script and compared byte for byte (line endings normalised from CRLF to LF) with the files at the named commit; quotations from the published Parts 1, 5, 6, 7 and 10 were compared also at the published baseline `87e50e9`. Comparisons: 33; mismatches: **0**.

| # | Source file | Lines | Result |
|---|---|---|---|
| 1 | `specs/part03-on-demand/01-on-demand.inc.md` | 3 | dc8c258: match |
| 2 | `docs/editor-candidate/c10/questions/OQ-06.md` | 1 | dc8c258: match |
| 3 | `specs/part02-core-cmaf/01-core-cmaf.inc.md` | 1 | dc8c258: match |
| 4 | `specs/part04-live-low-latency/02-low-latency.inc.md` | 4 | dc8c258: match |
| 5 | `specs/part04-live-low-latency/02-low-latency.inc.md` | 4 | dc8c258: match |
| 6 | `specs/part10-events/10-events.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 7 | `specs/part10-events/10-events.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 8 | `specs/part10-events/10-events.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 9 | `specs/part11-additional-technologies/11-additional-technologies.inc.md` | 5 | dc8c258: match |
| 10 | `specs/part02-core-cmaf/01-core-cmaf.inc.md` | 1 | dc8c258: match |
| 11 | `specs/part02-core-cmaf/01-core-cmaf.inc.md` | 1 | dc8c258: match |
| 12 | `docs/editor-candidate/c10/questions/OQ-02.md` | 1 | dc8c258: match |
| 13 | `docs/editor-candidate/c10/questions/OQ-04.md` | 1 | dc8c258: match |
| 14 | `docs/publication/architecture.md` | 1 | dc8c258: match |
| 15 | `publication/parts.yaml` | 1 | dc8c258: match |
| 16 | `docs/publication/safety.md` | 4 | dc8c258: match |
| 17 | `specs/part02-core-cmaf/01-core-cmaf.inc.md` | 5 | dc8c258: match |
| 18 | `specs/part05-ad-insertion/05-ad-insertion.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 19 | `specs/part07-video/07-video.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 20 | `specs/part07-video/07-video.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 21 | `specs/part05-ad-insertion/05-ad-insertion.inc.md` | 1 | dc8c258: match; 87e50e9: match |
| 22 | `specs/part06-content-protection/06-content-protection.inc.md` | 3 | dc8c258: match; 87e50e9: match |
| 23 | `publication/parts.yaml` | 1 | dc8c258: match |
| 24 | `specs/part04-live-low-latency/02-low-latency.inc.md` | 3 | dc8c258: match |
| 25 | `specs/part02-core-cmaf/01-core-cmaf.inc.md` | 1 | dc8c258: match |

Quotations inside the proposed wordings that are not marked as quotations (drafted text, and the before/after cells of Q3) are not part of this check; their "before" text is the same as the checked quotations. Clause numbers of the candidate parts are those recorded in the requirement inventories (`docs/reconciliation/partNN/requirements.yaml`) at `dc8c258`; Bikeshed numbers them at build time.
<!-- END VERIFICATION -->

### 6.2 Classification check against the diffs

All commits of `campaign11/recommendations` (`dc8c258...campaign11/recommendations`, 15 commits)
were read against the type assigned in section 3. The review package assigns no type to the 38
items, so no category changed (4 / 38 / 13 as in the package). Notes:

- **2.8 (`prft` flags) is substantive.** The package says that the sentence of P4-R258 is
  unchanged, and that no repository validator reads `prft` flags. Both are true. The meaning of
  "corresponding flags" changes, however: `flags` 1 no longer counts as `encoder`, and the stated
  conformance behaviour changes from "0 and 1" to "0". It is therefore classified substantive.
- **2.17 (Part 12 follow-ups) is substantive.** It is generated mechanically, but it adds ten Part 12
  statements and moves P12-2-MPD-86 to normative, which changes checked behaviour.
- **2.11 and 2.15 are editorial.** The diffs add a citation and narrow an Issue (2.11), and add a
  sentence without a keyword (2.15). No keyword, value or check changes.
- **2.16 is publication/process.** It adds a Part 12 sentence without a keyword about how
  conformance classes are based, and it makes the ISO check a publication gate.
- **New Part 12 statements: one is not experimental.** `recommendations-commits.md` says that all
  new statements of editor-resolved recommendations are experimental. P12-3-MPD-23 (recommendation
  2.7, mixed identifier) is in fact editor-resolved and an error, so it is normative. This matches
  the package text of 2.7 (new error code) but not the general sentence. The others
  (P12-4-MPD-87, P12-4-CLI-76 to -79, P12-4-XV-48) are experimental. P12-2-MPD-91 (2.3, a
  permission) and P12-4-MPD-86 (2.13) are agreed.
- **Commit subject of 7bac821 (2.12) is wrong.** It reads "single latency target across Periods".
  The change is the client limit of the availability time offset per Segment. History is not
  rewritten.

### 6.3 Merging `campaign11/recommendations` is not a clean merge

A trial merge with `git merge-tree` of `dc8c258` and `campaign11/recommendations` (41c542b), which
touches no branch, reports **5 conflicts**:

- `docs/editor-candidate/feature-inventory-review.csv`;
- `docs/reconciliation/part12/crosswalk.csv`;
- `specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md`;
- `specs/part12-conformance-reference-tools/03-change-history.inc.md`;
- `specs/part13-feature-inventory/02-inventory-tables.inc.md`.

The branch starts from `campaign11/decisions` (d672e08). The integration branch has since moved
Part 12 to revision 0.11 (4b359f6, 0aa71d4). Four of the files are generated, and the coordinator
must regenerate them with their tools (`part12_catalogue.py` sync and generate,
`feature-inventory-review.py`) rather than resolve them by hand. The Part 12 change-history row
"0.10.1 (campaign 11)" of the branch must be placed after the 0.11 row of the integration branch.
**Resolved after this section was written.** Branch `campaign11/recommendations-on-63acb09`
(bb3dad5) is that merge, done in advance: the 5 conflicts resolved, the generated files
regenerated, the branch's Part 12 change-history row renumbered "0.11.1 (campaign 11)" after the
0.11 row (Revision stays 0.11), all 15 gates passed, and `git merge-tree` against the integration
head reports 0 conflicts. Accepting the recommendations is therefore one clean merge of that
branch (report: `recommendations-port-report.md` on the branch).

## 7. Further items from the independent final review

The independent final review of the integrated candidate (report
`docs/editor-candidate/c11/final-review-report.md`, branch `campaign11/final-review`) found 23
items. It fixed 3 straightforward defects (stale Part 12 identifiers and comparison records), and
12 were no defect. The five below need your decision, followed by one item from the release simulation (R-1). They came after the ten questions were
written, so they are listed here and not counted among Q1 to Q10. The suggested answers are the
coordinator's, not the reviewer's: the reviewer gave options only.

| Item | Issue in words | Options | Suggested | Blocks |
|---|---|---|---|---|
| FR-01 | **Trick modes after live-to-VoD conversion.** Part 4 `#live-to-vod-offering` P4-R230 (shall, agreed, from the DASH-IF live2vod document) requires that the on-demand MPD keeps the live Segment template variables. Part 11 `#trick-mode-live-to-vod` P11-R016 (should, agreed, from IOP v4.3 4.10) says Trick-Mode Adaptation Sets should use one Segment per Period with indexed addressing after the conversion. Both cannot hold for a re-packaged trick-mode Representation. | (a) Scope P4-R230 to Representations whose live Segments are reused. (b) Scope P11-R016 to trick-mode Representations that are re-packaged; otherwise they keep the live template. (c) Keep both and add a Note naming the precedence. | (b): it limits the weaker, older *should* to the case where it makes sense and leaves the conversion rule of Part 4 intact. | Nothing; can be a WG review comment |
| FR-02 | **New InbandEventStream in an MPD update.** Published Part 10 `#inband-mpd-update` allows an MPD update to add an InbandEventStream. Part 4 `#live-mpd-update-constraints` P4-R273 (shall, agreed, from IOP v4.3 4.4.3.3) requires that a Representation of an existing Period keeps functionally equivalent elements. | (a) Part 4: add that an InbandEventStream may be added to an existing Period, as Part 10 permits. (b) Read Part 10 as applying to new Periods only, and record an enhancement for the next Part 10 version. (c) Ask the ISO/IEC 23009-1 question first (clause unverified). | (a): Part 4 is the draft, Part 10 is published; aligning the draft avoids contradicting a published part. | Nothing for WG review; should be settled before Part 4 is published |
| FR-03 | **Class of 20 Part 12 statements.** Part 12 says a statement takes its class from the status of the requirement it checks. For 19 Part 4 requirements that Part 4 records as editor-resolved (P4-R061, R083, R106, R113 to R115, R143, R156, R202, R213, R220, R232, R234, R241 to R243, R260, R261, R264), the 20 statements are classed "agreed", because the catalogue tool reads the source agreement field instead of the Part 4 status. Both classes are normative, so no check result changes; the class counts of Part 12 do. | (a) Fix the tool so that the class follows the Part 4 status; the 20 statements become editor-resolved, each with its direction and a new revision. (b) Keep "agreed" and change the Part 4 status of those requirements to agreed where the change was editorial. (c) Leave as is and record the exception in Part 12. | (a): it applies Part 12's own rule; a tool fix plus regeneration. | Nothing; before WG review is better, because Part 12 reports the counts |
| FR-04 | **Thumbnails in on-demand content.** Part 3 `#ondemand-profile` (P3-R016, P3-R017) requires indexed addressing for content that claims the DASH-IF on-demand profile. Part 11 `#thumbnail-tile-signalling` (P11-R022, P11-R023) requires `SegmentTemplate` with `$Number$` for Thumbnail Tile Adaptation Sets. No text says how the two combine. | (a) A Note in Part 3 or Part 11: a Thumbnail Tile Adaptation Set in such content signals its own `@profiles` and is not part of the on-demand claim. (b) Exempt Thumbnail Tile Adaptation Sets from P3-R016 explicitly. (c) Defer to the next revision of Part 3. | (a): informative, consistent with per-Adaptation-Set `@profiles`, no requirement changes. | Nothing |
| FR-05 | **Part 7 web edition, Annex A "Document Status".** The web edition has a "Document Status" subclause in Annex A with an open-issues table and a *may* sentence. The published 5.1.0 PDF has no such subclause, and the comparison records do not list it as a deliberate difference. | (a) Record it as a deliberate informative addition of the web edition. (b) Remove it, so that Annex A is the published change history only; the open issues stay in the issue tracker. | (b): a web edition reproduces the published text. | Release of the Part 7 web edition |
| R-1 | **Confirm web editions before the first release.** Found by the release simulation. After the first release every published version has a fixed folder on the site that holds its PDF. The settled rule "published version folders never change" then refuses to add a confirmed web edition to that folder later; a later confirmation needs a new patch version (for example 5.0.1). | (a) Confirm, before the first release, the web editions you want on the site as confirmed (Published) editions. (b) Release the published parts with PDF only first, and publish web editions later as patch versions. | (a) for the parts whose web edition you can confirm now (Part 7 5.1.0 was used in the simulation); (b) for the others. This is part of the first-release question (Q6). | First release (scope) |

Two smaller items were handed over and are not decisions: the stored comparison tables of the
published parts still list the IPR address row as "changed" (it is now identical; regenerating
the tables changes many other rows, so it needs its own check), and the summary rows of OQ-16 and
OQ-17 in the open-questions register were updated (done, commit `cbf3298`).
