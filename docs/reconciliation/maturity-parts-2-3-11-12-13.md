# Maturity of Parts 2, 3, 11, 12 and the feature inventory

Assessed on 2026-12-21 at commit 637da81. These documents have never been published as parts of IOP v5, so there is no published text to compare them with.

**Status note (2026-12-24).** This assessment describes commit 637da81 and is kept as a record.
The items that it assigns to a "Working Group" decision for Parts 2, 3 and 12 and the feature
inventory have since been resolved by the IOPv5 editor directions of 2026-12-24
([`docs/editor-candidate/EDITOR-DIRECTIONS.md`](../editor-candidate/EDITOR-DIRECTIONS.md)). The
editor's candidate has Part 2 revision 0.5, Part 3 0.4, Part 12 0.8 and Part 13 0.3. The earlier
decision items are closed with traceability in
[`REGISTER-RECONCILIATION.md`](../editor-candidate/REGISTER-RECONCILIATION.md). The remaining
technical questions, including the scope of Part 11, are in
[`OPEN-QUESTIONS.md`](../editor-candidate/OPEN-QUESTIONS.md). Part 11 itself was not changed.

## Result

| Document | Maturity | Main reason | Next step |
|---|---|---|---|
| Part 2 Core and CMAF | **Working draft** | Broad, but contradicts itself and Part 4; more than half of the requirement sentences have no known source | Settle five technical questions, then record sources |
| Part 3 On-demand | **Working draft** | Short; profile identifiers undecided; repeats Part 2 | Decide on the profiles |
| Part 11 Additional functionalities | **Outline** | Four headings, each with only an Issue note | Decide the scope, then move the v4.3 text |
| Part 12 Conformance and tools | **Working draft** | Tool descriptions are nearly ready; the mapping tables are not | Separate the two |
| Feature inventory | **Working draft**, early | 16 features, mostly empty records, two unconnected lists | Decide its role, then repair the data |

None is ready for Working Group review. **Part 2 comes first:** the published Parts 1, 6, 7, 8 and 9 already refer to it, although it was never published. Part 7 v5.1.0, for example, says that its Adaptation Set rules apply "in addition to the general provisions" of Part 2.

Levels: *outline* = mostly headings. *Working draft* = text exists, but is incomplete or has open technical questions. *Ready for Working Group review* = complete for its scope, sources known, no known contradictions.

## How this was checked

- Read in full: the five sources. Read in part: Parts 1, 4, 5, 7, 9 and 10, the reports in `rag/reports/`, the validators and their tests.
- Compared by shared word sequences: requirement sentences of Parts 2 and 3 against the public IOP v4.3 PDF and the public DASH-IF Timing Model (snapshot of 24 October 2024). The result shows where to look; it is not proof of origin.
- Built all five documents: no Bikeshed warnings. All 45 MPD tests give the expected result.
- **Not checked:** the text of ISO/IEC 23009-1 and CMAF. Statements about ISO are based on what the DASH-IF documents say and are marked "check against ISO". The earlier Word drafts of Parts 2 and 12 are not in the repository.

`P2:445` means line 445 of the Part 2 source; `P3`, `P11` and `P12` work the same way. `P4` is `00-live-services.inc.md`, `P4-LL` is `02-low-latency.inc.md`, and `INV` is the feature inventory, all under `specs/`.

### Numbers

Marked keywords in running text; those in notes and Issue notes are not counted.

| Document | shall | shall not | should | should not | may | Issue notes |
|---|---|---|---|---|---|---|
| Part 2 | 84 | 20 | 19 | 2 | 29 | 9 |
| Part 3 | 16 | 3 | 2 | 2 | 7 | 3 |
| Part 11 | 1 | 0 | 0 | 0 | 1 | 4 |
| Part 12 | 3 | 3 | 4 | 3 | 5 | 7 |

The feature inventory has none. The two keywords in Part 11 are about the authoring work (P11:20, 25), not about DASH. Those in Part 12 mostly explain the keywords themselves.

No requirement states its source. Only Issue notes and the open-issue tables name sources, as paragraph numbers of Word files that readers cannot open (for example P2:659).

| Likely source of requirement sentences | Part 2 (139) | Part 3 (29) |
|---|---|---|
| DASH-IF Timing Model | 51 | 3 |
| IOP v4.3 | 0 | 2 |
| Partly similar, or too short to tell | 6 | 6 |
| No match found | 82 | 18 |

## Part 2: Core principles and CMAF mapping

### Facts

