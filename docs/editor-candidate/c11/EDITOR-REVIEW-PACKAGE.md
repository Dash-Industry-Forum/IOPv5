# Campaign 11: editor review package (the 55 Campaign 10 decisions, consolidated)

> For the decisions, use the self-contained [`EDITOR-DECISIONS-FINAL.md`](EDITOR-DECISIONS-FINAL.md) (2026-12-25); this package remains the record.

Stream "decisions", branch `campaign11/decisions`, based on the integration head c76865f.
Input: [`c10/EDITOR-DECISIONS.md`](../c10/EDITOR-DECISIONS.md) (55 decisions T-01 to T-31,
P-01 to P-11, F-01 to F-06, R-01 to R-07) and the files it cites. Paths are relative to
`docs/editor-candidate/` unless they start with `docs/`, `specs/`, `tools/`, `tests/` or
`publication/`.

Not reopened here: directions A to H (`EDITOR-DIRECTIONS.md`), `OPEN-QUESTIONS.md` section 4,
the owner's decision register, and the two decisions of 2026-12-25: the permanent base address
is `https://dashif.org/IOPv5/`, and each part is versioned independently.

## How to use this package

| Section | What it contains | What you do |
|---|---|---|
| 1 | Routine editorial and tool corrections (category 1) | Nothing. Those in the candidate parts and the tools are applied on `campaign11/decisions`; those in published parts are in the five errata candidates (approval in Q8) |
| 2 | Technical and publication decisions with a clear, evidence-supported recommendation (category 2) | Accept them en bloc with the statement at the end of section 2, or name the items you take out. All of them are implemented on branch `campaign11/recommendations`, so accepting is one merge |
| 3 | 10 questions that need your personal decision (category 3) | Answer each one. Each gives the issue, the alternatives, a recommendation and what changes |
| 4 | Mapping of every old ID to its category and question | Check that nothing is lost |

**Counts.** 55 decisions: 4 in category 1, 38 in category 2 and 13 in category 3, merged into
10 questions. Four are split, and counted under their main category: R-01 and R-02 (corrections in
category 1, the approval and the Part 6 date in Q8), T-11 (items 1 and 2 in category 2, item 3 in
Q2) and T-17 (items 1 and 4 in category 2, the registry submission in Q9). Section 4 lists all
55.

## 1. Routine editorial and tool corrections (category 1)

No normative meaning changes. Each is supported by the cited source.

