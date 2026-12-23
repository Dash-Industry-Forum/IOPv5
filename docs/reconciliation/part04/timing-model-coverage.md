# Part 4: DASH-IF Timing Model coverage

## Purpose

This analysis checks, statement by statement, how the normative statements of the
DASH-IF Timing Model ("DASH-IF implementation guidelines: restricted timing model")
are reflected in the IOP v5 Part 4 draft (Live and Low-Latency Services) and in
Part 2 (Core CMAF and DASH). It identifies statements that are covered,
reworded, contradicted or missing. For gaps, it recommends whether the rule belongs
in Part 2 (common DASH/CMAF timing rule) or Part 4 (rule specific to live or
low-latency services).

The proposed Part 2 text referred to below is a draft that the Working Group has not
agreed. Where a Timing Model statement is covered only by that proposal, it is
reported as "proposal only" and is not treated as an IOP v5 requirement.

## Sources

| Source | Version | Files |
|---|---|---|
| DASH-IF Timing Model | `Guidelines-TimingModel` commit `6202416` (62024169ceab4272667bd08a0e2bf5973cefc402) | `01-Intro`, `21-Timing`, `22-Addressing`, `29-Misc` (`.inc.md`) |
| Part 4 draft (baseline) | IOP v5 repository commit `3cbcab9` | `specs/part04-live-low-latency/00-live-services.inc.md`, `01-part04.inc.md`, `02-low-latency.inc.md` |
| Part 2 draft (baseline), column "B" | commit `3cbcab9` | `specs/part02-core-cmaf/01-core-cmaf.inc.md` |
| Part 2 proposal, column "P" (not agreed) | draft pull request #125, commit `4e3b69b` | `specs/part02-core-cmaf/01-core-cmaf.inc.md`; Issue blocks "Proposed change PC-P2-0x, Working Group decision D-P2-0x" |

Line numbers point to the line of the sentence or to the first line of the paragraph or list item that contains the
sentence. Part 4 locations are written `00-live-services:NNN` or
`02-low-latency:NNN`. `01-part04.inc.md` (scope and references) has no counterpart to
any Timing Model statement.

## Method

1. **Extraction.** The Timing Model files are split into paragraphs and list items
   and then into sentences with the functions `blocks()` and `sentences()` of
   `tools/reconciliation/part02_requirements.py` (commit `4e3b69b`), skipping
   paragraphs that start with `Note:`, `Issue:` or `Advisement:`, the informative
   examples clause (`#timing-examples`) and comments. A sentence is a normative
   statement if it contains `SHALL`, `SHOULD`, `MAY`, `MUST`, `REQUIRED`,
   `RECOMMENDED` or `OPTIONAL` (upper case, as the Timing Model writes them). This
   gives 130 sentences; one (`01-Intro`, `#interpretation`) only explains the
   keywords and is excluded, leaving the 129 statements that the existing helper
   `tm_coverage()` also counts. Two `Advisement:` paragraphs contain a keyword
   (`21-Timing` lines 181 and 706) and are added, giving **131 statements**.
2. **Candidate matching.** For each statement, the best-matching sentence is
   computed separately in Part 4, baseline Part 2 and proposed Part 2, using the
   helper's `shingles()` (5-word shingles after removing markup; score = shared
   shingles / shingles of the Timing Model sentence).
3. **Reading.** Every candidate and every statement without a candidate was read in
   context and classified by hand. Similarity scores were used only to find
   candidates; reworded rules with low scores were found by reading the relevant
   Part 4 and Part 2 clauses.
4. **Classes.** One class per statement, in this order of precedence:
   - *contradicted by Part 4*: Part 4 states a rule that conflicts with the statement;
   - *contradicted by Part 2 baseline*: baseline Part 2 conflicts, the proposal resolves it;
   - *covered in Part 4*: Part 4 states the same rule (Part 2 may state it too);
   - *covered in Part 2 baseline*: baseline Part 2 states the same rule;
   - *proposal only*: only the proposed Part 2 text states it (proposal named);
   - *partial / reworded*: a counterpart exists but is weaker, narrower or only informative;
   - *missing*: no counterpart in Part 4 or either Part 2 text.
5. **Placement and dependencies.** "Belongs to" gives the recommended home: Part 2 for
   rules that apply to all DASH-IF presentations, static or dynamic; Part 4 for rules
   that only apply to dynamic presentations and that Part 4 already deals with
   (availability, time shift buffer, presentation delay, MPD updates and refreshes,
   end of live). "Depends on" names the Working Group decisions that the
   classification or the recommendation depends on.

The earlier helper result (62 of 129 statements without a similar sentence in Parts 2
and 4, threshold 0.5) is a similarity count against the proposed Part 2 text. The
reading-based result below is lower because many rules are reworded in the drafts,
and because short sentences and list items do not reach the similarity threshold.

## Summary

| Class | Statements | Of which: recommended home Part 2 / Part 4 |
|---|---:|---|
| Covered in Part 4 | 28 | 2 / 26 (two Period-timing rules are in both parts) |
| Covered in Part 2 baseline | 45 | 45 / 0 |
| Proposal only | 16 | PC-P2-04: 5, PC-P2-05: 3, PC-P2-07: 8 |
| Partial / reworded | 10 | 3 / 7 |
| Contradicted by Part 4 | 7 | 7 / 0 (Part 4 needs to follow the Part 2 decision) |
| Contradicted by Part 2 baseline (resolved by proposal) | 2 | PC-P2-04 |
| Missing | 23 | 4 / 19 |
| **Total** | **131** | |

Observations:

- Part 4 has a counterpart for 42 of the 131 statements (28 covered, 7 partial,
  7 contradicted). All of them are in `00-live-services` (availability window, time
  shift buffer, presentation delay, MPD validity, adding and removing content, end of
  live, MPD refreshes) except the low-latency rules on UTCTiming,
  `LeapSecondInformation` and `@availabilityTimeComplete` in `02-low-latency`.
