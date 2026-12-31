# Part 4: gap and contradiction assessment

> **Status 2026-12-24 (editor's candidate 0.5):** the questions and contradictions on this page are resolved by the editor directions of 2026-12-24; see `docs/editor-candidate/part04-resolution-log.md` for each item, its resolution and the remaining open questions. This page is kept as the record of the analysis.


Status 2026-12-23. This page brings together the results of the Part 4 reconciliation: the
requirement inventory ([requirements.yaml](requirements.yaml), [traceability.md](traceability.md)),
the comparison with change request r8 ([README](README.md), [proposals.md](proposals.md)), the
[Timing Model coverage](timing-model-coverage.md), the [IOP v4.3 migration gap](v43-migration-gap.md)
and the [conditional resolutions](conditional-resolutions.md) for the open Part 2 decisions.

Nothing here is agreed. The Part 2 proposals (PC-P2-01 to PC-P2-08) and the Part 4 questions
(P1 to P11) are proposals for the Working Group. Sources are cited by status as described in
[Status of r8 and r9](README.md#status-of-r8-and-r9): r8 is an agreed change request, not a
published guideline; r9 is draft material and is not used.

## Inventory

The Part 4 text has 169 requirement sentences with stable identifiers (P4-R001 to P4-R173;
P4-R125, R127, R129 and R130 are retired, because their "may not" was an editorial "might not").

| Source of the sentence | Sentences | | Classification | Sentences |
|---|---:|---|---|---:|
| Change request r8 | 103 | | Migrated from the source | 100 |
| IOP v4.3 | 35 | | No source found (unsupported) | 37 |
| Timing Model | 35 | | Restriction of ISO/IEC 23009-1 | 19 |
| | | | Restates ISO/IEC 23009-1 | 17 |

Counts before the retirement of four sentences. Dispositions: keep 95, editorial 50, Working
Group decision 20, replace by a reference 6, informative 2.

## Gaps

1. **Requirements without a source (37).** Sentences that are in neither r8, v4.3 nor the
   Timing Model. They come from the draft. Most are restatements or reasonable restrictions; they
   are listed with `unsupported` in the traceability matrix and need a confirmation by the editors.
2. **Timing Model statements without a counterpart (23 missing, 10 partly).** 33 statements depend
   on D-P2-08 (the home of the Timing Model rules): 26 belong in Part 4 (MPD updates, identity of
   Periods, Adaptation Sets and Representations across updates, availability window), 7 in Part 2.
3. **IOP v4.3 live material (42 units).** 16 units are missing and 13 partly carried. 15 units are
   candidates for Part 4, among them the live-edge publish-time rules (4.3.6), the last Segment
   signalling (4.4.3.5, 4.4.3.6) and the robust-operation package (4.8.1, 4.8.2, 4.8.5, 4.8.6).
   Five units need a Working Group decision (4.4.3 `lmsg`, 4.7.2, 4.8.2, 4.8.6, 4.11.3).
4. **r8 rules not restored.** `@availabilityTimeOffset` / `@availabilityTimeComplete` for Chunked
   Adaptation Sets and the presentation latency computation (P1, P2), because r8 contradicts
   itself or the draft there.
5. **Not checked by any tool.** Rules that need several MPD snapshots, the Segments or a client
   (MPD update rules, `prft` and `emsg` boxes, client behaviour). Part 12 lists them as candidate
   checks.

## Contradictions

| # | Topic | Part 4 | Other source | Decision |
|---|---|---|---|---|
| C1 | UTCTiming presence | Live clause "should" (P4-R063); low-latency clause "shall" (P4-R083) | Timing Model "SHALL"; Part 2 baseline agrees with the Timing Model | D-P2-02 |
| C2 | UTCTiming schemes | Live clause six schemes; low-latency clause three | Timing Model four; PC-P2-02 four plus `http-ntp` for low latency | D-P2-02, P7 |
| C3 | Client without UTCTiming | Client "should" use its system clock (P4-R066) | Timing Model: client "SHALL NOT" use a method not listed in the MPD | D-P2-02 |
| C4 | `@availabilityTimeComplete` | Clients shall parse it (P4-R143); Segment Adaptation Sets shall not carry it (P4-R106) | Timing Model "SHALL NOT be used"; PC-P2-01 permits `false` for Chunked Adaptation Sets | D-P2-01, P11 |
| C5 | Gaps | "Gaps are possible" | Timing Model: no gaps or overlaps; Part 2 baseline: gaps signalled by ISO/IEC 23009-1 means | D-P2-03 |
| C6 | Negative `S@r` | Describes ISO/IEC 23009-1 semantics (no keyword) | Timing Model: only the last `S` element | D-P2-07 |
| C7 | Representation-level availability attributes | Shall not be defined (P4-R020) | r8 and ISO/IEC 23009-1 permit them | D-P2-01, P1 |
| C8 | `$Number$ and $Time$` | P4-R101 copies r8 literally | r8 elsewhere: either `$Number$` or `$Time$` | P3 |

C6 is a broader description rather than a conflicting rule. A further contradiction (Period
connectivity) is inside baseline Part 2 and does not affect Part 4.

## Defects corrected without a change in meaning

- Example MPDs: all Part 4 examples are valid against the MPD schema, 5th edition (primary) and
  6th edition. The intentional negatives keep only their intended errors.
- Informative examples: the livesim2 availability time offsets were larger than the Segment
  duration; `utc_direct` was replaced by a permitted scheme; FFmpeg values were aligned with the
  text (editor proposal, r8 P8). The changed livesim2 URLs were checked; the FFmpeg command lines
  were not re-run.
- Prose: "may not" in the sense of "might not" (4 places), a split "shall not" (3), `@wallClockTime`
  spelled as in the schema (3).

## Proposed editorial changes (editors to confirm)

- Replace P4-R004 and P4-R005 (Period start and duration) by a reference to Part 2.
- Add the Part 2 bibliography entry, so that Part 4 can refer to Part 2 clauses.
- Mark or reword the unmarked "must not" in the live clause and the "It is recommended" sentences.
- Write `true` instead of `TRUE` for `Resync@marker` (an `xs:boolean`).
- Check the citation "ISO/IEC 23009-1:2020/Amd.1" against the edition that IOP v5 cites.

## Validator

`tools/validation/validate_part4_live_mpd.py` checks 23 finding codes that map to Part 4
identifiers; each finding names them. An independent review found the mapping correct and
reported false results for format tags, inherited segment information, Period-level
`@availabilityTimeOffset`, a double report and Representation-level `@presentationTimeOffset`;
these are fixed, with a chunked low-latency example that covers them. Findings that do not come
from a Part 4 requirement name their basis (schema or plausibility check). UTCTiming beyond the
existing warning, `@availabilityTimeComplete` and Representation-level availability attributes
are not checked until D-P2-02, D-P2-01 and P1 are decided.

## Consistency with the Part 2 proposals

Checked on a temporary integration of the Part 2 and Part 4 campaigns (not for review):

- All gates pass on the combined tree: strict builds, 106 of 106 MPD examples as expected, schema
  results as expected under both editions with no defect left, both requirement inventories
  consistent.
- The Part 4 positive examples pass all Part 2 rules. The Part 4 negatives for P4-R004 and P4-R016
  are also rejected by the Part 2 validator: the rules are duplicated, which supports replacing
  them by a reference to Part 2.
- The Part 2 low-latency example does not signal the low-latency profile. With the profile added,
  Part 4 would require a UTCTiming inside its ProducerReferenceTime (P4-R096) and recommend
  Resync, LeapSecondInformation and MPD validity events. Part 2 examples are not meant to be
  Part 4 services, but the example should either name the profile and satisfy Part 4, or say
  that it does not.
- MPD schema, 6th edition: `ServiceDescription@id` becomes required. The Part 4 examples already
  set it; the Part 4 text does not mention it.
