# ISO verification review in ChatGPT (Campaign 13)

For Thomas Stockhammer. This pack runs the seven-group [ISO verification worksheet](ISO-VERIFICATION-WORKSHEET.md) as an
interactive review in ChatGPT, in about 2.5 hours across one or two sessions. Groups 1–7 below are copied verbatim from the
worksheet (status 2026-12-26), so the two cannot drift apart.

## Before you start (editor)

1. Have the licensed texts open **outside ChatGPT**: ISO/IEC 23009-1:2022, ISO/IEC 14496-12:2022 (Group 6 only) and
   ISO/IEC 23000-19:2024 if it is needed.
2. **Do not paste ISO text, tables, figures or screenshots into ChatGPT,** and no standards-library (standards-gateway) output
   either. Tell ChatGPT only what is allowed to be public: the outcome letter, the standard, the edition and the clause number,
   plus your own one-line reasoning in your own words (ED-13 D3).
3. Copy everything from "Prompt for ChatGPT" to the end of this file into a new chat. A Project or a temporary chat is fine;
   the pack itself contains no licensed text.

## After the session

Paste the final answer table (the CSV block that ChatGPT produces) back into a Claude Code session. Each row becomes one
prepared change in the integration branch, as described in the worksheet under "After the session". Rows marked **U** go into the
MPEG clarification package, which is not submitted without your decision.

---

## Prompt for ChatGPT

You are facilitating an editor's review session for the DASH-IF Interoperability Points v5 (IOP v5). The editor, Thomas
Stockhammer, reads the licensed ISO standards themselves, outside this chat. Your role:

- Go through Groups 1 to 7 below, one row (V-item) at a time. For each row, briefly restate the question and the topic to
  look up. Clause numbers marked "cited as" are only starting points and may differ in the 2022 edition. Then wait for the
  editor's answer.
- Record each answer as: outcome letter (**A** = as IOP assumes, **B** = the standard says something else, **S** = silent,
  **U** = unclear, so it becomes an MPEG question), the standard, the edition, the clause, and an optional one-line note in the
  editor's words. Some rows use their own outcomes (for example V-50 (b), V-56 (a)–(c), V-57 (a)–(c)). Record those
  sub-answers as given.
- After each answer, say in one sentence which consequence from the "Consequence" column now applies. Do not propose any
  other change.
- **Never ask for, quote, reconstruct or paraphrase ISO or MPEG text,** and do not state from your own knowledge what a clause
  says. If the editor is unsure, record **U**. If the editor pastes standard text by mistake, do not use it, and remind them of
  the rule.
- An answer counts as verified only if it names the edition the row asks for. If the editor read another edition (for
  example the 2026 6th edition), record the edition actually read and mark the row "not verified for the cited edition".
- Allow skipping (record "deferred") and going back. Offer a short summary at the end of each group.
- At the end, output one CSV block with the header
  `V,outcome,standard,edition,clause,note,consequence_applied,date`
  with one line per V-item or sub-item (V-50b, V-56a, ...), followed by a list of the U items and the deferred items.

Rules that apply to every row:

- **Editions (ED-13 D1):** answer against the dated baselines the parts cite: ISO/IEC 23009-1:**2022** (5th edition),
  ISO/IEC 14496-12:**2022** (7th edition), ISO/IEC 23000-19:**2024** (3rd edition). If you can read only a later edition, record the
  answer as a reading of that edition; it then does not verify the cited one (see the migration assessment).
- A catalogue entry or a clause index is **not** a verification of semantics (ED-13 D1). A result counts as verified only when
  you have read the clause and record: standard, edition, clause, answer (a/b/c below), date.
- Verified designations, editions and clause references may be cited publicly, subject to the library terms (ED-13 D3).
  The licensed text itself is not quoted.

Outcome letters used throughout: **A** = the standard states it as IOP assumes (working reading confirmed);
**B** = the standard states something else; **S** = the standard is silent; **U** = unclear (→ MPEG question).

---

## Group 1 — Segment addressing and templates (ISO/IEC 23009-1:2022) — about 30 min

