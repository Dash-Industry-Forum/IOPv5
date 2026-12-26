# Part 4: low-latency text compared with change request r8

> **Status 2026-12-24 (editor's candidate 0.5):** the questions and contradictions on this page are resolved by the editor directions of 2026-12-24; see `docs/editor-candidate/part04-resolution-log.md` for each item, its resolution and the remaining open questions. This page is kept as the record of the analysis.


Compared on 2026-12-21. Only the low-latency clause of Part 4 was compared. The general live clauses come from IOP v4.3 and were not part of this work.

## Result

The draft had lost most of the detailed requirements of r8. They are back, in the words of r8. Two groups of rules are not back, because r8 contradicts itself or the draft: `@availabilityTimeOffset` / `@availabilityTimeComplete`, and the computation of the presentation latency. The Working Group has to decide them ([P1 and P2](proposals.md)).

Part 4 has never been published as a part of IOP v5. r8 is an agreed change request, not a published part.

| Class | All r8 sentences: start | now | Definitions, service offering, client (9.X.3 to 9.X.5): start | now |
|---|---|---|---|---|
| identical | 14 | 72 | 13 | 60 |
| editorial | 46 | 65 | 25 | 42 |
| moved | 9 | 9 | 2 | 2 |
| weakened | 6 | 2 | 4 | 1 |
| strengthened | 1 | 1 | 1 | 1 |
| missing | 182 | 109 | 82 | 21 |
| **Total** | **258** | **258** | **127** | **127** |

77 sentences were restored: 64 in clauses 9.X.3 to 9.X.5, and 13 in the guideline clauses that those clauses refer to. Of the 109 missing sentences, 21 belong to clauses 9.X.4 and 9.X.5 (P1, P2, P5). The other 88 are in informative clauses.

A sentence counts as identical if the words are the same. Editorial means the same rule in other words, or a link instead of a clause number.

## Three statements that needed a correction

The [reconciliation matrix](../../publication/reconciliation-matrix.md) says that r8 requires chunks that do not overlap, and that the draft only recommends it. The inventory shows a different picture:

- **Chunks.** The general rule is `should` in r8 too (9.X.4.5, item 3). It was never changed. r8 has a `shall` only for one option of item 7. That option was missing and is back.
- **UTCTiming.** The `shall` inside `ProducerReferenceTime` was always there. The missing rule was the one for the MPD (9.X.4.2, item 2). It is back. The `should` is in the general live clause and stays.
- **SegmentTimeline.** Confirmed. The option was lost, and also `$Number$` for `@duration`. Both are back.

## Sources

- r8: `CR-Low-Latency-Live-r8.pdf`, 36 pages, 2020-03-27, status "Agreed". See [Status of r8 and r9](#status-of-r8-and-r9).
- Draft at 637da81. The requirement clauses have the same words as in the first import (dc02b53). Only markup changed. So the losses are as old as the import.
- GitHub issues with "[Part 4]" in the title. None of them asks for a removal of r8 rules.
- `rag/reports/`. `iop-v5-authoring-status.md` lists "Reconcile Low-Latency CR r8/r9 normative text" as open. `reconcile-low-latency-r8-r9.md` says that the core requirements are the same in r8 and r9.

Not available: Part 4 draft r1 (the source of the draft) and change request r9. A difference may still come from one of them.

## Status of r8 and r9

Checked on 2026-12-23 against public sources only.

- **r8 is public.** The CR "Low-latency Modes for DASH" (source Live TF, 2020-03-27) is at
  <https://dashif.org/docs/CR-Low-Latency-Live-r8.pdf>. Its SHA-256 is
  `0f2c2421ec2e231dff5cb96cc7ad0db13ebf8b36bdac93fc9d578f47b3781ad2`. The Web Archive has the same file from
  2020-09-28 on. The cover leaves the "rev" field blank; the name r8 comes from the file name.
- **Status "Agreed".** The X on the cover is in the box directly before "Agreed", not in the box before
  "Agreed in TF". The cover also calls the document technically frozen. DASH-IF lists the document under
  "Agreed Additions for Next Version" on its page of earlier versions. The IOP v5 page links it for Part 4 as
  "Prepublished v5 on Low-Latency Modes for DASH".
- **Not a published guideline.** DASH-IF says that published guidelines have gone through a community and an
  IPR review. No public record says that r8 went through the IPR review. No public record names the body that
  agreed it beyond the task force. The repository cites it as "Agreed change request r8". Its text can still
  change when it is integrated into Part 4. Comments on it are still open in Dash-Industry-Forum/Live
  (#67, #69, #71 to #73).
- **r9 is draft material.** No public copy of a change request r9 was found on dashif.org, on GitHub or in
  the Web Archive. The repository's records give it two different titles, and the file is not in this
  repository. Its agreement status is unknown. It is not the public L3D living document "Lower Latency,
  Startup and Switching for DASH" (2025). r9 is used for proposals only, never as a source of requirements.
- **Derived report.** `rag/reports/reconcile-low-latency-r8-r9.md` says that r8 numbers the low-latency clauses
  6.4.x. The public r8 uses 9.X throughout. The report probably compared another file. Its conclusion that the
  core requirements of r8 and r9 are the same is not used.

## When a rule was restored

1. No comment, change history entry, report or issue says that the change was wanted.
2. The text does not contradict other text of Part 4.
3. It is in r8 clauses 9.X.3 to 9.X.5, or in a guideline clause that they refer to (9.X.6.2.3, 9.X.6.2.8, 9.X.6.2.10).

Everything else is a question in `proposals.md`.

## Files

| File | Content |
|---|---|
| `requirements-r8.csv` | Every r8 sentence with a modal verb, a recommendation or a "mandatory" entry: page, draft text before and now, class before and now, action |
| `differences.md` | What was restored, how the words differ from r8, check of numbers and names |
| `proposals.md` | Questions for the Working Group, with both wordings |
| `defects.md` | Errors in r8 and in the draft examples |
| `figures.csv` | Figures and tables of r8 |
| `requirements.yaml`, `traceability.md` | Requirement inventory: every requirement sentence of Part 4 with a stable identifier, its source, classification, disposition, decisions and validator checks (`tools/reconciliation/requirements_inventory.py part04`) |
| `assessment.md` | Gaps and contradictions, with the consistency check against the Part 2 proposals |
| `conditional-resolutions.md` | What Part 4 says under each option of the open Part 2 decisions |
| `timing-model-coverage.md` | Each normative statement of the DASH-IF Timing Model and where Part 4 or Part 2 covers it |
| `v43-migration-gap.md` | How the live-service material of IOP v4.3 is reflected in Part 4 |
| `provenance.md`, `dashif-iop-v5-part4-draft-r1-images.md` | Source document, chunk ids and editorial notes of the migrated text, and the image manifest of the Part 4 draft r1 (moved out of `specs/` in Campaign 11) |

`compare_published.py` finds only 4 of the 27 headings it detects in this PDF, because r8 has another numbering. Its list of sentences was the starting point. The sentences, counterparts and classes were then assigned one by one. A script checked that every quoted r8 sentence is in the PDF text and every quoted draft sentence is in the built HTML. The cover page and the disclaimer are not in the inventory.

## Open

- The questions in `proposals.md`.
- The clause numbers of DVB-DASH (10.20, 10.20.6 to 10.20.8, 11.18.2.4) are those of r8. r8 cites the edition of February 2020, the draft lists the edition of 2024. The numbers were not checked.
- The annex numbers of ISO/IEC 23009-1:2020/Amd.1 (A.12.2, A.12.3) and all statements about ISO/IEC 23009-1 were not checked against the standard.
