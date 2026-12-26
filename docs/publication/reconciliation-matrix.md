# Reconciliation matrix: published versions and authoring sources

## Status on 2026-12-21

All seven published parts now carry the text of their published version, on the branch `restructure/repository-layout`. No published sentence with a requirement word is missing. Part 4 has the low-latency requirements of r8 back, except three points that need a decision.

"Changed" covers 16 sentences: the HTTPS address of the IPR policy in six parts, eight with repaired line breaks or generated numbers, and a spelling correction in two sentences of Part 7. Each case is explained in the part's folder.

| Part | Baseline | Requirement sentences: published / identical / changed / missing | Records | Open |
|---|---|---|---|---|
| 1 | 5.0.0 | 46 / 45 / 1 / 0 | [part01](../reconciliation/part01/README.md) | Editor confirms; Annexes Y and Z removed by D3 (Campaign 12; kept in the development candidate); Campaign 12 rerun: 46 / 46 identical, no added text |
| 5 | 5.0.0 | 268 / 264 / 4 / 0 | [part05](../reconciliation/part05/README.md) | Editor confirms; 20 proposals from the earlier draft |
| 6 | 5.1.0 | 152 / 152 / 0 / 0 | [part06](../reconciliation/part06/README.md) | Editor confirms |
| 7 | 5.1.0 | 73 / 68 / 5 / 0 | [part07](../reconciliation/part07/README.md) | Issues #111 to #117 |
| 8 | 5.1.0 | 137 / 135 / 2 / 0 | [part08](../reconciliation/part08/README.md) | Editor confirms |
| 9 | 5.0.0 | 36 / 35 / 1 / 0 | [part09](../reconciliation/part09/README.md) | Editor confirms |
| 10 | 5.0.0 | 131 / 128 / 3 / 0 | [part10](../reconciliation/part10/README.md) | Editor confirms; clause 6.1 seems to lack a "not" |
| 4 | Change request r8 | See the record | [part04](../reconciliation/part04/README.md) | Working Group decides P1, P2 and P5 |
| 2, 3, 11, 12, 13 | none | – | [maturity assessment](../reconciliation/maturity-parts-2-3-11-12-13.md) | First review not possible yet |

Errors in the published texts are kept and listed in each `defects.md`. Text that was only in the earlier drafts is in each `proposals.md`. It is not part of the specification until the Working Group accepts it.

The rest of this page is the assessment made **before** this work. It is kept to show what was changed and why.

# Assessment before the reconciliation

Compared on 2026-12-21: the latest published PDF of each part against the sources at 1a93715. No source was changed.

## Result

| Part | Latest published | Draft follows it? | Published requirement sentences found: same / reworded / not found | Priority |
|---|---|---|---|---|
| 1 Overview | 5.0.0, 2022-06-23 | Partly. Clauses 5.5, 5.6, 6 and Annex A are missing | 0 / 1 / 22 | High |
| 2 Core and CMAF | none | No published version | – | After 8 and 10 |
| 3 On-demand | none | No published version | – | After 2 |
| 4 Live, low latency | none; agreed change request Low-Latency r8, 2020-03-27 | Partly. Low-latency requirements missing or weaker | 12 / 25 / 154 | High |
| 5 Ad insertion | 5.0.0, 2021-11-29 | Partly. Shortened and rewritten, with new requirements | 26 / 69 / 127 | High |
| 6 Content protection | 5.1.0, 2025-12-09 | **Yes**, apart from small additions | 107 / 4 / 2 | Quick win |
| 7 Video | 5.1.0, 2026-11-24 | **Yes**, checked by hand | 31 / 19 / 2 | Done |
| 8 Audio | 5.1.0, 2024-03-12 | **No.** Written from an older draft | 1 / 2 / 109 | Highest |
| 9 Text | 5.0.0, 2022-01-04 | Mostly, but mixed with older text that contradicts it | 5 / 10 / 6 | Medium |
| 10 Events | 5.0.0, 2023-01-26 | **No.** Written from an older draft | 0 / 0 / 75 | Highest |
| 11 Additional functionalities | none | No published version; outline only | – | Low |
| 12 Conformance and tools | none | No published version | – | With each part |
| Feature inventory | not a part | Candidate informative companion. Stays outside the 12 parts | – | – |

