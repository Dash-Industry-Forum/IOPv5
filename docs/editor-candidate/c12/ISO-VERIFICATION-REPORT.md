# ISO verification report (Campaign 12, editor decision Q4; deliverable 3)

Status: 2026-12-25, coordination stream, branch `campaign12/coordination` from ca01af5. Updated 2026-12-26: access granted, nothing verified (section 11).
This report contains no ISO text. ISO documents are cited by number, edition and year only.
Clause numbers appear only where an earlier campaign recorded them **from a secondary source**,
and they are marked "to be verified". Nothing in this report is marked verified, because no ISO
text was read.

## 1. Summary

| Class | Count | Items |
|---|---|---|
| Verified against the licensed ISO text | **0** | none |
| Unavailable: the standards library is not granted to this project | 9 Q4 items; V-01 to V-04, V-08 to V-13 (ISO parts); V-14, V-20 to V-24 | sections 3 to 5 |
| Not an ISO-library item (public or project source) | V-05, V-06, V-07, and the CTA-5004 and DVB parts of V-13 | section 4 |
| Unresolved inconsistencies in the dated references | 6 findings | section 6 |
| Findings reusable from other projects (library provenance stated) | **0** | section 7 |

The verification is blocked by one owner action: grant the IOPv5 checkouts a library-only
entry in the standards-gateway policy (section 8). After that, the items in sections 3 and 4
are a reading task of about 20 clauses in three documents. Each result can then be applied as
one small change, because the outcomes are prepared (see `c11/EDITOR-DECISIONS-FINAL.md`, Q4).

## 2. Access check, recorded

Two calls were made, once each, on 2026-12-25 from the coordination worktree:

| Call | Result |
|---|---|
| `gateway_status` | project binding `null`, root `null`, sources `[]`, level `none`, search `false`; token present; upstream `ok` (v1) |
| `standards_library_lookup` with standard `ISO/IEC 23009-1` | **refused**: `access denied: project None is not authorized for source 'library'` |

As the brief requires, no workaround was attempted: the library folder was not read, no session
was run from another project's folder, and the gateway policy was not changed.

## 3. The nine Q4 items

"Edition needed" is the edition that the IOP v5 text cites. Where a part already plans to move
to a later edition (D-P2-12), the later edition is also listed. The edition data come from the
public catalogue listings named in section 6.1, not from the standard itself.