- The 23 missing and 10 partial statements (33) all depend on D-P2-08: if Part 2
  references the Timing Model normatively, they stay in force through that reference;
  if Part 2 replaces the Timing Model, each needs to be restated in Part 2 or Part 4
  or deliberately dropped. 26 of the 33 belong in Part 4, mainly the Timing Model's
  MPD update constraints (`#timing-mpd-updates`), which neither part contains.
- Five of the seven Part 4 contradictions concern rules for which a Part 2 proposal
  exists (PC-P2-01, PC-P2-02, PC-P2-03, PC-P2-07); the other two (UTCTiming
  presence and the client's clock without UTCTiming) are already stated as in the
  Timing Model in baseline Part 2. Part 4 needs to follow the decisions D-P2-01,
  D-P2-02, D-P2-03 and D-P2-07; none of the proposals is agreed.
- 16 statements are covered only by Part 2 proposals (Period connectivity,
  samples on Period boundaries, addressing restrictions). If the proposals are not
  agreed, these become *missing* (or remain *contradicted*, for the two connectivity
  statements) and depend on D-P2-08 in the same way.

## Contradictions

| # | Timing Model | Conflicting draft text | Decision |
|---|---|---|---|
| K1 | 21:394 `#clock-sync`: "The MPD of a dynamic presentation SHALL include at least one `UTCTiming` element" | Part 4 `00-live-services:519`: "The MPD should contain at least one UTCTiming element"; `:527`: "If the MPD does not contain any UTCTiming element, then the Segments shall be available no later than …". (`02-low-latency:145` makes it "shall" for low-latency services only; baseline Part 2 line 445 agrees with the Timing Model.) | D-P2-02 |
| K2 | 21:396 and 21:398 `#clock-sync`: clients "SHALL emit a warning or error … [when] no `UTCTiming` elements are defined"; "A DASH client SHALL NOT use a synchronization method that is not listed in the MPD unless explicitly instructed to do so by the application developer" (with the advisement that a "default time source" is not allowed) | Part 4 `00-live-services:540`: "If the MPD does not contain any UTCTiming element, the client should acquire an accurate wall-clock time from its system." | D-P2-02 |
| K3 | 21:402 `#clock-sync`: schemes "SHALL be restricted to" `http-xsdate`, `http-iso`, `http-head`, `direct` | Part 4 `00-live-services:519`: lists six schemes, adding `urn:mpeg:dash:utc:http-ntp:2014` and `urn:mpeg:dash:utc:ntp:2014`; `02-low-latency:145`: low-latency services restricted to `http-xsdate`, `http-iso`, `http-ntp`. Proposal PC-P2-02 keeps the four schemes and allows `http-ntp` for low-latency services. | D-P2-02 |
| K4 | 21:740 `#timing-nonos`: "The `@availabilityTimeComplete` attribute SHALL NOT be used." | Part 4 `02-low-latency:394`: "Clients shall parse the `@availabilityTimeComplete`, and if set to false, clients should request the next segment after the last HTTP chunk of the previous Segment is received." (The service-side rule of the low-latency change request r8 is not yet in Part 4, see `02-low-latency:286`.) Proposal PC-P2-01 allows the value `false` for Low-Latency Chunked Adaptation Sets. | D-P2-01 |
| K5 | 21:181 `#timing-segment-references` (advisement): "The sequence of segment references provided for a representation SHALL NOT leave gaps between media segments or define overlapping media segments." | Part 4 `00-live-services:157`–`163`: "Gaps are possible and indicate that no media is present for the gap." Baseline Part 2 line 1166: "Gaps shall be signalled using the mechanisms of ISO/IEC 23009-1" (and line 600, "Signaling gaps in the timeline"). Proposal PC-P2-03 adopts the Timing Model rule. | D-P2-03 |
| K6 | 22:180 `#addressing-explicit`: "The value of S@r is nonnegative, except for the last S element which MAY have a negative value" | Part 4 `00-live-services:161`–`162`: "A negative `@r` repeats until the next `@t` or the Period end". The sentence has no keyword; it paraphrases the semantics of ISO/IEC 23009-1 and so describes a broader case (a negative `@r` also on an `S` element other than the last, which ISO/IEC 23009-1 allows and the Timing Model excludes). It is a broader description, not a conflicting rule; if PC-P2-07 is agreed, Part 4 should restrict or refer to it. | D-P2-07 |
| K7 | 21:302 and 21:311 `#timing-connectivity`: unrelated Periods "MAY" lie between period-connected Periods; sample timelines "MAY be discontinuous between two periods" | Baseline Part 2 lines 697–713: Periods are period-connected when "Adjacent Periods have no gap …"; "Segment timing shall ensure that the last sample of a Period and the first sample of the next Period form a continuous timeline". Resolved by proposal PC-P2-04; Part 4 is not affected. | D-P2-04 |

K1 to K6 cover the seven statements classified "contradicted by Part 4". K7 covers the two
statements classified "contradicted by baseline Part 2": it is a contradiction in
baseline Part 2, not in Part 4.

Further tensions, not counted as contradictions because the Timing Model text
involved is weaker or informative, or the conflict is inside Part 4:

- **Leap seconds.** The Timing Model requires `LeapSecondInformation` in every
  dynamic presentation that may cross a leap second (21:415, "SHALL publish") and
  requires clients to process it (21:417). Part 4 recommends it for low-latency
  services only (`02-low-latency:151`), and its note at `00-live-services:531` ("The
  MPD time does not track leap seconds; if a leap second occurs during a live service
  it may advance or retard the media against real time") describes the behaviour
  that `LeapSecondInformation` is meant to prevent.
- **`MPD@minimumUpdatePeriod` = 0.** `00-live-services:334` ("the client should
  revalidate the MPD before requesting each Segment") is weaker than
  `00-live-services:363` and Timing Model 21:568 ("the client SHALL acquire a new
  MPD whenever it wants to make new media segments available").
- **Dynamic presentation without MPD updates.** `00-live-services:139` requires
  `MPD@mediaPresentationDuration` or a last `Period@duration`. The Timing Model
  (`#timing-mpd-mup`, informative list item) gives "an infinite sequence of segment
  references, defining a presentation that never ends and never changes" as a typical
  use of an MPD without `MPD@minimumUpdatePeriod`.
- **End of the last Period.** `00-live-services:181`–`183` derives the end of the
  last Period as `NOW` + `MPD@minimumUpdatePeriod` (IOP v4.3 model), while
  `00-live-services:89`–`92` and Timing Model 21:92 give a last Period without
  `Period@duration` an unlimited duration bounded only by the MPD validity duration.

## Recommendations for missing and partial statements

All of the following depend on D-P2-08. Statement numbers refer to the table below.

Part 4 (dynamic presentations only, in clauses Part 4 already has):

- **Leap seconds** (39, 40): `LeapSecondInformation` only exists in dynamic
  presentations; decide whether the Timing Model "SHALL" applies to all live
  services or only to low latency, and replace the reference to DVB-DASH with a client
  rule.
- **Time shift buffer and presentation delay** (47, 52, 53, 54, 55): Part 4 defines
  the time shift buffer, presentation delay and effective time shift buffer but not
  the rules on seeking, the `@suggestedPresentationDelay` constraint or the
  precedence of `@suggestedPresentationDelay` over a calculated value.
- **MPD update invariants** (56–65): Part 4 has the MPD update clauses, and the
  Part 2 clause `#mpd-updates` defers live-service rules to Part 4. These are the
  constraints most relevant to interoperable live services (identity of Periods,
  Adaptation Sets and Representations across updates) and the largest gap.
- **In-band MPD validity events** (69, 70): belongs in `#live-segment-based`; the
  rule that services shall not require client support for in-band events also
  bounds the low-latency "should" at `02-low-latency:159`.
- **Adding and removing content** (72, 74, 75, 78, 80): complete
  `#live-mpd-add-content` and `#live-mpd-remove-content`; rule 80 (repeating `S`
  elements) refines the existing removal rule at `00-live-services:420`.
- **End of live content** (85, 87): belongs in `#live-mpd-end` and `#live-to-vod`.

Part 2 (rules for all presentations or addressing modes, which Part 2 defines):

- **MPD duration** (2): add the XLink Period clause or state that XLink Periods are
  not used.
- **Unnecessary segment references** (18, 19): common rule for static and dynamic
  presentations, next to the necessary segment references; the proposal notes it as
  not carried over (PC-P2-07, D-P2-07).
- **Structure of the index segment** (111, 112): indexed addressing is defined in
  Part 2; also noted as not carried over (PC-P2-07, D-P2-07).
- **Simple addressing inaccuracy** (125, 126): Part 2 states it only as an
  informative advisement; the ±50 % limit is a testable constraint.

## Per-statement table

"B" = baseline Part 2 (commit `3cbcab9`), "P" = proposed Part 2 (draft pull request
#125, commit `4e3b69b`, not agreed). "—" = no counterpart. Statement starts are
quoted from the Timing Model with its `[=term=]` markup removed.

| # | TM id / anchor | Statement start | Part 4 location | Part 2 location (baseline / proposal) | Class | Belongs to | Depends on | Remark |
|---|---|---|---|---|---|---|---|---|
| 1 | 21:39 `#timing-and-presentation-types` | MPD@mediaPresentationDuration MAY be present in an MPD. | — | B:337 / P:340 | covered in Part 2 baseline | Part 2 | — |  |
| 2 | 21:39 `#timing-and-presentation-types` | If present, it SHALL accurately match the duration between the zero point on the MPD … | — | B:337 / P:340 | partial / reworded | Part 2 | D-P2-08 | Part 2 omits "including the duration of any XLink periods" |
| 3 | 21:39 `#timing-and-presentation-types` | Clients SHALL calculate the total duration of a static presentation by adding up the durations … | — | B:337 / P:340 | covered in Part 2 baseline | Part 2 | — |  |
| 4 | 21:54 `#period-timing` | Periods are self-contained - a service SHALL NOT require a client to know the contents … | — | B:304 / P:307 | covered in Part 2 baseline | Part 2 | — |  |
| 5 | 21:54 `#period-timing` | Knowledge of the contents of different periods MAY be used by a client to achieve … | — | B:304 / P:307 | covered in Part 2 baseline | Part 2 | — |  |
| 6 | 21:80 `#period-timing` | A period SHALL NOT have a duration of zero. MPD generators are expected to remove … | — | B:319 / P:322 | covered in Part 2 baseline | Part 2 | — |  |
| 7 | 21:80 `#period-timing` | Clients SHALL ignore periods with a duration of zero. | — | B:319 / P:322 | covered in Part 2 baseline | Part 2 | — |  |
| 8 | 21:84 `#timing-period-static` | In a static presentation, the first period SHALL start at the zero point of the … | — | B:325 / P:328 | covered in Part 2 baseline | Part 2 | — |  |
| 9 | 21:86 `#timing-period-static` | In a static presentation, the last period SHALL have a Period@duration. | — | B:325 / P:328 | covered in Part 2 baseline | Part 2 | — |  |
| 10 | 21:90 `#timing-period-dynamic` | In a dynamic presentation, the first period SHALL start at or after the zero point … | 00-live-services:87 | B:330 / P:333 | covered in Part 4 | Part 2 | — | Also Part 2; Part 4 restates |
| 11 | 21:92 `#timing-period-dynamic` | In a dynamic presentation, the last period MAY have a Period@duration, in which case it … | 00-live-services:89 | B:330 / P:333 | covered in Part 4 | Part 2 | — | Also Part 2; Part 4 restates |
| 12 | 21:156 `#timing-sampletimeline` | The same sample timeline is shared by all representations in the same adaptation set [DASH-CMAF]. … | — | B:366 / P:369 | covered in Part 2 baseline | Part 2 | — | Part 2 states the first sentence with "shall" |
| 13 | 21:162 `#timing-sampletimeline` | This value (the timescale) SHALL be present in the MPD as SegmentTemplate@timescale or SegmentBase@timescale (depending … | — | B:368 / P:371 | covered in Part 2 baseline | Part 2 | — |  |
| 14 | 21:179 `#timing-segment-references` | All representations in the same adaptation set SHALL use the same addressing mode. | — | B:483 / P:504 | covered in Part 2 baseline | Part 2 | — |  |
| 15 | 21:181 `#timing-segment-references` | Advisement: The sequence of segment references provided for a representation SHALL NOT leave gaps between … | 00-live-services:162 | B:1166 / P:1163 | contradicted by Part 4; Part 2 proposal PC-P2-03 | Part 2 | D-P2-03 | Part 4: "Gaps are possible"; baseline Part 2 (1166) also allows signalled gaps |
| 16 | 21:187 `#necessary-references-static` | In a static presentation, a representation SHALL provide enough media segments to cover the entire … | — | B:389 / P:392 | covered in Part 2 baseline | Part 2 | — |  |
| 17 | 21:196 `#necessary-references-dynamic` | In a dynamic presentation, a representation SHALL provide enough media segments to cover the time … | — | B:398 / P:401 | covered in Part 2 baseline | Part 2 | — | Part 4 could cross-reference it from its MPD update clauses |
| 18 | 21:211 `#unnecessary-segment-references` | In a static presentation, the MPD SHALL NOT contain unnecessary segment references, except for representations … | — | — / — | missing | Part 2 | D-P2-07, D-P2-08 | Not carried over (noted in PC-P2-07) |
| 19 | 21:213 `#unnecessary-segment-references` | In a dynamic presentation, the MPD SHALL NOT contain unnecessary segment references except when any … | — | — / — | missing | Part 2 | D-P2-07, D-P2-08 | Not carried over (noted in PC-P2-07); Part 4 removal rules (00-live-services:420) implement it |
| 20 | 21:229 `#timing-period-representation-alignment` | Clients SHALL NOT present any samples from media segments that are entirely outside the period, … | — | — / P:877 | proposal only (PC-P2-05) | Part 2 | D-P2-05 |  |
| 21 | 21:231 `#timing-period-representation-alignment` | If a media segment overlaps a period boundary, clients SHOULD NOT present the samples that … | — | — / P:880 | proposal only (PC-P2-05) | Part 2 | D-P2-05 |  |
| 22 | 21:235 `#timing-period-representation-alignment` | As perfect alignment between sample and period boundaries cannot be expected, clients MAY incur small … | — | — / P:888 | proposal only (PC-P2-05) | Part 2 | D-P2-05 |  |
| 23 | 21:252 `#no-clock-drift` | Therefore, a DASH service SHALL NOT publish content that suffers from clock drift. | — | B:422 / P:425 | covered in Part 2 baseline | Part 2 | — |  |
| 24 | 21:260 `#clock-drift-ugly-hacks` | DASH packagers SHOULD implement workarounds to ensure the presentation is conforming to targeted standards and … | — | B:428 / P:431 | covered in Part 2 baseline | Part 2 | — | Reworded, conditional on the encoder not being adjustable |
| 25 | 21:298 `#timing-connectivity` | Adaptation sets SHALL NOT be signaled as period-connected if the set of representations in them … | — | — / P:768 | proposal only (PC-P2-04) | Part 2 | D-P2-04 |  |
| 26 | 21:302 `#timing-connectivity` | An MPD MAY contain unrelated periods between periods that contain period-connected adaptation sets.Period connectivity MAY … | — | B:697 / P:772 | contradicted by Part 2 baseline; resolved by PC-P2-04 | Part 2 | D-P2-04 | Baseline Part 2 requires adjacent Periods |
| 27 | 21:304 `#timing-connectivity` | Period-connected adaptation sets content SHOULD be signaled in the MPD as period-connected. | — | — / P:776 | proposal only (PC-P2-04) | Part 2 | D-P2-04 |  |
| 28 | 21:311 `#timing-connectivity` | The sample timelines of representations in period-connected adaptation sets MAY be discontinuous between two periods … | — | B:712 / P:786 | contradicted by Part 2 baseline; resolved by PC-P2-04 | Part 2 | D-P2-04 | Baseline Part 2 requires a continuous timeline |
| 29 | 21:330 `#connectivity-duplicates` | Clients SHOULD NOT present a media segment twice when it occurs on both sides of … | — | — / P:821 | proposal only (PC-P2-04) | Part 2 | D-P2-04 |  |
| 30 | 21:332 `#connectivity-duplicates` | Clients SHOULD ensure seamless playback of period-connected adaptation sets in consecutive periods. | — | — / P:824 | proposal only (PC-P2-04) | Part 2 | D-P2-04 |  |
| 31 | 21:332 `#connectivity-duplicates` | Clients unable to ensure seamless playback MAY incur some amount of time shift at the … | — | — / P:824 | proposal only (PC-P2-04) | Part 2 | D-P2-04 |  |
| 32 | 21:340 `#timing-continuity` | Continuity SHALL NOT be signaled if the first/last sample in the media segment on the … | — | B:761 / P:844 | covered in Part 2 baseline | Part 2 | — |  |
| 33 | 21:344 `#timing-continuity` | Period continuity MAY be signaled in the MPD when the above condition is met, in … | — | B:766 / P:849 | covered in Part 2 baseline | Part 2 | — |  |
| 34 | 21:348 `#timing-continuity` | Clients MAY take advantage of any platform-specific optimizations for seamless playback that knowledge of period … | — | B:774 / P:857 | covered in Part 2 baseline | Part 2 | — |  |
| 35 | 21:394 `#clock-sync` | The MPD of a dynamic presentation SHALL include at least one UTCTiming element that defines … | 00-live-services:519 | B:445 / P:448 | contradicted by Part 4 | Part 2 | D-P2-02 | Part 4 "should"; Part 4 02-low-latency:145 "shall" for low latency only |
| 36 | 21:396 `#clock-sync` | A client presenting a dynamic presentation SHALL synchronize its local clock according to the UTCTiming … | 00-live-services:540 | B:447 / P:461 | contradicted by Part 4; Part 2 proposal PC-P2-02 | Part 2 | D-P2-02 | Baseline Part 2 (447) omits two warning conditions; PC-P2-02 restores them |
| 37 | 21:398 `#clock-sync` | A DASH client SHALL NOT use a synchronization method that is not listed in the … | 00-live-services:540 | B:449 / P:463 | contradicted by Part 4 | Part 2 | D-P2-02 | Part 4 tells clients to use the system clock without UTCTiming |
| 38 | 21:402 `#clock-sync` | The set of time synchronization mechanisms SHALL be restricted to the following subset of schemes … | 00-live-services:519; 02-low-latency:145 | — / P:450 | contradicted by Part 4; Part 2 proposal PC-P2-02 | Part 2 | D-P2-02 | Part 4 lists six schemes; low latency adds http-ntp |
| 39 | 21:415 `#leap-seconds` | The MPD of a dynamic presentations SHALL publish leap second offset information in the MPD, … | 02-low-latency:151 | — / — | partial / reworded | Part 4 | D-P2-08 | Part 4: "should", low latency only; note at 00-live-services:531 |
| 40 | 21:417 `#leap-seconds` | Clients SHALL process leap second offset information (and any updates received due to MPD refreshes) … | 02-low-latency:574 | — / — | partial / reworded | Part 4 | D-P2-08 | Part 4 refers to DVB-DASH 11.18.2.4 only |
| 41 | 21:425 `#timing-availability` | Services SHALL NOT define MPD attributes that affect the availability window on the representation level. | 00-live-services:200 | — / — | covered in Part 4 | Part 4 | — |  |
| 42 | 21:452 `#timing-availability` | Clients MAY at any point attempt to acquire any media segments that the MPD signals … | 00-live-services:229 | — / — | covered in Part 4 | Part 4 | — |  |
| 43 | 21:452 `#timing-availability` | Clients SHALL NOT attempt to acquire media segments that the MPD does not signal as … | 00-live-services:230 | — / — | covered in Part 4 | Part 4 | — |  |
| 44 | 21:454 `#timing-availability` | To ensure robust behavior even in the face of imperfect services, clients SHOULD NOT assume … | 00-live-services:233 | — / — | covered in Part 4 | Part 4 | — | Reworded |
| 45 | 21:476 `#timing-timeshift` | Clients MAY present samples from media segments that overlap (either in full or in part) … | 00-live-services:267 | — / — | covered in Part 4 | Part 4 | — |  |
| 46 | 21:476 `#timing-timeshift` | Clients SHALL NOT present samples from media segments that are entirely outside the time shift … | 00-live-services:268 | — / — | covered in Part 4 | Part 4 | — |  |
| 47 | 21:478 `#timing-timeshift` | The start of the time shift buffer MAY be before the start of the first … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 48 | 21:483 `#timing-timeshift` | A dynamic presentation SHALL contain a period that ends at or overlaps the end point … | 00-live-services:271 | — / — | covered in Part 4 | Part 4 | — | Part 4 omits the end-of-live "MAY" |
| 49 | 21:485 `#timing-timeshift` | Clients SHALL NOT allow seeking into regions of the time shift buffer that are not … | 00-live-services:274 | — / — | covered in Part 4 | Part 4 | — | Part 4 omits "before or after the periods" |
| 50 | 21:495 `#timing-delay` | Clients SHALL calculate a suitable presentation delay to ensure that the media segments it schedules … | 00-live-services:295 | — / — | covered in Part 4 | Part 4 | — |  |
| 51 | 21:499 `#timing-delay` | Services MAY define the MPD@suggestedPresentationDelay attribute to provide a suggested presentation delay. | 00-live-services:303 | — / — | covered in Part 4 | Part 4 | — |  |
| 52 | 21:499 `#timing-delay` | Clients SHOULD use MPD@suggestedPresentationDelay when provided by the MPD, ignoring any calculated value. | 00-live-services:305 | — / — | partial / reworded | Part 4 | D-P2-08 | Part 4 omits "ignoring any calculated value" |
| 53 | 21:505 `#timing-delay` | Services SHALL NOT define a value for MPD@suggestedPresentationDelay that results in an effective time shift … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 54 | 21:512 `#timing-delay` | Clients SHALL constrain seeking to the effective time shift buffer. | — | — / — | missing | Part 4 | D-P2-08 | Part 4 defines the effective time shift buffer (00-live-services:292) but has no rule |
| 55 | 21:512 `#timing-delay` | Clients SHALL NOT attempt to present media segments that fall entirely outside the effective time … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 56 | 21:539 `#timing-mpd-updates` | MPD@availabilityStartTime SHALL NOT change. | — | — / — | missing | Part 4 | D-P2-08 | No normative counterpart; the informative DVB note in baseline Part 2 (lines 1138–1147) lists `@availabilityStartTime` among the attributes that do not change for DVB-DASH. |
| 57 | 21:541 `#timing-mpd-updates` | Period@start SHALL NOT change. | — | — / — | missing | Part 4 | D-P2-08 | No normative counterpart; the informative DVB note in baseline Part 2 (lines 1138–1147) lists `Period@id` and `Period@start`. |
| 58 | 21:542 `#timing-mpd-updates` | Period@duration SHALL NOT change except when explicitly allowed by other statements in this document. | — | — / — | missing | Part 4 | D-P2-08 |  |
| 59 | 21:543 `#timing-mpd-updates` | AdaptationSet@id SHALL be present on every AdaptationSet element. | — | — / — | missing | Part 4 | D-P2-08 |  |
| 60 | 21:544 `#timing-mpd-updates` | The set of adaptation sets present in an existing period (i.e. the set of AdaptationSet@id … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 61 | 21:545 `#timing-mpd-updates` | The relative order of AdaptationSet elements in a Period element SHALL NOT change. | — | — / — | missing | Part 4 | D-P2-08 |  |
| 62 | 21:546 `#timing-mpd-updates` | The representations present in an existing adaptation set (i.e. the set of Representation@id values) SHALL … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 63 | 21:547 `#timing-mpd-updates` | The relative order of Representation elements in an AdaptationSet element SHALL NOT change. | — | — / — | missing | Part 4 | D-P2-08 |  |
| 64 | 21:551 `#timing-mpd-updates` | Clients SHALL use @id to track period, adaptation set and representation identity across MPD updates … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 65 | 21:553 `#timing-mpd-updates` | Services SHOULD perform changes well in advance of the changed data being processed by clients. | 00-live-services:329 | — / — | partial / reworded | Part 4 | D-P2-08 | Part 4 mentions a "change lead time" only |
| 66 | 21:561 `#timing-mpd-mup` | Clients SHALL process state changes that occur during the MPD validity duration. | 00-live-services:349 | — / — | covered in Part 4 | Part 4 | — |  |
| 67 | 21:565 `#timing-mpd-mup` | The presence or absence of MPD@minimumUpdatePeriod SHALL be used by DASH services to signal whether … | 00-live-services:354 | — / — | covered in Part 4 | Part 4 | — |  |
| 68 | 21:568 `#timing-mpd-mup` | In such a situation, the client SHALL acquire a new MPD whenever it wants to … | 00-live-services:363 | — / — | covered in Part 4 | Part 4 | — | Part 4 00-live-services:334 says "should revalidate" for the same case |
| 69 | 21:575 `#timing-mpd-inband` | In addition to the MPD@minimumUpdatePeriod mechanism for defining the MPD validity duration, a DASH service … | 00-live-services:485 | — / — | partial / reworded | Part 4 | D-P2-08 | Part 4 covers segment-based signalling, not the validity semantics |
| 70 | 21:581 `#timing-mpd-inband` | Services SHALL NOT require clients to support in-band events - it is an optional optimization … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 71 | 21:590 `#timing-mpd-updates-add-content` | Segment references SHALL NOT be added to any period other than the last period. | 00-live-services:375 | — / — | covered in Part 4 | Part 4 | — |  |
| 72 | 21:592 `#timing-mpd-updates-add-content` | An MPD update MAY combine adding segment references to the last period with adding of … | 00-live-services:372 | — / — | partial / reworded | Part 4 | D-P2-08 | Both mechanisms listed; combination not stated |
| 73 | 21:592 `#timing-mpd-updates-add-content` | An MPD update that adds content MAY be combined (ref). | 00-live-services:384 | — / — | covered in Part 4 | Part 4 | — |  |
| 74 | 21:601 `#timing-mpd-updates-add-content` | Such self-extending reference sequences are equivalent to explicitly defined segment reference sequences that extend to … | 00-live-services:349 | — / — | partial / reworded | Part 4 | D-P2-08 | Self-extending sequences not stated |
| 75 | 21:612 `#timing-mpd-updates-remove-content` | Multiple content removal mechanisms MAY be combined in a single MPD update. | — | — / — | missing | Part 4 | D-P2-08 |  |
| 76 | 21:612 `#timing-mpd-updates-remove-content` | An MPD update that removes content MAY be combined (ref). | 00-live-services:384 | — / — | covered in Part 4 | Part 4 | — |  |
| 77 | 21:628 `#timing-mpd-updates-remove-content` | Therefore, an MPD update removing content SHALL NOT remove any segment references to media segments … | 00-live-services:411 | — / — | covered in Part 4 | Part 4 | — |  |
| 78 | 21:635 `#timing-mpd-updates-remove-content` | Clients SHALL NOT fail catastrophically if an MPD update removes already buffered data but MAY … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 79 | 21:639 `#timing-mpd-updates-remove-content` | Explicitly defined segment references (S elements) SHALL be removed when they have expired (i.e. the … | 00-live-services:420 | — / — | covered in Part 4 | Part 4 | — |  |
| 80 | 21:640 `#timing-mpd-updates-remove-content` | A repeating explicit segment reference (S element with @r != 0) SHALL NOT be removed … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 81 | 21:641 `#timing-mpd-updates-remove-content` | Periods with their end points before the time shift buffer SHALL be removed. | 00-live-services:422 | — / — | covered in Part 4 | Part 4 | — |  |
| 82 | 21:649 `#timing-mpd-updates-theend` | When an MPD is updated to a state that describes the final content of a … | 00-live-services:426 | — / — | covered in Part 4 | Part 4 | — |  |
| 83 | 21:651 `#timing-mpd-updates-theend` | Upon detecting the removal of MPD@minimumUpdatePeriod clients SHOULD present a user experience suitable for end … | 00-live-services:436 | — / — | covered in Part 4 | Part 4 | — |  |
| 84 | 21:655 `#timing-mpd-updates-theend` | If the ending live service is to be converted to a static presentation for on-demand … | 00-live-services:443 | — / — | covered in Part 4 | Part 4 | — |  |
| 85 | 21:655 `#timing-mpd-updates-theend` | The resulting static presentation MAY remain accessible on the same URL as the original dynamic … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 86 | 21:659 `#timing-mpd-updates-theend` | Clients SHALL NOT lose track of the playback position if a dynamic presentation becomes a … | 00-live-services:445 | — / — | covered in Part 4 | Part 4 | — | Part 4 omits the clause on a longer static time span |
| 87 | 21:661 `#timing-mpd-updates-theend` | The MPD of a dynamic presentation in which all content has expired (and which is … | — | — / — | missing | Part 4 | D-P2-08 |  |
| 88 | 21:667 `#timing-mpd-refreshes` | Clients presenting dynamic presentations SHALL execute the following MPD refresh logic: | 00-live-services:454 | — / — | covered in Part 4 | Part 4 | — |  |
| 89 | 21:671 `#timing-mpd-refreshes` | The clients MAY refresh the MPD at any point. | 00-live-services:461 | — / — | covered in Part 4 | Part 4 | — |  |
| 90 | 21:681 `#conditional-mpd-downloads` | Clients using HTTP to perform MPD refreshes SHOULD use conditional GET requests as specified in … | 00-live-services:468 | — / — | covered in Part 4 | Part 4 | — |  |
| 91 | 21:692 `#missing-segments` | Therefore, DASH services SHALL NOT publish periods that have missing segments, whether the segment loss … | — | B:1216 / P:1225 | covered in Part 2 baseline | Part 2 | — |  |
| 92 | 21:699 `#missing-segments` | Instead, DASH services SHOULD start a new period that does not include the representation that … | — | B:1228 / P:1237 | covered in Part 2 baseline | Part 2 | — |  |
| 93 | 21:706 `#missing-segments` | Advisement: Some DASH clients experience difficulties when transitioning to/from a very short period ... Implementations … | — | B:1242 / P:1251 | covered in Part 2 baseline | Part 2 | — |  |
| 94 | 21:708 `#missing-segments` | Alternatively, given a sufficiently capable DASH packager and provided that technical constraints of representations are … | — | B:1244 / P:1253 | covered in Part 2 baseline | Part 2 | — |  |
| 95 | 21:716 `#standalone-text-timing` | Timecodes in stand-alone text files SHALL be relative to the period start point. | — | B:1257 / P:1266 | covered in Part 2 baseline | Part 2 | — |  |
| 96 | 21:718 `#standalone-text-timing` | @presentationTimeOffset SHALL NOT be present and SHALL be ignored by clients if present. | — | B:1259 / P:1268 | covered in Part 2 baseline | Part 2 | — |  |
| 97 | 21:739 `#timing-nonos` | The @presentationDuration attribute SHALL NOT be used. | — | B:1268 / P:1277 | covered in Part 2 baseline | Part 2 | — |  |
| 98 | 21:740 `#timing-nonos` | The @availabilityTimeComplete attribute SHALL NOT be used. | 02-low-latency:394 | B:1270 / P:1279 | contradicted by Part 4; Part 2 proposal PC-P2-01 | Part 2 | D-P2-01 | Part 4 clients act on @availabilityTimeComplete=false; PC-P2-01 proposes an exception |
| 99 | 21:741 `#timing-nonos` | There SHALL NOT be "missing content segments" ([DASH] 6.2.6) in the content. | — | B:1273 / P:1284 | covered in Part 2 baseline | Part 2 | — |  |
| 100 | 22:5 `#addressing` | Addressing modes not defined in this chapter SHALL NOT be used by DASH services. | — | — / P:501 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 101 | 22:5 `#addressing` | Clients SHOULD support all addressing modes defined in this chapter. | — | — / P:501 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 102 | 22:7 `#addressing` | All representations in the same adaptation set SHALL use the same addressing mode. Representations in … | — | B:483 / P:504 | proposal only (PC-P2-07) | Part 2 | D-P2-07 | First two sentences in baseline (483); Period-connected sentence only in PC-P2-07 |
| 103 | 22:9 `#addressing` | You SHOULD choose the addressing mode based on the nature of the content: | — | B:487 / P:509 | covered in Part 2 baseline | Part 2 | — |  |
| 104 | 22:21 `#addressing` | A service MAY use simple addressing which enables the packager logic to be very simple. | — | B:492 / P:514 | covered in Part 2 baseline | Part 2 | — |  |
| 105 | 22:45 `#addressing-indexed` | Multiple representations SHALL NOT be stored in the same CMAF track file (i.e. no multiplexed … | — | B:535 / P:558 | covered in Part 2 baseline | Part 2 | — |  |
| 106 | 22:47 `#addressing-indexed` | At least one Representation/BaseURL element SHALL be present in the MPD, containing a URL pointing … | — | B:538 / P:561 | covered in Part 2 baseline | Part 2 | — |  |
| 107 | 22:49 `#addressing-indexed` | The SegmentBase@indexRange attribute SHALL be present in the MPD. | — | B:541 / P:564 | covered in Part 2 baseline | Part 2 | — |  |
| 108 | 22:51 `#addressing-indexed` | The SegmentBase@timescale attribute SHALL be present and its value SHALL match the value of the … | — | B:546 / P:569 | covered in Part 2 baseline | Part 2 | — |  |
| 109 | 22:53 `#addressing-indexed` | The SegmentBase/Initialization@range attribute SHALL identify the byte range of the initialization segment in the CMAF … | — | B:551 / P:574 | covered in Part 2 baseline | Part 2 | — |  |
| 110 | 22:53 `#addressing-indexed` | The Initialization@sourceURL attribute SHALL NOT be used. | — | B:551 / P:574 | covered in Part 2 baseline | Part 2 | — |  |
| 111 | 22:80 `#addressing-indexed-indexstructure` | The index segment SHALL consist of a single Segment Index Box (sidx) as defined by … | — | — / — | missing | Part 2 | D-P2-07, D-P2-08 | Not carried over (noted in PC-P2-07) |
| 112 | 22:111 `#addressing-indexed-indexstructure` | The values of the fields SHOULD be determined as follows: | — | — / — | missing | Part 2 | D-P2-07, D-P2-08 | Not carried over (noted in PC-P2-07) |
| 113 | 22:172 `#addressing-explicit` | The MPD SHALL contain a SegmentTemplate/SegmentTimeline element, containing a set of segment references that satisfies … | 00-live-services:157 | B:587 / P:609 | covered in Part 2 baseline | Part 2 | — | Part 4 describes it informally |
| 114 | 22:180 `#addressing-explicit` | The value of S@r is nonnegative, except for the last S element which MAY have … | 00-live-services:162 | — / P:618 | contradicted by Part 4; Part 2 proposal PC-P2-07 | Part 2 | D-P2-07 | Part 4 describes a negative @r repeating "until the next @t" |
| 115 | 22:182 `#addressing-explicit` | (ref) MAY add more S elements, remove expired S elements, increment SegmentTemplate@startNumber, add the S@t … | — | — / P:631 | proposal only (PC-P2-07) | Part 2 | D-P2-07 | Part 4 MPD update clauses do not reference it |
| 116 | 22:184 `#addressing-explicit` | The S@n attribute SHALL NOT be used - segment numbers form a continuous sequence starting … | — | — / P:624 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 117 | 22:186 `#addressing-explicit` | The SegmentTemplate@eptDelta attribute SHALL NOT be present. | — | — / P:627 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 118 | 22:188 `#addressing-explicit` | The SegmentTemplate@media attribute SHALL contain the URL template for referencing media segments. | — | B:575 / P:597 | covered in Part 2 baseline | Part 2 | — |  |
| 119 | 22:188 `#addressing-explicit` | The SegmentTemplate@initialization attribute SHALL contain the URL template for referencing initialization segments. | — | B:575 / P:597 | covered in Part 2 baseline | Part 2 | — |  |
| 120 | 22:190 `#addressing-explicit` | Either the $Time$ or $Number$ template variable SHALL be present in SegmentTemplate@media to uniquely identify … | — | B:579 / P:601 | covered in Part 2 baseline | Part 2 | — |  |
| 121 | 22:288 `#addressing-simple` | The @eptDelta attribute SHALL be present if its value is not zero. | — | B:633 / P:682 | covered in Part 2 baseline | Part 2 | — |  |
| 122 | 22:294 `#addressing-simple` | The SegmentTemplate@media attribute SHALL contain the URL template for referencing media segments. | — | B:575 / P:597 | covered in Part 2 baseline | Part 2 | — |  |
| 123 | 22:294 `#addressing-simple` | The SegmentTemplate@initialization attribute SHALL contain the URL template for referencing initialization segments. | — | B:575 / P:597 | covered in Part 2 baseline | Part 2 | — |  |
| 124 | 22:296 `#addressing-simple` | Either the $Time$ or $Number$ template variable SHALL be present in SegmentTemplate@media to uniquely identify … | — | B:579 / P:601 | covered in Part 2 baseline | Part 2 | — |  |
| 125 | 22:327 `#addressing-simple-inaccuracy` | When using simple addressing, the samples contained in a media segment MAY cover a different … | — | B:613 / P:662 | partial / reworded | Part 2 | D-P2-08 | Informative advisement only |
| 126 | 22:338 `#addressing-simple-inaccuracy` | The maximum deviation of either edge is 50% of the nominal media segment duration and … | — | B:613 / P:662 | partial / reworded | Part 2 | D-P2-08 | Informative advisement only ("up to ±50%") |
| 127 | 22:346 `#addressing-simple-inaccuracy` | The [=media segment] that starts at or overlaps the period start point SHALL contain a … | — | — / P:690 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 128 | 22:347 `#addressing-simple-inaccuracy` | The [=media segment] that ends at or overlaps the period end point SHALL contain a … | — | — / P:690 | proposal only (PC-P2-07) | Part 2 | D-P2-07 |  |
| 129 | 29:5 `#timescale-constraints` | All timescales are start times used in a DASH presentations SHALL be sufficiently small that … | — | B:1286 / P:1307 | covered in Part 2 baseline | Part 2 | — | Draft PR corrects the bound to 2^53 − 1 |
| 130 | 29:19 `#xml-duration-constraints` | All units expressed in MPD fields of datatype xs:duration SHALL be treated as fixed size: | — | B:1300 / P:1321 | covered in Part 2 baseline | Part 2 | — |  |
| 131 | 29:27 `#xml-duration-constraints` | MPD fields having datatype xs:duration SHALL NOT use the year and month units and SHOULD … | — | B:1308 / P:1329 | covered in Part 2 baseline | Part 2 | — |  |

## Limitations

- Coverage is judged against the text of the drafts at the commits named above. The
  ISO/IEC 23009-1 clause numbers cited by the Timing Model (4th edition) were not
  checked against later editions.
- "Covered" means that the same rule is stated; it does not mean that the rule is
  tested. Requirement-to-test mapping is a separate deliverable.
- Rules that Part 4 or Part 2 state beyond the Timing Model (for example the
  low-latency service description, chunked delivery and resynchronization rules) are
  outside the scope of this analysis.

## Review

An independent review on 2026-12-23 re-checked 28 statements of this analysis against the
Timing Model, Part 4 and Part 2: 25 confirmed, 3 partly confirmed, none refuted. The three
corrections (K6, the scope of K7, the DVB note for rows 56 and 57) are applied above.