**How to read the numbers.** A script looks for each published sentence with shall, should, may, must or recommended in the draft, by shared word sequences. "Not found" means that the wording is not there; the rule may still be expressed in other words or in a table. Part 7 shows the error: its content is known to match, yet 19 sentences count as reworded and 2 as not found. The numbers show where to look. They do not replace an editor's check.

## Rule for reconciling

1. The latest published version is the starting point. Its requirements stay unless a change was agreed.
2. Every difference is recorded as one of: agreed change (with a reference), editorial, new proposal, or lost by mistake.
3. New proposals go to the Working Group separately from the reconciliation.
4. For Part 7, the baseline is v5.1.0. Requirements from earlier drafts are not brought back.

## Details by part

### Part 8: Audio

The change history says the text came from an old v5 draft. The published version 5.1.0 was not used.

| Topic | Published 5.1.0 | Draft |
|---|---|---|
| Preselections, next-generation audio (4.3) | Specified | Missing |
| DTS-UHD (`dtsx`, `dtsy`), MPEG-H Baseline profile, MPEG-H multi-stream (`mhm2`) | Specified | Missing |
| CMAF brands for each codec (Table 4-1) | Listed | Missing |
| Client recommendations (6), legacy interoperability points (Annex A) | Present | Missing |
| `Role` on audio Adaptation Sets | Mandatory | Not mentioned |
| `@audioSamplingRate` | Optional | "shall be present" |
| `AudioChannelConfiguration` | 0 to N; refers to ISO/IEC 23091-3 | "shall be present"; refers to ISO/IEC 23001-8 |
| `@lang` | Optional for Adaptation Sets referenced by Preselections | "shall be present on every audio adaptation set" |
| Dolby TrueHD, MPEG Surround, DTS-HD Lossless | Additional formats, with reference to the v4.3 audio amendment | Listed with their own requirements |

Only in the draft: services "shall use only media codecs that are registered in the DASH-IF Codec Registry or explicitly defined in this part". This is a new requirement.

**Action:** convert v5.1.0 to Bikeshed, as was done for Part 7. Then check which draft texts, such as the codec registry clause and the DVB notes, are worth proposing as additions.

### Part 10: Events

As with Part 8, the text came from an old draft. The published version is not even listed in `rag/sources.yaml`.

Missing: client processing (5), inband event authoring (6), most of MPD event authoring (7), combining both kinds of events (8), timed metadata Representations (9). These include dispatch modes, repeating events, early insertion, and the attribute tables.

Only in the draft: MPD validity updates through inband events, which reads as a general rule ("Services shall define `MPD@minimumUpdatePeriod=0`") after an introduction that limits it to services using this method; a DASH Callback clause.

**Action:** convert v5.0.0 to Bikeshed. Check whether the MPD validity text belongs in Part 4.

### Part 1: Overview

| Published 5.0.0 | Draft |
|---|---|
| 5.5 HTTP: server and client requirements, byte ranges, cookies, proxies | Missing |
| 5.6 Features; 6 Interoperability points | Missing |
| 7 DASH-IF Identifiers | Replaced by a longer registry clause with new requirements |
| 5.4 Part descriptions | Shortened |
| Annex A: legacy interoperability points | Missing |
| – | New: "Services and clients shall use only identifiers and codec strings that are registered"; document workflow (Annex A) |

The loss of clause 5.5 explains why the HTTP, cookie and TLS references in Part 1 are cited nowhere. The published text cites RFC 7230 to 7234 and RFC 6265.