| Q4 | Claim to verify | Standard and edition needed | V-number | Status | Interim treatment in the text | Impact if verified either way |
|---|---|---|---|---|---|---|
| 1 | Whether `$Time$` and `$Number$` may both appear in one `SegmentTemplate@media` | ISO/IEC 23009-1:2022 (5th edition), URL-template identifier clause (cited by dashcheck as 5.3.9.4; to be verified); also 23009-1:2026 (6th edition) for D-P2-12 | V-08 | unavailable: library not granted to this project | P2-R211 "should not", open/editor-resolved; Part 12 P12-2-MPD-85 not an error; MPEG question M-3 held | **Forbidden:** "shall not" with `[[!MPEGDASH]]`, status agreed, dashcheck error confirmed, M-3 dropped. **Silent:** keep "should not" with the prepared Note; the dashcheck error becomes a tool-defect draft; M-3 dropped. **Unclear:** send M-3 |
| 2 | Whether `SegmentTemplate@duration` may coexist with a SegmentTimeline | ISO/IEC 23009-1:2022, segment-information clause (cited by the Timing Model as 5.3.9.2; to be verified) | V-08 | unavailable: library not granted to this project | Recommendation 2.6: avoid the combination; P2-R212 keeps its basis `[DASHIF-TIMING]`; the Part 12 check stays a warning (B1-2 rule 3) | **Forbidden:** add the ISO citation; the check may become an error. **Silent:** state "This is an additional IOP constraint" (2.6); the check stays a warning or, if the editor so decides, the restriction is kept as a deliberate IOP rule |
| 3 | Profile inheritance and the subset requirement between MPD, Adaptation Set and Representation `@profiles` | ISO/IEC 23009-1:2022, semantics of the common attribute `@profiles` (cited by dashcheck as 5.3.7; to be verified) | V-09 (and V-01, `@profiles` subset clause) | unavailable: library not granted to this project | P2-R215 "should", editor-resolved on IOP v4.3 2.4.2; Part 3 `#mixed-on-demand` keeps its "not checked" remark; Q1, 2.7 and FR-04 are worded so that they do not depend on the outcome | **"shall" in ISO:** P2-R215 becomes "shall" with `[[!MPEGDASH]]`, agreed; P12-2-MPD-89 normative. **Not a "shall":** stays "should"; the dashcheck error is too strict (tool-defect draft). Either way the mixed-profile signalling (2.7) and the thumbnail exception (FR-04) need a re-read |
| 4 | Semantics of the `prft` `flags` values | ISO/IEC 14496-12:2022 (7th edition), ProducerReferenceTimeBox (cited by r8 as 8.16.5; to be verified); the 8th edition (2026) exists and should be checked for changes | V-10 | unavailable: library not granted to this project | Recommendation 2.8: `encoder` 0, `captured` 24, `application` unresolved; no other value is called invalid; P4-R258 checks only the two agreed values | **Defined as assumed:** the mapping becomes normative with the clause. **Other values defined** (for example 16 or 1): add them or state them as out of scope; M-2 dropped if `application` is answered |
| 5 | Relation between the `prft` media time and edit lists | ISO/IEC 14496-12:2022, ProducerReferenceTimeBox and edit-list semantics; ISO/IEC 23009-1:2022, ProducerReferenceTime (recorded as 5.12 from a working extraction; to be verified) | V-20 (new, allocated by the live stream) | unavailable: library not granted to this project | Part 2 and Part 4 recommend no presentation-shifting edit list with producer reference times; checks report both readings and do not fail on a difference of the edit shift | **Answered:** fix one reading and make the cross-check normative; drop MPEG question M-1. **Not answered:** send M-1 (high priority) |
| 6 | Scope and precedence of MPD-level and Period-level ServiceDescription | ISO/IEC 23009-1:2022, ServiceDescription semantics and the table that DVB-DASH TS 103 285 V1.4.1 10.20.3 cites as "Table 4" (to be verified) | V-11 (with V-24 for the `Latency@referenceId` and ProducerReferenceTime selection, Q2) | unavailable: library not granted to this project | Recommendation 2.9: at most one description without Scope and one per distinct Scope at each level; MPD level applies to the presentation, Period level to that Period (DVB-DASH); no precedence rule stated, a service needing defined behaviour uses the MPD level only, `P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS` stays a warning (live stream Note V-11); Q2: MPD-level `Latency@referenceId` omitted in multi-Period presentations unless the mapping applies throughout | **Precedence given:** cite it and align 2.9 and Q2. **Silent:** keep the IOP recommendation as editor-resolved. Implementation evidence only: a dashcheck PR of 2026-12-25 reads Period-level descriptions as replacing MPD-level ones with the same scope (section 9) |
| 7 | The five ISO restatements of Part 2: P2-R111 (`MPD@type` static), P2-R112 (presentation duration determinable), P2-R189 (no `$Time$`/`$Number$` in `@initialization`), P2-R191 (no Segment longer than `@maxSegmentDuration`), P2-R197 (`@availabilityStartTime` in a static MPD) | ISO/IEC 23009-1:2022, clauses to be verified | V-01 (extended by 2.16) | unavailable: library not granted to this project | Status "agreed" stays (2.16); the check against the cited edition is a publication gate, not a WG review gate | **Confirmed:** record the clause as check basis. **Not confirmed:** reword as an IOP rule or delete the citation; a "shall" without an ISO basis needs an editor decision |
| 8 | V-01 to V-13 and all clause numbers marked "number unchecked" | see section 4 | V-01 to V-13 | see section 4 | see section 4 | see section 4 |
| 9 | Dated DASH, CMAF and ISO BMFF references across the family | public catalogue listings (no library access needed for the edition data) | V-04 | **partly done from public listings**; the content check is unavailable | see section 6 | Inconsistencies in section 6 are editorial for development parts and errata candidates for published parts |

