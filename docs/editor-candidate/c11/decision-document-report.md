# Campaign 11 stream "decision document": report

Branch `campaign11/decision-document` from the integration head `dc8c258`. Documentation only: no
specification, tool, test or generated file changed. Nothing pushed, merged, deployed or filed.

## What changed

| Commit | Change |
|---|---|
| c8e712c | `EDITOR-DECISIONS-FINAL.md` (self-contained decision document: overview and answer sheet; Q1 to Q10 with quoted current text, alternatives, recommendation, before/after wording, consequences and what each blocks; the 38 recommendations as an approval table; mapping of the 55 identifiers; verification notes). `RECOMMENDATIONS-TABLE.md` and `RECOMMENDATIONS-TABLE.csv` (the table alone, UTF-8, all fields quoted). One-line pointer at the top of `EDITOR-REVIEW-PACKAGE.md` |
| (this commit) | This report |

## Key numbers

- Categories as in the package: 4 / 38 / 13 (in 10 questions); no category changed.
- Types of the 38, checked against `dc8c258...campaign11/recommendations`: 10 substantive technical
  (2.3, 2.6 to 2.10, 2.12 to 2.14, 2.17), 16 editorial (confirmations and deferrals included), 12
  publication/process. Kinds: 13 text changes on the branch, 4 in the publication stream, 12
  confirmations, 9 deferrals.
- Quotations: 25, compared byte for byte (CRLF normalised) at `dc8c258`, and for the published
  parts also at `87e50e9`: 33 comparisons, 0 mismatches. Re-checked in a throwaway worktree of
  c8e712c (removed).

## Findings for the coordinator

- A trial merge (`git merge-tree`) of `campaign11/recommendations` into `dc8c258` has 5 conflicts:
  `feature-inventory-review.csv`, `part12/crosswalk.csv`, Part 12 `02-catalogue-crosswalk.inc.md`,
  Part 12 `03-change-history.inc.md`, Part 13 `02-inventory-tables.inc.md`. Cause: Part 12 moved
  to 0.11 on integration (4b359f6, 0aa71d4) after the branch was cut from d672e08. Regenerate the
  generated files with the tools; place the branch's Part 12 row "0.10.1 (campaign 11)" after 0.11.
- `recommendations-commits.md` says all new statements of editor-resolved recommendations are
  experimental; P12-3-MPD-23 (2.7) is editor-resolved and an error (normative), as package 2.7
  implies.
- Q2 option ii as drafted in Campaign 10 conflicts with P4-R252 ("`Latency@referenceId` should be
  present" with several `@type` values); the document adds an exception clause and says so.
- Package Q8 names the Part 1 branch at 6fd2feb; the errata review and this document use 583a49b.

## Gates

`gates.sh` on the final head: 15 of 15 rc=0 (see the hand-back for the head). `check_links.py`: OK,
48 files, no issues.

## Open items

- The verification scripts are kept outside the repository with the shared assets of this stream
  (`campaign11/decision-document`, with `SHA256SUMS`).
- No PDF or Word rendering of the decision document was made in this stream.