**Action:** restore 5.5, 5.6, 6 and Annex A with current references, or record the decision to drop them. The new registry requirement affects all services and needs Working Group agreement.

### Part 5: Ad insertion

The interface structure matches, but much of the text is condensed.

- **Status changed:** the published text calls clause 5.9 (IF-7) "informational only". The draft uses `shall` there, for example for HTTPS addresses and against chained remote references.
- **New:** DASH Callback requirements in IF-6, such as `shall` for sending the request.
- **Shortened or missing:** use cases (4.1), effects at transitions (4.1.7), live and VOD metadata (5.1), packager ingest (5.2), client rules at Period transitions (5.7.4).
- Editor's notes such as "should be checked against the original DOCX/PDF" are still visible.

**Action:** go through the published text clause by clause and restore what was cut. Send the new IF-6 and IF-7 requirements to the Working Group.

### Part 4: Live and low latency

Baseline: the change request "Low-Latency Modes for DASH", r8, marked as agreed. The draft was migrated from a later Part 4 draft that is not in the repository, so some differences may be intended.

- **Likely error:** r8 allows either `SegmentTemplate@duration` with `$Number$`, or `SegmentTimeline` with `$Number$` and `$Time$`. The draft offers "`SegmentTemplate@duration`, or `SegmentTemplate@media` with `$Number$` and `$Time$`", so `SegmentTimeline` is lost.
- **Weaker:** r8 requires (`shall`) a `UTCTiming` element and CMAF chunks that do not overlap. The draft recommends both (`should`).
- **Not found:** rules for `@availabilityTimeOffset` and `@availabilityTimeComplete`, position of `emsg` boxes, alignment of chunks across Representations, latency computation in the client.

For the general live clauses the predecessor is IOP v4.3; `rag/reports/migration-gap-v43-live.md` lists what is still open.

**Action:** correct the `SegmentTimeline` error first. Then compare with r8, and with r9 if it was agreed.

### Part 9: Text

The published structure is there, but clauses 9 and 10 of the draft come from an older text.

- CTA-608/708: the published text requires `Accessibility@value`. The draft says so in one clause and calls it optional in another. The draft also adds `urn:scte:dash:cc:cea-708:2015`.
- The draft allows IMSC1 as a separate XML file. The published version covers CMAF packaging only.
- Missing: the default Role "subtitle" when no value is given.

**Action:** remove clauses 9 and 10, or reduce them to what the published version says.

### Part 6: Content protection

The text matches 5.1.0. Differences: added notes on DVB-DASH, one of them with a new `should`; clause 12 "Migration Notes"; and the wrong version label ("5.0" and "0.1" instead of 5.1.0).

**Action:** correct the version, remove clause 12, and decide on the DVB notes. After that, Part 6 can be the second part, next to Part 7, whose HTML edition matches the published version. Five unused source files still need a decision.

### Part 7: Video

Matches v5.1.0. Open editorial points: [work items for Part 7](../governance/part07-work-items.md).

### Parts 2, 3, 11 and 12: no published version

| Part | Predecessor | Draft |
|---|---|---|
| 2 | IOP v4.3; DASH-IF Timing Model; Part 2 draft | Substantial. Most of the requirement sentences (148 of 162) are not in v4.3, so their origin needs to be recorded |
| 3 | IOP v4.3 clause on on-demand services | Short. 11 of 31 requirement sentences come from v4.3 |
| 11 | IOP v4.3, for example thumbnails and trick modes | Outline |
| 12 | Part 12 draft | Substantial. Depends on the requirements of the other parts |

These parts cannot be "reconciled". They need a normal review before their first publication as 5.0.0.

## Order of work

1. Part 6: version and clean-up.
2. Parts 8 and 10: convert the published versions. Until then, do not send these drafts for review.
3. Part 4: correct the `SegmentTimeline` error, then the low-latency comparison.
4. Parts 1, 9 and 5.
5. Parts 2, 3, 12 and 11: first review.