## 4. Verification tasks V-01 to V-13

| V | Claim | Standard and edition needed | Status | Interim treatment | Impact if verified either way |
|---|---|---|---|---|---|
| V-01 | Clause numbers marked "number unchecked": the Extended ISO BMFF On Demand profile (recalled as 8.9) and its identifier (recalled as `isoff-ext-on-demand:2014`), the Indexed Self-Initializing Media Segment (recalled as 6.3.5.2), the `@profiles` subset clause, the edition that introduced `@availabilityTimeOffset`; plus the five restatements of Q4 item 7 | ISO/IEC 23009-1:2022 (5th edition); 23009-1:2026 (6th edition) for the D-P2-12 move | unavailable: library not granted to this project | Numbers marked "number unchecked" or "clause to be verified"; publication gate per 2.16 | Correct numbers in place; if the identifier spelling differs, Part 3 changes the identifier text (no IOP semantics change) |
| V-02 | Edition of each later-edition addressing feature of P2-R185 (list taken from the pinned 2022 and 2026 schemas) | ISO/IEC 23009-1:2022 and :2026 text (the schemas are not a substitute, Q4) | unavailable: library not granted to this project | P2-R185 Note lists the features from the schemas | Feature list confirmed or corrected; P2-R185 scope unchanged |
| V-03 | The `@value` codes of `urn:mpeg:dash:event:2012` in the current edition | ISO/IEC 23009-1:2022 (and :2026) | unavailable: library not granted to this project | Part 4 P4-R088 treats values other than 1 as other events; `P4_LL_MPD_VALIDITY_EVENT_VALUE` is INFO | List the codes; possibly a Part 4 Note |
| V-04 | ISO/IEC 23000-19:2024 is the "Edition 3" the Conformance Software cites; year of the 6th edition of 23009-1; DASHSchema tags `5th-Ed` and `6th_Edition` | public catalogue listings | **partly answered from public listings, not from the standard**: 23000-19:2024 is listed as edition 3 (2024-02); 23009-1:2026 is listed as edition 6 (2026-07, day unverified). The tag mapping is a schema fact and stays as recorded in `docs/reconciliation/part12/editions.csv` | Part 12 `#edition-model` unchanged | Confirms the Part 12 edition model; no text change |
| V-05 | DVB-DASH edition (biblio 2024; r8 cites February 2020) and the DVB clause numbers used by Part 4, including 10.20.4 | ETSI TS 103 285 (public ETSI text, not in the ISO library) | not an ISO-library item; not done in this stream | Part 4 cites as recorded | Clause numbers corrected; no normative change expected |
| V-06 | Did IOP v4.3 3.10.3.4.2 make every `sidx` field value mandatory, as P3-R031 does? | DASH-IF IOP v4.3 (public) | not an ISO-library item. **Observation for the editor (not a resolution):** the public v4.3 text introduces the field list with "the following applies" and uses "is set to" for `reference_type`, `starts_with_SAP`, `SAP_type` and `SAP_delta_time`, while `earliest_presentation_time` is "typically 0" and "may be larger" (local copy, `_assets` public sources, v4.3 text lines 5028 to 5091). P3-R031 states "shall" only for the four fixed values, which matches this reading | P3-R031 unchanged | The editor confirms or narrows P3-R031; no ISO dependency |
| V-07 | Campaign 8 evidence rows that disagree (P12-4-MPD-04, -09, -32, -35; P12-2-MPD-43, -54) | project data, not ISO | not an ISO-library item; owner of the campaign data | as recorded | none on the ISO question |
| V-08 | `$Time$` with `$Number$` in one `@media`; `@duration` with a SegmentTimeline | ISO/IEC 23009-1:2022 | unavailable: library not granted to this project | Q4 items 1 and 2 | Q4 items 1 and 2 |
| V-09 | The `@profiles` subset relation is a "shall" | ISO/IEC 23009-1:2022 | unavailable: library not granted to this project | Q4 item 3 | Q4 item 3 |
| V-10 | `prft` `flags` values and their meaning | ISO/IEC 14496-12:2022 (7th edition); check the 8th edition (2026) for changes | unavailable: library not granted to this project | Q4 item 4 | Q4 item 4 |
| V-11 | Whether "Table 4 of ISO/IEC 23009-1" gives the precedence of MPD- and Period-level ServiceDescription | ISO/IEC 23009-1:2022; DVB-DASH TS 103 285 V1.4.1 for the citation itself (public) | unavailable: library not granted to this project | Q4 item 6 | Q4 item 6 |
| V-12 | Element-level `@timeShiftBufferDepth` smaller than `MPD@timeShiftBufferDepth` (dashcheck MPD-SEGBASE-TSBD cites 5.3.9.2; to be verified) | ISO/IEC 23009-1:2026 (6th edition), as the task states, and :2022 for the baseline | unavailable: library not granted to this project | Part 4 example `time-shift-buffer-same.mpd` kept positive; dashcheck finding held as a draft | **Constraint stated:** the example is a vector defect and is changed. **Not stated:** the dashcheck finding becomes a tool-defect draft for dashcheck#26 |
| V-13 | CTA-5004 edition (V-P11-1); ISO clause or annex numbers of the MPD anchors, flexible insertion of URL parameters, MPD Patch, `AdaptationSet@group` (V-P11-2); `PatchLocation@ttl` semantics (V-P11-3); DVB-DASH clause on MPD size limits | ISO/IEC 23009-1:2022 / :2026 for V-P11-2 and V-P11-3; CTA-5004 and ETSI TS 103 285 are public | ISO parts unavailable: library not granted to this project; CTA and DVB parts not done in this stream | Part 11 "clause to be verified"; MPD Patch by reference (B1) | Clause numbers filled in; `PatchLocation@ttl` may change one Part 11 sentence |