- **Written, mostly from the Timing Model:** timing model, addressing modes, segment loss, forbidden techniques, timing constraints.
- **Written, no source found:** segment overlap, samples on Period boundaries, tracks of unequal length, Period splitting (P2:729-1052). They hold 38 of the 82 sentences without a match.
- **Thin:** CMAF mapping, segment list, subsegments, bandwidth, MPD updates, locations, gaps, multi-Period profile. Content annotation (P2:1187) is only a principle.

The nine Issue notes and the table at P2:1315 describe the open work correctly, but do not mention the contradictions below.

Contradictions:

| # | Subject | Statements |
|---|---|---|
| A | `@availabilityTimeComplete` | Part 2 forbids it for all services (P2:1270). The agreed low-latency change request r8 requires it, set to `FALSE`, on the Representations of chunked Adaptation Sets if it is not on the Adaptation Set. Part 4 requires its absence only for non-chunked Adaptation Sets (P4-LL:163) |
| B | `UTCTiming` in dynamic MPDs | "Shall" be present (P2:445); "should" (P4:519). Part 4 also has rules for MPDs without it (P4:527, 540). Low-latency r8 requires it |
| C | Gaps | Forbidden (P2:1216, 1273). Allowed if signalled (P2:1166), and named as a use of `SegmentTimeline` (P2:501, 600; also P3:109, P4:162) |
| D | Period connectivity | Part 2 requires a continuous timeline (P2:712) and adjacent Periods (P2:703). The Timing Model says that the timeline *may* be discontinuous and that unrelated Periods may lie between; what matters is an equivalent Initialization Segment. The Part 5 client rules, which adjust the timing when Periods are connected, fit the Timing Model |
| E | Samples across Periods | A Period must be presentable without knowing another one (P2:304). Samples may depend on the previous Period (P2:794, 1035) |
| F | Where to split a Period | "Shall" be at a random access point (P2:911, 1001). "Need not be an IDR frame" (P2:1036). Segments may cross the boundary (P2:731) |
| G | Stand-alone text files | Part 2 has timing rules for them (P2:1248). The published Part 1 (5.4.9) says that Part 9 does not cover such files |
| H | `$Time$` with `@duration` | Allowed (P2:625). Missing from the table of modes (P2:500) and from the list computation (P2:653) |

Other errors:

- **Wrong box:** the media timescale is said to be in the `tkhd` box (P2:549). IOP v4.3 takes it from the Media Header Box (`mdhd`). The error comes from the Timing Model.
- **Missing signalling:** continuity is signalled "the same as for period connectivity" (P2:770), but Part 2 never says how connectivity is signalled. The identifier `urn:mpeg:dash:period-connectivity:2015` appears only in Part 12 (P12:362).
- Small errors: the value written for 2^53 is 2^53 - 1 (P2:1284); two clause numbers for connectivity, 5.3.2.1 (P2:701) and 5.3.2.4 (P2:753); a requirement in a note (P2:1254); "may" in a definition (P2:79).
- RFC 7233 is cited as obsolete (P2:543, 553). The bibliography cites the 2022 edition of DASH, while the source comment names a 2026 draft (P2:8).
- All 21 figures lack an alternative text. 17 PNG files are unused, several of them duplicates. The change history has one entry, although most of the timing text was added later.
- 37 of 104 Timing Model statements with "shall" or "should" have no similar text in Parts 2 or 4. Examples: `AdaptationSet@id` is mandatory; no gaps or overlaps between Segments; clients support all addressing modes; leap seconds. No list says which were left out on purpose.

**Stricter than ISO/IEC 23009-1** (check against ISO). IOP may restrict DASH, but each restriction needs a reason and a decision: forbidden `@presentationDuration`, `@availabilityTimeComplete` and missing content segments (P2:1268-1273); mandatory `UTCTiming` (P2:445) and `@timescale` (P2:368); one addressing mode for each Adaptation Set (P2:483); mandatory duration of the last Period in static MPDs, even if `@mediaPresentationDuration` is present (P2:327); no `Initialization@sourceURL` (P2:554).

### Judgement and work packages

The timing and addressing text is a sound basis. The clauses on Period boundaries read well but are the riskiest: they contain many "shall" statements without a known source, some against the Timing Model.

