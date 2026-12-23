# Part 4: IOP v4.3 migration and gap assessment

## Purpose

This assessment records, subclause by subclause, how the live-service material of DASH-IF IOP v4.3 (clause 4, "Live Services", and the related parts of clause 3) is reflected in the IOP v5 Part 4 working draft. It identifies material that is missing or only partly carried over, assesses whether it is still relevant, and proposes a disposition for each gap. It does not contain specification text. Candidate proposals are described only. None of them has been agreed.

Low-latency operation was not part of IOP v4.3. The low-latency clause of Part 4 is outside the scope of this assessment, except where it covers v4.3 live material.

## Sources and method

| Item | Source |
|---|---|
| IOP v4.3 | DASH-IF Interoperability Points, Version 4.3, 15 November 2018 (public). Text extraction of the published PDF. Page footers read "v4.3", the running header in the table of contents reads "V4.2". |
| Part 4 draft | Repository revision `3cbcab9`, `specs/part04-live-low-latency/`: `00-live-services.inc.md` (LS below), `02-low-latency.inc.md` (LL below) |
| Part 2 draft | Same revision, `specs/part02-core-cmaf/01-core-cmaf.inc.md` (P2 below). This is the baseline text. Proposals still waiting for Working Group decisions are not taken into account. |
| Other parts | Same revision, Part 1 (`02-architecture.inc.md`), Part 3, Part 11 |
| Repository records | `docs/reconciliation/part04/` (comparison with CR r8), `rag/reports/migration-gap-v43-live.md` (earlier machine-generated gap report, checked below), `rag/reports/pr-guidelines-timing-model-integration.md` |

Method:

1. The headings of v4.3 clause 4 were taken from the body text, not from the table of contents. Cross-references that look like headings were removed. 42 units were assessed: 4.1, 4.2 and the 40 third-level subclauses 4.3.1 to 4.11.5. Fourth-level subclauses are named where they matter.
2. **Words** are whitespace-separated tokens. Line numbers and running headers or footers are not counted. Tables, examples and figure labels are counted. **shall / should / may** are occurrences of the lowercase key word, including negated forms. Occurrences of "may" in descriptive prose are counted too, so the "may" figures are upper bounds. **other** counts "must", "required" and "recommended". These are occurrence counts, not sentence counts. A bulleted list under one "shall" counts once.
3. Each unit was compared by reading it against the Part 4 text. Line numbers refer to revision `3cbcab9`.
4. Status values:
   - **carried**: same rules, nearly the same words.
   - **reworded**: same rules, other words or condensed.
   - **partly**: some rules carried, others not.
   - **replaced**: covered by text that comes from the DASH-IF Timing Model guidelines rather than from v4.3. The text may be in Part 4 or in Part 2.
   - **missing**: not covered.
   - **dropped**: intentionally removed, with a repository record cited.

   The Timing Model clauses of Part 4 are availability window, time shift buffer, presentation delay, MPD snapshot validity, adding and removing content, end of live content, and MPD refreshes. They were integrated from DASH-IF Guidelines-TimingModel (`rag/reports/pr-guidelines-timing-model-integration.md`, lines 45–52), not migrated from v4.3.
5. Dispositions for missing or partial material:
   - **candidate Part 4**: a proposal for Part 4.
   - **Part 2**: a common DASH/CMAF rule. It is recorded for Part 2 and not proposed here.
   - **Part 11**: as recorded in the repository.
   - **obsolete**: the reason is given.
   - **needs WG**: the Working Group has to decide.

## Summary

| Status | Units | Words | shall | should | may | other |
|---|---:|---:|---:|---:|---:|---:|
| carried | 1 | 98 | 0 | 1 | 0 | 0 |
| reworded | 4 | 1,494 | 0 | 0 | 14 | 2 |
| partly | 12 | 13,838 | 54 | 65 | 116 | 22 |
| replaced (Timing Model wording, Part 4 or Part 2) | 5 | 1,371 | 0 | 10 | 11 | 2 |
| missing | 17 | 4,978 | 13 | 36 | 68 | 7 |
| dropped (with record) | 3 | 422 | 5 | 0 | 1 | 2 |
| **Total clause 4** | **42** | **22,201** | **72** | **112** | **210** | **35** |