### 4.1 V-numbers from V-14 upward

The C12 convention lets streams allocate new V-numbers. The following were found read-only on
the other Campaign 12 stream branches at the time of writing. They are not yet merged and the
coordinator should confirm them when merging, so that no number is used twice.

| V | Stream (branch) | Claim | Standard |
|---|---|---|---|
| V-14 | profiles | Reference point of `#t=` for a dynamic MPD with `Period@start`, and a time in a gap between Periods | ISO/IEC 23009-1:2022, MPD anchors annex (number to be verified) |
| V-20 | live | `prft` `media_time` before or after the edit list | ISO/IEC 14496-12:2022; ISO/IEC 23009-1:2022 |
| V-21 | live | Whether the MPD update constraints permit adding an InbandEventStream to an existing Period (FR-02) | ISO/IEC 23009-1:2022 |
| V-22 | live | Whether the update that makes the MPD static is subject to the MPD update constraints | ISO/IEC 23009-1:2022 |
| V-23 | live | Whether ISO requires `Period@start` on the first Period of a dynamic MPD (2.13) | ISO/IEC 23009-1:2022 |
| V-24 | live | Selection of ProducerReferenceTime and its `@type` when `Latency@referenceId` is absent; multi-Period MPD-level `Latency@referenceId` (Q2) | ISO/IEC 23009-1:2022 |

V-15 to V-19 were not seen in a note. Note for the coordinator: strings such as `V-14` to `V-19`
also occur as parts of Part 12 statement and crosswalk identifiers (for example in
`02-catalogue-crosswalk.inc.md`); they are a different namespace and are not verification tasks.

All six are unavailable for the same reason (library not granted).

## 5. Interim convention applied by the streams

