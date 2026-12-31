# Open technical questions of the IOPv5 editor's candidate

Branch `integration/register-reconciliation`, based on 38b1ca2 (Part 2 0.5, Part 3 0.4,
Part 4 0.7, Part 12 0.8, Part 13 0.3). This file consolidates the unresolved questions of
the resolution logs, the review-fix logs, the handoffs, the Part 13 review, the campaign 9
reviews and the campaign 9 validator comparison. Several of these reports list the same
question, so each one appears here once.

The register items these questions come from are closed or marked open in
[`REGISTER-RECONCILIATION.md`](REGISTER-RECONCILIATION.md).

Campaign 10 (branch `campaign10/open-questions`) adds a recommendation to each of OQ-01 to OQ-14 and
OQ-18, with evidence in [`c10/questions/`](c10/questions/SUMMARY.md) and a draft MPEG package in
[`c10/mpeg-clarification-package.md`](c10/mpeg-clarification-package.md). The interim rules below stay in
force until the editor decides. OQ-15 to OQ-17 are handled by the Part 11 stream.

Campaign 11 sorts the recommendations into the editor review package
[`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md): OQ-03, OQ-05, OQ-07 (apart from `application`),
OQ-08 (items 1 and 2), OQ-09 to OQ-14, OQ-18 (policy) and OQ-21 are category 2 recommendations, implemented on
branch `campaign11/recommendations` and closed when the editor accepts them en bloc; OQ-06 and OQ-08 item 3
are questions Q1 and Q2, and the OQ-18 check is part of question Q4. Each question below has a "Campaign 11" line.

Campaign 12 (profiles stream) removes the drafting-only clauses "Open Issues and Work Items" from Parts 2
(revision 0.6), 3 (revision 0.5) and 11 (revision 0.3). Every row of those clauses is kept here: Part 2 edit lists
and `prft` as OQ-01 (V-20), `$Time$` with `$Number$` as OQ-02 and V-08, the `@profiles` subset as OQ-04 and V-09, the
clause numbers as V-01; Part 3 clause numbers as V-01; Part 11 timed metadata `@contentType` as OQ-17 (question Q3
and erratum E-P10-1), MPD Patch as OQ-15, MPD anchors as OQ-16 and V-14, the references as V-13. The Part 11 row
"Conformance mapping" is closed: the Part 12 statements P12-11-* exist since Part 12 revision 0.10.

Scope rules:

- A question is listed only if the applicable specifications, the DASH-IF documents and the
  implementation evidence available to the editors cannot settle it.
- Questions that the text now settles are listed in section 4, with the text that settles them.
- Clause numbers to be checked against licensed text are verification tasks (section 5), not
  questions.
- Errors in published documents (section 6) and tool defects (section 7) are not questions either.

"Strength" gives the keyword of the interim rule and the class of its requirement or check
(`agreed`, `editor-resolved`, `open`; Part 12 checks normative or experimental).
`P2 #anchor` is an anchor of `specs/part02-core-cmaf/01-core-cmaf.inc.md`; P3 and P4 are the
corresponding parts.

## Summary

| ID | Question in one line | Interim rule | Who can answer |
|---|---|---|---|
| OQ-01 | Is the media time of a `prft` box counted before or after the track's edit list? | should not (open) | MPEG |
| OQ-02 | May one segment URL template use both `$Time$` and `$Number$`? | should not (open); Part 4: one of them, shall | MPEG |
| OQ-03 | May `SegmentTemplate@duration` be present together with a SegmentTimeline? | should not, experimental warning, until V-08 (Campaign 12, 2.6) | MPEG |
| OQ-04 | Must every `@profiles` value of a lower level also appear at the higher levels? | should (open); shall for DASH-IF identifiers in `MPD@profiles` | MPEG |
| OQ-05 | Should each Adaptation Set of mixed on-demand content also list `dash-if-mixed`? | Decided (2.7): shall, P3-R041; ISO semantics pending V-09 | DASH-IF IOP TF |
| OQ-06 | Does the reused identifier `dash-if-ondemand` still imply the IOP v4.3 3.2.4 video and audio rules? | Decided (Q1, alternative B): yes, P3-R042, unless a media-specific part specifies otherwise | DASH-IF IOP TF, tool maintainers |
| OQ-07 | Which `prft` flag values mean "encoder" and which mean "captured"? | implementation values accepted; shall carry matching flags | MPEG |
| OQ-08 | Which ServiceDescription applies when both the MPD and the Period have one? | not specified; should use the MPD level | MPEG, DASH-IF IOP TF |
| OQ-09 | Suggested presentation delay or target latency: which one does the client follow? | no rule | MPEG, DASH-IF IOP TF |
| OQ-10 | Do the MPD update rules apply when a live MPD becomes static at the same URL? | may, under conditions | MPEG, DASH-IF IOP TF |
| OQ-11 | May a server announce a Segment before the previous one is complete (ATO longer than a Segment)? | no rule (Note) | MPEG, DASH-IF IOP TF |
| OQ-12 | What is a first Period without `@start` in a live MPD, and are never-updated live MPDs allowed? | shall have `@minimumUpdatePeriod` if the end is unknown | MPEG, DASH-IF IOP TF |
| OQ-13 | How does a low-latency client behave at a Period boundary? | latency per Period, shall; nothing more | DASH-IF IOP TF |
| OQ-14 | Is the low-latency identifier registered, and should it drop `www.`? | identifier of r8 used | Part 1 editor, DASH-IF IOP TF |
| OQ-15 | Do MPD Patch, CMCD, Content Steering and MPD Variable Substitution get IOP v5 text? | MPD Patch out of this edition | DASH-IF IOP TF |
| OQ-16 | Where do `#t=` media fragments and restart belong (#77, #82)? | Part 11 0.2: trick modes and restart settled (Part 11 `#trick-mode`, `#restart`); the reference point of `#t=` with `Period@start` remains open (Issue in Part 11 `#mpd-anchors`) | DASH-IF IOP TF |
| OQ-17 | Does Part 11 cover query and token mechanisms, and how are metadata tracks split with Part 10? | Part 11 0.2: query and token mechanisms by reference (P11-R033); timed metadata tracks in Part 10; the Part 10 `@contentType="meta"` value is a separate technical erratum question | Part 1 editor, DASH-IF IOP TF |
| OQ-18 | May a requirement that restates ISO/IEC 23009-1 be classed `agreed` without checking the ISO text? | classed agreed, check basis recorded | DASH-IF IOP TF |
| OQ-21 | Do the Part 2 `@codecs` and `@timescale` rules apply to image (thumbnail) Adaptation Sets? | Decided (2.3): both may be absent (P2-R216), inherited values apply | Part 2 and Part 11 editors |
| OQ-22 | Part 2 coverage gaps from the Part 13 0.4 review (bitstream switching, `ExtendedBandwidth`, xlink, switching-set alignment) | no text | Part 2 editor, DASH-IF IOP TF |

## 1. Technical questions about DASH semantics

### OQ-01 Edit lists and producer reference time

- **Question.** A `prft` box in a Segment pairs a wall-clock time with a media time. A track can
  have an edit list that shifts its timeline, for example to hide audio priming samples. Is the
  media time in the `prft` box counted before or after that shift?
- **Why the sources cannot settle it.**
  - The public texts of ISO/IEC 14496-12 and 23009-1 available to the editors do not say, and the
    licensed text was not checked. r8, the Timing Model and IOP v4.3 are silent.
  - Packagers use both readings (campaign 8 observation O-10). FFmpeg writes the media time after
    the edit, and one public low-latency stream uses an MPD timeline before a 4096-sample audio
    edit. The FFmpeg and GPAC files examined have no effective edit list, so they cannot tell the
    two readings apart.
  - The difference equals the edit shift: about 21 ms for one AAC frame, 85 ms for 4096 samples at
    48 kHz.
- **Interim rule.** P2-R183: in a Representation that carries producer reference times, an edit
  list that shifts the presentation timeline **should not** be used (class open). Part 12 reports
  both readings with an experimental check (P12-2-SEG-04).
- **Who can answer.** MPEG (ISOBMFF and DASH).
- **Affected.** P2 `#producer-reference-time` (Issue), P2-R183. P4 `#ll-adaptation-set` (Issue
  that refers to Part 2; P4-R257 retired). Campaign 8 D-T-05 and ambiguity S-3.
- **Campaign 10 recommendation.** Keep P2-R183 (open); MPEG package question M-1, with replacement text for both answers. Class (a). Details: [`c10/questions/OQ-01.md`](c10/questions/OQ-01.md).

### OQ-02 `$Time$` and `$Number$` in one template

- **Question.** A segment URL template can insert either the segment number or the segment start
  time. May one template contain both?
- **Why the sources cannot settle it.**
  - The Timing Model says "either". The IOP v4.3 derivation uses `$Number$` if present, otherwise
    `$Time$`.
  - r8 says "`$Number$` and `$Time$`" in one place (9.X.4.3 item 3), but "either … or" elsewhere and
    in its packager table.
  - The MPD schema types `@media` as a string. A prohibition is recalled for early editions of
    ISO/IEC 23009-1, but not checked for the 2022 or 2026 edition.
  - Every implementation examined uses only one of them.
- **Interim rule.** P2-R211: `@media` **should not** contain both (class open). Experimental check
  `P2_TEMPLATE_NUMBER_AND_TIME` (P12-2-MPD-85); the normative check P12-2-MPD-22 does not reject
  the combination. Part 4 P4-R101: one of the two **shall** be present ("or", editor-resolved).
- **Who can answer.** MPEG.
- **Affected.** P2 `#template-variables` (Issue), P2-R211 (P2-R188 retired). P4
  `#ll-adaptation-set`, P4-R101. Register P3/C8, review R23-13.
- **Campaign 10 recommendation.** Verification task V-08 first: "shall not" (agreed) if ISO/IEC 23009-1 forbids the combination, otherwise "should not" as editor-resolved; MPEG question M-3 only if the text is unclear. dashcheck rejects the combination, the Conformance Software does not, dash.js and Shaka substitute both. Details: [`c10/questions/OQ-02.md`](c10/questions/OQ-02.md).
- **Campaign 12 (profiles stream).** Unverified (no standards-library access). P2-R211 stays "should not" with an experimental warning; the Issue in P2 `#template-variables` is replaced by the note "ISO verification pending (V-08)". Q4 item 1; MPEG clarification package (block E1).

### OQ-03 Segment duration together with a SegmentTimeline

- **Question.** When the Segment times are listed one by one in a SegmentTimeline, may the
  template also carry a nominal Segment duration (`SegmentTemplate@duration`)?
- **Why the sources cannot settle it.** The Timing Model says the attribute "is not present" and
  cites an ISO/IEC 23009-1 clause that could not be checked. The schema permits both. No agreed
  DASH-IF text states it with a keyword.
- **Interim rule.** P2-R212: the attribute **should not** be present with explicit addressing
  (class open). Experimental check `P2_TIMELINE_WITH_DURATION` (P12-2-MPD-86).
- **Who can answer.** MPEG.
- **Affected.** P2 `#explicit-addressing` (Issue), P2-R212. Review R23-16 and its question Q6
  (first part).
- **Campaign 10 recommendation.** Raise P2-R212 to "shall not", class agreed, on the DASH-IF Timing Model; the Conformance Software Schematron (l. 188) and dashcheck reject the combination. Class (b); editor decision; V-08 adds the ISO clause. Details: [`c10/questions/OQ-03.md`](c10/questions/OQ-03.md).
- **Campaign 11.** Recommendation 2.6 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: P2-R212 raised to shall not (agreed, Timing Model), validator error P2_TIMELINE_WITH_DURATION; the Issue becomes a Note. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.
- **Campaign 12 (profiles stream).** The Campaign 12 instruction (block B2, 2.6) approves avoiding the combination but makes a shall-not rule and an error depend on Q4. With V-08 unverified, P2-R212 is "should not" again (source agreement unchanged: Timing Model), with the note "ISO verification pending (V-08)", which also states that a stronger rule without an ISO prohibition would be an additional IOP constraint; P2_TIMELINE_WITH_DURATION is a warning and P12-2-MPD-86 (revision 3) is experimental by class override. Open until V-08.

### OQ-04 Subset rule for `@profiles`

- **Question.** If an Adaptation Set or Representation names profiles in its own `@profiles`,
  must every one of them also be named at the level above (Adaptation Set, MPD)?
- **Why the sources cannot settle it.**
  - IOP v4.3 2.4.2 requires a claimed profile in `MPD@profiles`. That rule is agreed and
    implemented for DASH-IF identifiers.
  - The general subset relation is attributed to ISO/IEC 23009-1 but is only recalled.
  - Both conformance tools enforce it as an error: the Conformance Software Schematron, and
    dashcheck `MPD-PROFILE-SUBSET`. This is evidence of practice, not of the specification.
- **Interim rule.** P2-R215 **should** (class open), with the experimental check
  `P2_PROFILES_NOT_SUBSET` (P12-2-MPD-89). For the DASH-IF identifiers the rule is "shall"
  (agreed): P2-R106, P3-R036, P3-R039.
- **Who can answer.** MPEG.
- **Affected.** P2 `#multi-period-profile-signalling`; P3 `#mixed-on-demand`, `#ondemand-profile`.
  Review R23-04; comparison R-5.
- **Campaign 10 recommendation.** Verification task V-09 (ISO `@profiles` semantics): "shall" (agreed) if confirmed, otherwise editor-resolved "should". Not an MPEG question. New tool-defect candidate T-21. Details: [`c10/questions/OQ-04.md`](c10/questions/OQ-04.md).
- **Campaign 12 (profiles stream).** Unverified (Q4 item 3). P2-R215 stays "should" with an experimental warning; notes "ISO verification pending (V-09)" in P2 `#multi-period-profile-signalling` and P3 `#mixed-on-demand`. The Part 3 exception for Thumbnail Tile Adaptation Sets (P3-R043, FR-04) does not depend on the outcome.
- **Campaign 12 final decisions (D2, supplement to ED-12, 2026-12-26).** A Thumbnail Tile Adaptation Set is not required to signal `urn:mpeg:dash:profile:isoff-live:2011` because it uses a SegmentTemplate. P3-R045 (its own `@profiles` names the profile whose addressing it uses; review fixes F-4, F-5) is retired with its check `P3_ONDEMAND_THUMBNAIL_PROFILES` (P12-3-MPD-26 retired); the profile signalling rules of mixed on-demand content do not apply to Thumbnail Tile Adaptation Sets; no DASH-IF thumbnail profile identifier is introduced. The addressing exception P3-R043 stays. The profile inheritance, subset and conformance semantics for such Adaptation Sets are verification task V-50.

### OQ-05 Mixed on-demand identifier on each Adaptation Set

- **Question.** In mixed on-demand content, each Adaptation Set signals a live or an on-demand
  profile. Under the IOP v4.3 profile rules, a check for the mixed profile then skips those
  Adaptation Sets. Should each of them also list `http://dashif.org/guidelines/dash-if-mixed`?
- **Why the sources cannot settle it.**
  - IOP v4.3 3.10.4 describes per-Period identifiers, and v4.3 2.4.2 prunes Adaptation Sets that
    do not list a profile.
  - Per-Adaptation-Set signalling replaces `Period@profiles`, which is in no schema edition. It is
    new in IOP v5 (direction F), so no earlier text covers the combination.
  - The Conformance Software still expects `Period@profiles` (T-08), so it gives no evidence
    either.
- **Interim rule.** No rule. The examples signal only the live or on-demand identifier on the
  Adaptation Sets. P3-R028 and P3-R036 ("shall", in `MPD@profiles`) apply.
- **Who can answer.** DASH-IF IOP TF.
- **Affected.** P3 `#mixed-on-demand`, `#open-issues`; P3-R028, P3-R036.
- **Campaign 10 recommendation.** Require `dash-if-mixed` in the same `@profiles` as the structure identifier (extend P3-R028), because IOP v4.3 2.4.2 otherwise prunes every Adaptation Set from the mixed check. Class (b); editor decision. Details: [`c10/questions/OQ-05.md`](c10/questions/OQ-05.md).
- **Campaign 11.** Recommendation 2.7 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new P3-R041 (the @profiles that carries the structure identifier also contains dash-if-mixed), check P3_MIXED_IDENTIFIER_MISSING. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.
- **Campaign 12 (profiles stream).** Accepted (block B2, 2.7), subject to V-09: P3-R041 stays an editor-resolved "shall" on the basis of IOP v4.3 2.4.2, with the note "ISO verification pending (V-09)". Closed except for V-09.

### OQ-06 What the reused on-demand identifier implies

- **Question.** Part 3 keeps the IOP v4.3 identifier `http://dashif.org/guidelines/dash-if-ondemand`.
  Do the general IOP v4.3 video and audio signalling rules (v4.3 clause 3.2.4) still apply to
  content that signals it? Both conformance tools apply them.
- **Why the sources cannot settle it.**
  - Part 3 restores the on-demand profile constraints of v4.3 3.10.3 in its own words. It says
    nothing about v4.3 3.2.4.
  - In IOP v5 the media signalling rules belong to Parts 7 and 8.
  - The tools' reading follows from the identifier, not from IOP v5 text: campaign 9 recorded
    252 unmapped tool findings of this kind.
- **Interim rule.** No rule. Content that signals the identifier meets the Part 3 constraints
  (P3-R016 to R021, R030 to R033, R039, R040), all of them "shall" and agreed.
- **Who can answer.** DASH-IF IOP TF. The Conformance Software and dashcheck maintainers then
  adjust their checks.
- **Affected.** P3 `#ondemand-profile`; Part 12 statements of P3-R016 to P3-R040; comparison
  question Q3.
- **Campaign 10 recommendation.** State that the identifier also implies the IOP v4.3 3.2.4 presence rules unless Parts 7 to 9 say otherwise (option B), which matches both tools. Class (b); editor decision. Details: [`c10/questions/OQ-06.md`](c10/questions/OQ-06.md).
- **Campaign 11.** Kept open: question Q1 of the campaign 11 package; not implemented.
- **Campaign 12 (profiles stream).** **Decided: alternative B** (Campaign 12 instruction, block A, Q1). P3 `#ondemand-profile` keeps the identifier with its IOP v4.3 meaning, including the 3.10.3 constraints and the 3.2.4 presence rules unless a media-specific part specifies otherwise; new P3-R042 (editor-resolved, shall), subclause `#ondemand-presence-rules`, check P3_ONDEMAND_PRESENCE_RULES (error), Part 12 P12-3-MPD-24 mapped to the Conformance Software Schematron rules RD3.0 to RD3.5 and RD5.0 to RD5.3. Part 8 `@lang` for Adaptation Sets referenced by a Preselection is the only rule of Parts 7 to 9 read as "specifies otherwise". Closed. **Campaign 12 review fixes (F-2): one sub-question for the editor.** Whether the optional statuses of Part 8 Table 4-3 for `@audioSamplingRate` ("O") and `AudioChannelConfiguration` ("0..N") "specify otherwise" than IOP v4.3 3.2.4 is not settled by the decision. Interim treatment: the text keeps the reading that 3.2.4 applies (editor's note in P3 `#ondemand-presence-rules`); their absence alone is reported by `P3_ONDEMAND_PRESENCE_RULES_PART8` with check severity warning (P12-3-MPD-24), never as a failure.
- **Campaign 12 final decisions (D1, supplement to ED-12, 2026-12-26).** **Decided.** The explicit optionality in Part 8 takes precedence over the IOP v4.3 3.2.4 presence rules: `@audioSamplingRate` ("O") and AudioChannelConfiguration ("0..N") may be absent in content that signals the DASH-IF On-Demand Profile. P3 `#ondemand-presence-rules` lists the three Part 8 exceptions; the editor's note and the interim warning are removed; `P3_ONDEMAND_PRESENCE_RULES_PART8` is withdrawn (P12-3-MPD-24 keeps `P3_ONDEMAND_PRESENCE_RULES` only); `ondemand-presence-part8.mpd` is a positive vector. P3-R042 is unchanged in wording. The Conformance Software (Schematron RD5.x) and dashcheck still report these two items: expected tool divergence, recorded in P12-3-MPD-24. F-2 closed.

### OQ-07 `prft` flag values

- **Question.** The flags of a `prft` box say which instant its wall-clock time refers to, for
  example the encoder input or the capture. Which flag values correspond to the MPD
  ProducerReferenceTime types `encoder` and `captured`?
- **Why the sources cannot settle it.** The correspondence used comes from implementations:
  FFmpeg and GPAC write 0 for the encoder input and 24 for capture, and 1 is used for the encoder
  output. r8 gives the flags 8 and 16 two different meanings. The ISO/IEC 14496-12 text was not
  checked.
- **Interim rule.** P4 `#ll-prft-linkage`: 0 or 1 count as `encoder` and 24 as `captured`; other
  combinations are reported for information only. P4-R258 (editor-resolved): with
  `@inband="true"` the Representations **shall** carry `prft` boxes with the corresponding flags.
- **Who can answer.** MPEG.
- **Affected.** P4 `#ll-prft-linkage` (Issue), P4-R258; P2 `#producer-reference-time` P2-R177;
  review R4-15; campaign 8 ambiguity S-6.
- **Campaign 10 recommendation.** Use the agreed r8 correspondence (0 `encoder`, 24 `captured`) and stop counting 1 as `encoder`; narrowed Issue on `application` (MPEG M-2, low priority). The statement above that GPAC writes 24 is wrong: GPAC writes 0 and 4 (corrected editorially in Part 4, commit a1c5e20). Details: [`c10/questions/OQ-07.md`](c10/questions/OQ-07.md).
- **Campaign 11.** Recommendation 2.8 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: prft flags as in r8 (0 encoder, 24 captured); the Issue is narrowed to `application`, which stays open. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-08 Which ServiceDescription applies

- **Question.** When both the MPD and the current Period contain a ServiceDescription (target
  latency, playback rates), which one does a client use?
- **Related consequence.** ProducerReferenceTime `@id` is unique in the MPD (P2-R178). So in a
  multi-Period live service, an MPD-level `Latency@referenceId` can point to the producer
  reference time of only one Period.
- **Why the sources cannot settle it.**
  - IOP v4.3 and r8 do not say. ISO/IEC 23009-1 (Annex K) may say, but it was not checked.
  - The earlier rule P4-R268 rested on recalled text and was withdrawn.
  - The tools disagree: the Conformance Software reads only Period-level descriptions (T-01),
    dashcheck only MPD-level ones (T-13).
- **Interim rule.** A non-normative sentence in P4 `#ll-client` says that precedence is not
  specified. P4-R250: the ServiceDescription **should** be a child of the MPD element. P4-R249:
  without one, every Period **shall** contain one. P4-R251 (shall) resolves `Latency@referenceId`.
- **Who can answer.** MPEG; DASH-IF IOP TF.
- **Affected.** P4 `#ll-client`, `#ll-so-requirements`; P4-R249 to P4-R252; P2-R178. Reviews R4-25
  and REVIEW-P2-P3 Q4.
- **Campaign 10 recommendation.** Cite DVB-DASH TS 103 285 V1.4.1 10.20.3 (MPD level for the presentation, Period level for that Period, precedence per ISO/IEC 23009-1, verification task V-11); recommend at most one unscoped ServiceDescription per level and no MPD-level `Latency@referenceId` in multi-Period MPDs. dash.js and Shaka read only the MPD level. Details: [`c10/questions/OQ-08.md`](c10/questions/OQ-08.md).
- **Campaign 11.** Recommendation 2.9 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: items 1 and 2: levels of ServiceDescription (DVB-DASH 10.20.3) and new P4-R279 (at most one per Scope), check P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS; item 3 (MPD-level Latency@referenceId) is question Q2 and stays open. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-09 Suggested presentation delay against target latency

- **Question.** An MPD can give a suggested presentation delay and a low-latency target. If the
  two lead to different playback positions, which one does the client follow?
- **Why the sources cannot settle it.** No DASH-IF text decides it. DVB-DASH clause 10.20.4 is
  relevant but was not available. The ISO/IEC 23009-1 text was not checked.
- **Interim rule.** No rule (Issue).
- **Who can answer.** MPEG; DASH-IF IOP TF, together with DVB.
- **Affected.** P4 `#presentation-delay` (Issue), `#ll-client`; review R4-26.
- **Campaign 10 recommendation.** In low-latency mode at the live edge follow `Latency@target`, otherwise SPD (r8 to DVB 10.20.4; DVB 10.9.2, 10.20.1); matches dash.js. Class (b); editor decision. Details: [`c10/questions/OQ-09.md`](c10/questions/OQ-09.md).
- **Campaign 11.** Recommendation 2.10 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new client rule P4-R277 (Latency@target in low-latency mode at the live edge, otherwise MPD@suggestedPresentationDelay). Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-10 Live MPD becoming static at the same URL

- **Question.** When a live MPD is turned into an on-demand (static) MPD at the same address, do
  the normal rules for MPD updates apply to that last update? These rules keep the start time,
  the Period starts, the offsets and the Representations unchanged.
- **Why the sources cannot settle it.** The Timing Model says yes. The pre-published DASH-IF
  live2vod feature permits all on-demand modifications after a grace period. The update
  constraints of ISO/IEC 23009-1 were not checked.
- **Interim rule.** P4-R240 (agreed, live2vod) **may** change `MPD@type` in place only if the
  first Period has a `Period@start` of zero and no Segment has left the time shift buffer.
  Otherwise the change comes after the grace period. Issue box.
- **Who can answer.** MPEG; DASH-IF IOP TF (owners of live2vod).
- **Affected.** P4 `#live-to-vod-transition` (Issue), P4-R240; P2 `#timing-model-differences`;
  review R4-06.
- **Campaign 10 recommendation.** Keep P4-R240; add IOP v4.3 4.6.4 as a source of step 3; narrow the Issue to the ISO update constraints (MPEG M-4, low priority). The Issue wording was corrected editorially (commit a1c5e20). Details: [`c10/questions/OQ-10.md`](c10/questions/OQ-10.md).
- **Campaign 11.** Recommendation 2.11 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: IOP v4.3 4.6.4 cited; the Issue is narrowed to the ISO/IEC 23009-1 update constraints, which stay open (MPEG question M-4, not submitted). Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-11 Availability time offset longer than a Segment

- **Question.** In chunked low-latency delivery, the availability time offset lets a server
  announce a Segment before it is complete. If the offset is longer than one Segment, may a
  Segment be announced before the previous Segment is complete, or before its first sample
  exists?
- **Why the sources cannot settle it.** No DASH-IF or ISO text was found. The r8 bound, relative
  to the maximum Segment duration, cannot be met with short Segments.
- **Interim rule.** No rule change. A Note in P4 `#ll-chunked-as` covers the case. P4-R260 (shall)
  defines the permitted effective offset.
- **Who can answer.** MPEG; DASH-IF IOP TF.
- **Affected.** P4 `#ll-chunked-as`, P4-R260; review R4-10.
- **Campaign 10 recommendation.** Settled for the Low-Latency Service Offering by P4-R260 (r8); for Segments shorter than the ATO add a client "should not" that limits the ATO to the Segment duration (GPAC behaviour, DVB 4.2.9). Class (b) for the residual case. Details: [`c10/questions/OQ-11.md`](c10/questions/OQ-11.md).
- **Campaign 11.** Recommendation 2.12 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new client rule P4-R278 (the effective ATO is applied to a Segment only up to its duration). Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-12 First Period without a start time; live MPDs that are never updated

- **Question.** What does a first Period without a start time mean in a live MPD? DASH calls
  this an "early available Period". And should Part 4 allow a live MPD that is never updated and
  has no known end, as the Timing Model does?
- **Why the sources cannot settle it.** The early-available semantics are in the current ISO/IEC
  23009-1 edition, which was not checked. The Timing Model permits a never-updated dynamic MPD.
  IOP v4.3 (4.4.2.1, Table 13) requires `MPD@minimumUpdatePeriod` when the end is unknown.
- **Interim rule.** P4-R017 (agreed, v4.3): `MPD@minimumUpdatePeriod` **shall** be present when the
  end of the presentation is not known in advance. A Note in P4 `#live-so-requirements` says
  that the never-updated case is not supported. There is no rule for a first Period without
  `@start`.
- **Who can answer.** MPEG; DASH-IF IOP TF.
- **Affected.** P4 `#live-so-requirements`, `#live-segment-derivation`; P4-R012, P4-R017; reviews
  R4-02 (c), R4-29.
- **Campaign 10 recommendation.** Add "the first Period shall have `Period@start`" (agreed: IOP v4.3 4.3.2.1 Table 8 and 4.4.2.1 Table 13); keep P4-R017 and its Note. dash.js skips a dynamic first Period without `@start`. Details: [`c10/questions/OQ-12.md`](c10/questions/OQ-12.md).
- **Campaign 11.** Recommendation 2.13 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new P4-R276 (the first Period shall have Period@start, IOP v4.3 Tables 8 and 13), check P4_FIRST_PERIOD_START_MISSING. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-13 Low-latency client at Period boundaries

- **Question.** How should a low-latency client behave when a new Period starts: joining,
  catching up to the target latency, resynchronizing?
- **Why the sources cannot settle it.** r8 has no text on it, IOP v4.3 has no low-latency Period
  rules, and no implementation evidence was collected.
- **Interim rule.** P4-R263 (agreed, r8): the client **shall** compute the latency within each
  Period. The Period-boundary rules of Part 2 apply. There is no specific low-latency rule.
- **Who can answer.** DASH-IF IOP TF (live and low-latency experts).
- **Affected.** P4 `#ll-client`; register E-1.
- **Campaign 10 recommendation.** Continue latency control across Period boundaries, no obligation to react to latency changes within a Period, and the same ServiceDescription parameters across seamless boundaries (DVB 10.20.4, 11.18.3). Class (b); editor decision. Details: [`c10/questions/OQ-13.md`](c10/questions/OQ-13.md).
- **Campaign 11.** Recommendation 2.14 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new P4-R280 to P4-R282 (latency control across Period boundaries; DVB-DASH 10.20.4 and 11.18.3). Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

### OQ-14 Low-latency profile identifier

- **Question.** Part 4 uses the low-latency identifier
  `http://www.dashif.org/guidelines/low-latency-live-v5` from r8. Is it registered? Should it use
  the host `dashif.org`, without `www.`, like the other DASH-IF identifiers?
- **Why the sources cannot settle it.** No public record shows a registration. Part 1 Annex A
  does not list the identifier. Changing it would break services that already signal it, and
  there is no evidence on how many do.
- **Interim rule.** The r8 identifier is used unchanged.
- **Who can answer.** The Part 1 editor (identifier list); DASH-IF IOP TF.
- **Affected.** P4 `#ll-so-general`; Part 1 Annex A (E-P1-3); Part 13 record
  `profile-dashif-low-latency`; register E-2.
- **Campaign 10 recommendation.** Keep the r8 identifier exactly (with `www.`), because livesim2, the GPAC dasher and the Conformance Software use it; it is not in the DASH-IF registry. Prepare, do not submit, a registry entry; Part 1 erratum E-P1-3. Class (b). Details: [`c10/questions/OQ-14.md`](c10/questions/OQ-14.md).
- **Campaign 11.** Recommendation 2.15 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: the identifier is used exactly as written in r8, including www.; registry entry and Part 1 erratum E-P1-3 remain prepared, not submitted. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

## 2. Scope questions

### OQ-15 Extension specifications

- **Question.** Do MPD Patch, CMCD, Content Steering and MPD Variable Substitution get IOP v5
  text, or does IOP v5 only point to the separate DASH-IF and CTA documents?
- **Why open.** No part specifies them. No interoperability evidence for MPD Patch was
  available.
- **Interim rule.** MPD Patch is out of this edition (Note in P4 `#live-mpd-updates`). The others
  are not mentioned.
- **Who can answer.** DASH-IF IOP TF.
- **Affected.** Part 4; Part 13 records `mpd-patching`, `cmcd`, `content-steering`, `varsub`.
- **Campaign 10 status (Part 11 revision 0.2).** CMCD (CTA-5004, P11-R030), Content Steering
  (ETSI TS 103 998 V1.1.1, P11-R031, P11-R032) and variable substitution with query and header
  parameters (ISO/IEC 23009-1 flexible insertion of URL parameters, P11-R033) are specified by
  reference: editor-resolved, to be confirmed by the editor (D-P11-09 to D-P11-11). **MPD Patch
  remains open**: specified by ISO/IEC 23009-1 and not profiled; the interim rule (the complete
  MPD is also offered) is P11-R029, class open, with an Issue in Part 11 `#mpd-patch` on the
  provisions of the DASH-IF draft (D-P11-08). Part 12 statement P12-11-MAN-07 (experimental).
- **Campaign 12 (profiles stream).** CMCD, Content Steering and URL parameters confirmed (recommendation 2.1, block B1). MPD Patch confirmed by reference only (2.2): the Issue in Part 11 `#mpd-patch` is now a Note stating that not profiling MPD Patch is not a prohibition; P11-R029 stays open and P12-11-MAN-07 experimental. Whether a later edition profiles MPD Patch stays open here.

### OQ-16 Media fragments and restart

- **Question.** Where are `#t=` media fragments and MPD anchors (issue #77) and restart
  (issue #82) specified: in Part 2, for all presentations, or in Part 11? Part 11 is also asked to
  confirm that it owns trick-mode signalling and client behaviour.
- **Why open.** D-P3-05 removed them from Part 3. Neither Part 2 nor Part 11 has text.
- **Interim rule.** No text.
- **Who can answer.** DASH-IF IOP TF (editors of Parts 2 and 11).
- **Affected.** P3 `#seeking-trick-modes`; Part 11 `#trick-mode`; `handoff-p3.md` (Part 2 item 4,
  Part 11 item 1).
- **Campaign 10 status (Part 11 revision 0.2).** Trick-mode ownership settled: Part 11 owns
  trick-mode signalling and client behaviour (D-P11-01). Restart settled: a new
  `MPD@availabilityStartTime` at the same URL is not permitted by Part 4
  `#live-mpd-update-constraints`; Part 11 `#restart` points there (D-P11-13). **`#t=` remains
  open**: Part 11 `#mpd-anchors` points to the ISO/IEC 23009-1 MPD anchors; the reference point of
  `t` for a dynamic MPD with `Period@start` (DASH-IF-IOP issue 416) is an Issue and a candidate MPEG
  question (D-P11-12).
- **Campaign 12 (profiles stream).** The Issue in Part 11 `#mpd-anchors` is replaced by the note "ISO verification pending (V-14)"; no rule until V-14; candidate question of the MPEG clarification package (block E1).

### OQ-17 Scope of Part 11

- **Question.** Part 1 says that Part 11 covers query and token mechanisms (#30), and Part 11 does
  not. Part 11 also asks for a split of metadata tracks with Part 10. Which part covers what?
- **Interim rule.** No text.
- **Who can answer.** The Part 1 editor; DASH-IF IOP TF.
- **Affected.** Part 1 `#part-11-additional` (E-P1-5); Part 11 `#scope`,
  `#specific-metadata-tracks`; Part 13 records `request-params`, `timed-metadata`.
- **Campaign 10 status (Part 11 revision 0.2).** Query and token mechanisms settled by reference:
  Part 11 `#url-parameters` (P11-R033; application token APIs out of scope), which closes E-P1-5
  (D-P11-11). Metadata split settled: Part 10 specifies timed metadata tracks, Part 11 adds no
  rule (D-P11-07). **New question**: Part 10 requires `@contentType="meta"`, which the 2022 and
  2026 MPD schemas do not allow (Issue in Part 11 `#specific-metadata-tracks`; erratum candidate
  E-P10-1; candidate MPEG question).

### OQ-21 `@codecs` and `@timescale` of image Adaptation Sets

- **Question.** Part 2 `#cmaf-exceptions` item 4 applies the timing and addressing rules of Part 2
  to image Segments "as far as they are applicable". Do the `@timescale` rule of
  `#timing-sampletimeline` (P2-R020, P2-R039) and the codec signalling of Part 2 apply to a
  Thumbnail Tile Adaptation Set?
- **Why open.** IOP v4.3 6.2.6 and Part 11 give the tile duration "in seconds" when `@timescale` is
  absent, so they expect it to be absent at times; neither says anything on `@codecs` for image
  Representations. dashcheck exempts image Representations from `@codecs`.
- **Interim rule.** Part 11 keeps IOP v4.3 (`@timescale` may be absent). The Part 2 validator
  exempts Thumbnail Tile Representations from `SegmentTemplate@initialization` only (Part 11
  P11-R023) and still reports P2_CODECS_MISSING and P2_TIMESCALE_MISSING for them
  (`tests/mpd-expectations.yaml`).
- **Who can answer.** The Part 2 and Part 11 editors.
- **Affected.** P2 `#cmaf-exceptions`, `#timing-sampletimeline`; Part 11
  `#thumbnail-tile-signalling`; `tools/validation/validate_part2_core_cmaf_mpd.py`.
- **Campaign 11.** Recommendation 2.3 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: new P2-R216 (in a Thumbnail Tile Adaptation Set @timescale and @codecs may be absent, IOP v4.3 6.2.6); the Part 2 validator exempts them. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.
- **Campaign 12 (profiles stream).** Accepted with the block B2 direction: P2 `#cmaf-exceptions` item 4 states that the permission covers absence at all levels of the segment information (an inherited `@timescale` applies) and that the CMAF track constraints do not apply to image Segments; Part 11 `#thumbnail-tile-signalling` has a matching Note. Closed.

### OQ-22 Part 2 coverage gaps from the Part 13 review

- **Question.** The Part 13 0.4 review (`c10/feature-coverage-report.md`, section 5) found Part 2
  topics without IOP v5 text: (a) the alignment and SAP signalling of CMAF switching sets is not
  stated once; (b) no general xlink rules; (c) IOP v4.3 3.2.10 permits bitstream switching
  Adaptation Sets with constraints, IOP v5 has no text (`period-bitstream-switching`, future);
  (d) `ExtendedBandwidth` interacts with the `@bandwidth` rule (`extended-bandwidth`, future).
- **Interim rule.** No text; Part 13 assigns (c) and (d) to the next Part 2 revision.
- **Who can answer.** Part 2 editor; DASH-IF IOP TF.
- **Affected.** P2 `#mapping-considerations`, `#bandwidth-signalling`; Part 13 records
  `switching-signalling`, `period-xlink`, `period-bitstream-switching`, `extended-bandwidth`.

Related items of published parts from the same review, for the next editions: Part 5 marks the
ad content identifier "may be annotated" in one place and "should contain" in another
(P5 `#ad-if4d-ad-content-storage`); Part 6 has no rule on MPD- and Period-level ContentProtection
placement (Adaptation Set `@ref`/`@refId` is permitted).

## 3. Conformance framework questions (Part 12)

These come from the independent Part 12 review. Its findings R12-01 to R12-25 are implemented in
Part 12 revision 0.9; OQ-19 and OQ-20 are settled there (section 4).

### OQ-18 "Agreed" without checking the source

- **Question.** 13 requirements restate ISO/IEC 23009-1 and are classed `agreed`, with the check
  basis "standard text not available; not checked". May "agreed" be claimed without checking the
  source?
- **Interim rule.** Classed agreed. The check basis is recorded in the inventory.
- **Who can answer.** DASH-IF IOP TF (policy).
- **Affected.** Inventories of Parts 2 to 4 (`agreement: agreed: restates ISO/IEC 23009-1`);
  Part 12 `#conformance-check-classes`; REVIEW-P12 Q4.
- **Campaign 10 recommendation.** Keep "agreed"; make a check against the cited ISO edition a publication gate for the five specific restatements (P2-R111, R112, R189, R191, R197), extending V-01. Delegations need no check. Class (b), policy. Details: [`c10/questions/OQ-18.md`](c10/questions/OQ-18.md).
- **Campaign 11.** Recommendation 2.16 of [`c11/EDITOR-REVIEW-PACKAGE.md`](c11/EDITOR-REVIEW-PACKAGE.md) (category 2), implemented on branch `campaign11/recommendations`: policy sentence in Part 12 #conformance-check-classes; the check of the five specific restatements is question Q4. Closed when the editor accepts category 2; until then the interim rule above stays in force on the candidate branches.

## 4. Questions dropped because the text now settles them

| Earlier question (where raised) | Settled by |
|---|---|
| OQ-19: class of requirements changed by editor directions (REVIEW-P12 Q6) | Direction H, applied in Part 12 0.9: a substantive change made by an editor direction makes the requirement editor-resolved; editorial rewording keeps it agreed. 22 requirements were reclassified through the annotation files; every agreed statement above revision 1 records its basis, and `part12_catalogue.py check` enforces it |
| OQ-20: class-aware validators (REVIEW-P12 Q9) | Direction H (validator-independent framework): the repository validators stay class-blind; Part 12 maps findings to outcomes (`tools/conformance/map_findings.py`), so experimental checks give observation, never fail |
| `Period@profiles` in the schemas (REVIEW-P12 Q3) | The 2022/2026 schema has no `profiles` attribute on `PeriodType`; `per-rule/period-profiles.mpd` is invalid against both pinned editions in `tests/test_mpd_schema.py` |
| Mandatory `sidx` values (REVIEW-P12 Q5) | IOP v4.3 3.10.3.4.2 fixes `reference_ID`, timescale, `reference_type` = 0, `starts_with_SAP` = 1, `SAP_type` 1 or 2 and `SAP_delta_time` = 0, and leaves the earliest presentation time open; P3-R031 has a public source |
| UTCTiming scheme rule inside ProducerReferenceTime (D-P2-02 open 1) | P2 `#clock-sync` P2-R165 |
| UTCTiming in a static MPD with `@availabilityStartTime` (D-P2-02 open 2; Part 13 question 4; `handoff-fix4.md` §2) | P2-R214 and P4-R274, both "should" (IOP v4.3 4.7.2); P3 `#live-to-ondemand` keeps UTCTiming with the start time |
| Leap seconds for every dynamic presentation (package 3.B) | P4-R208, P4-R269 (Timing Model) |
| Several `@availabilityTimeOffset` values: sum or deepest level (#41) | P2-R171: one value per delivery path, so both readings agree |
| PRFT on the Adaptation Set and the Representation: override or union (campaign 8 S-2) | P2-R176: if both apply they shall agree |
| Scope of ProducerReferenceTime `@id` uniqueness (S-5; REVIEW-P2-P3 Q4) | P2-R178: unique in the MPD (an editor decision, stricter than either reading). The multi-Period consequence is part of OQ-08 |
| PRFT comparison tolerance (D-T-03) | P2-R180: within one sample. The 2 ms MPD-only bound is reported as warn (Part 12 log H-11) |
| `@wallClockTime` format (S-4) | P2-R179, P4-R254 |
| Latency anchor and WCA formula (r8 contradictions; S-7) | P4 `#ll-client` P4-R263 to P4-R265, `#ll-prft` |
| Segment availability end time (REVIEW-P4 Q4; `review-fixes-p4.md` Q4) | P2 `#segment-availability-general`: SAST + time shift buffer + Segment duration (IOP v4.3) |
| Adaptation Set without `@profiles` when `MPD@profiles` lists several profiles (REVIEW-P2-P3 Q2) | IOP v4.3 2.4.2: it inherits, so it must conform to every listed profile (P2-R106) |
| `MPD@profiles` contains the identifiers of the Adaptation Sets: should or shall (comparison Q2) | P3-R036 "shall" (IOP v4.3 2.4.2); `P3_MIXED_PROFILE_NOT_IN_MPD` is an ERROR |
| `Period@profiles` absent from every schema edition (REVIEW-P12 Q3) | `tests/mpd-schema-expectations.yaml`: `period-profiles.mpd` is schema-invalid under the 5th and 6th editions |
| D-T-05 resolved in Part 4 but open in Part 2 (REVIEW-P12 Q5; R12-17) | P4-R257 is retired. The question is held once, in Part 2 (OQ-01); P12-4-XV-42 is replaced by P12-2-SEG-04 |
| Low-latency checks for an MPD without the profile (comparison Q1, R-1) | P4 `#ll-so-general` Note: the Low-Latency Service Offering requirements apply when the profile is signalled; otherwise the service is a legacy offering (`#ll-legacy`) |
| `MultipleSegmentBase@tolerance` (REVIEW-P2-P3 Q7) | P2-R185: later-edition features, including `@tolerance`, are not used |
| `Period@duration` shorter than the distance to the next `Period@start` (REVIEW-P2-P3 Q8) | P2 `#period-timing-general`: early terminated Period (IOP v4.3); excluded by the gap-free set (P2-R210); forbidden for on-demand content (P3-R034) |
| Negative `S@r` on an `S` that is not the last (REVIEW-P2-P3 Q6, second part) | P2-R141 (Timing Model): only on the last `S` |
| Non-CMAF video profiles: Part 2 excludes them, Part 7 points to them (Part 13 question 6) | Direction A and P2 `#cmaf-exceptions`: only listed exceptions apply. Part 7 erratum E-P7-1 |
| Mixed identifier spelling (Part 13, Part 1 item 1) | P3 `#mixed-on-demand`: `dash-if-mixed`, as in Part 1 Annex A |
| Part 5 IF-5 `Period@duration` against Part 2 (Part 13 open question 4) | P2-R012: a static MPD may give the last Period duration by `MPD@mediaPresentationDuration` only |

## 5. Verification tasks before publication (not questions)

| ID | Task | Who | Where |
|---|---|---|---|
| V-01 | Check the ISO/IEC 23009-1 clause numbers marked "number unchecked" against the licensed text of the cited edition. These include the Extended ISO BMFF On Demand profile (8.9) and its identifier (recalled as `isoff-ext-on-demand:2014`), the Indexed Self-Initializing Media Segment (6.3.5.2), the `@profiles` subset clause, and the edition in which `@availabilityTimeOffset` first appeared. Then move all parts to the 2026 editions together (D-P2-12). Campaign 11 (recommendation 2.16, OQ-18): also check the specific claims of the restatements P2-R111, P2-R112, P2-R189, P2-R191 and P2-R197 against the cited edition and record the clause as their check basis; a publication gate, not a WG review gate | IOPv5 editor with the licensed text; MPEG liaison | P2 `#template-variables`, `#segment-durations`, `#static-services` (notes "ISO verification pending (V-01)"); P3 `#ondemand-profile` (note V-01); Part 4 citations. The "Open Issues and Work Items" clauses of Parts 2 and 3 that listed this task were removed in Campaign 12 |
| V-02 | Confirm the edition of each later-edition addressing feature of P2-R185. The list comes from the pinned 2022 and 2026 schemas | IOPv5 editor | P2 `#segment-addressing-features` (Note) |
| V-03 | List the `@value` codes of `urn:mpeg:dash:event:2012` in the current edition (REVIEW-P4 Q6). Part 4 already treats values other than 1 as other events | IOPv5 editor | P4 `#ll-so-requirements`, P4-R088; `P4_LL_MPD_VALIDITY_EVENT_VALUE` (INFO) |
| V-04 | Confirm that ISO/IEC 23000-19:2024 is the "Edition 3" that the Conformance Software cites. Confirm the year of the 6th edition of 23009-1 and the DASHSchema tags `5th-Ed` and `6th_Edition` (REVIEW-P12 Q1, Q2) | Part 12 editor | Part 12 `#edition-model`; `docs/reconciliation/part12/editions.csv` |
| V-05 | Check the DVB-DASH edition (biblio `DVBDASH`, 2024; r8 cites February 2020) and the DVB clause numbers cited by Part 4, including 10.20.4 | IOPv5 editor | Part 4 biblio; `#ll-dvb`, `#ll-client` |
| V-06 | Read IOP v4.3 3.10.3.4.2 word by word: did it make every `sidx` field value mandatory, as P3-R031 now does? This is public text (REVIEW-P12 Q7) | IOPv5 editor | P3 `#ondemand-profile`, P3-R031 |
| V-07 | Resolve the campaign 8 evidence rows that disagree with each other (P12-4-MPD-04, -09, -32, -35; P12-2-MPD-43, -54) before the crosswalk switches to campaign 9 (REVIEW-P12 Q8) | owner of the campaign data | `docs/reconciliation/part12/campaign8/` |
| V-08 | (Campaign 10) Read the URL-template identifier clause (cited by dashcheck as 5.3.9.4) and the segment-information clause (cited by the Timing Model as 5.3.9.2) of ISO/IEC 23009-1: are `$Time$` with `$Number$` in one `@media`, and `@duration` with a SegmentTimeline, forbidden? (OQ-02, OQ-03) | IOPv5 editor with the licensed text | P2 `#template-variables`, `#explicit-addressing` |
| V-09 | (Campaign 10) Read the semantics of the common attribute `@profiles` (cited by dashcheck as 5.3.7): is the subset relation a "shall"? (OQ-04) | IOPv5 editor with the licensed text | P2 `#multi-period-profile-signalling` |
| V-10 | (Campaign 10) Read the ProducerReferenceTimeBox clause of ISO/IEC 14496-12 (cited by r8 as 8.16.5): `flags` values and their meaning (OQ-07) | IOPv5 editor with the licensed text | P4 `#ll-prft-linkage` |
| V-11 | (Campaign 10) Read the table that DVB-DASH TS 103 285 V1.4.1 10.20.3 cites as "Table 4 of ISO/IEC 23009-1": does it give the precedence of MPD- and Period-level ServiceDescription? (OQ-08) | IOPv5 editor with the licensed text | P4 `#ll-client` |
| V-12 | (Campaign 10, S-1) Read the ISO/IEC 23009-1 (6th edition) text on an element-level `@timeShiftBufferDepth` smaller than `MPD@timeShiftBufferDepth` (dashcheck rule MPD-SEGBASE-TSBD cites 5.3.9.2; clause to be verified). If the text states the constraint, the Part 4 positive example `time-shift-buffer-same.mpd` is a vector defect; otherwise the dashcheck finding becomes a tool-defect draft | IOPv5 editor with the licensed text | P4 `#availability-window` (P4-R020); `c10/validator-defects-draft.md` |
| V-13 | (Campaign 10, Parts 11 and 13) Confirm the CTA-5004 edition to cite (V-P11-1); the ISO/IEC 23009-1 clause or annex numbers of the MPD anchors, the flexible insertion of URL parameters, MPD Patch and `AdaptationSet@group` (V-P11-2); the semantics of `PatchLocation@ttl` (V-P11-3); the DVB-DASH clause on MPD size limits (`mpd-size-limits`) | IOPv5 editor with the licensed texts | Part 11 `#by-reference-general`; `part11-resolution-log.md`; Part 13 `#feature-assignments` |
| V-14 | (Campaign 12, profiles stream) Read the ISO/IEC 23009-1 definition of MPD anchors: for a dynamic MPD with `Period@start`, and for a time in a gap between Periods, is the time of `#t=` counted from `MPD@availabilityStartTime` or from the start of the Period? (OQ-16; IOP v5 issue #77, DASH-IF-IOP issue 416). Candidate question of the MPEG clarification package | IOPv5 editor with the licensed text; MPEG | Part 11 `#mpd-anchors` (note V-14) |
| V-20 | (Campaign 12, live stream; Q4 item 5) Read the Producer Reference Time Box clause of ISO/IEC 14496-12: is `media_time` a time on the media timeline of the track before the edit list is applied, or on the presentation timeline after it? Candidate question of the MPEG clarification package | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only); MPEG | Part 2 `#producer-reference-time` (note V-20); Part 4 `#ll-prft-linkage` refers to it |
| V-21 | (Campaign 12, live stream; FR-02) Read the MPD update constraints of ISO/IEC 23009-1: may an MPD update add an InbandEventStream element to an existing Period? | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 4 `#live-mpd-update-constraints` (P4-R283, note V-21) |
| V-22 | (Campaign 12, live stream) Read ISO/IEC 23009-1: is the MPD update that changes `MPD@type` to `static` subject to the MPD update constraints? Candidate question of the MPEG clarification package | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only); MPEG | Part 4 `#live-to-vod-transition` (note V-22) |
| V-23 | (Campaign 12, live stream; recommendation 2.13) Read ISO/IEC 23009-1: is `Period@start` required on the first Period of a dynamic MPD? If not, P4-R276 is recorded as an additional IOP constraint | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 4 `#live-so-requirements` (P4-R276, note V-23) |
| V-24 | (Campaign 12, live stream; Q2) Read ISO/IEC 23009-1: the selection semantics of ProducerReferenceTime and its `@type` when `Latency@referenceId` is absent, and any rule for MPD-level references in multi-Period MPDs | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 4 `#ll-so-requirements` (P4-R284, P4-R285, note V-24) |
| V-40 | (Campaign 12, review fixes; B1-2) Read ISO/IEC 23009-1 (cited as 5.3.9.5.3, number unchecked): is a `@availabilityTimeOffset` on the BaseURL combined with the value of the segment information by addition? | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R171, note V-40; P12-2-MPD-59 experimental) **Superseded (2026-12-26)** by ED-12 supplement D5: P2-R171 and its note V-40 are removed, P12-2-MPD-59 is retired; the question is carried by V-55 to V-59 |
| V-41 | (Campaign 12, review fixes; B1-2) Read ISO/IEC 23009-1 (cited as Annex A.3.2, number unchecked): does `MPD@mediaPresentationDuration` determine the end of a last Period without `Period@duration`? | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#first-last-period-timing` (P2-R017, note V-41; P12-2-CLI-04 experimental) |
| V-42 | (Campaign 12, review fixes; B1-2) Read ISO/IEC 23009-1 (cited as 6.2.6, number unchecked): what are "missing content segments", and are they distinct from a signalled gap? | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#segment-loss-handling` (P2-R126, note V-42; P12-2-XV-15 experimental) |
| V-43 | (Campaign 12, review fixes; B1-2) Read ISO/IEC 23009-1 (cited through IOP v4.3 4.8.2.1 as Annex A.7, number unchecked): do the client rules on HTTP responses agree with the cited edition? | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 (P2-R207, P2-R208, note V-43; warnings, no class change) |
| V-50 | (Campaign 12 final decisions, D2) Read ISO/IEC 23009-1, the edition cited by Part 3 (biblio `MPEGDASH`; and the 2026 edition when Parts move to it, D-P2-12), the semantics of `@profiles` and the profile conformance rules (clause numbers to be verified; dashcheck cites the `@profiles` clause as 5.3.7, number unchecked). Questions: (a) does the `@profiles` of an Adaptation Set inherit from, replace or narrow the identifiers of `MPD@profiles`, and is the subset relation a "shall" (see V-09)? (b) does an on-demand profile claimed in `MPD@profiles` (`isoff-on-demand:2011`, `isoff-ext-on-demand:2014`) constrain every Adaptation Set, including one that uses SegmentTemplate addressing and whose Segments are image files, or is such an Adaptation Set excluded from the claim (removed when conformance is checked), with or without its own `@profiles`? (c) does any profile define conformance for an Adaptation Set of image Segments? Consequences: if (b) excludes such an Adaptation Set from the claim without signalling, Part 3 needs no profile rule and the current text stands; if exclusion needs its own `@profiles` without the on-demand identifier, a Part 3 requirement on that `@profiles` can be stated as agreed (no thumbnail identifier is needed if an existing identifier fits, decision D2); if an MPEG on-demand profile in `MPD@profiles` cannot be combined with a SegmentTemplate Adaptation Set at all, the Part 3 exception (P3-R043) is limited to content that does not list an MPEG on-demand profile, or a question goes to MPEG. Until verified, no check fails content on the profile signalling of a Thumbnail Tile Adaptation Set | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 3 `#ondemand-thumbnails` (note V-50 after P3-R043; P3-R045 retired), `#mixed-on-demand`; Part 11 `#thumbnail-tile-signalling` (Note) |
| V-55 | (Campaign 12, D5; ED-12 supplement D5) Read ISO/IEC 23009-1:2022 (5th edition, cited by Parts 2 and 4 as MPEGDASH; also the 6th edition) on `BaseURL@availabilityTimeOffset` and on the segment information value (cited as 5.3.9.5.3, number unchecked): is the `@availabilityTimeOffset` of the BaseURL used for a request added to the value of the segment information? **If yes:** the working reading is confirmed; remove the note; nothing else changes. **If the BaseURL value replaces it:** the additive rule of D5 is an additional IOP v5 constraint that differs from ISO/IEC 23009-1; the editor decides whether to keep it (and to raise it with MPEG) or to change the shared computation `tools/validation/availability_offset.py` (one place) and the vectors `ato-c2`, `ato-c6-*`, `ato-c7-*`. **If ISO says nothing:** keep D5 as the IOP v5 rule and record it as an additional constraint | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R217, notes V-55 to V-59; P12-2-CLI-29 experimental); Part 4 `#ll-chunked-as` (P4-R260 note), `#availability-window`, `#live-edge` |
| V-56 | (Campaign 12, D5) In the same edition, which levels and mechanisms add: (a) within the segment information (Period, Adaptation Set, Representation): does a lower-level `@availabilityTimeOffset` replace the inherited value (working reading) or are the values of all levels added (literal wording of IOP v4.3 4.3.2.2.5)? (b) BaseURL elements on several levels of one path: added (working reading) or the lowest only? (c) does a BaseURL above an absolute BaseURL contribute (working reading: no)? **Consequence of each answer:** set the reading in `availability_offset.py` (`WORKING`; the alternatives are `SI_SUM`, `BASE_LOWEST`, `BASE_ALL_LEVELS`) and drop the confirmed alternatives from `CANDIDATE_READINGS`; findings now reported as `P2_AVAILABILITY_TIME_OFFSET_READING` / `P4_AVAILABILITY_TIME_OFFSET_READING` then become errors of their own codes (or disappear); update the expectations of `ato-c4-inheritance-repeated`, `ato-c5-zero-override`, `ato-c7-live-edge-reading` | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R217, notes V-55 to V-59; P12-2-CLI-29 experimental); validator codes `P2_AVAILABILITY_TIME_OFFSET_READING`, `P4_AVAILABILITY_TIME_OFFSET_READING` |
| V-57 | (Campaign 12, D5) In the same edition: (a) `INF` combined with a finite value on another level (working reading: `INF`); (b) the value 0 on a lower level of the segment information (working reading: replaces the inherited value; dashcheck treats 0 as absent); (c) are negative values permitted (schema type xs:double; this part does not use them)? **If (a) or (b) differ:** change `total()` or the segment information step in `availability_offset.py` and the vectors `ato-c5-*` (until then the alternatives are candidate readings `INF_FINITE` and `ZERO_ABSENT`; drop the rejected ones, and findings now reported as reading warnings become errors of their own codes or disappear); **if negative values are permitted:** decide whether IOP v5 excludes them (new requirement) or the bounds of P2-R173 and P4-R260 cover them | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R217, notes V-55 to V-59; P12-2-CLI-29 experimental); P2-R173 |
| V-58 | (Campaign 12, D5) In the same edition: which `@availabilityTimeComplete` applies when several elements of a delivery path give `@availabilityTimeOffset` (working reading: the lowest-level element of the path that gives it, segment information before the BaseURL of the same level)? **If different:** change the completeness step of `availability_offset.py` (until then the alternatives are candidate readings `ATC_OFFSET_ELEMENT` and `ATC_ANY_FALSE`; drop the rejected ones; vector `ato-c3-path-inf-complete-false`); P2-R172 to P2-R174 and P4-R261 keep their text | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R217, notes V-55 to V-59; P12-2-CLI-29 experimental); P2 `#availability-time-complete`; P4-R261, P4-R262 |
| V-59 | (Campaign 12, D5) Check the clause numbers cited in Part 2 `#availability-time-offset` (5.3.9.5.3; the clauses of the SegmentBase and BaseURL semantics, recalled as 5.3.9.5 and 5.6 in the 6th-edition feature notes) and whether the 6th edition changed these semantics. **Consequence:** correct the numbers ("number unchecked" removed); a changed semantics in the 6th edition is a new editor question | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only) | Part 2 `#availability-time-offset` (P2-R217, notes V-55 to V-59; P12-2-CLI-29 experimental) |
| V-35 | (Campaign 12, fidelity stream; Q3) Read the ISO/IEC 23009-1 clause on the values of `@contentType`: is `meta` excluded, as the schema evidence suggests? Candidate question of the MPEG clarification package | IOPv5 editor with the licensed text (licensed-text reading pending; the library grant gives register metadata only); MPEG | Part 10 technical correction (branch `maintenance/part10-technical-contenttype`, note V-35) |