| # | Old ID | What | Where | Source | Applied |
|---|---|---|---|---|---|
| 1.1 | T-28 | Add, after "`Period@start` may be used instead": "When `Period@start` is used, the `Period@start` of each Period after the first is its *PeriodStart* in the live MPD minus τ0, as follows from the durations above." The sentence has no keyword; it states what the required durations already imply (the first Period starts at 0 and lasts *PeriodStart*(second) − τ0) | Part 4 `#live-to-vod-offering`; change-history row 0.7.1 | The corrected Period-duration rules P4-R232 to P4-R234 (derivation in the errata stream's live2vod folder, E-L2V-1); errata report handoff 2 | `campaign11/decisions` f33e194. Requirement inventory unchanged (254 sentences) |
| 1.2 | R-07 | The release rehearsal compared a status string anywhere on the home page, so Part 13 (released, "Working Draft 0.4") made the unreleased Part 3 (also "Working Draft 0.4") fail. The check now reads the table row of each unreleased draft and fails if that row shows its version or links to its page, or if the row is missing | `publication/tools/release_dry_run.py`; test `tests/test_release_gate.py` class `DryRunHomePage` (4 cases) | The false positive recorded in `c10/consolidation-report.md`; the row structure of `publication/tools/template.py` `landing()` (`<tr id=ANCHOR>`) | `campaign11/decisions` d4b2b7a |
| 1.3 | R-01 (corrections) | The mechanical corrections of the five errata candidates, 105 change rows in all: Part 1 5.0.1-draft.1 (19 rows), Part 5 5.0.1-draft.1 (18 rows), Part 6 5.1.1-draft.1 (21 rows), Part 7 5.1.1-draft.2 (13 rows), Part 10 5.0.1-draft.1 (34 rows). Typing errors, wrong cross-references and citations, field error text ("Error! Reference source not found."), numbering, mistyped identifiers, template residue. Two former items are not editorial and are out of the candidates: E-P5-9 (now ENH-P5-11) and E-P10-1 (now ENH-P10-1); both are in Q8 and Q3 | Published Parts 1, 5, 6, 7, 10: **not edited here**. Branches `maintenance/part01-5.0.1-candidate` (6fd2feb), `maintenance/part05-5.0.1-candidate` (e52aac2), `maintenance/part06-5.1.1-candidate` (5f6969d), `maintenance/part07-5.1.1-candidate` (57239b1), `maintenance/part10-5.0.1-candidate` (62f2fa5); previous and proposed wording of every row in the consolidated errata review `c11/ERRATA-REVIEW.md` (branch `campaign11/errata-review`, 6ec71ed) | The published PDFs and web editions; IOP v4.3 Table 1 (E-P1-1); the Part 1 reference list (E-P1-4); the Part 5 clause structure (E-P5-1) | Errata stream. Publishing them needs your approval: question Q8 |
| 1.4 | R-02 (files) | Move the four Part 6 draft source files that the build does not include (they hold the six old Issue boxes N-1 to N-6, whose dispositions are recorded) out of `specs/part06-content-protection/` | Published Part 6 folder: **not edited here** | `c10/errata-report.md` Part 6; `part06-reconciliation-notes.md` | Errata stream (Part 6 maintenance branch). The date of defect 14 is in question Q8 |

## 2. Decisions with a clear, evidence-supported recommendation (category 2)

"Implemented" names the commit on branch `campaign11/recommendations` (see section 2.3). Items
marked "no change" are accepted as already applied, or are deferrals whose only effect is a
record.

### 2.1 Specification text and conformance

| # | Old ID | Recommendation in one sentence | Evidence | Consequence |
|---|---|---|---|---|
| 2.1 | T-01 | Confirm the seven editor-resolved Part 11 requirements (P11-R019, R023, R026, R030, R031, R032, R033) as they are. | Direction A and instruction B; IOP v4.3 example places the descriptor on the Representation; both validators and dash.js read it there; Part 2 `#cmaf-exceptions` item 4 (`part11-resolution-log.md` D-P11-04, -05, -09 to -11) | No change; their class stays editor-resolved (normative in Part 12). Removes one WG-review blocker |
| 2.2 | T-02 | MPD Patch: point to ISO/IEC 23009-1 only in this edition, and keep P11-R029 (the complete MPD is also offered) open until interoperability evidence exists. | No published DASH-IF profile; the DASH-IF draft *MPD Patch* 0.1 is unpublished; D-P11-08 | No change (current text). P12-11-MAN-07 stays experimental |
| 2.3 | T-04 | Thumbnail (image) Adaptation Sets may omit `@timescale` (tile duration then in seconds) and `@codecs`; state it in Part 2 `#cmaf-exceptions` item 4 and exempt Thumbnail Tile Representations in the Part 2 validator. | IOP v4.3 6.2.6: "in the timescale provided by the value of the @timescale attribute, if present, otherwise in seconds", and its example has neither attribute; dashcheck exempts images from `@codecs`; Part 11 keeps the v4.3 rule (OQ-21) | New Part 2 sentence (agreed, IOP v4.3 6.2.6); `validate_part2_core_cmaf_mpd.py` no longer reports P2_CODECS_MISSING / P2_TIMESCALE_MISSING for Thumbnail Tile Representations; two expectations change; OQ-21 closes |
| 2.4 | T-05 | Keep the class rule for the 2026-schema checks (CMCD, Content Steering): editor-resolved, as applied. | Class rule of Part 12; no local validator check exists for them | No change |
| 2.5 | T-06 | Keep the four Part 11 plausibility codes without a Part 12 statement, as for Parts 2 to 4. | Same treatment as the plausibility codes of Parts 2 to 4 (`docs/reconciliation/part12/code-links.csv`) | No change |
| 2.6 | T-07 | OQ-03: P2-R212 becomes "`SegmentTemplate@duration` shall not be present with explicit addressing", class agreed, with the Note of OQ-03. | DASH-IF Timing Model (agreed DASH-IF text) states the absence in its normative definition of explicit addressing; the Conformance Software and dashcheck both report an error; Shaka uses the timeline | Part 2 text and inventory; P2_TIMELINE_WITH_DURATION becomes an ERROR; P12-2-MPD-86 becomes normative (agreed, error): content that got an observation now fails. The ISO clause is added after V-08 (Q4) |
| 2.7 | T-08 | OQ-05 option A: the `@profiles` that carries the structure identifier of each Adaptation Set of mixed on-demand content also contains `http://dashif.org/guidelines/dash-if-mixed`. | IOP v4.3 2.4.2 (the profile-specific MPD procedure that P3-R036 and P3-R039 cite) otherwise removes every Adaptation Set from the mixed check; per-Adaptation-Set signalling is itself new in IOP v5 (direction F) | new sentence P3-R041 after P3-R028 (editor-resolved; the inventory binds it as a requirement of its own), Note added, first row of P3 `#open-issues` removed; Part 3 mixed examples updated; new validator code P3_MIXED_IDENTIFIER_MISSING (error) and per-rule example; new statement P12-3-MPD-23 |
| 2.8 | T-10 | OQ-07: the `prft` correspondence is that of r8: flags 0 for `encoder`, 24 for `captured`; 1 is no longer counted as `encoder`; the Issue is narrowed to `application`. | CR r8 9.X.6.2.3 and 9.X.6.3.2 (agreed); FFmpeg, mp4ff and dash.js agree on 0 and 24; no examined packager writes 1 | Part 4 `#ll-prft-linkage` text and Issue; P4-R258 wording unchanged ("corresponding flags" now means 0 or 24); no validator reads `prft` flags today. V-10 stays (Q4) |
| 2.9 | T-11 (items 1, 2) | OQ-08: say which level a ServiceDescription applies to (MPD: whole presentation; Period: that Period; precedence per ISO/IEC 23009-1, clause to be verified), and recommend at most one ServiceDescription without Scope, and at most one per Scope, at each level. | DVB-DASH TS 103 285 V1.4.1 10.20.3 (both statements, and "behaviour is undefined" for several); dash.js takes the last, Shaka the first | Part 4 `#ll-client` sentence (informative apart from the reference); new P4 "should" (editor-resolved) with validator code P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS (warning) and a per-rule example; Part 12 statement experimental (class override) until conformance evidence exists. Item 3 is question Q2 |
| 2.10 | T-12 | OQ-09: in low-latency mode at the live edge the client follows `Latency@target`; otherwise `MPD@suggestedPresentationDelay`. | r8 9.X.5 points to DVB 10.20.4; DVB 10.9.2 and 10.20.1; dash.js precedence; Shaka converges to the target | Part 4 `#presentation-delay`: Issue replaced by a "should"/"should not" (editor-resolved) and a Note; Part 12 client statement, experimental |
| 2.11 | T-13 | OQ-10: keep P4-R240, add IOP v4.3 4.6.4 as source of step 3, and narrow the Issue to the ISO update constraints. | IOP v4.3 4.6.4 (agreed) and live2vod permit the on-demand modifications at or after the type change | Part 4 `#live-to-vod-transition`: one citation added, Issue narrowed; no requirement changes |
| 2.12 | T-14 | OQ-11: a client should not apply the availability time offset to a Segment beyond that Segment's own duration. | r8 9.X.4.2 (P4-R260) settles the main case; DVB-DASH 4.2.9 limits ATO to the Segment duration; GPAC clamps | Part 4 `#ll-chunked-as`: Note replaced by a client "should not" (editor-resolved) and a shorter Note; Part 12 client statement, experimental |
| 2.13 | T-15 | OQ-12: the first Period of a dynamic MPD shall have `Period@start`. | IOP v4.3 Table 8 ("Mandatory for the first Period in the MPD") and Table 13 (agreed); dash.js skips such a Period; the Conformance Software rule exists but is commented out | New P4 "shall" (agreed, v4.3); Note extended; new validator code P4_FIRST_PERIOD_START_MISSING (error) with a per-rule example and expectation; Part 12 normative statement (error) |
| 2.14 | T-16 | OQ-13: a low-latency client continues latency control across a Period boundary; services keep the ServiceDescription parameters equal across seamless boundaries. | DVB-DASH 10.20.4 (clients need not react within a Period) and 11.18.3 (same latency requirements on both sides); dash.js and Shaka behave so | Two new Part 4 sentences (editor-resolved): a client "should"/"may" and a service "should"; Part 12 client and cross statements, experimental |
| 2.15 | T-17 (items 1, 4) | OQ-14: keep `http://www.dashif.org/guidelines/low-latency-live-v5` exactly, say that no variant without `www.` is defined, and record in Part 13 that it is not registered. | livesim2, GPAC and the Conformance Software use the exact string; the DASH-IF registry lists none of the three IOP v5 identifiers (checked 2026-12-24) | Part 4 `#ll-so-general` sentence (no keyword); Part 13 record `profile-dashif-low-latency`. The registry submission is in Q9 |
| 2.16 | T-18 | OQ-18: keep "agreed" for restatements of ISO/IEC 23009-1, and make a check against the cited edition a publication gate for the five specific restatements P2-R111, R112, R189, R191, R197. | Definition of `agreed` in the editor directions; a delegation cannot misstate the standard | Sentence in Part 12 `#conformance-check-classes`; V-01 extended. The check itself is in Q4 |
| 2.17 | T-20 | Apply the Part 12 follow-ups of the accepted answers (statement classes and new statements). | The handoff list of `c10/questions-report.md` | Done by `part12_catalogue.py sync`/`generate` in the commits of 2.6 to 2.16; IDs from the ledger |
| 2.18 | T-21 | Mark eight features "not supported in IOP v5", each with its one-line rationale. | `c10/feature-coverage-report.md` section 2 | No change (Part 13 0.4) |
| 2.19 | T-22 | `group` is external: ISO/IEC 23009-1, used with its ISO meaning. | Same, section 7 | No change |
| 2.20 | T-23 | A "should" counts as "constrained", a pure delegation as "supported". | Same, section 7 (21 statuses) | No change |
| 2.21 | T-24 | Keep the records `varsub` and `request-params` separate, so their identifiers stay stable. | Stable-identifier rule of Part 13 | No change |
| 2.22 | T-25 | Part 2 coverage gaps (switching-set alignment once, xlink rules, bitstream switching, `ExtendedBandwidth`) go to the next Part 2 revision. | OQ-22; no DASH-IF text or interoperability problem known | No change; OQ-22 stays as a work item |
| 2.23 | T-26 | Part 5 ad content identifier wording and Part 6 MPD/Period-level ContentProtection: next editions of Parts 5 and 6. | Published parts; enhancement lists of the errata stream | No change |
| 2.24 | T-27 | Part 7 "should conform to CMAF media profiles" → "shall" and a list of the CMAF video profiles: next version of Part 7 (ENH-P7-1), not an erratum. | It changes a requirement, so it cannot be an erratum | No change |
| 2.25 | T-29 | Part 1 5.4.11 description of Part 11: update in the next Part 1 version (ENH-P1-3). | E-P1-5 is closed: Part 11 0.2 covers query and token mechanisms (D-P11-11), so the published sentence is correct | No change |
| 2.26 | T-30 | Part 1 Annex A (missing Table A.2, defect D3; the low-latency and ad content identifiers, E-P1-2, E-P1-3): next Part 1 version, with the registry entry. | New content cannot go into an erratum | No change |
| 2.27 | T-31 | The "exceeding 2^53" bound of the Timing Model SHALL sentence is for the Timing Model editor; IOP v5 needs no change. | Part 2 already uses 2^53 − 1 | No change; it travels with the E-TM-1 filing (Q9) |

### 2.2 Publication and process

| # | Old ID | Recommendation in one sentence | Evidence | Consequence |
|---|---|---|---|---|
| 2.28 | P-01 | Base address `https://dashif.org/IOPv5/`. | **Decided by you on 2026-12-25.** Listed so that nothing is lost | `parts.yaml` `site` already has it |
| 2.29 | P-02 | Each part is versioned independently (**decided 2026-12-25**); a draft is named after its target version with a rising counter (`5.0.0-draft.N` for Parts 2, 3, 4, 11, 12; `5.0.1-draft.1` for an erratum of Part 1), as in `docs/publication/architecture.md` "Status and version". | Semantic versions of the published parts (5.0.0, 5.1.0); one counter per part | Implemented and tested by the publication stream (`campaign11/publication` d9d572b; readiness checklist item 2). Part 1 Annex Z.3 still describes the old scheme; it needs WG agreement in the next Part 1 version (handoff, section 2.4) |
| 2.30 | P-04 | A web edition carries the title of the version it reproduces ("Ad Insertion in DASH", "Content Protection"); the catalogue titles come with the next versions of Parts 5 and 6. | Published PDF covers; `docs/reconciliation/part06/differences.md` row 10 | Publication stream: catalogue titles of the web editions and the home-page rows are prepared (PR-06, PR-23, readiness "Open items"); your acceptance of this item settles P-04 |
| 2.31 | P-08 | Retire the old layout (`dist` in CI) and the inconsistent `!Document Status` lines once the template is approved (after Q5). | PR-16, PR-17 | Publication stream, after Q5 and P-04; the old layout is still built in CI until then |
| 2.32 | P-09 | Remove the numbered "Open Issues and Work Items" clauses of Parts 2, 3 and 11 when the candidate goes to WG review. | PR-10; each clause already carries the comment | Done as a step of Q10 |
| 2.33 | P-10 | Part 13 is an informative companion, not a numbered part. | `parts.yaml`; Scope, References and Terms clauses added on that basis (62109d8) | No change |
| 2.34 | F-06 | Rerun the campaign with dashcheck after its dependency update (#27) in the next campaign, not now. | The change is a dependency update; the comparison of campaign 10 stays valid for its pinned revision | No change |
| 2.35 | R-04 | Keep the revision numbers as recorded (Part 4 0.7.1, Part 12 0.10, Part 13 0.4); bump them when the candidate goes to WG review. | Revision numbers mark review states, not campaigns | The category 2 changes are listed in each part's change history under the current revision with "(campaign 11)"; the bump is a step of Q10 |
| 2.36 | R-05 | Do not re-import the campaign 9 snapshot; snapshots are imported, never edited, and campaign 10 is correct. | `c10/part12-media-report.md` open item 2 | No change |
| 2.37 | P-06 | IPR policy address in the legal notice: each web edition prints the address of its published PDF (`http://dashif.org/` for Parts 1, 5, 7, 8, 9 and 10; `https://www.dashif.org/` for Part 6); drafts and new versions keep the shared address of `specs/_boilerplate/ipr.inc.md`. | The text of the 10 published PDFs, checked by text extraction (`c11/publication-report.md` section 3); a web edition reproduces its published version | Implemented by the publication stream: `legal: published` in `parts.yaml` (the default) with `ipr` per published version; `legal: harmonised` restores the shared address. DASH-IF confirms the choice before the first release (handoff, section 2.4); if it prefers the other variant, only `legal` changes |
| 2.38 | P-07 | Web editions reproduce the cover elements of their published PDF: the designation "TECHNICAL SPECIFICATION" on the cover, the postal address and the "Important notice" on page 2, word for word; nothing is added to drafts and new versions. | Page 2 of the 10 published PDFs, word for word (`specs/_boilerplate/cover-notice.html`); no text invented | Implemented by the publication stream under the same `legal` switch, tested (`test_publication.py` `Legal`). Part 10: the designation is not in the text of its PDF and is not shown; a visual check of the PDF is a handoff (section 2.4). DASH-IF confirms with 2.37 |

### 2.3 Implementation and en-bloc acceptance

The items 2.3, 2.6 to 2.17 change the text. They are implemented on branch
`campaign11/recommendations`, which starts from the head of `campaign11/decisions`. The commit of
each item is listed in [`recommendations-commits.md`](recommendations-commits.md). Every other
item of this section is a confirmation or a deferral that needs no change, or (P-02, P-04, P-06, P-07, P-08)
belongs to the publication stream, which implemented them on `campaign11/publication` (d9d572b,
merged into integration as 5596cff; report `c11/publication-report.md`, readiness
`docs/publication/PUBLICATION-READINESS.md`).

> **En-bloc acceptance.** "I accept the category 2 recommendations 2.1 to 2.38 of the Campaign 11
> editor review package as written, and the implementation on branch `campaign11/recommendations`.
> Excluded: (none / list the numbers)."

After acceptance the coordinator merges `campaign11/recommendations` into the integration branch;
the questions OQ-03, OQ-05, OQ-07 (apart from `application`), OQ-09 to OQ-14, OQ-18 and OQ-21 then
close.

### 2.4 Handoffs from the publication stream (no decision needed)

These follow from the publication work and need an owner, not a decision:

- **Part 1 owner and WG:** Annex Z.3 (`03-maintenance.inc.md`) still describes the `stable`
  branch, versions `0.x`/`1.x` and the address `https://dashif.org/Guidelines/iop-v5/`; it needs
  WG agreement in the next Part 1 version (2.29).
- **Parts 4, 6, 7 and 9:** the `!Biblio` links move to `https://dashif.org/IOPv5/part-N/` after the
  first release.
- **Parts 4, 12 and 13:** the visible text still shows `rag/` paths (PR-08); `assemble_site.py`
  stops their release until the part streams remove them.
- **DASH-IF:** confirm the licence notice of the libraries bundled in Mermaid's browser build
  (MIT licence of Mermaid; list in `publication/template/vendor/README.md`), and confirm the
  legal defaults 2.37 and 2.38 in one message.
- **Part 10:** the cover shows no designation (not found in the text of the published PDF);
  check the PDF visually.

## 3. Questions that need your decision (category 3)

Each question says what holds up what: **WG review** (sending the candidate to Working Group
review), **release** (the first release of a draft on the permanent site), **errata** (an errata
version of a published part), or **nothing**.

### Q1. What does the reused identifier `dash-if-ondemand` imply? (T-09, OQ-06)

- **Issue.** Part 3 keeps `http://dashif.org/guidelines/dash-if-ondemand` "with the meaning it
  has in IOP v4.3". In v4.3 the identifier is defined inside clause 3, whose general rules include
  3.2.4 "Presence of Attributes and Elements" (for example `@maxWidth`/`@width`, `@par`,
  `@maxFrameRate`/`@frameRate` for video, `@lang` and AudioChannelConfiguration for audio). Part 3
  does not say whether these presence rules come with the identifier. Both validators apply them
  today (by a prefix match on `http://dashif.org/guidelines/dash`), and campaign 9 found 252 such
  findings with no IOP v5 statement to map to. In IOP v5 the media signalling belongs to Parts 7,
  8 and 9, which do not restate 3.2.4.
- **Alternatives.**
  - (B, continuity) The identifier also implies the v4.3 3.2.4 presence rules unless Parts 7 to 9
    say otherwise for their media type. Exact wording in `c10/questions/OQ-06.md`.
  - (A, clean break) The identifier implies only the v4.3 3.10.3 constraints restated in Part 3;
    the media signalling of Parts 7 to 9 applies instead.
- **Recommendation.** B. It loses no rule that content signalling the identifier meets today and
  matches both tools. It is not in category 2 because it imports a block of v4.3 rules into IOP
  v5 by reference, which is a policy on how far direction F reaches, and the Part 7 to 9 editors
  may prefer A.
- **Consequences.** B: one sentence in P3 `#ondemand-profile` (editor-resolved); a new Part 12
  statement for the 3.2.4 rules, normative; the campaign 9 unmapped findings re-mapped to it
  (crosswalk); the Part 7 to 9 editors should confirm. A: one sentence; the tool maintainers would
  have to stop applying 3.2.4 to `dash-if-ondemand` (an upstream request). Blocks nothing.

### Q2. MPD-level `Latency@referenceId` in a multi-Period service (T-11 item 3, OQ-08)

- **Issue.** `ProducerReferenceTime@id` is unique in the MPD (P2-R178, settled), so an
  MPD-level `Latency@referenceId` names the producer reference of one Period only. In a
  multi-Period live service the latency target would then refer to a time mapping that the later
  Periods do not have, unless the mapping is continuous across Periods.
- **Alternatives.** (i) Keep the text: the reference is meaningful only if the mapping is
  continuous. (ii) Add "In a Media Presentation with more than one Period, an MPD-level
  `Latency@referenceId` should not be present; the client then uses the ProducerReferenceTime of
  the current Period with the `@type` it selects." (iii) Allow a Period-level ServiceDescription
  with its own `Latency@referenceId` as the multi-Period solution (but deployed clients read only
  the MPD level).
- **Recommendation.** (ii): it uses only the MPD level, which dash.js and Shaka read, and avoids a
  reference into one Period. It is not in category 2 because no source or implementation states
  it; it is a consequence argument only.
- **Consequences.** (ii): one P4 sentence in `#ll-so-requirements` (editor-resolved); a validator
  warning for an MPD-level `Latency@referenceId` in a multi-Period MPD; an experimental Part 12
  statement; the low-latency examples have one Period and are not affected. Blocks nothing.

### Q3. Which `@contentType` for timed metadata Adaptation Sets in Part 10? (T-03, ENH-P10-1, formerly E-P10-1)

- **Issue.** Part 10 v5.0.0 clause 9.2.5 (item 5) and its Examples 9-1 and 9-2 require
  `@contentType="meta"`. In the MPD schemas of ISO/IEC 23009-1 (the 2022 edition that Part 10
  cites, and the later schema files) `@contentType` is an enumeration of `text`, `image`,
  `audio`, `video`, `application` and `font`, so an MPD that follows item 5 fails schema
  validation. Any correction changes a value that packagers write and validators and clients
  check, so it is a technical erratum, not an editorial one; the errata stream took it out of
  the Part 10 editorial candidate.
- **Alternatives** (exact wording in `c11/enhancements-part10.md` section A on branch
  `maintenance/part10-5.0.1-candidate`, 62f2fa5):
  (A) item 5 "The `@contentType` attribute set to "application"", examples
  `contentType="application"`;
  (B) item 5 "The `@contentType` attribute, if present, set to "application"", `contentType`
  removed from the examples;
  (C) keep `meta` and ask MPEG to add it to the enumeration.
- **Recommendation.** A, as a technical erratum approved separately from the editorial Part 10
  candidate, with the informative note "Clients identify timed metadata Adaptation Sets by the
  `urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs`", and the MPEG question
  asked in any case (with M-1, Q9). `application` matches the `@mimeType` `application/mp4` of
  item 4 and is the only value that makes conforming content schema-valid now; B makes the
  attribute optional, so no client can rely on it for timed metadata, and C leaves every conforming MPD invalid
  until a new schema exists. This replaces the earlier recommendation of this package (leave the
  text to the next version), because the errata stream has now prepared the exact wording.
- **Consequences.** A or B: a separate technical erratum on the Part 10 maintenance branch (item 5,
  both examples, and the wrong opening quotation mark of `”meta”`), with schema validation of the examples;
  content made to 5.0.0 with `meta` has to be regenerated to conform, and clients that look for
  `meta` should also accept `application`. Part 11 `#specific-metadata-tracks` then cites the
  corrected value instead of its Issue. C: no Part 10 change now; the Part 11 Issue stays. Blocks
  errata (Part 10 technical erratum) only; the editorial Part 10 candidate (Q8) does not depend on it.

### Q4. The checks that need the licensed ISO text (T-19, and the V tasks behind T-10, T-11, T-18)

- **Issue.** Several answers depend on what ISO/IEC 23009-1 or ISO/IEC 14496-12 actually say. No
  stream could read them (the standards library refuses access with the project binding
  "none"). Only you, with the licensed text, can do these checks:
  - V-08: is `$Time$` with `$Number$` in one `@media`, and `@duration` with a SegmentTimeline,
    forbidden (clause cited by dashcheck as 5.3.9.4, by the Timing Model as 5.3.9.2)? Decides
    OQ-02 (P2-R211) and adds the ISO clause to OQ-03.
  - V-09: is the `@profiles` subset relation a "shall" (cited as 5.3.7)? Decides OQ-04 (P2-R215).
  - V-10: the `prft` flag semantics of ISO/IEC 14496-12 (cited by r8 as 8.16.5).
  - V-11: does "Table 4 of ISO/IEC 23009-1" give the ServiceDescription precedence?
  - V-01 extended (OQ-18): the five specific restatements P2-R111, R112, R189, R191, R197, and the
    clause numbers marked "number unchecked".
  - Also open: V-02 to V-07, V-12, V-13 (`OPEN-QUESTIONS.md` section 5).
- **Alternatives.** (a) You do V-08, V-09 and the five V-01 restatements before WG review, and the
  rest before publication. (b) You enable the standards library for the project so that a stream
  can do them under your supervision. (c) Send the candidate to WG review with the interim rules
  and ask the WG members with access to check.
- **Recommendation.** (a) for V-08 and V-09 (two short clauses that decide two requirements),
  then V-01 for the five restatements before publication. The outcomes are prepared: OQ-02 "shall
  not" (agreed) if the text forbids it, else "should not" (editor-resolved) with a Note; OQ-04
  "shall" (agreed) if confirmed, else "should" (editor-resolved).
- **Consequences.** P2-R211, P2-R215 change keyword or class; P12-2-MPD-85 and P12-2-MPD-89 become
  normative or stay experimental; the dashcheck `$Time$`+`$Number$` error is then either correct or
  a tool defect. Blocks publication (the OQ-18 gate), not WG review.

### Q5. Series name on the covers (P-03)

- **Issue.** The published PDFs say "DASH-IF Interoperability Points; Part N: …". The template and
  the home page say "DASH-IF Interoperability Guidelines, Version 5". One name should be used
  everywhere; the choice belongs to DASH-IF.
- **Alternatives.** (a) Keep "Interoperability Points" everywhere. (b) "Interoperability
  Guidelines, Version 5" for new versions, the published name on web editions of published
  versions. (c) Ask the WG and use (b) until it answers.
- **Recommendation.** (c): a web edition reproduces a published version, so it keeps its published
  name; the name of new versions is a WG decision.
- **Consequences.** `parts.yaml` `series`, the cover and running header of all 13 documents, the
  home page. P-08 (retire the old layout) waits for this. Blocks release.

### Q6. First release on `https://dashif.org/IOPv5/`: settings, approver and scope (P-11; architecture decisions 3 and 4)

- **Issue.** Before the first release, the repository settings that only an administrator can
  change must be set, because the organisation hides them from the API
  (`docs/publication/safety.md`, "Still to do"): environment `github-pages` restricted to `main`;
  "Allow administrators to bypass" off; a second reviewer; delete `mcp-bootstrap` and
  `workflow-bootstrap`. Also open: who approves a publication and who confirms the deployment, and
  which drafts may be public at `/draft/` (each needs its own approval). The release workflow has
  never run on GitHub.
- **Alternatives.** (a) Set the four settings, name the approver and the second reviewer, and
  release only the published parts as web editions first. (b) Release the drafts at the same time.
- **Recommendation.** (a). Drafts go to `/draft/` only after WG review (Q10).
- **Consequences.** GitHub settings (no file change); `publication/approvals.yaml` entries at
  release time; the release checklist. Blocks release.

### Q7. Timing Model deprecation notice and forwarding (P-05)

- **Issue.** Parts 2 and 4 now carry the Timing Model content (complete migration record,
  `timing-model-migration.md`). The deprecation has two stages, each with its own approval:
  (1) a notice at the top of the Timing Model page, after DASH-IF approves a release with Parts 2
  and 4; (2) later, a forwarding page that maps its 59 anchors to IOP v5 clauses
  (`publication/redirects/timing-model.yaml`).
- **Alternatives.** (a) Notice after the release of Parts 2 and 4, forwarding later by a separate
  decision. (b) Notice only, no forwarding. (c) Both together.
- **Recommendation.** (a). The notice is not issued without your approval, as instructed.
- **Consequences.** Nothing until the Parts 2 and 4 release; then one change of the Timing Model
  repository (notice), later the forwarding page. Blocks nothing in IOP v5.

### Q8. Approve the five errata candidates (R-01, R-02, ENH-P5-11)

- **Issue.** Five errata candidates contain only mechanical corrections (section 1.3), 105 change
  rows in all, each shown with previous and proposed wording, rationale and source in the
  consolidated errata review `c11/ERRATA-REVIEW.md` (branch `campaign11/errata-review`, 6ec71ed):
  Part 1 5.0.1-draft.1 (19), Part 5 5.0.1-draft.1 (18), Part 6 5.1.1-draft.1 (21), Part 7
  5.1.1-draft.2 (13), Part 10 5.0.1-draft.1 (34). The points that are yours:
  1. Approve each candidate as a whole, or first add the remaining language defects of Parts 1
     and 5 as a draft.2.
  2. Confirm two items kept in the candidates: E-P5-1 (Part 5 Table 5: `@availabilityTimeOffset`
     moved under BaseURL, because Period has no such attribute in the MPD schema and 5.7.3 of the
     same document places it on BaseURL; the "M" then applies to `BaseURL@availabilityTimeOffset`),
     and E-P7-d1.9 and E-P7-d1.10 (Part 7 6.3.1 and 6.3.2: the old "clause 5.5.2" linked to 5.4.2,
     HDR video source metadata, as issue #111 proposes, while the hdr-dmi row E-P7-d1.6 links the
     same old number to 5.4.3; 6.3.2 speaks of "SDR and HDR" parameters, which could also mean 5.4
     as a whole).
  3. ENH-P5-11, moved out of the Part 5 candidate as not purely editorial: in Part 5 5.7.2 Table 5
     the Use value of `Latency@target` is "0", and the description says "Target Latency is
     provided". "O" (optional) is the evident intent, but in the same column "0" means "shall be
     absent" for elements, so the correction chooses between absent, optional and mandatory.
  4. Part 6 defect 14: the change history of the published 5.1.0 PDF says 2025-12-08, while
     `publication/parts.yaml` says 2025-12-09 (the PDF file was made on 2025-12-09). Which is the
     publication date?
- **Alternatives.** For 1: approve now; approve with a draft.2 of Parts 1 and 5; hold. For 2:
  confirm, or name another target (for E-P7-d1.10: 5.4). For 3: "O" as a technical erratum of
  Part 5; "O" in the next version of Part 5; "M". For 4: 2025-12-08 or 2025-12-09.
- **Recommendation.** 1: approve the five candidates as they are, and put the remaining language
  defects into the next versions. 2: confirm both (E-P5-1 follows the document's own 5.7.3;
  5.4.2 is the subject of both sentences). 3: "O" in the next version of Part 5, not as an erratum
  now: it chooses the strength of a requirement, which the errata candidates exclude (an
  erratum that changes "0" now would be a technical erratum like Q3). 4: 2025-12-08, the document's own statement; correct
  `publication/parts.yaml`.
- **Consequences.** After approval the errata stream sets the status and each erratum is
  released by the release procedure (Q6), one part at a time. E-P1-5 (Part 1) needs no text
  change; the errata stream aligns the wording of `enhancements-part01.md` with OPEN-QUESTIONS
  section 6. The Part 10 technical erratum (Q3) is a separate decision. Blocks errata.

### Q9. External filings and coordination: one approval (F-01 to F-05, R-03, T-17 item 2)

Nothing has been filed. Each item below needs your approval; the drafts exist.

| Item | What | Recommended |
|---|---|---|
| F-01 | MPEG clarification package (`c10/mpeg-clarification-package.md`): M-1 `prft` and edit lists (high), M-2 `prft` flags `application` (low), M-3 `$Time$`+`$Number$` (only if V-08 is unclear), M-4 update to static (low); plus the Part 11 questions `@contentType="meta"` (Q3) and the `#t=` reference point with `Period@start` | Send M-1 with the two Part 11 questions now; M-2 and M-4 at low priority; hold M-3 for V-08 |
| F-02, F-03 | Tool defects C10-CS-1, C10-DC-1, C10-DC-2, T-21 and the earlier unfiled drafts (T-03, T-05, T-08, T-12, T-13, T-15 to T-17, T-19, T-20, CS-D23); coverage requests C10-GAP-1 to -8 | Only within DASH-IF-Conformance #794 and dashcheck #26, after a reply there; FFmpeg and GPAC reports separately |
| F-04 | E-L2V-1 (live2vod Period formula) to DASH-IF-IOP; E-TM-1 (Timing Model `mdhd`, 2^53 − 1, and the bound of T-31) to Guidelines-TimingModel | File both; patches are ready |
| F-05, T-17 | DASH-IF registry entry for the low-latency, `dash-if-ondemand` and `dash-if-mixed` identifiers | Submit after you accept 2.15 |
| R-03 | Part 7 E-P7-2 ("subclause 5.1" without a document) and the other issue #111 cases | Ask the Part 7 author |

- **Recommendation.** Approve the column "Recommended" as a whole, or strike items.
- **Consequences.** None in the repository; status lines in `OPEN-QUESTIONS.md` sections 6 and 7
  after filing. Blocks nothing.

### Q10. Sending the candidate to WG review (R-06; with P-09 and R-04)

- **Issue.** The consolidated candidate is on draft PR #131 (superseding #125, #127 to #129).
  WG review needs: the decision on category 2 (section 2), the removal of the "Open Issues and
  Work Items" clauses of Parts 2, 3 and 11 and their Issues Index (P-09), and the revision bump of
  each part (R-04). It does not need Q1 to Q9 except Q4 if you want V-08 and V-09 done first.
- **Alternatives.** (a) Accept category 2, merge `campaign11/recommendations`, remove the clauses,
  bump the revisions, then mark PR #131 ready and request review. (b) Wait for Q4.
- **Recommendation.** (a); the open interim rules (OQ-01, OQ-02, OQ-04, OQ-08 item 3, OQ-10
  residual) are marked as such and can be reviewed as they are.
- **Consequences.** One more commit on the integration branch (clauses removed; revisions: Parts
  2, 3, 4, 11 to their review versions, Part 12 and Part 13 rows); PR #131 marked ready and
  closing #125, #127 to #129; nothing merged into `main`, nothing deployed. Blocks WG review.

## 4. Mapping of the 55 decisions

"Cat." is the category; "Where" is the item of section 1 or 2, or the question of section 3.

| Old ID | Cat. | Where | Old ID | Cat. | Where |
|---|---|---|---|---|---|
| T-01 | 2 | 2.1 | P-01 | 2 | 2.28 (decided 2026-12-25) |
| T-02 | 2 | 2.2 | P-02 | 2 | 2.29 (versioning decided 2026-12-25) |
| T-03 | 3 | Q3 | P-03 | 3 | Q5 |
| T-04 | 2 | 2.3 | P-04 | 2 | 2.30 |
| T-05 | 2 | 2.4 | P-05 | 3 | Q7 |
| T-06 | 2 | 2.5 | P-06 | 2 | 2.37 |
| T-07 | 2 | 2.6 | P-07 | 2 | 2.38 |
| T-08 | 2 | 2.7 | P-08 | 2 | 2.31 |
| T-09 | 3 | Q1 | P-09 | 2 | 2.32 (step of Q10) |
| T-10 | 2 | 2.8 | P-10 | 2 | 2.33 |
| T-11 | 2 + 3 | 2.9 (items 1, 2); Q2 (item 3); Q4 (V-11) | P-11 | 3 | Q6 |
| T-12 | 2 | 2.10 | F-01 | 3 | Q9 |
| T-13 | 2 | 2.11 | F-02 | 3 | Q9 |
| T-14 | 2 | 2.12 | F-03 | 3 | Q9 |
| T-15 | 2 | 2.13 | F-04 | 3 | Q9 |
| T-16 | 2 | 2.14 | F-05 | 3 | Q9 |
| T-17 | 2 + 3 | 2.15 (items 1, 4); Q9 (registry submission) | F-06 | 2 | 2.34 |
| T-18 | 2 | 2.16 (policy); Q4 (the check) | R-01 | 1 + 3 | 1.3 (corrections); Q8 (approval, E-P5-1, E-P7-d1.9/10, ENH-P5-11) |
| T-19 | 3 | Q4 | R-02 | 1 + 3 | 1.4 (draft files); Q8 (date) |
| T-20 | 2 | 2.17 | R-03 | 3 | Q9 |
| T-21 | 2 | 2.18 | R-04 | 2 | 2.35 (bump in Q10) |
| T-22 | 2 | 2.19 | R-05 | 2 | 2.36 |
| T-23 | 2 | 2.20 | R-06 | 3 | Q10 |
| T-24 | 2 | 2.21 | R-07 | 1 | 1.2 |
| T-25 | 2 | 2.22 | | | |
| T-26 | 2 | 2.23 | | | |
| T-27 | 2 | 2.24 | | | |
| T-28 | 1 | 1.1 | | | |
| T-29 | 2 | 2.25 | | | |
| T-30 | 2 | 2.26 | | | |
| T-31 | 2 | 2.27 (filed with E-TM-1, Q9) | | | |

By primary category: category 1: T-28, R-07, R-01, R-02 (4; R-01 and R-02 also feed Q8);
category 2: 38 (T-01, 02, 04 to 08, 10 to 18, 20 to 27, 29 to 31; P-01, 02, 04, 06, 07, 08, 09, 10;
F-06; R-04, R-05; T-11 and T-17 also feed Q2 and Q9); category 3: 13 (T-03, T-09, T-19, P-03,
P-05, P-11, F-01 to F-05, R-03, R-06) in 10 questions. 4 + 38 + 13 = 55. P-06 and P-07 were
question Q6 until the publication stream implemented the published wording as the default (items
2.37, 2.38); the later questions are renumbered.