The streams apply the convention B1-2 of the brief: a Note "ISO verification pending (V-NN): …"
after each dependent requirement, the source-agreement status unchanged, no strength raised, and
no Part 12 check made an error on an unverified ISO claim. This stream changed no normative text.

## 6. Dated references to ISO/IEC 23009-1, 23000-19 and 14496-12

### 6.1 Editions from public catalogue listings

The ISO catalogue pages returned HTTP 403 to automated fetches. The data below come from public
web-search result listings (ISO, ANSI webstore preview titles, VDE preview titles) seen on
2026-12-25, and from the project's earlier public-source notes. They identify editions only.

| Document | Editions relevant here |
|---|---|
| ISO/IEC 23009-1 | 4th edition 2020 (with Amd 1, cited by r8 and Part 4); **5th edition 2022** (ISO catalogue 83314; the IOP v5 baseline); **6th edition 2026** (2026-07, catalogue 89027; day unverified) |
| ISO/IEC 23000-19 | 2nd edition 2020; **3rd edition 2024** (2024-02, catalogue 85623), Amd 1:2024; an Amd 2 (2026) is listed on one language version of the catalogue page (to be confirmed) |
| ISO/IEC 14496-12 | 6th edition 2020 (2020-12); **7th edition 2022** (2022-01, catalogue 83102); **8th edition 2026** (2026-04) |

### 6.2 Citations by part

Biblio = the part's local `biblio` block; inline = an edition written in the prose. Parts 1 and 5
to 10 are published editions reproduced on the web; their citations are what the published PDF
says and are not changed outside the maintenance line.

| Part | 23009-1 (DASH) | 23000-19 (CMAF) | 14496-12 (ISO BMFF) | Notes |
|---|---|---|---|---|
| 1 (published 5.0.0) | biblio 2022; inline 23009-1:2022 | biblio 2022; inline 23000-19:2022 | biblio 2021; inline 14496-12:2021 | **F-1, F-2** |
| 2 (development) | biblio 2022 (83314); inline 23009-1:2022 | biblio 2024 (85623) | biblio 2022 (83102); inline 14496-12:2022 | consistent; D-P2-12 move to 2026 pending |
| 3 (development) | biblio 2022; inline 23009-1:2022 | biblio 2024 | biblio 2022 | consistent |
| 4 (development) | biblio 2022; **inline 23009-1:2020/Amd.1** at four places (`02-low-latency.inc.md` lines 410, 559, 563, 679) | biblio 2024 | biblio undated, href 83102 (the 2022 edition) | **F-3, F-4** |
| 5 (published 5.0.0) | biblio undated | biblio undated | not cited | undated |
| 6 (published 5.1.0) | biblio and inline 23009-1:2022 | biblio and inline 23000-19:2020 | biblio and inline 14496-12:2020 | older CMAF and ISO BMFF editions than Part 2 (**F-5**) |
| 7 (published 5.1.0) | **biblio 2026**, href `https://www.iso.org/standard/23009-1` (not a catalogue address); inline 23009-1:2022 (line 344) | biblio 2024; inline 23000-19:2024 | not cited | **F-6** |
| 8 (published 5.1.0) | biblio undated (href as Part 7) | biblio undated (85623) | not cited | undated |
| 9 (published 5.0.0) | biblio undated | biblio undated | not cited | undated |
| 10 (published 5.0.0) | biblio 2022 | biblio 2024 | biblio undated | — |
| 11 (development) | biblio 2022; inline 23009-1:2022 | biblio 2024 | not cited | consistent |
| 12 (development) | biblio 2022; `#edition-model`: 5th edition 2022 baseline, 6th edition 2026 additional schema check | 2024 in `#edition-model` | not cited | consistent |
| 13 (informative) | no biblio; inline 23009-1:2026 (6th edition) for the feature timeline | — | — | consistent with its purpose |

### 6.3 Findings