## 6. Errata candidates for published documents (not questions)

Nothing here has been filed. The complete defect lists of the published parts are in
`docs/reconciliation/part01/defects.md`, `part05/defects.md` and `part09/defects.md`. The entries
below are the ones raised by the IOPv5 integration, or the ones that the integration depends on.

| ID | Document | Erratum candidate | Source |
|---|---|---|---|
| E-P1-1 | Part 1 v5.0.0, Annex A | **In candidate** (branch `maintenance/part01-5.0.1-candidate`, 5.0.1-draft.1). The row of `http://dashif.org/guidelines/dash-if-main` shows "Error! Reference source not found." instead of the name of the interoperability point | Part 1 defects D2; `handoff-p3.md` |
| E-P1-2 | Part 1, Annex A | The rows of `dash-if-ondemand` and `dash-if-mixed` give version 4.3 only. Add that IOP v5 Part 3 keeps both with their v4.3 meaning. Optional: note the v4.3 3.10.4 spelling `dash-if-mixed-ondemand`, which Part 3 treats as equivalent for clients (P3-R038) | `handoff-p3.md` |
| E-P1-3 | Part 1, Annex A | The low-latency identifier of Part 4 is not listed (after OQ-14) | `handoff-p13.md`; `feature-inventory-review.md` 3.2 |
| E-P1-4 | Part 1, 5.3 | **In candidate** (branch `maintenance/part01-5.0.1-candidate`). "For details, refer to DASH-IF IOP Part 10 [13]": [13] is Part 6 | Part 1 defects D1; `handoff-p13.md` Part 1 item 5 |
| E-P1-5 | Part 1, `#part-11-additional` | **Closed by Part 11**: Part 11 revision 0.2 covers query and token mechanisms as URL parameters (P11 `#url-parameters`, P11-R033; D-P11-11), so the Part 1 statement is correct and no erratum is needed. Adding trick modes to the Part 1 description of Part 11 is an enhancement (ENH-P1-3). Earlier text: it claims that Part 11 covers query and token mechanisms (after OQ-17) | `handoff-p13.md` Part 1 item 3 |
| E-P5-1 | Part 5 v5.0.0, Table 5 | **In candidate** (branch `maintenance/part05-5.0.1-candidate`, 5.0.1-draft.1). `@availabilityTimeOffset` is indented as a Period attribute but belongs to `BaseURL`. The table also has a "slate" copy-and-paste error and broken references ("clause 0", "Error! Reference source not found.") | Part 4 decision package §4; Part 5 defects D1 to D3 |
| E-P5-9 | Part 5 v5.0.0, Table 5, `Latency@target` | **Moved out of the editorial candidate** (Campaign 11): it changes normative meaning, so it is enhancement ENH-P5-11, recommended "O" for the next Part 5 version (editor question Q8 of `c11/EDITOR-REVIEW-PACKAGE.md`). Consolidated errata review of Parts 1, 5, 6, 7 and 10: `c11/ERRATA-REVIEW.md` | Campaign 11 errata review |
| E-P7-1 | Part 7 v5.1.0, `#cmaf-media-profiles` | **In candidate** (branch `maintenance/part07-5.1.1-candidate`, 5.1.1-draft.2); the Part 2 sentence is reworded on the integration branch ("Part 7 does not include them"). It lists no CMAF video media profile and points to the non-CMAF video profiles of IOP v4.3, which Part 2 excludes. The matching Part 2 sentence in `#cmaf-exceptions` ("Part 7 defines only CMAF video media profiles") is reworded together with it | `feature-inventory-review.md` 3.3; `handoff-p13.md` Part 2 item 2, Part 7 item 1 |
| E-P7-2 | Part 7 | "subclause 5.1" and "subclause 5.2" do not name the document | `handoff-p13.md` Part 7 item 2 |
| E-P9-0 | Part 9 v5.0.0 | The integration raised no new erratum: the stand-alone text conflict is resolved in Part 2 (D-P2-09). The 20 recorded defects of the published text stay as listed, for example ISO/IEC 23009-1 cited as [1], which is Part 2 | Part 9 defects 1 to 20 |
| E-L2V-1 | DASH-IF live2vod (`specs/live2vod/` at 5618939), Period timing of the on-demand MPD | **Prepared, not filed** (derivation, patch and check script in the owner's assets, campaign 10 errata folder `live2vod/`; filing in the DASH-IF-IOP repository needs approval). The duration and start rules subtract media times (*T0*, *T1*) from MPD-timeline Period starts. This is correct only if PTO/timescale equals the Period start: the example gives 3690 s instead of 90 s. Proposed correction: *τ0* = *PeriodStart*(*P0*) + (*T0* − *PTO0*)/*TS*, *τ1* = *PeriodStart*(*P1*) + (*T1* − *PTO1*)/*TS*, PTO of the first on-demand Period = *T0*. Editorial: the last-Period rule repeats the first-Period rule, and *P1* is "not earlier than *P1*" (intended: *P0*) | Review R4-07; `handoff-fix4.md` §1; applied in P4 `#live-to-vod-offering` (P4-R232, P4-R234) |
| E-TM-1 | DASH-IF Timing Model (6202416) | **Prepared, not filed** (patch in the owner's assets, campaign 10 errata folder `timing-model/`; filing in Guidelines-TimingModel needs approval). The media timescale is in the Media Header Box (`mdhd`), not the Track Header Box (`tkhd`). The largest time value is 2^53 − 1. Both are listed in P2 `#timing-model-differences` | D-P2-12 Q2; `timing-model-migration.md` |
| E-V43-1 | DASH-IF IOP v4.3 | The MPD validity event scheme is written `urn:mpeg:dash:event:2014` in two places; the scheme is `:2012`. For the record only, because v4.3 is superseded | Discussion package 3.F |
| E-V43-2 | DASH-IF IOP v4.3, 6.2.6 | The thumbnail example gives the thumbnail size as "256 vertical and 180 horizontal"; with `@width` 6400, `@height` 180 and 25x1 tiles a thumbnail is 256 wide and 180 high (width and height interchanged). Corrected in the Part 11 example, with a Note. For the record only | `part11-resolution-log.md` D-P11-06 |
| E-P10-1 | Part 10 v5.0.0, clause 9 (MPD signalling, item 5) and examples 9-1, 9-2 | **Technical erratum, outside the editorial candidate** (Campaign 11: ENH-P10-1; the editorial candidate `maintenance/part10-5.0.1-candidate`, 5.0.1-draft.1, carries E-P10-2 to E-P10-35 only, because a changed value that validators check changes normative meaning; options A `application`, recommended, B no `@contentType`, C keep `meta` and ask MPEG: editor question Q3 of `c11/EDITOR-REVIEW-PACKAGE.md`). `@contentType="meta"` is not a value of the `@contentType` enumeration of the 2022 and 2026 MPD schemas (text, image, audio, video, application, font). The correction (for example `application`, or no `@contentType`) is for the Part 10 editor, possibly with an MPEG question | `part11-resolution-log.md` D-P11-07; Part 11 `#specific-metadata-tracks` Issue |

The numbering errors of r8 (robustness cited as "clause 4.4", and "4.11.3.7") are not errata of a
published guideline. Part 4 resolves them in `#ll-r8-reconciliation`.

## 7. Tool defects for upstream (not questions; not to be filed from here)

The issue numbers are those of `docs/reconciliation/part12/upstream-issues.csv` and the campaign 9
comparison. "Not filed" means that no issue exists. Filing needs the owner's approval, and the
collaboration proposal (DASH-IF-Conformance#794, dashcheck#26) is pending.

| ID | Tool | Defect | Issue |
|---|---|---|---|
| T-01 | DASH-IF Conformance Software | The resolved manifest keeps only the Periods, so MPD-level ServiceDescription, UTCTiming, LeapSecondInformation and BaseURL are not seen (187 pairs in campaign 9) | DASH-IF-Conformance#781 (other reporter) |
| T-02 | Conformance Software | A Representation does not fall back to its Adaptation Set: inherited InbandEventStream, SegmentTemplate, ContentProtection and Role are not found | DASH-IF-Conformance#791 |
| T-03 | Conformance Software | SegmentTemplate attributes split over Adaptation Set and Representation are not merged (Schematron duration rule; `LowLatency/MPD/SegmentURL.php`) | not filed (related to #791) |
| T-04 | Conformance Software | Five Schematron assertions fail valid MPDs or never fire (lines 71, 106, 220, 400, 408) | DASH-IF-Conformance#789 |
| T-05 | Conformance Software | The Schematron rule "at least one BaseURL, SegmentTemplate or SegmentList" fails on an empty Period with `@duration` PT0S | not filed (same family as #789) |
| T-06 | Conformance Software | The IOP 4.3 On-Demand check requires `SegmentTemplate@indexRange` instead of `SegmentBase@indexRange` | DASH-IF-Conformance#787 |
| T-07 | Conformance Software | The IOP 4.3 live-profile check never runs (misspelled identifiers in `Live.php`) | DASH-IF-Conformance#786 |
| T-08 | Conformance Software | `MixedOnDemand.php` and the Schematron Period rule require `Period@profiles`, which the tool's own schema step rejects | not filed |
| T-09 | Conformance Software | A second command-line run reports on the MPD of the first run | DASH-IF-Conformance#788 |
| T-10 | Conformance Software | The xs:duration check never runs for DASH-IF IOP identifiers; a month unit without a time part is reported valid | DASH-IF-Conformance#790 |
| T-11 | Conformance Software | The bitstream-switching checks never evaluate AVC level and profile, and run without `@bitstreamSwitching` | DASH-IF-Conformance#792 |
| T-12 | dashcheck | ProducerReferenceTime on every Representation (P4-R094) is not read (`MPD-LL-PRT`) | not filed |
| T-13 | dashcheck | A Period-level ServiceDescription (P4-R249) is not read (`MPD-LL-SERVICEDESC`) | not filed |
| T-14 | dashcheck | `BaseURL@availabilityTimeComplete` is ignored. xs:duration values with year or month units abort the parser, and negative durations (a schema-valid negative `Period@start`) hit the same parser limit | tobbee/dashcheck#26 (the negative case is not in #26) |
| T-15 | FFmpeg (dashenc) | The `UTCTiming@value` written from `-utc_timing_url` is not XML-escaped (`&`) | not filed (draft report R1) |
| T-16 | dashcheck | The Resync rules (`@type`, `@marker`, `@qualityRanking`) are applied to every Resync element, not only to the lowest-bandwidth Representation of the second option | not filed |
| T-17 | dashcheck | `$Time$` with `SegmentTemplate@duration` is not addressed (`ADDR-TEMPLATE`), although ISO/IEC 23009-1 allows it (Part 2 P2-R190 makes it a warning) | not filed |
| T-18 | Conformance Software | The CMAF 7.3.2.2 decode-time continuity check ignores sample durations signalled in `trun` | DASH-IF-Conformance#772 (other reporter) |
| T-19 | FFmpeg (movenc) | A negative `prft` version 1 `media_time` is written as an unsigned value (2^64 − 1024) (campaign 8 O-11) | not filed |
| T-20 | GPAC | A 64-bit ProducerReferenceTime `@presentationTime` is truncated when the MPD is rewritten (campaign 8 O-15) | not filed |
| T-21 | Conformance Software | (Campaign 10) The Schematron `@profiles` subset rules (l. 404, 434, 444) use `contains()` on the whole string, so they accept non-subsets that are substrings and reject valid subsets listed in another order | not filed |
| T-22 | Conformance Software | (Campaign 10, C10-CS-1) CMAF 7.3.3.3 "each subsegment referenced in the `sidx` shall be a single fragment" tests only the reference type, so a subsegment of two movie fragments passes (`SegmentIndex.php`, 59d220b; vector `od-subseg-two-fragments`) | not filed (draft in `c10/validator-defects-draft.md`) |
| T-23 | dashcheck | (Campaign 10, C10-DC-1) MPD-LL-CHUNKED reports "without @availabilityTimeOffset" when `@availabilityTimeOffset="0"` is present (message only; vector `ll-ato-zero-atc-false`) | not filed (draft in `c10/validator-defects-draft.md`) |
| T-24 | dashcheck | (Campaign 10, C10-DC-2) No finding when every Segment of a static Representation lies after the end of its Period (live-to-VoD conversion without `@presentationTimeOffset`; vector `l2v-pto-missing`) | not filed (draft in `c10/validator-defects-draft.md`) |

Not defects: the dash.js "union" and Shaka "override" readings of Adaptation Set and
Representation PRFT (settled for content by P2-R176). Also not defects: livesim2 reusing PRFT
`@id` 0 in each Adaptation Set (an IOP restriction, P2-R178), and the dashcheck advisory warning
on `http-ntp`.
