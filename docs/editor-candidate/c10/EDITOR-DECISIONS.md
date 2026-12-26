# Campaign 10: decisions for the editor

One list of every decision that the campaign 10 reports leave to the editor, without
duplicates. Each entry gives the question in plain language, the recommended default, and the
file with the details. Paths are relative to `docs/editor-candidate/` unless they start with
`docs/`, `specs/` or `publication/`; errata files are on the named maintenance branches.

"Blocks" says what the decision holds up:

- **release**: the first release of a draft on the permanent publication site;
- **WG review**: sending the editor's candidate to Working Group review;
- **errata**: publishing an errata version of a published part;
- **no**: nothing is held up; the interim rule stays in force.

Decisions already taken (`EDITOR-DIRECTIONS.md`, `OPEN-QUESTIONS.md` section 4,
`DECISION-REGISTER.md` in the owner's assets) are not repeated here.

**Count: 55 decisions** (technical 31, publication and legal 11, external filing and
coordination 6, process 7). 14 of them block a release (7), WG review (4) or an errata
version (3): T-01, T-03, T-18, P-01 to P-04, P-06, P-07, P-09, P-11, R-01, R-02, R-06.

## 1. Technical (specification text)

### Part 11 (revision 0.2)

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| T-01 | Confirm the seven editor-resolved Part 11 requirements: descriptor on each Representation (P11-R019), no Initialization Segment (P11-R023), tile timing by Part 2 simple addressing (P11-R026), CMCD by reference (P11-R030), Content Steering by reference (P11-R031, P11-R032), URL parameters by reference, "should" (P11-R033) | Confirm all seven; they follow direction A and instruction B and match the tools | WG review | `part11-resolution-log.md` D-P11-04, -05, -09 to -11 |
| T-02 | MPD Patch: profile it with the provisions of the DASH-IF draft, or only point to ISO/IEC 23009-1 | Point to ISO/IEC 23009-1 only in this edition; keep P11-R029 (complete MPD also offered) open until interoperability evidence exists | no | `part11-resolution-log.md` D-P11-08; OQ-15 |
| T-03 | Part 10 requires `@contentType="meta"`, which the MPD schemas do not allow. Which value should timed metadata Adaptation Sets use? | Pass to the Part 10 editor (for example `application`, or no `@contentType`); ask MPEG together with M-1 | errata (Part 10) | OQ-17; `OPEN-QUESTIONS.md` E-P10-1 |
| T-04 | Do the Part 2 `@codecs` and `@timescale` rules apply to thumbnail (image) Adaptation Sets? | Exempt them from both (IOP v4.3 lets `@timescale` be absent; dashcheck exempts images from `@codecs`), by a sentence in P2 `#cmaf-exceptions` item 4; then extend the validator exemption | no | OQ-21 |
| T-05 | Part 12 class of the 2026-schema checks (CMCD, Content Steering, P12-11-CLI-03, -MPD-14, -CLI-04): editor-resolved by the class rule, or experimental while D-P2-12 is open | Keep the class rule (editor-resolved) as applied; no local validator check exists for them | no | `c10/part11-to-part12-handoff.md` checks 23 to 26 |
| T-06 | Part 11 plausibility checks (image without descriptor, grid not divisible, JPEG size, unspecified scheme): give them experimental Part 12 statements, or keep them as validator information without a statement | Keep without a statement, as for the plausibility codes of Parts 2 to 4 (applied) | no | `c10/part11-to-part12-handoff.md` checks 12 to 16; `docs/reconciliation/part12/code-links.csv` |

### Open technical questions OQ-01 to OQ-14 and OQ-18 (recommendations with exact wording)

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| T-07 | OQ-03: `SegmentTemplate@duration` with a SegmentTimeline | Raise P2-R212 to "shall not", class agreed (DASH-IF Timing Model) | no | `c10/questions/OQ-03.md` |
| T-08 | OQ-05: must each Adaptation Set of mixed on-demand content list `dash-if-mixed`? | Yes, in the same `@profiles` as the structure identifier (P3-R028), option A; update the Part 3 examples | no | `c10/questions/OQ-05.md` |
| T-09 | OQ-06: does `dash-if-ondemand` still imply the IOP v4.3 3.2.4 presence rules? | Yes, unless Parts 7 to 9 say otherwise | no | `c10/questions/OQ-06.md` |
| T-10 | OQ-07: `prft` flags | Use r8 (0 encoder, 24 captured); flags 1 no longer counts as encoder; keep a narrowed Issue on `application` | no | `c10/questions/OQ-07.md` |
| T-11 | OQ-08: MPD- or Period-level ServiceDescription | Cite DVB-DASH 10.20.3 after V-11; at most one unscoped description per level; no MPD-level `Latency@referenceId` in multi-Period MPDs | no | `c10/questions/OQ-08.md` |
| T-12 | OQ-09: suggested presentation delay or target latency | Follow `Latency@target` in low-latency mode at the live edge, otherwise the suggested presentation delay | no | `c10/questions/OQ-09.md` |
| T-13 | OQ-10: MPD update rules when a live MPD becomes static at the same URL | Keep P4-R240, add IOP v4.3 4.6.4 as source, narrow the Issue to the ISO update constraints | no | `c10/questions/OQ-10.md` |
| T-14 | OQ-11: availability time offset longer than a Segment | Add a client "should not" that limits the offset to the Segment's own duration | no | `c10/questions/OQ-11.md` |
| T-15 | OQ-12: first Period of a dynamic MPD without `@start` | Add "the first Period shall have `Period@start`" (agreed, IOP v4.3 Tables 8 and 13) | no | `c10/questions/OQ-12.md` |
| T-16 | OQ-13: low-latency client at a Period boundary | Continue latency control across the boundary; services keep the ServiceDescription parameters across seamless boundaries | no | `c10/questions/OQ-13.md` |
| T-17 | OQ-14: low-latency identifier | Keep `http://www.dashif.org/guidelines/low-latency-live-v5` exactly; prepare a registry entry (see F-05) | no | `c10/questions/OQ-14.md` |
| T-18 | OQ-18: may restatements of ISO/IEC 23009-1 be "agreed" without checking the ISO text? | Keep "agreed"; make a check against the cited edition a publication gate for P2-R111, R112, R189, R191, R197 | WG review | `c10/questions/OQ-18.md` |
| T-19 | OQ-02 and OQ-04 (`$Time$` with `$Number$`; `@profiles` subset): decide after the verification tasks V-08 and V-09 | "shall not" / "shall" (agreed) if the ISO text says so, otherwise editor-resolved "should not" / "should" | no | `c10/questions/OQ-02.md`, `OQ-04.md` |
| T-20 | Part 12 follow-ups of these answers (P12-2-MPD-86 to normative, new checks of OQ-05, 08, 12, 13, flags-1 mapping) | Apply in Part 12 after T-07 to T-19 | no | `c10/questions-report.md`, Handoffs |

### Feature coverage (Part 13 revision 0.4)

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| T-21 | Mark eight features "not supported in IOP v5": `mpd-metrics`, `period-subset`, `switching-signalling`, `media-stream-structure`, `content-popularity-rate`, `index-range-exact`, `mpd-chaining`, `nonlinear-playback` | Accept; each has a one-line rationale | no | `c10/feature-coverage-report.md` section 2 |
| T-22 | `group` assigned to ISO/IEC 23009-1 (external, used with its ISO meaning) | Accept | no | same, section 7 |
| T-23 | Status rule: a "should" counts as "constrained", a pure delegation as "supported" (changed 21 statuses) | Accept | no | same, section 7 |
| T-24 | Merge the records `varsub` and `request-params` (same authority) | Keep both, so the identifiers stay stable | no | same, section 7 |
| T-25 | Part 2 coverage gaps: switching-set alignment stated once, general xlink rules, bitstream switching (IOP v4.3 3.2.10), `ExtendedBandwidth` | Next Part 2 revision; no text now | no | OQ-22 |
| T-26 | Part 5 ad content identifier: "may be annotated" against "should contain"; Part 6 MPD/Period-level ContentProtection placement | Next editions of Parts 5 and 6 | no | OQ-22 (related items) |

### Errata and published parts

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| T-27 | Part 7: should "should conform to CMAF media profiles" become "shall", and should Part 7 list the CMAF video media profiles itself? | Next version of Part 7 (ENH-P7-1), not an erratum | no | `enhancements-part07.md` (branch `maintenance/part07-5.1.1-candidate`) |
| T-28 | Part 4 `#live-to-vod-offering`: add "the `Period@start` of each Period after the first is its *PeriodStart* in the live MPD minus τ0" | Add it (it follows from the corrected formula), as an editor-resolved clarification | no | `errata-report.md` handoff 2 (branch `maintenance/part01-5.0.1-candidate`) |
| T-29 | Part 1 5.4.11 description of Part 11: replace "query and token mechanisms" by the revision 0.2 scope (ENH-P1-3) | Not an erratum (Part 11 now covers them, E-P1-5 closed); update in the next Part 1 version | no | `enhancements-part01.md`; `OPEN-QUESTIONS.md` E-P1-5 |
| T-30 | Part 1 Annex A: restore or delete the missing Table A.2 (D3); add the low-latency and ad content identifiers (E-P1-2, E-P1-3) | Next Part 1 version, with the registry entry (F-05) | no | `errata-report.md` Part 1 |
| T-31 | Timing Model E-TM-1: the "exceeding 2^53" bound of the SHALL sentence | Leave to the Timing Model editor; Part 2 already uses 2^53 − 1 | no | `errata-report.md` section 3 |

## 2. Publication and legal

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| P-01 | Base address of the permanent site: `https://dashif.org/IOPv5/`? | Yes (the `site` value in `parts.yaml`) | release | `docs/publication/architecture.md` decision 1 |
| P-02 | Version of a draft: `5.0.0-draft.N`, N continuing the present counter? | Yes | release | architecture decision 2 |
| P-03 | Series name: published "DASH-IF Interoperability Points" or the template's "DASH-IF Interoperability Guidelines, Version 5" | Keep the published name for web editions of published parts; decide the name of new versions with the WG | release | architecture decision 5; `c10/publication-review.md` PR-05 |
| P-04 | Titles of Parts 5 and 6 (published "Ad Insertion in DASH", "Content Protection"; catalogue titles differ) | A web edition carries the title of the version it reproduces; the new title comes with the next version | release | decision 6; PR-06, PR-23 |
| P-05 | Timing Model forwarding: should stage 2 (forwarding page) follow the deprecation notice, and when? | Yes, after the notice and a separate approval | no | decision 7 |
| P-06 | DASH-IF legal: is the harmonised IPR address `https://www.dashif.org/` acceptable in the legal notice? | Ask DASH-IF; keep the harmonised address meanwhile | release | PR-15 |
| P-07 | DASH-IF legal: reproduce the published cover elements ("TECHNICAL SPECIFICATION", postal address, "Important notice" download line) in web editions and new versions? | Ask DASH-IF; no text is invented meanwhile | release | PR-14 |
| P-08 | Retire the old layout (`dist` in CI) once the template is approved; remove the inconsistent `!Document Status` lines then | Yes, after P-01 to P-04 | no | PR-16, PR-17 |
| P-09 | Remove the numbered "Open Issues and Work Items" clauses of Parts 2, 3 and 11 (and the Issues Index) before WG review | Remove them when the candidate goes to WG review; a comment in each clause records this | WG review | PR-10 |
| P-10 | Status of Part 13: informative companion, or a numbered part? | Informative companion (as in `parts.yaml`); Scope, References and Terms clauses were added on that basis | no | PR-11 |
| P-11 | Repository protection still open: branch rule, administrator bypass of the publishing environment, second reviewer | Set them before the first release | release | `docs/publication/safety.md`, "Still to do" |

## 3. External filing and coordination (nothing has been filed)

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| F-01 | Circulate the MPEG clarification package: M-1 (`prft` and edit lists, high), M-2 (`prft` flags `application`, low), M-3 (`$Time$` and `$Number$`, only if V-08 is unclear), M-4 (update to static, low); add the `@contentType="meta"` and MPD anchor (`#t=` with `Period@start`) questions of Part 11 | Send M-1 now with the two Part 11 questions; hold M-3; M-2 and M-4 at low priority | no | `c10/mpeg-clarification-package.md`; `c10/part11-report.md` |
| F-02 | File the campaign 10 tool defects C10-CS-1, C10-DC-1, C10-DC-2 and T-21, and the coverage requests C10-GAP-1 to -8 | Only within the coordination of DASH-IF-Conformance #794 and dashcheck #26, after a reply there | no | `c10/validator-defects-draft.md`; `OPEN-QUESTIONS.md` T-21 to T-24 |
| F-03 | File the earlier unfiled drafts (CS-D23 and the "not filed" entries T-03, T-05, T-08, T-12, T-13, T-15 to T-17, T-19, T-20) | As F-02; FFmpeg and GPAC reports separately | no | `OPEN-QUESTIONS.md` section 7 |
| F-04 | File E-L2V-1 (DASH-IF-IOP live2vod formula) and E-TM-1 (Timing Model) upstream | File both; patches are ready in the owner's assets | no | `errata-report.md` sections 2 and 3 |
| F-05 | Submit a DASH-IF registry entry for the low-latency, `dash-if-ondemand` and `dash-if-mixed` identifiers | Prepare it; submit after T-17 | no | `c10/questions-report.md` |
| F-06 | dashcheck #27 updates its dependencies after 3904445; rerun the campaign with the new revision? | Rerun in the next campaign, not now | no | `c10/part12-media-report.md`, Issue monitoring |

## 4. Process

| # | Decision | Recommended default | Blocks | Details |
|---|---|---|---|---|
| R-01 | Approve the four errata candidates (Part 1 5.0.1-draft.1, Part 5 5.0.1-draft.1, Part 6 5.1.1-draft.1, Part 7 5.1.1-draft.2); include the remaining language defects of Parts 1 and 5 in a draft.2? | Approve the mechanical candidates as they are; language defects in the next version | errata | `errata-report.md` (branch `maintenance/part01-5.0.1-candidate`) |
| R-02 | Part 6 defect 14 (date) and the four unused Part 6 draft files under `specs/` | Date: editor; move the draft files out of `specs/` | errata (Part 6) | `errata-report.md` Part 6 |
| R-03 | Part 7 E-P7-2 ("subclause 5.1" without a document) and the other issue #111 cases | Ask the Part 7 author | no | `enhancements-part07.md` ENH-P7-2, ENH-P7-3 |
| R-04 | Revision numbers: Part 4 changes of this campaign recorded as 0.7.1 (editorial), Part 12 and Part 13 in their 0.10 and 0.4 rows; bump any of them? | Keep as recorded; bump when the candidate goes to WG review | no | change history of Parts 4, 12, 13 |
| R-05 | Re-import the campaign 9 snapshot, whose module lists the old importer truncated | Do not re-import (snapshots are imported, never edited); campaign 10 is correct | no | `c10/part12-media-report.md`, Open items 2 |
| R-06 | Push the consolidated candidate, open the consolidated draft PR superseding #125, #127 to #129, and request review | As in the campaign plan; no merge or deploy | WG review | coordinator |
| R-07 | The release rehearsal reports an unreleased draft on the home page when two documents share a status string (Part 3 and Part 13 are both "Working Draft 0.4"); make the check compare the document, not the string | Fix the check in `release_dry_run.py` (publication stream) | no | `c10/consolidation-report.md` |