| ID | Finding | Kind | Proposed handling |
|---|---|---|---|
| F-1 | Part 1 cites ISO/IEC 14496-12:**2021**, in the web edition and in the published PDF (reference [2]). No 2021 edition appears in the public listings (2020 and 2022 do) | probable citation error in a published part | Errata candidate for the Part 1 maintenance line (5.0.1), after a catalogue confirmation; the reproduced 5.0.0 stays unchanged |
| F-2 | Part 1 cites ISO/IEC 23000-19:**2022**, also in the published PDF (reference [3]). The listings show 2020 (2nd) and 2024 (3rd) editions | probable citation error in a published part | as F-1 |
| F-3 | Part 4 cites ISO/IEC 23009-1:2020/Amd.1 inline, while its biblio and Parts 2, 3 and 11 cite 23009-1:2022 | inconsistent editions in one part | Development text: cite the feature by the baseline edition, or keep the 2020/Amd.1 citation only as the edition that introduced the feature, and say so; with D-P2-12 |
| F-4 | Part 4 ISO BMFF biblio has no date but points to the 2022 catalogue entry | undated | Add `"date": "2022"`, as Parts 2 and 3 |
| F-5 | Part 6 (published) cites 23000-19:2020 and 14496-12:2020, the development parts cite 2024 and 2022 | different editions between parts | Record only; a change of a published part's normative references is a technical revision, not an erratum |
| F-6 | Part 7 (published 5.1.0, dated 2026-11) web edition dates 23009-1 as 2026 in its biblio, with a non-catalogue address, while its prose cites 23009-1:2022 (line 344). The published PDF lists the reference undated ("[2] ISO/IEC 23009-1") and cites 23009-1:2022 in the prose (PDF text, item 7 of the EL constraints) | presentation difference of the web edition (an added date), internally inconsistent | Fidelity stream (FR-09): record as a web-edition difference or remove the biblio date so that the web edition matches the PDF; no change to the PDF |

## 7. Reuse of authorized findings from other projects

Searched read-only, not including the library folder: `_assets/dash-json-schema`,
`projects/dash-json-schema`, `projects/DASHSchema`, `projects/Ingest` (Markdown, text, CSV and
JSON files, excluding virtual environments), for library provenance markers and for the topics of
section 3 (`$Time$`/`$Number$`, SegmentTimeline with `@duration`, `@profiles` subset, `prft` flags,
ServiceDescription precedence, `@timeShiftBufferDepth`, `@contentType`).

**Result: nothing reusable.** No document records a finding on these questions with a stated
library source and edition. The DASH JSON MPD project's edition notes are schema-driven (schema
evidence, which Q4 excludes as a substitute). The Ingest guideline mentions `prft` only as a box to
carry. Finding nothing is recorded as the result.

## 8. Owner action: grant the standards library to IOPv5

Add a library-only project entry to the standards-gateway policy, in the same format as the
existing `dashif-json-mpd` entry. Roots: the main IOPv5 clone and its `IOPv5-*` worktrees.
Sources: `library` only. Search: off. Download and AI-derived content: off. The exact JSON snippet,
with the real paths, is in the owner's Campaign 12 assets
(`coordination/OWNER-ACTION-library-grant.md`). Its shape, with the root folder abbreviated:

```json
"iopv5": {
  "roots": ["<projects>\\IOPv5", "<projects>\\IOPv5-*"],
  "sources": ["library"],
  "meetings": [],
  "download": false,
  "ai_derived": false,
  "search": false,
  "search_blocklist": [],
  "guidance": "DASH-IF IOP v5: normative reference checks of ISO/IEC 23009-1, 14496-12 and 23000-19 only; no export of library text."
}
```

The streams did not edit the policy. After the grant, start a new session in an IOPv5 worktree,
call `gateway_status` (expect project `iopv5`, sources `["library"]`), and run the reading in the
order Q4 items 1, 3, 2, 7, 4, 5, 6, then V-01 numbers, V-12, V-03, V-02 and V-13.

## 9. Implementation evidence seen during this check (not verification)