| Order | Work | Size | Decision |
|---|---|---|---|
| 1 | Settle A to E: low latency, clock, gaps, connectivity, sample dependencies | Medium | Working Group |
| 2 | Correct `tkhd`, 2^53, clause numbers, RFC 7233; add connectivity signalling | Small | Editor |
| 3 | Record a source for every requirement; for the 82 sentences without one: keep, make informative or delete | Large | Editor proposes, Working Group confirms |
| 4 | Review the 37 Timing Model statements that were not taken over; decide whether Part 2 replaces the Timing Model | Medium | Working Group |
| 5 | Complete: parameter table for the addressing modes, segment list, bandwidth, `BaseURL` and `Location`, gaps, multi-Period profile | Large | Editor; Working Group for the profile |
| 6 | Move annotation, client selection model and DVB limits to one agreed place | Medium | Working Group |
| 7 | Check all restrictions and clause numbers against one edition of ISO/IEC 23009-1 | Medium | Editor |

Packages 1 to 5 and 7 are needed for Working Group review.

## Part 3: On-demand services

### Facts

| Subject | Finding |
|---|---|
| Written | Common MPD rules, Period timing, On-Demand profile |
| Thin | Live-profile structures (table missing, P3:126), client operation, mixed content |
| Missing | Seeking and trick modes (P3:221), restart (issue #82), preference for one addressing mode (issue #81) |
| Repeats Part 2 | MPD rules (P3:64-71 and P2:1110-1114), Periods (P3:78-80 and P2:325-327), coverage (P3:86 and P2:389) |
| Contradicts Part 2 | Duration may come from `@mediaPresentationDuration` *or* the last Period (P3:65). Part 2 says that clients shall not rely on the former (P2:340) |
| Contradicts itself | `@timeShiftBufferDepth` and `@suggestedPresentationDelay` "should not" be present (P3:68, 70), but "shall not" with live-profile structures (P3:124) |
| Undecided | Whether the identifiers `dash-if-ondemand` and `dash-if-mixed-ondemand` remain valid (P3:160, 200). The profile requirements apply only "unless superseded" (P3:137) |
| Broken link, version | The cover says 0.1, the change history 0.2. The Timing Model address `https://dashif.org/guidelines/timing-model/` returns 404. The same wrong address is in Part 4. The one in Part 2 works |

**The "valid" example breaks the part's own rules.** `valid-on-demand.mpd` signals the ISO On-Demand profile but uses `SegmentTemplate` with `$Number$`. For that profile, Part 3 requires one indexed Segment and `@indexRange` (P3:140-142). The valid example of Part 2 has the same fault.

### Work packages

Judgement: Part 3 can become a short part quickly if it states only what differs from Part 2.

| Order | Work | Size | Decision |
|---|---|---|---|
| 1 | Decide on the two profile identifiers and the mixed profile | Small | Working Group |
| 2 | Decide "should not" or "shall not" for live-only attributes, including `@availabilityStartTime` (issue #81) | Small | Working Group |
| 3 | Replace repeated rules by references to Part 2 (after its packages 1 and 2); correct the examples, add indexed and multi-Period ones | Small | Editor |
| 4 | Rebuild the v4.3 table for live-profile structures; review the `sidx` rules | Medium | Editor |
| 5 | Seeking, restart and trick modes: write here or refer to Part 11 | Medium | Working Group |

## Part 11: Additional functionalities

### Facts

- The part says itself that it "has not yet been substantively drafted" (P11:14).
- **The scope differs from what DASH-IF announced.** The published Part 1 v5.0.0 (5.4.11) lists thumbnail tracks, *query and token mechanisms*, and metadata tracks. The draft has no clause on query and token mechanisms, although its abstract names them. It adds trick modes and a registration process, which overlaps with the registry clause in the Part 1 draft.
- Good source text exists in IOP v4.3: trick modes in 3.2.9 and 4.10, thumbnails in 3.2.14 and 6.2.6. The draft names 3.2.9, but no clause for thumbnails.
- `rag/reports/document-porting-status-map.md:30` wrongly says that requirements were "ported" from a Part 11 draft. There are none, and that draft is not in the source list.

### Work packages

| Order | Work | Size | Decision |
|---|---|---|---|
| 1 | Decide the scope, including the features without a home below | Small | Working Group |
| 2 | Move thumbnails from v4.3; correct the definition of "tile" (#52), multi-Period use (#106) | Medium | Editor; Working Group for changes |
| 3 | Move trick modes from v4.3; `@maxPlayoutRate` (#53), variable segment durations (#31) | Medium | Editor; Working Group for changes |
| 4 | Query and token mechanisms (#30) | Medium to large | Working Group |
| 5 | Divide metadata tracks between Parts 10 and 11 after Part 10 is restored; replace the registration process by a reference to Part 1 | Small | Editors of both parts |

Packages 1 to 3 lead to a working draft. If nobody takes them on, publishing IOP v5 without Part 11 is an option for the Working Group.

### Features without a home

| Feature | Finding | Issue |
|---|---|---|
| CMCD, Content Steering | The inventory points to Part 12, which has no text on them. The issues suggest Parts 1 or 11 | #103, #104 |
| MPD Patching | The inventory points to Part 4, which has no text on it. Variable substitution and L3D are only named in the inventory | - |
| Query and token mechanisms | See above | #30 |
| CMAF playback platform | Both the published and the draft Part 1 say that Part 2 gives details; it does not | - |
| Media capabilities | The published Part 7 has a mapping for video; nothing general | #105 |
| URL fragments (`#t=`), xlink, `@startWithSAP`, contents of an Adaptation Set | Part 2 lacks rules | #77, #80, #51, #79 |

## Part 12: Conformance and reference tools

### Facts

- **Good state:** the descriptions of the tools and test assets (P12:84-216). The links to the tools work.
- **Working notes in the text:** local scripts, `rag/` and `tools/` paths, and progress notes such as "M1 synchronization note" (P12:219-265, 382-386, 595, 644-682).
- **Promise and reality differ:** for every "shall" the validator "provides a check" (P12:58) and test content "is provided" (P12:72). Each mapping table then says that it was not compared with the real tools (for example P12:382).
- "Should" appears in two rules with different results: a warning (P12:60) and information only (P12:63).
- The mapping stands after the change history. Version: 0.1 in the metadata, 0.6 on the cover.
- The published Part 1 refers to "Part 12 clause 4" for the keywords. In the current build the clause has number 4 only because the legal notice is counted; with the new template it becomes 3.

### Is the mapping to other parts still right?

The mapping has 45 rows and names features and tables, not clause numbers. New clause numbers therefore break little; only the typed "Table 4" and "Table 5" of Part 5 are at risk, and they match the published numbers. **The problem is the content:** several rows describe drafts that are now being replaced.

| Part | Rows | Finding |
|---|---|---|
| 2 | 10 | Follow the text, including the disputed rules A to D. Nothing on CMAF mapping, overlap, splitting, bandwidth or locations |
| 3 | 6 | Treats "should not" attributes as forbidden (P12:402) |
| 4 | 5 | Nothing on low latency. Permits four `UTCTiming` schemes (P12:457); Part 4 lists six (P4:521-526) |
| 5 | 7 | IF-6 waits for a callback scheme (P12:623) that the published part already defines. IF-7 is informational in the published part |
| 7 | 6 | **Four have no basis in Part 7 v5.1.0:** picture attributes, AVC, HEVC, scan type. The Codec Registry row is too strict: v5.1.0 only points to it for examples. Colour signalling fits |
| 8 | 5 | **Wrong against v5.1.0:** `@lang` on every set, mandatory `@audioSamplingRate` and `AudioChannelConfiguration`, the AC-4 scheme (P12:536), Codec Registry. Missing: `Role`, Preselections, DTS, USAC |
| 9 | 6 | Mostly right. Stand-alone IMSC1 files (P12:580) are outside the published scope |
| 1, 6, 10, 11 | 0 | No mapping. `iop-v5-authoring-status.md` wrongly says that Parts 6 and 10 have one |

### Local tests for Parts 2 and 3

Each part has two examples. They trigger 9 of the 29 findings that the Part 2 validator can report, and 6 of 11 for Part 3. Of the ten Part 2 rows, only Period timing and addressing have an example that must fail, each for part of the row. No Part 2 example is dynamic, so clock, update and time-shift checks are never exercised. Parts 11 and 12 have no tests.

Errors in the validators, confirmed with small test files unless marked "code":

- Segment information on a Representation is not seen. A correct indexed MPD gets a warning, and a missing `@timescale` is not reported.
- The checks for `@presentationDuration` and for `@presentationTimeOffset` in stand-alone text look at the wrong element and miss real cases.
- Rejected without a rule in the text: `startNumber="0"`; an on-demand MPD without `@mediaPresentationDuration` (allowed by P3:65); the `UTCTiming` schemes `ntp` and `http-ntp`, which Part 4 lists (code).

### Work packages

| Order | Work | Size | Decision |
|---|---|---|---|
| 1 | Take working notes and local tool lists out of the part | Small | Editor |
| 2 | Decide what the keywords promise about the tools, the role of reference tools (#99), and whether the mapping stays in Part 12 or becomes separate data | Small | Working Group |
| 3 | Remove the rows without a basis now; rebuild Parts 5, 7, 8, 9 and 10 from the restored texts | Medium | Editor |
| 4 | Give requirements stable identifiers, and map identifiers instead of descriptions | Large | Editor; Working Group for the scheme |
| 5 | Compare with the real validator, dash.js samples and test assets | Large | Tool maintainers |
| 6 | Correct the validators; one failing example for each rule | Medium | Editor |

With packages 1 and 2, and the mapping moved out, the tool part is ready for Working Group review. This is the shortest path to a review among the five documents.

## Feature inventory

### Facts

- The document says that it is non-normative, exploratory and not agreed (INV:4). The Part 1 draft nevertheless lists it as "Part 13", next to the 12 parts.
- `rag/features/feature-inventory.yaml` has 16 features; the first analysis recommended 36. The 16 identifiers match the table in the text.
- **13 of 16 records have no content or client requirement.** The other three paraphrase Part 4 without a clause reference.
- The data has a second list with 23 features from ISO/IEC 23009-1. The two lists share no identifier. Only the text combines some of them (INV:624-650).
- Links between features and examples disagree for three features: `availability-time-offset`, `service-description-latency` and `cmaf-chunked-delivery` name two examples, while all four examples claim to cover them.
- ISO clause numbers disagreed with Part 2 (for example for `UTCTiming`, P2:443), and two features had the same number. The timeline now has no clause numbers until they are checked against the published edition.
- Broken: both links to GitHub files (INV:190, 343), all links to parts under `/Guidelines/iop-v5/`, and two commands (INV:387, 393) with paths that do not exist.
- The text contains a review of features by another organisation (INV:428-589) and a link to an external document (INV:668).

### What it needs to be generated and stay correct

1. One list with one record for each feature; the ISO timeline becomes a field.
2. Required fields: identifier, title, home (part and anchor, or "none"), ISO edition and clause, status, date of last check. Drop empty fields.
3. References to anchors or requirement identifiers, not copied requirements. Links to examples in one direction only; the other is calculated.
4. A script that writes the tables, and a check in every build: unique identifiers, existing anchors and examples. Neither exists today.
5. A named owner, and tool support taken from the dash.js sample list with a date, not typed by hand.

### Judgement and work packages

The idea fits an informative companion well: no part answers the question "which feature is covered where". The present document is not fit for that role: it mixes a feature list, a project plan and an external review, and some entries point to parts without any text.

| Order | Work | Size | Decision |
|---|---|---|---|
| 1 | Decide: companion outside the 12 parts, a Part 13, or an internal tool | Small | Working Group |
| 2 | Remove the external review, workflow text and the external link | Small | Editor |
| 3 | Merge the lists; correct homes, example links and ISO clauses | Medium | Editor |
| 4 | Generator and build check | Medium | Editor |
| 5 | Extend to the features of all 12 parts, after the published parts are restored | Large | Editors of the parts |

Packages 1 to 4 make a small but dependable companion for review.

## GitHub issues and links

Each of these pairs has the same title and text; one of each can be closed. In the Part 7 pair #54/#73, the higher number was closed.

- Part 2: #42/#61, #43/#62, #51/#70, #57/#76. Part 11: #52/#71, #53/#72. Parts 3 and 12: none. Other parts: 12 more pairs between #39 and #75. The six pairs in Parts 2 and 4 were closed as duplicates on 2026-12-23 (#61, #62, #70, #76, #60, #75), the other twelve also on 2026-12-23 (#58, #59, #63 to #69, #71, #72, #74; each in favour of the issue 19 numbers lower).
- #31 and #106 belong to Part 11, but have no part in the title.
- #42 (formerly also #61) is largely answered by P2:584 and P2:653; an example is missing.
- The clause numbers in the issues are out of date. "Part 2 clause 10 (Forbidden Techniques)" in #76, for example, is now 13.
- The text names other parts without linking to clauses.
- Every link to a part at `https://dashif.org/Guidelines/iop-v5/...` returns 404, including "Document Status" and "Contributing" on each cover. The publication proposal already plans new addresses. The links to the GitHub project boards return 404 without a login.

## Recommended order

1. Working Group, in one prepared discussion: Part 2 contradictions A to E, on-demand profiles, scope of Part 11, role of the inventory.
2. Editor: small corrections in Parts 2, 3 and 12; remove the Part 12 rows for Parts 7 and 8 that have no basis.
3. Restore the published parts. Then rebuild the mapping and the inventory data.
4. Review in this order: Part 12 (tools only), Part 2, Part 3, inventory, Part 11.
