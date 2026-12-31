# Part 12 resolution log (editor direction H of 2026-12-24)

Implements editor direction H ("Part 12 is a validator-independent framework; stable requirement
identifiers, shared test vectors, executable checks, specification editions, and traceability to
the DASH-IF Conformance Software and to dashcheck; agreed requirements, editor-resolved changes
and experimental checks are kept apart") and the handoffs `handoff-p2-to-p12.md`,
`handoff-p3-to-p12.md`, `handoff-p4-to-p12.md` and the Part 12 items of `handoff-p13.md`.

Branch `integration/work-p12` (base e6ab8a1, Part 3 0.3 merged in e2edf6c), revision 0.8.
Commits: C1 = 9fe123a (catalogue, vector registry, crosswalk generator); C2 = 573df2b (Part 3 0.3
data update, checker and tests); C3 = 9370341 (framework text, revision 0.8); C4 = the commit with
this log and `handoff-p12.md`; C5 = the follow-up commit for the Part 2 0.4 / Part 4 0.6 reconciliation
(after c8ea0a8).

Status: **resolved** (closed with traceability), **open** (kept as an Issue in the text),
**handoff** (needs another part; in `handoff-p12.md`).

## Framework decisions

| Item | Question | Resolution | Anchor / file | Commit | Status |
|---|---|---|---|---|---|
| H-01 | What is a conformance statement and how is it identified | One statement per testable requirement (or small group). ID `P12-<part>-<kind>-<nn>`, kinds MPD, SEG, XV, CLI, MAN. IDs are never reused or renumbered; numbering per prefix is contiguous (checked) | `#statement-model`; `part12_catalogue.py check` | C1, C3 | resolved |
| H-02 | What happens when a requirement changes or is retired | A changed requirement (text fingerprint differs) bumps the statement revision; the ID stays. A statement whose requirements are all retired is retired with `retired_because` and, where the content moved, `replaced_by` (must name an active statement). Multi-requirement statements drop the rows of retired requirements and stay active | `#statement-model`, `#framework-maintenance` | C1, C2 | resolved |
| H-03 | How agreed, editor-resolved and experimental are kept apart | Class is derived from the requirement inventory (`agreement`), never set by hand except `class_override` to experimental. Editor-resolved statements record the direction (A–H / register ID). Statements without a requirement are always experimental. Experimental statements never make a run fail; only agreed and editor-resolved errors do | `#conformance-check-classes`; checker `--fail-on` | C1, C3 | resolved |
| H-04 | Severity | From the requirement keyword: shall → error, should → warning, may → permission, none → info | `#statement-severity` | C1 | resolved |
| H-05 | Specification editions | Each statement records the Part revision; editions table for ISO/IEC 23009-1 5th (schema 169fbd3) and 6th (cc941bd), CMAF 2024, IOP v4.3, Timing Model 6202416, LL r8, live2vod 5618939 | `#edition-model`; `editions.csv` | C1, C3 | resolved |
| H-06 | Shared test vectors | One registry, `vectors.csv`: `repo:` (repository examples, SHA-256 of LF-normalized bytes), `poc:` (synthetic), `c8:` (campaign 8 vectors as served). Each vector names expected codes/statements | `#vector-model`; `vectors.csv` | C1, C2 | resolved |
| H-07 | Result vocabulary and reporting | pass, fail, warn, observation, not-applicable, not-run, inconclusive; mapping of Conformance Software and dashcheck results; JSON report with statement, revision, class, severity, outcome | `#result-vocabulary`, `#reporting` | C3 | resolved |
| H-08 | Traceability to both tools | Generated crosswalk statement ↔ Conformance Software ↔ dashcheck from the committed campaign 8 snapshot (`campaign8/`), with `--check` mode; statements revised after campaign 8 are flagged; statements added after it are "not assessed" | `#tool-crosswalk`, Annex A; `crosswalk.csv` | C1, C2 | resolved |
| H-09 | Old coverage tables PC-P12-01 to PC-P12-04 | Replaced by Annex A (generated) | Annex A | C3 | resolved |
| H-10 | Part 1 reference to "Part 12 clause 4" | Clause 4 is again Conformance Interpretations | clause 4 | C3 | resolved |
| H-11 | ProducerReferenceTime mapping tolerance (Part 2 validator 1 ms, Part 4 2 ms working value, P2-R180 "one sample") | Closed by Part 2 0.4: `#producer-reference-time` defines "the same mapping" as equal offsets compared within the duration of one sample (P2-R175, R176, R180). The MPD-only checks cannot know the sample duration; both validators use a 2 ms bound and report a warning beyond it, which Part 12 records as an approximating method (outcome warn, never fail). A Segment cross check (P12-2-XV-25) would use the sample duration | `#executable-checks` (Issue removed) | C5 | resolved |
| H-12 | Is the BaseURL-level summation of `@availabilityTimeOffset` (`P4_AVAILABILITY_WINDOW_DIFFERS`, `P4_LL_CHUNKED_ATO_INVALID`) still experimental | No: P2-R171 (cited by Part 4 0.6, P4-R260) allows one level only, so the sum is the effective value on conforming content, and content with several values fails P12-2-MPD-59. Both codes leave `EXPERIMENTAL_CODES` | `#executable-checks`, Part 4 mapping row | C5 | resolved |
| H-13 | P4-R208 LeapSecondInformation applies to every dynamic presentation; the Part 4 validator checks low-latency MPDs only | Recorded as a check gap on P12-4-MPD-62 and in `#executable-checks`; from an MPD alone a missing element is warn (the exception depends on the service intent). Part 4 validator not changed | P12-4-MPD-62 note | C5 | resolved (gap recorded; validator change in `handoff-p12.md`) |
| H-14 | `part12_catalogue.py check` in CI | Own step after `test_conformance_poc.py` in `.github/workflows/build.yml` | workflow | C5 | resolved |

## Data updates from the other parts

| Item | Source | Resolution | Commit | Status |
|---|---|---|---|---|
| D-01 | Part 2: new P2-R161 to R205 | Statements added (45 new Part 2 statements incl. P12-2-SEG-03..06, XV-25, MPD-60..81) | C1 | resolved |
| D-02 | Part 2: retired R005, R007, R029, R051, R116, R132, R158, R188 | Statements retired or rows dropped; P12-2-MPD-40 replaced by P12-2-MPD-60 and P12-2-MPD-61 (R172/R173) | C1 | resolved |
| D-03 | Part 2 changed codes / severity (handoff-p2-to-p12) | Codes and notes updated (e.g. P2_TIMELINE_GAP removed from P12-2-MPD-54); revisions bumped where text changed | C1 | resolved |
| D-04 | Part 4: new P4-R174 to R268 | 95 new Part 4 statements (MPD-58..81, XV-26..42, CLI-44..72, MAN-38..60, SEG-08/09) | C1 | resolved |
| D-05 | Part 4: retired R004, R005, R034, R064 | P12-4-MPD-01 → P12-2-MPD-04, P12-4-MPD-02 → P12-2-MPD-05, P12-4-XV-04 → P12-2-XV-14, P12-4-XV-20 retired | C1 | resolved |
| D-06 | Part 4 severity changes incl. P12-2-MPD-22 (`$Number$` or `$Time$`) | Severity follows the keyword; notes record the change | C1 | resolved |
| D-07 | Part 4: ServiceDescription placement (P4-R249) and Representation-level PRFT (P4-R094) | Both readings conforming; tool disagreements recorded in the crosswalk notes (CS #781; dashcheck rejects Representation-level PRFT) | C1 | resolved; tool fixes in `handoff-p12.md` |
| D-08 | Part 3 0.3 (handoff-p3-to-p12) | 13 Part 3 statements retired with `replaced_by` to Part 2 where the requirement moved (MPD-02..05 → P12-3-MPD-01 and P2-R112..R114 statements; MPD-06 → P12-2-MPD-03; MPD-08 → P2-R022/R198 statements; CLI-01 → P2-R196 statement); P12-3-SEG-02..05 reactivated on P3-R031; new SEG-08, MPD-16..21, CLI-05; removed validator codes dropped | C2 | resolved |
| D-09 | Part 13: 15 features without statements | Traced through `feature_ids`; 83 of 85 features homed in Parts 2–4 have an active statement; `ll-multicast` and `fast-switching` have no requirements yet | C1 | resolved (2 wait for Part 4 text) |
| D-10 | Part 13: 6 untraced statements | `feature_ids` set (dynamic-mpd-live, chunked-transfer, mpd-minimum-update-period, service-description, segment-based-mpd-updates; P12-3-MAN-01 since retired) | C1 | resolved |
| D-11 | Part 13 Q3: are multi-requirement statements intended | Yes (one check can verify a group); rows per requirement share the statement ID; consistency checked | C1 | resolved |
| D-12 | Parts 5, 7, 8, 9 mapping clauses | Feature-level experimental statements (P12-5-*, P12-7-*, P12-8-*, P12-9-*, 24 in all) added to the mapping tables; they become agreed/editor-resolved only when those parts have requirement inventories | C1, C3 | resolved; inventories in `handoff-p12.md` |

| D-13 | Part 2 0.4 / Part 4 0.6 reconciliation (`handoff-p24-to-p12.md`, `p2-p4-consistency.md`) | `sync`: new P12-2-MPD-82 (P2-R206), P12-2-CLI-27/28 (P2-R207/R208), P12-4-CLI-73 (P4-R269); revisions for P2-R169, P4-R016, R020, R068, R094, R208, R254, R258, R260, R261; retired P12-4-CLI-01..03 → P12-2-CLI-19..21, MPD-28 → P12-4-MPD-62, MPD-40 → P12-2-MPD-68, MPD-76 → P12-2-MPD-66, XV-41 → P12-2-XV-25, MPD-78 → P12-2-MPD-64, XV-42 → P12-2-SEG-04, SEG-08 → P12-2-SEG-03. Availability codes moved from P12-4-MPD-12 (P4-R020, now time shift buffer only, not checked) to P12-2-MPD-57/82 with the Part 4 codes. P12-2-MPD-22 note: combining `$Number$` and `$Time$` is open in Part 2, a check does not reject it. Spec text: P4-R084 → P4-R208, P4-R098 → P2-R181 (with P2-R175, R176, R178..R181), availability row now normative | C5 | resolved |

## Counts (revision 0.8, before the Part 2 0.4 / Part 4 0.6 update; current counts in Annex A)

479 statements (302 at e6ab8a1; 177 added; 24 retired; 35 active statements at revision 2 or
higher). Active: 362 agreed, 66 editor-resolved, 27 experimental. Tool coverage of the 455 active
statements (campaign 8 mapping): both tools 83, Conformance Software only 6, dashcheck only 13,
neither 71, outside automated validation 170, not assessed 112.