Correction after the review: 4.6.2 is *partly*, not *missing* (see its row). The table above still counts it
as missing; with the correction, *partly* has 13 units and 14,297 words, and *missing* has 16 units and 4,519 words.

Primary disposition of the 29 partial or missing units:

| Disposition | Units |
|---|---:|
| candidate Part 4 | 15 |
| needs WG | 5 |
| Part 11 (repository record) | 4 |
| obsolete | 4 |
| Part 2 | 1 |

Seven further items inside partial units belong in Part 2 as common rules. They are listed in "Items recorded for Part 2" below.

Main findings:

- About 62 % of the clause 4 words (13,838 of 22,201) are in partly migrated subclauses. The Part 4 live clause has about 4,400 words in total, so most of the v4.3 detail is condensed or absent. This is acceptable where ISO/IEC 23009-1 or the Timing Model text now covers it. It is a gap where v4.3 had testable rules: publish-time consistency (4.3.6), permitted MPD updates (4.4.3.3), SegmentTimeline update rules (4.4.3.4), inband MPD validity expiration processing (4.5.2.2, 4.5.3) and live-to-VoD conversion (4.6.2).
- Robust operation (v4.3 4.8, 1,129 words) is almost entirely absent from Part 4. Segment loss and clock drift are covered by Part 2 in Timing Model form, which is stricter than v4.3. HTTP error handling, segment unavailability signalling and redundancy or failover are not covered anywhere. The CR r8 references that point here are unresolved (`docs/reconciliation/part04/proposals.md`, P5).
- One repository record supports an intentional drop: the "simple live" and "main live" operations (4.9). The low-latency clause still uses these terms (LL:1026–1028).
- Five cross-part inconsistencies or source defects were found (see "Contradictions and source defects").

## Per-subclause assessment

Sh/Sd/My = shall/should/may occurrences, as defined in "Sources and method".

