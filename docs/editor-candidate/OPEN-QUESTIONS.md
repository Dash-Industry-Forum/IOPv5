# Open technical questions of the IOPv5 editor's candidate

Branch `integration/register-reconciliation`, based on 38b1ca2 (Part 2 0.5, Part 3 0.4,
Part 4 0.7, Part 12 0.8, Part 13 0.3). This file consolidates the unresolved questions of
the resolution logs, the review-fix logs, the handoffs, the Part 13 review, the campaign 9
reviews and the campaign 9 validator comparison. Several of these reports list the same
question, so each one appears here once.

The register items these questions come from are closed or marked open in
[`REGISTER-RECONCILIATION.md`](REGISTER-RECONCILIATION.md).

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
| OQ-03 | May `SegmentTemplate@duration` be present together with a SegmentTimeline? | should not (open) | MPEG |
| OQ-04 | Must every `@profiles` value of a lower level also appear at the higher levels? | should (open); shall for DASH-IF identifiers in `MPD@profiles` | MPEG |
| OQ-05 | Should each Adaptation Set of mixed on-demand content also list `dash-if-mixed`? | no rule | DASH-IF IOP TF |
| OQ-06 | Does the reused identifier `dash-if-ondemand` still imply the IOP v4.3 3.2.4 video and audio rules? | no rule | DASH-IF IOP TF, tool maintainers |
| OQ-07 | Which `prft` flag values mean "encoder" and which mean "captured"? | implementation values accepted; shall carry matching flags | MPEG |
| OQ-08 | Which ServiceDescription applies when both the MPD and the Period have one? | not specified; should use the MPD level | MPEG, DASH-IF IOP TF |
| OQ-09 | Suggested presentation delay or target latency: which one does the client follow? | no rule | MPEG, DASH-IF IOP TF |
| OQ-10 | Do the MPD update rules apply when a live MPD becomes static at the same URL? | may, under conditions | MPEG, DASH-IF IOP TF |
| OQ-11 | May a server announce a Segment before the previous one is complete (ATO longer than a Segment)? | no rule (Note) | MPEG, DASH-IF IOP TF |
| OQ-12 | What is a first Period without `@start` in a live MPD, and are never-updated live MPDs allowed? | shall have `@minimumUpdatePeriod` if the end is unknown | MPEG, DASH-IF IOP TF |
| OQ-13 | How does a low-latency client behave at a Period boundary? | latency per Period, shall; nothing more | DASH-IF IOP TF |
| OQ-14 | Is the low-latency identifier registered, and should it drop `www.`? | identifier of r8 used | Part 1 editor, DASH-IF IOP TF |
| OQ-15 | Do MPD Patch, CMCD, Content Steering and MPD Variable Substitution get IOP v5 text? | MPD Patch out of this edition | DASH-IF IOP TF |
| OQ-16 | Where do `#t=` media fragments and restart belong (#77, #82)? | no text | DASH-IF IOP TF |
| OQ-17 | Does Part 11 cover query and token mechanisms, and how are metadata tracks split with Part 10? | no text | Part 1 editor, DASH-IF IOP TF |
| OQ-18 | May a requirement that restates ISO/IEC 23009-1 be classed `agreed` without checking the ISO text? | classed agreed, check basis recorded | DASH-IF IOP TF |
| OQ-19 | Are the changes that editor directions made to "agreed" requirements substantive or editorial? | agreed, revision bumped | DASH-IF IOP TF |
| OQ-20 | Should the repository validators report class-aware outcomes? | Part 12 proof of concept maps; validators are class-blind | tool maintainers, DASH-IF IOP TF |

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

### OQ-09 Suggested presentation delay against target latency

- **Question.** An MPD can give a suggested presentation delay and a low-latency target. If the
  two lead to different playback positions, which one does the client follow?
- **Why the sources cannot settle it.** No DASH-IF text decides it. DVB-DASH clause 10.20.4 is
  relevant but was not available. The ISO/IEC 23009-1 text was not checked.
- **Interim rule.** No rule (Issue).
- **Who can answer.** MPEG; DASH-IF IOP TF, together with DVB.
- **Affected.** P4 `#presentation-delay` (Issue), `#ll-client`; review R4-26.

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

### OQ-13 Low-latency client at Period boundaries

- **Question.** How should a low-latency client behave when a new Period starts: joining,
  catching up to the target latency, resynchronizing?
- **Why the sources cannot settle it.** r8 has no text on it, IOP v4.3 has no low-latency Period
  rules, and no implementation evidence was collected.
- **Interim rule.** P4-R263 (agreed, r8): the client **shall** compute the latency within each
  Period. The Period-boundary rules of Part 2 apply. There is no specific low-latency rule.
- **Who can answer.** DASH-IF IOP TF (live and low-latency experts).
- **Affected.** P4 `#ll-client`; register E-1.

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

### OQ-16 Media fragments and restart

- **Question.** Where are `#t=` media fragments and MPD anchors (issue #77) and restart
  (issue #82) specified: in Part 2, for all presentations, or in Part 11? Part 11 is also asked to
  confirm that it owns trick-mode signalling and client behaviour.
- **Why open.** D-P3-05 removed them from Part 3. Neither Part 2 nor Part 11 has text.
- **Interim rule.** No text.
- **Who can answer.** DASH-IF IOP TF (editors of Parts 2 and 11).
- **Affected.** P3 `#seeking-trick-modes`; Part 11 `#trick-mode`; `handoff-p3.md` (Part 2 item 4,
  Part 11 item 1).

### OQ-17 Scope of Part 11

- **Question.** Part 1 says that Part 11 covers query and token mechanisms (#30), and Part 11 does
  not. Part 11 also asks for a split of metadata tracks with Part 10. Which part covers what?
- **Interim rule.** No text.
- **Who can answer.** The Part 1 editor; DASH-IF IOP TF.
- **Affected.** Part 1 `#part-11-additional` (E-P1-5); Part 11 `#scope`,
  `#specific-metadata-tracks`; Part 13 records `request-params`, `timed-metadata`.

## 3. Conformance framework questions (Part 12)

These come from the independent Part 12 review, whose findings R12-01 to R12-25 are not yet
implemented at 38b1ca2.

### OQ-18 "Agreed" without checking the source

- **Question.** 13 requirements restate ISO/IEC 23009-1 and are classed `agreed`, with the check
  basis "standard text not available; not checked". May "agreed" be claimed without checking the
  source?
- **Interim rule.** Classed agreed. The check basis is recorded in the inventory.
- **Who can answer.** DASH-IF IOP TF (policy).
- **Affected.** Inventories of Parts 2 to 4 (`agreement: agreed: restates ISO/IEC 23009-1`);
  Part 12 `#conformance-check-classes`; REVIEW-P12 Q4.

### OQ-19 Class of requirements changed by editor directions

- **Question.** About 30 requirements are classed `agreed`, but an editor direction changed their
  text, so their Part 12 statements went to revision 2. Examples: P3-R017 (`@indexRange` named
  on `SegmentBase`) and P4-R101 ("and" changed to "or"). Is each change substantive, so that the
  requirement is editor-resolved? Or is it editorial, so that the revision should not have
  changed?
- **Interim rule.** The inventories keep `agreed`, and the catalogue bumps the revision.
- **Who can answer.** DASH-IF IOP TF (the IOPv5 editor).
- **Affected.** Part 12 catalogue and the inventories of Parts 2 to 4; findings R12-03 and R12-19;
  REVIEW-P12 Q6.

### OQ-20 Class-aware validators

- **Question.** Should the repository validators report class-aware outcomes (for example
  "observation" for an experimental check)? Or should they stay class-blind and leave the
  mapping to Part 12?
- **Interim rule.** The Part 12 proof of concept maps outcomes. The Part 5 and Part 9 validators
  report ERROR for checks that Part 12 classes as experimental.
- **Who can answer.** Tool maintainers (repository validators); DASH-IF IOP TF.
- **Affected.** Part 12 `#conformance-check-classes`, `#result-vocabulary`; finding R12-06;
  REVIEW-P12 Q9.

## 4. Questions dropped because the text now settles them

| Earlier question (where raised) | Settled by |
|---|---|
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
| V-01 | Check the ISO/IEC 23009-1 clause numbers marked "number unchecked" against the licensed text of the cited edition. These include the Extended ISO BMFF On Demand profile (8.9) and its identifier (recalled as `isoff-ext-on-demand:2014`), the Indexed Self-Initializing Media Segment (6.3.5.2), the `@profiles` subset clause, and the edition in which `@availabilityTimeOffset` first appeared. Then move all parts to the 2026 editions together (D-P2-12) | IOPv5 editor with the licensed text; MPEG liaison | P2 `#open-issues`; P3 `#open-issues`; Part 4 citations |
| V-02 | Confirm the edition of each later-edition addressing feature of P2-R185. The list comes from the pinned 2022 and 2026 schemas | IOPv5 editor | P2 `#segment-addressing-features` (Note) |
| V-03 | List the `@value` codes of `urn:mpeg:dash:event:2012` in the current edition (REVIEW-P4 Q6). Part 4 already treats values other than 1 as other events | IOPv5 editor | P4 `#ll-so-requirements`, P4-R088; `P4_LL_MPD_VALIDITY_EVENT_VALUE` (INFO) |
| V-04 | Confirm that ISO/IEC 23000-19:2024 is the "Edition 3" that the Conformance Software cites. Confirm the year of the 6th edition of 23009-1 and the DASHSchema tags `5th-Ed` and `6th_Edition` (REVIEW-P12 Q1, Q2) | Part 12 editor | Part 12 `#edition-model`; `docs/reconciliation/part12/editions.csv` |
| V-05 | Check the DVB-DASH edition (biblio `DVBDASH`, 2024; r8 cites February 2020) and the DVB clause numbers cited by Part 4, including 10.20.4 | IOPv5 editor | Part 4 biblio; `#ll-dvb`, `#ll-client` |
| V-06 | Read IOP v4.3 3.10.3.4.2 word by word: did it make every `sidx` field value mandatory, as P3-R031 now does? This is public text (REVIEW-P12 Q7) | IOPv5 editor | P3 `#ondemand-profile`, P3-R031 |
| V-07 | Resolve the campaign 8 evidence rows that disagree with each other (P12-4-MPD-04, -09, -32, -35; P12-2-MPD-43, -54) before the crosswalk switches to campaign 9 (REVIEW-P12 Q8) | owner of the campaign data | `docs/reconciliation/part12/campaign8/` |

## 6. Errata candidates for published documents (not questions)

Nothing here has been filed. The complete defect lists of the published parts are in
`docs/reconciliation/part01/defects.md`, `part05/defects.md` and `part09/defects.md`. The entries
below are the ones raised by the IOPv5 integration, or the ones that the integration depends on.

| ID | Document | Erratum candidate | Source |
|---|---|---|---|
| E-P1-1 | Part 1 v5.0.0, Annex A | The row of `http://dashif.org/guidelines/dash-if-main` shows "Error! Reference source not found." instead of the name of the interoperability point | Part 1 defects D2; `handoff-p3.md` |
| E-P1-2 | Part 1, Annex A | The rows of `dash-if-ondemand` and `dash-if-mixed` give version 4.3 only. Add that IOP v5 Part 3 keeps both with their v4.3 meaning. Optional: note the v4.3 3.10.4 spelling `dash-if-mixed-ondemand`, which Part 3 treats as equivalent for clients (P3-R038) | `handoff-p3.md` |
| E-P1-3 | Part 1, Annex A | The low-latency identifier of Part 4 is not listed (after OQ-14) | `handoff-p13.md`; `feature-inventory-review.md` 3.2 |
| E-P1-4 | Part 1, 5.3 | "For details, refer to DASH-IF IOP Part 10 [13]": [13] is Part 6 | Part 1 defects D1; `handoff-p13.md` Part 1 item 5 |
| E-P1-5 | Part 1, `#part-11-additional` | It claims that Part 11 covers query and token mechanisms (after OQ-17) | `handoff-p13.md` Part 1 item 3 |
| E-P5-1 | Part 5 v5.0.0, Table 5 | `@availabilityTimeOffset` is indented as a Period attribute but belongs to `BaseURL`. The table also has a "slate" copy-and-paste error and broken references ("clause 0", "Error! Reference source not found.") | Part 4 decision package §4; Part 5 defects D1 to D3 |
| E-P7-1 | Part 7 v5.1.0, `#cmaf-media-profiles` | It lists no CMAF video media profile and points to the non-CMAF video profiles of IOP v4.3, which Part 2 excludes. The matching Part 2 sentence in `#cmaf-exceptions` ("Part 7 defines only CMAF video media profiles") is reworded together with it | `feature-inventory-review.md` 3.3; `handoff-p13.md` Part 2 item 2, Part 7 item 1 |
| E-P7-2 | Part 7 | "subclause 5.1" and "subclause 5.2" do not name the document | `handoff-p13.md` Part 7 item 2 |
| E-P9-0 | Part 9 v5.0.0 | The integration raised no new erratum: the stand-alone text conflict is resolved in Part 2 (D-P2-09). The 20 recorded defects of the published text stay as listed, for example ISO/IEC 23009-1 cited as [1], which is Part 2 | Part 9 defects 1 to 20 |
| E-L2V-1 | DASH-IF live2vod (`specs/live2vod/` at 5618939), Period timing of the on-demand MPD | The duration and start rules subtract media times (*T0*, *T1*) from MPD-timeline Period starts. This is correct only if PTO/timescale equals the Period start: the example gives 3690 s instead of 90 s. Proposed correction: *τ0* = *PeriodStart*(*P0*) + (*T0* − *PTO0*)/*TS*, *τ1* = *PeriodStart*(*P1*) + (*T1* − *PTO1*)/*TS*, PTO of the first on-demand Period = *T0*. Editorial: the last-Period rule repeats the first-Period rule, and *P1* is "not earlier than *P1*" (intended: *P0*) | Review R4-07; `handoff-fix4.md` §1; applied in P4 `#live-to-vod-offering` (P4-R232, P4-R234) |
| E-TM-1 | DASH-IF Timing Model (6202416) | The media timescale is in the Media Header Box (`mdhd`), not the Track Header Box (`tkhd`). The largest time value is 2^53 − 1. Both are listed in P2 `#timing-model-differences` | D-P2-12 Q2; `timing-model-migration.md` |
| E-V43-1 | DASH-IF IOP v4.3 | The MPD validity event scheme is written `urn:mpeg:dash:event:2014` in two places; the scheme is `:2012`. For the record only, because v4.3 is superseded | Discussion package 3.F |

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

Not defects: the dash.js "union" and Shaka "override" readings of Adaptation Set and
Representation PRFT (settled for content by P2-R176). Also not defects: livesim2 reusing PRFT
`@id` 0 in each Adaptation Set (an IOP restriction, P2-R178), and the dashcheck advisory warning
on `http-ntp`.