- dashcheck PR tobbee/dashcheck#28 (merged 2026-12-25) resolves `BaseURL@availabilityTimeComplete`
  and `@availabilityTimeOffset`, and makes a Period-level ServiceDescription replace the MPD-level
  ones with the same scope. Its description cites ISO/IEC 23009-1 clauses (Table 35, 5.3.9.5.3,
  5.3.2.2). These are the dashcheck author's citations, not checked here; they are useful as
  pointers for V-11 and the BaseURL questions once the library is available.
- dashcheck PR tobbee/dashcheck#29 (merged 2026-12-25) turns year and month units in IOP durations
  into an error for IOP profiles, citing IOP v4.3 3.2.7.4 (public text).

## 10. Update 2026-12-26: tasks added by decisions D1 to D5, and the access procedure

Status: still blocked. The project has no library grant, and no lookup has been made. Nothing in this report is verified.

New verification tasks. They are recorded in `docs/editor-candidate/OPEN-QUESTIONS.md`, each with the consequence of each answer:

| V | Decision | Question (summary) | Held until verified |
|---|---|---|---|
| V-50 | D2 | ISO/IEC 23009-1 `@profiles` inheritance, subset and conformance semantics for a SegmentTemplate Adaptation Set of image Segments | Profile signalling of thumbnail Adaptation Sets: no rule enforced; the addressing exception P3-R043 applies |
| V-55 | D5 | Is the `@availabilityTimeOffset` of the BaseURL used added to the segment-information value (clause cited as 5.3.9.5.3, number unchecked)? | P2-R169, P2-R173, P4-R175 statements experimental; P12-2-CLI-29 experimental |
| V-56 | D5 | Which levels and mechanisms add: segment-information levels (replace or add), BaseURL levels, alternative BaseURL paths | Findings that do not hold under every reading are warnings |
| V-57 | D5 | INF with a finite value; explicit 0 on a lower level; negative values | as V-56 |
| V-58 | D5 | Which `@availabilityTimeComplete` applies when several elements of a path give an offset | as V-56 |
| V-59 | D5 | Clause numbers in Part 2 `#availability-time-offset`; changes in the 6th edition | the numbers stay "number unchecked" |

V-40 (Campaign 12 review fixes) is superseded by V-55 to V-58.

Access procedure. The owner's procedure is kept with the owner's private Campaign 12 papers, not in this repository. It contains:
- the exact policy entry, in the shape shown in section 8, extended with an empty `editorial` list;
- an owner-run script that makes a backup and adds only this entry;
- a read-only check of the binding.

Two points belong to the owner:
- The gateway returns library register metadata, not text excerpts. Questions about substance (V-01, V-09, V-50, V-55 to V-58) may therefore need the editor's own reading of the licensed text, recorded with its edition and clause.
- Whether clause numbers confirmed by a lookup may be cited in this public repository.

A session binds to a project by its start folder. After the grant, Q4 must run in a new session started in an IOPv5 folder.


## 11. Update 2026-12-26 (Campaign 13): access granted; what the gateway provides

Status: **access in place, verification still open.** Nothing in this report is marked verified.
Branch `campaign13/iso-verification` from 0835a44.

### 11.1 Access check, recorded

| Call | Result |
|---|---|
| `gateway_status` | project binding `iopv5`, sources `["library"]`, search off, download off, AI-derived content off; token present; upstream `ok` (v1) |
| `standards_library_lookup`, standard `ISO/IEC 23009-1` (the one authorized MPEG-DASH lookup) | answered (evidence class `LIBRARY_REGISTER`) |
| Further lookups, by clause, for the numbers marked "number unchecked" or "to be verified" in Parts 2, 3 and 4, and one lookup each for ISO/IEC 14496-12 and ISO/IEC 23000-19 | answered |

No search, download or export was made. The library folder and the registered source files were
not opened outside the gateway.

### 11.2 What is accessible