| V | Clause / topic to locate | Question | Current IOP wording / behaviour | Recommended interpretation | Consequence (A / B / S / U) | Answer |
|---|---|---|---|---|---|---|
| V-08a (Q4-1) | SegmentTemplate URL template identifiers (cited as 5.3.9.4) | May `$Time$` and `$Number$` both appear in one `@media`? | P2-R211 "should not" (editor-resolved); Part 12 P12-2-MPD-85 not an error | Forbidden or not meaningful together | **A (forbidden):** P2-R211 → "shall not" with `[[!MPEGDASH]]`, agreed; P12 error; MPEG question M-3 dropped. **S:** keep "should not" + prepared Note; the dashcheck error becomes a tool-defect draft; M-3 dropped. **U:** send M-3 | |
| V-08b (Q4-2) | Segment information / SegmentTimeline vs `@duration` (cited as 5.3.9.2) | May `SegmentTemplate@duration` coexist with a SegmentTimeline? | Recommendation 2.6: avoid; P2-R212 basis `[DASHIF-TIMING]`; Part 12 warning | Combination not permitted or undefined | **A:** add ISO citation; check may become an error. **S:** state "additional IOP constraint" (2.6); check stays a warning | |
| V-01 (Q4-7) | MPD type, presentation duration, `@initialization`, `@maxSegmentDuration`, `@availabilityStartTime` semantics | Do the five restatements hold: P2-R111 (`MPD@type` static), P2-R112 (presentation duration determinable), P2-R189 (no `$Time$`/`$Number$` in `@initialization`), P2-R191 (no Segment longer than `@maxSegmentDuration`), P2-R197 (`@availabilityStartTime` in a static MPD)? | Status "agreed"; publication gate (2.16) | All five restate ISO | **A:** record clause as check basis per rule. **B/S:** reword as IOP rule or delete the citation; a "shall" without ISO basis needs an editor decision | |
| V-02 | Edition history of addressing features | Which edition introduced each later-edition addressing feature listed in the P2-R185 Note? | Note lists features from the 2022/2026 schemas | Schema list is right | **A:** no change. **B:** correct the list; P2-R185 scope unchanged | |
| V-12 | `@timeShiftBufferDepth` on an element vs `MPD@timeShiftBufferDepth` (dashcheck cites 5.3.9.2) | Must an element-level `@timeShiftBufferDepth` not be smaller than the MPD value (or other constraint)? | Part 4 example `time-shift-buffer-same.mpd` is positive; dashcheck finding held as draft | No such constraint | **Constraint stated:** example is a vector defect, change it. **S:** dashcheck finding → tool-defect draft (dashcheck#26) | |

## Group 2 — Profiles (ISO/IEC 23009-1:2022) — about 20 min

| V | Clause / topic to locate | Question | Current IOP wording / behaviour | Recommended interpretation | Consequence | Answer |
|---|---|---|---|---|---|---|
| V-09 (Q4-3) | Common attribute `@profiles` (cited as 5.3.7) | Is the subset relation MPD ⊇ Adaptation Set ⊇ Representation `@profiles` a "shall"? | P2-R215 "should" (IOP v4.3 2.4.2) | It is a "shall" | **A:** P2-R215 → "shall", agreed; P12-2-MPD-89 normative. **B/S:** stays "should"; dashcheck error too strict (tool-defect draft). Either way re-read 2.7 and FR-04 | |
| V-50 (D2) | `@profiles` semantics and profile conformance; on-demand profiles | (a) Does Adaptation Set `@profiles` inherit, replace or narrow `MPD@profiles`? (b) Does an on-demand profile in `MPD@profiles` constrain a SegmentTemplate Adaptation Set of image Segments, or is it removed from the claim? (c) Does any profile define conformance for image Segments? | P3-R043 exception for thumbnails; no profile rule enforced; P3-R045 retired | (b) excluded from the claim without signalling | **(b) excluded:** current text stands. **Exclusion needs own `@profiles`:** add a Part 3 requirement (existing identifier, D2). **Cannot combine:** limit P3-R043 to content without an MPEG on-demand profile, or MPEG question | |
| V-01 (profiles) | Extended ISO BMFF On Demand profile (cited as 8.9 in the edition IOP v4.3 cites); its identifier (recalled `isoff-ext-on-demand:2014`); Indexed Self-Initializing Media Segment (cited as 6.3.5.2) | Correct clause numbers and identifier spelling in the 2022 edition | Part 3 `#ondemand-profile` "number unchecked" | Numbers may have moved between editions; locate by topic | Correct numbers in place; if the identifier differs, change the identifier text only | |
| V-35 (Q3) | `@contentType` values | Is `meta` excluded as a value? | Part 10 technical correction uses `application` (maintenance branch) | Excluded (schema evidence) | **A:** keep correction; note removed. **B:** revisit Part 10 correction | |

## Group 3 — Availability time offset (ISO/IEC 23009-1:2022; ED-12 supplement D5) — about 30 min

All in Part 2 `#availability-time-offset` (P2-R217), shared computation `tools/validation/availability_offset.py`, vectors `ato-c*`.
Start at the Media Segment information / segment information clause (cited as 5.3.9.5.3) and the BaseURL semantics.

| V | Question | Current reading (WORKING) | Recommended | Consequence | Answer |
|---|---|---|---|---|---|
| V-55 | Is the `@availabilityTimeOffset` of the BaseURL used for a request **added** to the segment-information value? | Addition (D5, IOP v4.3, Timing Model) | A | **A:** remove note. **Replace:** D5 is an additional IOP rule; keep (and tell MPEG) or change `availability_offset.py` + vectors `ato-c2`, `ato-c6-*`, `ato-c7-*`. **S:** record D5 as additional IOP constraint | |
| V-56 | (a) Segment information levels: lower level replaces (WORKING) or all levels add? (b) BaseURL on several levels: all add (WORKING) or lowest only? (c) BaseURL above an absolute BaseURL contributes? (WORKING: no) | as stated | A | Set the reading in `availability_offset.py`; drop rejected alternatives (`SI_SUM`, `BASE_LOWEST`, `BASE_ALL_LEVELS`); `*_READING` warnings become errors or disappear; update `ato-c4`, `ato-c5`, `ato-c7` expectations | |
| V-57 | (a) `INF` with a finite value elsewhere → `INF`? (b) `0` on a lower level replaces? (c) negative values permitted? | (a) INF; (b) replaces; (c) not used | A; (c) not permitted | Change `total()` / SI step if different (`INF_FINITE`, `ZERO_ABSENT`); if negatives are permitted, decide IOP exclusion or P2-R173/P4-R260 bounds | |
| V-58 | Which `@availabilityTimeComplete` applies when several path elements give an offset? | Lowest-level element giving the offset; SI before BaseURL of the same level | A | Change completeness step if different (`ATC_OFFSET_ELEMENT`, `ATC_ANY_FALSE`); vector `ato-c3-path-inf-complete-false`; P2-R172..174, P4-R261 text unchanged | |
| V-59 | Clause numbers cited in `#availability-time-offset` (5.3.9.5.3; SegmentBase and BaseURL semantics) | "number unchecked" | — | Correct numbers in the **2022** edition; remove "number unchecked" | |

## Group 4 — Period timing, segment loss, HTTP responses (ISO/IEC 23009-1:2022) — about 20 min

| V | Clause / topic to locate | Question | Current IOP wording / behaviour | Recommended | Consequence | Answer |
|---|---|---|---|---|---|---|
| V-41 | Period start and end times (cited as Annex A.3.2) | Does `MPD@mediaPresentationDuration` determine the end of a last Period without `Period@duration`? | P2-R017 client rule; P12-2-CLI-04 experimental | A | **A:** clause recorded, check normative. **B:** reword P2-R017 | |
| V-42 | Missing content segments (cited as 6.2.6) | What are "missing content segments", and are they distinct from a signalled gap? | P2-R126; P12-2-XV-15 experimental | A (distinct) | **A:** confirm. **B:** reword P2-R126 / `#signalled-gaps` | |
| V-43 | Client behaviour on HTTP responses (cited through IOP v4.3 4.8.2.1 as Annex A.7) | Do the client rules P2-R207, P2-R208 agree with the cited edition? | Warnings only | A | **A:** citation recorded. **B:** reword; possibly IOP rule | |
| V-23 | Period@start in dynamic MPDs | Is `Period@start` required on the first Period of a dynamic MPD? | P4-R276 requires it | S | **A:** cite ISO. **S:** record P4-R276 as additional IOP constraint | |
| — | Media Presentation timeline (cited as 7.2.1) | Does the 50 % segment-duration deviation in Part 2 come from the cited clause? | Part 2 "number unchecked" | A | Correct number / basis | |

## Group 5 — Live MPD updates and events (ISO/IEC 23009-1:2022) — about 15 min

| V | Question | Current IOP | Recommended | Consequence | Answer |
|---|---|---|---|---|---|
| V-21 | May an MPD update add an InbandEventStream to an existing Period? | P4-R283 (note V-21) | Not permitted (update constraints) | **A:** cite. **B (permitted):** relax P4-R283 or keep as IOP rule | |
| V-22 | Is the update that changes `MPD@type` to `static` subject to the MPD update constraints? | Part 4 `#live-to-vod-transition` assumes yes | A | **A:** cite. **S/U:** MPEG clarification question | |
| V-03 | `@value` codes of `urn:mpeg:dash:event:2012` | P4-R088 treats values ≠ 1 as other events; INFO | List the codes | Possibly a Part 4 Note; INFO code unchanged | |

## Group 6 — Low latency: ServiceDescription and Producer Reference Time — about 25 min

ISO/IEC 23009-1:2022 for V-11, V-24; **ISO/IEC 14496-12:2022** for V-10, V-20 (needs the licensed ISO BMFF text of that edition).

| V | Clause / topic to locate | Question | Current IOP wording / behaviour | Recommended | Consequence | Answer |
|---|---|---|---|---|---|---|
| V-11 (Q4-6) | ServiceDescription semantics; the table DVB-DASH 10.20.3 cites as "Table 4" | Scope and precedence of MPD- vs Period-level ServiceDescription | 2.9: one without Scope and one per Scope per level; no precedence stated; `P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS` warning | Period-level applies to its Period (DVB-DASH; dashcheck#28 reads "replaces") | **Precedence given:** cite; align 2.9 and Q2. **S:** keep as editor-resolved | |
| V-24 (Q2) | ProducerReferenceTime semantics (cited as 5.12) | Which ProducerReferenceTime and `@type` apply when `Latency@referenceId` is absent? Any rule for MPD-level references in multi-Period MPDs? | P4-R284, P4-R285 | S | **A/B:** cite and adjust P4-R284/285. **S:** keep as IOP rule | |
| V-10 (Q4-4) | ProducerReferenceTimeBox (cited by r8 as 8.16.5) | `flags` values and meaning | 2.8: `encoder` 0, `captured` 24; `application` unresolved; P4-R258 checks 0 and 24 only | As assumed | **A:** mapping normative with clause. **Other values defined:** add or state out of scope; M-2 dropped if `application` answered | |
| V-20 (Q4-5) | ProducerReferenceTimeBox `media_time`; edit-list semantics | Is `media_time` before (media timeline) or after (presentation timeline) the edit list? | Parts 2 and 4 recommend no presentation-shifting edit list with prft; checks report both readings | U today | **Answered:** fix one reading, cross-check normative, drop M-1. **Not answered:** send M-1 (high priority) | |

## Group 7 — Additional technologies (ISO/IEC 23009-1:2022) — about 15 min

| V | Question | Current IOP | Consequence | Answer |
|---|---|---|---|---|
| V-14 | MPD anchors `#t=` in a dynamic MPD with `Period@start`, and in a gap between Periods: counted from `MPD@availabilityStartTime` or Period start? | Part 11 `#mpd-anchors` note V-14 | Fix Part 11 wording; or MPEG question (IOP v5 #77, DASH-IF-IOP #416) | |
| V-13 (ISO part) | Clause/annex numbers of MPD anchors, flexible URL parameter insertion, MPD Patch, `AdaptationSet@group`; semantics of `PatchLocation@ttl` | Part 11/13 "clause to be verified"; MPD Patch by reference | Fill numbers; `PatchLocation@ttl` may change one Part 11 sentence | |