| v4.3 clause | Title | Words | Sh/Sd/My | Part 4 location | Status | Disposition and relevance |
|---|---|---:|---|---|---|---|
| 4.1 | Introduction | 224 | 0/0/1 | LS:16–41 | reworded | None. Table 7 ("simple" and "main" live) is replaced by the note at LS:28–33 (see 4.9). |
| 4.2 | Overview Dynamic and Live Media Presentations | 765 | 0/0/8 | LS:43–66 | reworded | None. The three service types are kept as definitions. The function overview is informative. |
| 4.3.1 | Background and Assumptions | 123 | 0/0/1 | LS:70–81 | reworded | None. |
| 4.3.2 | Preliminaries (4.3.2.1 MPD Information; 4.3.2.2 Segment Information Derivation, 4.3.2.2.1–.9) | 2,198 | 5/1/9 | LS:123–168; LS:139–143 carries 4.3.2.2.3 | partly | **Part 2.** The `@duration`-based derivation (4.3.2.2.5, first case), the segment list parameters (4.3.2.2.7: SAST, ASAST, SAET, SD, URL) and URL generation (4.3.2.2.8) are not carried. Part 2 has an open Issue for the segment list computation (P2:655–659). Part 4 needs only the live-specific availability terms (`@availabilityTimeOffset`, time shift buffer), and these are already in LS:214–227. Still relevant as a reference for validators. Recommendation: refer to ISO/IEC 23009-1 rather than restate. |
| 4.3.3 | Service Offering Requirements and Guidelines (4.3.3.1–4.3.3.5) | 2,710 | 6/17/17 | LS:105–117, 170–188; Timing Model LS:238–305 | partly | **Candidate Part 4.** 4.3.3.1 bullets 1–3 are carried (LS:110–117). Bullet 4 (delivery within MBT at `@bandwidth`) is missing and belongs in **Part 2** (P2:1089). 4.3.3.2 parameter guidance (TSB ≥ 4·SDURATION and 6 s, SPD 2–4 × segment duration, MBT) is missing. Still relevant as informative service configuration guidance; candidate Part 4. 4.3.3.3 (accurate `Period@start`, timescale ≤ 90 kHz) belongs in Part 2. 4.3.3.4 (`$Time$` times accurate; `$Number$` with SegmentTimeline within 0.5 s) is missing in Parts 2 and 4: Part 2, linked to P4. 4.3.3.5 MPD Anchor joining: candidate Part 4 (anchors also apply to static presentations, so check with Part 2). |
| 4.3.4 | Client Operation, Requirements and Guidelines (4.3.4.1–4.3.4.5) | 2,294 | 7/12/30 | LS:549–576; Timing Model LS:214–236, 284–305 | partly | **Candidate Part 4.** 4.3.4.1 and 4.3.4.2 are replaced by the Timing Model availability window and presentation delay text. 4.3.4.3 multi-Period client rules (Asset Identifier, period-continuous seamless playout, "shall seamlessly switch") are only partly in P2:711–775: Part 2. 4.3.4.4 is reworded at LS:562–573, with modals strengthened from "may" to "should" (a change to note). 4.3.4.5 client summary (3 shall: single-Period and multi-Period consumption, seamless playout) is missing. Relevant as a client conformance baseline for Part 12: candidate Part 4. |
| 4.3.5 | Additional DVB-DASH alignment aspects | 66 | 0/1/0 | LS:35–41, 277–282, 494–499, 531–533 | partly | **Candidate Part 4** (informative note). The pointers to DVB-DASH on HTTP response codes and live edge are missing. The clause numbers cited by v4.3 (10.8.6, 10.9.2) need checking against the current TS 103 285. |
| 4.3.6 | Considerations on live edge | 263 | 3/2/3 | — | missing | **Candidate Part 4.** The publish-time consistency rules (at PUBT all computed Segments are available; the last S of a non-negative `@r` timeline has SAST < PUBT < SAST + duration) can be checked by a validator. Client back-off after 404 and an author safety margin are also covered. Still relevant, for Part 12 too. |
| 4.4.1 | Background and Assumptions | 382 | 0/0/4 | LS:315–321 | reworded | None. Condensed. |
| 4.4.2 | Preliminaries (MPD information, derivation, special cases) | 433 | 0/0/5 | LS:181–183; Timing Model LS:342–365 | replaced | None. The Period end at NOW + `@minimumUpdatePeriod` is carried. MPD validity is in Timing Model form. |
| 4.4.3 | Service Offering Requirements and Guidelines (4.4.3.1–4.4.3.6) | 1,650 | 12/9/17 | LS:323–340, 367–447; P2:1130–1150, 1284–1296 | partly | **Needs WG.** 4.4.3.1: termination is replaced by LS:424–447. v4.3 adds `@mediaPresentationDuration` where the Timing Model sets a fixed last Period duration; both are valid alternatives. The 2^53 rule is carried in P2:1284–1296. 4.4.3.2 is replaced (LS:342–365). 4.4.3.3 permitted updates (7 shall, per ISO/IEC 23009-1 clause 5.4: ids stable, Representations functionally equivalent, `@availabilityStartTime` and `Period@start` unchanged) is only partly in P2:1130–1150: **Part 2**, which has an open Issue there. 4.4.3.4 (last S `@r` negative, additions compatible with clients that have not updated) is partly in LS:367–375: candidate Part 4. 4.4.3.5 and 4.4.3.6 (`lmsg` brand, last segment number) are missing. Whether `lmsg` signalling is still recommended next to the current ISO/IEC 23009-1 and DVB-DASH mechanisms is a WG decision. |
| 4.4.4 | MPD-based Live Client Operation based on MPD | 424 | 0/4/0 | Timing Model LS:449–470 | replaced | **Candidate Part 4** for one residual rule. The "should" that the client takes MPD delivery and processing delay into account (not the reception time) is missing. Conditional GET is carried (LS:468–470), with an obsolete RFC 7232 reference (see editorial notes). |
| 4.5.1 | Preliminaries (MPD information, derivation) | 564 | 3/0/7 | LS:474–479, 485–489 | partly | **Candidate Part 4.** Missing: `@minimumUpdatePeriod` recommended 0, `@value` 1 or 3, and "MPDs with a later `@publishTime` shall be an update". Relevant. |
| 4.5.2 | Service Offering Requirements and Guidelines | 879 | 7/1/3 | LS:481–499; LL:159 | partly | **Candidate Part 4**, together with Part 10 for `emsg` semantics. Missing: the triggers that require a new MPD, an `emsg` in each Segment carrying the previous publish time, and "at least all Representations of all audio Adaptation Sets" (4.5.2.2). LS:485 generalises this to "shall carry inband events". LL:159 restricts `@value` to 1, where v4.3 allows 1 or 3. |
| 4.5.3 | Client Requirements and Guidelines (4.5.3.1–4.5.3.3) | 792 | 8/1/4 | LS:490–492 | partly | **Candidate Part 4.** Only one "may" is carried. The client "shall" rules (download a Representation with the event stream, parse up to the first `moof`, derive ept/dur, process `emsg` validity, refetch before ept + ptd) are missing. They are relevant, testable client behaviour and should be mapped to Part 12. |
| 4.6.1 | Scenario | 145 | 0/0/3 | LS:580–584 | partly | **Candidate Part 4.** Belongs to the live-to-VoD package below. |
| 4.6.2 | Content Offering Requirements and Recommendations | 459 | 2/6/5 | LS:580–584 in part (`static`, removal of `@minimumUpdatePeriod` in weakened form: "removed or adjusted" against v4.3 "shall not be present"); stub with Issue at LS:586–588 | partly | **Candidate Part 4**, coordinated with Part 3 and the DASH-IF Live-to-VoD guidance. Rules on `Period@start` and `@availabilityStartTime` handling, removing TSB and MUP, keeping the templating mode, a SegmentTimeline with accurate timing, and no MPD validity events. Relevant. |
| 4.6.3 | Client Behavior | 120 | 1/2/3 | — | missing | **Candidate Part 4.** Gap handling, and "shall ignore `emsg` without a matching InbandEventStream". The latter is a generic event rule, to check against Part 10. |
| 4.6.4 | Transition Phase between Live and On-Demand | 125 | 0/1/1 | Timing Model LS:443–447 | replaced | None. LS:445–447 is stronger than v4.3 ("shall not lose track" against "should support"). |
| 4.7.1 | Background | 98 | 0/1/0 | LS:503–509 | carried | None. |
| 4.7.2 | Service Provider Requirements and Guidelines | 475 | 4/9/5 | LS:511–533; P2:437–452; LL:145–151 | partly | **Needs WG.** The core bullets are carried. Missing: cautions on `ntp`, `http-head` and `direct` (Date header accuracy behind caches, uncacheable MPD), the RFC 7164 reference, and the pointer to robust-operation tools. Contradiction C1 (below) must be settled first. |
| 4.7.3 | Client Requirements and Guidelines | 251 | 1/6/2 | LS:535–547 | partly | **Candidate Part 4.** Missing: time-zone handling (shall), recovery when Segments are late, not querying the UTCTiming server more often than necessary (should), and taking source accuracy into account (may). The v4.3 "must not request Segments prior to SAST" is kept in lowercase at LS:546 (see editorial notes). |
| 4.8.1 | Background | 27 | 0/0/0 | — | missing | **Candidate Part 4.** Part of a robust-operation package together with 4.8.2, 4.8.5 and 4.8.6. |
| 4.8.2 | Tools for Robust Operations (4.8.2.1 General Robustness) | 422 | 0/5/12 | residual LS:233–236; P2:1152–1162 (multiple BaseURL) | missing | **Needs WG.** Client reaction to 4xx/5xx and redirects, MPD refresh on errors, alternative BaseURL. Still relevant. Placement is open: generic HTTP error handling applies to on-demand too (Part 1 or Part 2), live-specific recovery fits Part 4. Linked to P5. |
| 4.8.3 | Synchronization Loss of Segmenter | 304 | 0/1/5 | P2:1201–1246, 1262–1278 | replaced | None for Part 4. Part 2 forbids missing content segments and any undescribed gap, and prefers a new Period or a substitute Segment. Two v4.3 options (an S element describing a gap, early-terminated Periods) are therefore no longer permitted. This is an intended change; Part 4 should not reintroduce them. |
| 4.8.4 | Encoder Clock Drift | 85 | 0/4/0 | P2:409–435; LL (ProducerReferenceTime) | replaced | None. Part 2 "shall not publish content that suffers from clock drift" is stronger than v4.3. |
| 4.8.5 | Segment Unavailability | 78 | 0/1/0 | — | missing | **Candidate Part 4.** Plain 404 responses plus the Date header, so that a client can tell loss from clock error. Relevant. Must be consistent with UTCTiming (C1). |
| 4.8.6 | Swapping across Redundant Tools | 184 | 0/1/6 | P2:1159–1162 (BaseURL redundancy only) | missing | **Needs WG.** Hot and warm swaps via multiple BaseURLs, an inserted Period, or a new MPD. Relevant for failover (LL:433 refers to failover that no clause describes; P5). Overlaps with DASH-IF Live Media Ingest redundancy. |
| 4.8.7 | Service Provider Requirements and Guidelines | 12 | 1/0/0 | — | missing | **Obsolete** in this form. It is an umbrella "shall follow subsections 8.2 to 8.6" with a broken reference (meaning 4.8.2–4.8.6). Replace it with the migrated rules. |
| 4.8.8 | Client Requirements and Guidelines | 17 | 1/0/0 | — | missing | **Obsolete** in this form, for the same reason as 4.8.7. |
| 4.9.1 | Interoperability Aspects: Introduction | 21 | 0/0/0 | — | dropped | Record: LS:7–9 (file header: "simple vs main live interoperability point framing is intentionally replaced") and the note at LS:28–33. |
| 4.9.2 | Simple Live Operation | 188 | 2/0/0 | — | dropped | Same record. Residual use of the term in LL:1026–1028. |
| 4.9.3 | Main Live Operation | 213 | 3/0/1 | — | dropped | Same record. The profile identifier requirement (4.9.3.2) is dropped with it. |
| 4.10.1 | Trick Mode for Live Services: Introduction | 104 | 0/0/0 | — | missing | **Part 11.** Record: Part 11 lines 16–17 and 46–50 (generic trick mode moves to Part 11; live-specific constraints "may remain in Part 4"). |
| 4.10.2 | Service Offering Requirements and Recommendations | 367 | 0/3/2 | — | missing | **Part 11**, with one live-specific residue that is a candidate for Part 4: trick-mode segment durations are equal to, or integer multiples of, the main Adaptation Set durations, which affects availability at the live edge. |
| 4.10.3 | Client Implementation Guidelines | 36 | 0/1/0 | — | missing | **Part 11.** |
| 4.10.4 | Conversion for Live-to-VoD for Trick Mode Adaptation Sets | 32 | 0/0/0 | — | missing | **Part 11**, cross-referenced from the live-to-VoD package. |
| 4.11.1 | Deployment Scenarios: Introduction | 20 | 0/0/0 | — | missing | **Obsolete.** Introductory sentence only. |
| 4.11.2 | Reliable and Consistent-Delay Live Service | 971 | 0/6/17 | — (mentioned in Issue LS:586–588) | missing | **Candidate Part 4** (informative). The 24/7 linear scenario with program changes (for example SCTE-35), change lead time, consistent delay and minimised MPD updates is still relevant. The low-latency clause covers latency targets only. It does not replace this scenario. |
| 4.11.3 | Relevant DASH-IF IOP Technologies (4.11.3.1–4.11.3.6) | 1,814 | 1/8/19 | LL (latency, `@availabilityTimeOffset`); LS:361–363; P2:613–616, 1201–1246 | partly | **Needs WG.** 4.11.3.2 (consistent latency) is largely superseded by the low-latency clause. 4.11.3.3 (unanticipated new Periods, MUP = 0) is replaced by LS:342–365. 4.11.3.5 (losses) is replaced by Part 2. 4.11.3.4: the "shall" that the MPD start time lies within EPT − PTO ± 0.5·DUR is only an informative "Advisement" in Part 2 (±50 %, P2:613–616). The WG has to decide where the measurable rule lives (P4). 4.11.3.6 (minimising MPD updates): candidate Part 4, informative. |
| 4.11.4 | Proposed Service Configuration and Generation of the MPD and Segments based on a "Segment Stream" | 1,724 | 3/7/20 | LL:1011–1034 (low-latency packager only) | missing | **Candidate Part 4** (informative packager guidance). It could be merged with the low-latency packager clause, without the simple/main framing. It contains normative-looking rules (`@presentationTimeOffset` matches the new Segment's EPT; `emsg` in all Representations that announce the stream). The WG has to decide whether these become requirements. The failure handling in 4.11.4.3 documents losses in the SegmentTimeline, which conflicts with P2:1262–1278 and must not be carried as is. |
| 4.11.5 | Client Support Considerations | 142 | 2/2/0 | — | missing | **Obsolete.** It is defined in terms of the dropped simple and main live operations. The one substantive rule (the client re-checks the MPD until a Representation is available again) moves into the robust-operation package. |

### Related subclauses of v4.3 clause 3

These are not counted in the summary.

| v4.3 clause | Title | Words | Sh/Sd/My | Location in IOP v5 drafts | Assessment |
|---|---|---:|---|---|---|
| 3.2.7 | DASH Timing Model | 1,016 | 5/2/2 | P2:229–452; LS:110–117; P2:1298–1310 (xs:duration) | Covered by Part 2. The dynamic availability bound (3.2.7.3) is in LS:115–117. |
| 3.2.8 | Bandwidth and Minimum Buffer Time | 544 | 0/4/1 | P2:1089–1099 | Part 2, with an open Issue. Relevant to the 4.3.3.1 bullet 4 gap. |
| 3.2.9 | Trick Mode Support | 405 | 1/3/2 | Part 11 (Issue) | Part 11, per record. |
| 3.2.11 | Media Time Information of Segment | 876 | 2/0/3 | P2:668 ff. | Part 2. Not assessed in detail here. |
| 3.2.12 | Content Offering with Periods | 743 | 3/5/8 | P2:691–777 | Part 2 (period connectivity and continuity). |
| 3.4 | Transport and Protocol-Related Issues | 485 | 4/3/6 | Part 1 `02-architecture.inc.md`:160–175 | HTTP baseline in Part 1. "Clients shall follow the reaction to HTTP status codes in ISO/IEC 23009-1 Annex A.7" (3.4.3) is not found. Relevant to 4.8.2. |
| 3.5 | Synchronization Considerations | 155 | 0/2/1 | P2:437–452; LS:501–547 | Covered. |

## Items recorded for Part 2

These are listed for the Part 2 editors. They are not proposed changes to Part 2 at this stage.

1. Segment list derivation and parameters (v4.3 4.3.2.2.5, 4.3.2.2.7, 4.3.2.2.8). Part 2 already has an open Issue at P2:655–659.
2. Delivery within MBT at `@bandwidth` (4.3.3.1, bullet 4).
3. Accurate `Period@start` and the timescale recommendation (4.3.3.3).
4. SegmentTimeline timing accuracy for `$Time$` and for `$Number$` (0.5 s) (4.3.3.4.1).
5. Multi-Period client behaviour: Asset Identifier, period-continuous and period-connected processing (4.3.4.3).
6. Permitted MPD updates per ISO/IEC 23009-1 clause 5.4 (4.4.3.3). Part 2 has an open Issue at P2:1149.
7. Segment duration variation as a measurable rule (4.11.3.4), linked to P4.

## Contradictions and source defects

| Id | Finding | Evidence |
|---|---|---|
| C1 | **UTCTiming presence, three different modals.** v4.3 4.7.2 says "should". The Part 4 live clause keeps "should" with six schemes. Part 2 says "shall include at least one". The low-latency clause says "shall", restricted to three schemes (P7). The clients side differs in the same way: LS:537–547 "should", P2:447 "shall". | LS:519; P2:445–450; LL:145–151; `docs/reconciliation/part04/proposals.md` P7 |
| C2 | **Simple/main live terms still in use** after the intentional drop. | LS:28–33 against LL:1026–1028 |
| C3 | **Inband MPD validity event `@value`.** v4.3 allows 1 or 3 in 4.5.1.1 and 4.5.2.2, but its 4.5.1 MPD table says "1, 2 or 3" (with `urn:mpeg:dash:event:2014`), so v4.3 is itself inconsistent. The low-latency clause requires 1. The live clause does not constrain it. | v4.3 4.5.1.1 and 4.5.2.2; LL:159; LS:485–489 |
| C4 | **Segment loss handling.** v4.3 4.8.3 and 4.11.4.3 describe losses in the SegmentTimeline or by early-terminated Periods. Part 2 forbids missing content segments by any means. CR r8 text (LL248 in the r8 inventory) refers to an unspecified clause for encoder failure. | P2:1216–1218, 1262–1278; `docs/reconciliation/part04/proposals.md` (LL248) |
| C5 | **Source defects in v4.3.** 4.5.2.2 and the 4.5.1 MPD table use `urn:mpeg:dash:event:2014`; the other clauses use `:2012`. 4.8.7 and 4.8.8 refer to "subsections 8.2 to 8.6", which means 4.8.2–4.8.6. | v4.3 text, pages 95, 98 and 107 |

Input to open questions P4 and P5 of the CR r8 comparison: in v4.3 as published, clause 4.4 is "Simple Live Service Offering including MPD Updates", and robust operation is clause 4.8. There is no clause 4.11.3.7: clause 4.11.3 ends at 4.11.3.6, and the ±0.5·DUR rule is restated in 4.11.3.4 (its normative origin is v4.3 3.2.7.1, repeated in 4.11.4.2). r8 itself says in 9.X.6.2.5: "For robustness, the guidelines in clause 4.8 apply". So r8's reference to "clause 4.4" for robustness matches v4.3 4.8 rather than 4.4, and its "clause 4.11.3.7" most likely means 4.11.3.4. Both readings have to be confirmed by the Working Group, because r8 may cite a different draft numbering.

## Editorial notes

- LS:469 cites `[[!RFC7232 obsolete]]`. HTTP conditional requests are now in RFC 9110. Part 1 still lists RFC 7230–7234.
- LS:546 keeps "must not" in lowercase without a modal-keyword mark. The WG has to decide whether it is normative ("shall not").
- LS:420–422 (Timing Model) adds a "shall remove" for expired S elements and Periods. v4.3 only permitted their removal. This is a deliberate strengthening, to be confirmed.
- LS:562–573 strengthens the v4.3 joining strategies from "may" to "should".

## Corrections to the earlier report (`rag/reports/migration-gap-v43-live.md`)

1. **Total size.** The report gives "~18,300 words across 23 subsections". v4.3 clause 4 has 22,201 words, counted as described in "Sources and method", in 11 second-level and 40 third-level subclauses. The report's chunk file (`rag/chunks/dashif-iop-v4-3.jsonl`) is not in the repository, and its rerun command is elided ("..."), so the figure cannot be reproduced.
2. **"Tools for Robust Operations 1,227 words": wrong.** Subclause 4.8.2 has 422 words. The whole of 4.8 "Robust Operation" (4.8.1–4.8.8) has 1,129. No subclause or combination of subclauses gives 1,227.
3. **"Service Offering Requirements and Guidelines (full detail) 3,088": wrong.** Three v4.3 subclauses have this title: 4.3.3 (2,710 words), 4.4.3 (1,650) and 4.5.2 (879).
4. **"Segment Information Derivation (exact formulae) 1,838".** 4.3.2.2 has 1,707 words.
5. **"Client Operation, Requirements and Guidelines (full) 1,766".** 4.3.4 has 2,294 words.
6. **"Joining, Initial Buffering and Playout (full detail) 947": wrong.** 4.3.4.4 has 498 words. "Joining Recommendation" (4.3.3.5, 343 words) is a separate subclause.
7. **"Content Offering with Segment Timeline 736": wrong.** 4.3.3.4 has 369 words. "Usage of Segment Timeline" (4.4.3.4, 195 words) is separate.
8. **Smaller deviations:**
   - Provisioning: 849 words, not 923.
   - Trick Mode for Live Services: 539, not 605.
   - Content Offering with Periods: 532, not 496 (v4.3 3.2.12 adds another 743).
   - Dynamic Service Offering Guidelines: 1,239, not 1,194.
   - Reliable and Consistent-Delay Live Service: 971, not 969 (consistent).
   - Simple/Main Live Operation: 401, or 422 with 4.9.1, not 419 (consistent).
9. **"Segment Availability Timing Model | done".** No v4.3 subclause has this title. The Part 4 subclause (LS:105–121) carries bullets 1–3 of 4.3.3.1. Bullet 4 is not carried.
10. **"Live Service Offering including MPD Updates | done (core)".** The v4.3 title is "*Simple* Live Service Offering including MPD Updates". The status is partly: 4.4.3.3 (7 shall), 4.4.3.4, 4.4.3.5 and 4.4.3.6 are not carried.
11. **"MPD- and Segment-based Live Service Offering | done (core)".** The status is partly. The client rules of 4.5.3 (8 shall) and the service rules of 4.5.2.2 are not carried.
12. **"Availability Time Synchronization | done".** The status is partly. Missing client and service rules are listed under 4.7.2 and 4.7.3. The Part 4 "should" contradicts Part 2 (C1).
13. **"Client Operation / Joining, Initial Buffering, Playout | done (core)".** The status is partly. The modals were strengthened from "may" to "should", and the client summary 4.3.4.5 is missing.
14. **Attribution.** The report presents the whole Part 4 live clause as migrated from v4.3. Seven Part 4 subclauses come from the DASH-IF Timing Model guidelines (record cited in "Sources and method"): availability window, time shift buffer, presentation delay, MPD snapshot validity, adding content, removing content, and end of live with MPD refreshes. Some of their rules differ from v4.3 (see "Editorial notes").
15. **Omitted subclauses.** These subclauses are in neither of the report's tables: 4.3.5, 4.3.6, 4.4.4, 4.6.3, 4.6.4, 4.8.1, 4.8.3–4.8.8, 4.10.4, 4.11.3 (1,814 words), 4.11.4 (1,724 words) and 4.11.5.
16. **"Reliable and Consistent-Delay Live Service: may be superseded by Low-Latency clause".** Only partly. The low-latency clause covers latency targets. It does not cover the linear-service scenario, change lead time or the minimisation of MPD updates.
17. **"Simple/Main Live Operation: intentionally removed".** Confirmed by the record at LS:7–9 and LS:28–33. The report does not mention the residual terms in LL:1026–1028.
18. **Missing cross-part context.** The report does not mention that clock drift and segment loss (v4.3 4.8.3, 4.8.4, 4.11.3.5) are now in Part 2 with stricter rules. It also does not mention that trick mode is routed to Part 11 by a repository record.

## Review

An independent review on 2026-12-23 re-checked 17 claims of this assessment against v4.3, r8 and
Part 4: 14 confirmed, 3 partly confirmed, none refuted. The corrections (C3, C5, 4.6.2, the r8
reference to clause 4.8, the origin of the ±0.5·DUR rule) are applied above. The word counts
were reproduced.