The gateway answers with **register metadata only**: for each registered source its edition,
stage and eligibility class, and, where a clause index exists, clause numbers with their titles.
It returns **no normative text and no excerpts.** The gateway marks the answers as confidential
working data for the local session ("never commit"). This report therefore records only the kind
of answer; the item-level results were given to the owner in the session and are not in this
repository.

Consequences:

1. **Claims of substance cannot be verified through the gateway.** This covers Q4 items 1 to 6,
   V-03, V-08 to V-12, V-14, V-20 to V-24, V-35, the claims of V-41 to V-43, V-50 and V-55 to V-58.
   They need the editor's own reading of the licensed text, recorded with edition and clause
   (section 10). Their status, their Notes "ISO verification pending (V-NN)" and the strength and
   severity of the dependent requirements and Part 12 checks are unchanged.
2. **Clause numbers can be checked against a clause index, but the result is not applied here**,
   for two reasons the owner and editor decide:
   - the citation in this public repository of clause numbers obtained from the register
     (section 10, second owner point);
   - the edition: Parts 2, 3, 4 and 11 cite ISO/IEC 23009-1:2022 (5th edition). A check against
     another edition does not confirm a number in the cited edition. Applying such numbers needs
     the move to the 2026 edition (D-P2-12) or a check in the 5th edition.
   Until then every "number unchecked" and "clause to be verified" marking stays (V-01, V-13,
   V-41 to V-43, V-59).
3. **ISO BMFF and CMAF items** (V-10, V-20 and the CMAF parts of V-02 and V-13) need, in addition,
   an accepted text of the cited edition; the owner was told the register state in the session.

### 11.3 Changes made

No normative text, requirement status, check severity or test vector was changed, because no
claim was verified. Changed: this section; the Q4 row of the editor decision register; the
status line of the MPEG clarification package; the "held by" column of the V-items in
`OPEN-QUESTIONS.md` ("standards library grant pending" becomes "licensed-text reading pending;
the library grant gives register metadata only").

### 11.4 Remaining blockers (owner or editor)

| # | Blocker | Who | Unblocks |
|---|---|---|---|
| B-1 | Reading of the licensed text for the claims of substance, recorded with edition and clause | editor | items in 11.2 (1) |
| B-2 | Whether clause numbers obtained from the register may be cited in this public repository | owner | items in 11.2 (2) |
| B-3 | Edition used for ISO/IEC 23009-1 clause numbers: stay on 2022 (needs that text) or move to 2026 (D-P2-12) | editor | items in 11.2 (2) |
| B-4 | Accepted texts of the cited editions of ISO/IEC 14496-12 and ISO/IEC 23000-19 | owner (acquisition) | items in 11.2 (3) |

Once B-1 to B-3 are settled, each result is one small change: the outcomes are prepared in
sections 3, 4 and 10 and in `c11/EDITOR-DECISIONS-FINAL.md` (Q4).

### 11.5 Editor directions ED-13 (2026-12-26)

- **Baselines kept (D1).** The development parts keep ISO/IEC 23009-1:2022, ISO/IEC 14496-12:2022 and ISO/IEC 23000-19:2024.
  Every V-item is verified against these editions. A reading of a later edition is recorded with that edition and does not
  verify the cited one. Catalogue listings and clause indexes are not verification of semantics. The move to 23009-1:2026 is
  assessed separately (`c13/DASH-2026-MIGRATION-ASSESSMENT.md`). Blocker B-3 is therefore settled: numbers are checked in
  the 2022 edition.
- **Public citation (D3).** Verified designations, editions and clause references may be cited publicly, subject to the
  library terms, as the owner already authorized. Blocker B-2 is settled. Nothing becomes citable through this direction
  alone: a clause number counts as verified only when read in the cited edition and recorded with edition and clause.
- **Worksheet (D2).** All open items are in `c13/ISO-VERIFICATION-WORKSHEET.md`, grouped for one session.
- Remaining: B-1 (the editor's reading) and B-4 (licensed texts of the cited editions available to the editor).
