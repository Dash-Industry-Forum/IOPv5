# Part 1: reconciliation with the published version 5.0.0

**Result:** the specification follows DASH-IF IOP-1 v5.0.0 (2022-06-23) again. All clauses, figures, tables and requirements are back, with the published numbers. Text about the maintenance of the document set was first kept in two new informative annexes, Y and Z; editor decision D3 (Campaign 12 supplement to ED-12) removed them from this web edition, because the published 5.0.0 does not have them. They are kept in the next technical edition of Part 1 (development candidate 5.1.0-draft.N, branch `campaign12/part01-next`).

| Check | Result |
|---|---|
| Clauses | 41 compared by the tool, all 41 present with the same number |
| Sentences with modal verbs | 46 compared by the tool: 46 identical, 0 changed, 0 missing (Campaign 12; the address of the IPR policy is the published one, see the [guide](../README.md)) |
| All words, clauses 1 to 7, Annexes A and X | Same words in the same order, apart from the entries in `differences.md` |
| Added text (`additions.csv`) | None since D3 (before: six sentences of Annexes Y and Z) |
| Clauses not in the published version | None since D3 |
| Figures | 2 of 2, original vector drawings from the PDF |
| Tables | 3 of 3, all cells |

The tool reports less than 100 % for clauses 5.1 and 5.3, because labels inside the figures count as text in the PDF. Nothing is missing there.

In `figures.csv`, "check" marks three sentences that only mention a figure or table.

## Sources

- Published: https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part1-v5.0.0.pdf (17 pages)
- Earlier draft: `specs/part01-overview/` at commit 637da81

## What is open

1. The shared IPR text, foreword and modal verbs clause now follow the published wording (differences 1 and 3 are closed).
2. `proposals.md`: five proposals with requirements (P1 to P5), newer references, and other additions.
3. `defects.md`: 34 entries. Most important: a wrong reference for Part 10 (D1), a lost name in Annex A (D2) and a missing table of extensions (D3).
4. Questions about the kept text, at the end of `differences.md`.
5. The editors have to confirm this comparison.

## Anchors

Since D3 the anchors of Annexes Y and Z (`#registries` and the anchors below it, `#document-status` and the anchors below it) are no longer in this web edition. They were never anchors of the published 5.0.0 PDF, but they are on the public preview page of Part 1, so links to them can exist. `publication/anchors/part01-overview.txt` therefore keeps them, and `publication/anchors/moved.yaml` forwards each of them: the registry anchors to clause 7 (`#dash-if-identifiers`), the Document Status, workflow and contributing anchors to `#change-history`. A page forwards only an id it does not have, so the development candidate, which keeps the annexes, is not affected. Links to them from other parts were changed (Part 11 and Part 13 to clause 7; the Document Status and Contributing lines of the `.bs` files name the development candidate).

Before D3 (record of the reconciliation): no anchor was removed. These moved to another clause or annex:

| Anchor | Before | Now |
|---|---|---|
| `#registries` and the anchors below it | Clause "DASH-IF Registries" | Annex Y |
| `#document-status` | Annex A | Annex Z |
| `#living-document`, `#document-workflow`, `#stable-dev-branches`, `#issue-reporting` | A.1 to A.4 | Z.1 to Z.4 |
| `#contributing`, `#contributing-pr` | A.5, A.5.5 | Z.5, Z.5.5 |
| `#change-history` | Clause "Change History" | Annex X |

The published Annex A has the anchor `#annex-interoperability-points`, and clause 7 has `#dash-if-identifiers`.

The new annexes have the letters Y and Z, because the last published annex is Annex X. The letters stay valid if a later version adds an Annex B.

## Typed references to change in other files

The links still work. Only the visible words are wrong. Nothing was changed outside Part 1.

| File | Line | Now | Correct |
|---|---|---|---|
| `specs/part02` to `part11` and `part13`, `.bs` file | 13 | "Annex A: Document Status" | "Annex Z: Document Status" |
| `specs/part02` to `part11`, `.bs` file | 15 | "Part 1 §1.4 Contributing and Reviewing" | "Part 1 Annex Z.5 Contributing and Reviewing" |
| `specs/part13-feature-inventory/*.bs` | 15 | "Part 1 Annex A.1.4 Contributing and Reviewing" | "Part 1 Annex Z.5 Contributing and Reviewing" |
| `README.md` | 111 | "Part 1 §1 for versioning" | "Part 1 Annex Z.1" |
| `README.md` | 153 | "Part 1 §4 (DASH-IF Registries)" | "Part 1 Annex Y" |
| `README.md` | 203 | "Part 1 §1.4 (Contributing and Reviewing)" | "Part 1 Annex Z.5" |
| `README.md` | 367 | "Part 1 §1.2 (Stable and Development Versions)" | "Part 1 Annex Z.3" |
| `docs/publication/architecture.md` | 87 | "Annex A.3" (twice) | "Annex Z.3" |
| `docs/publication/reconciliation-matrix.md` | 9, 64 to 77 | Part 1 clauses "missing"; "document workflow (Annex A)" | Update the status; "Annex Z" |
| `rag/reports/dash-if-iop-legacy-issues-analysis.md` | 44, 66, 73 | "§1.4", "§4", "§2 (Scope)" | "Annex Z.5", "Annex Y", "clause 1". A report of the past; may stay |
| `tools/archive/update_bs_metadata.py` | 4, 5, 65, 69 | "§1.3", "§1" | Archived tool; may stay |
| `README.md` | 73 | Part 1 version "0.3" | 5.0.0 edition, if the table follows `Revision` |

In Part 7, the line 13 link goes to `#document-status` of Part 7 itself, where the clause has no letter of its own. This needs a look by the Part 7 editor.
