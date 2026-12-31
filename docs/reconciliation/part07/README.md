# Part 7 (Video): comparison with version 5.1.0

**Result:** the text follows the published version 5.1.0. Nothing is missing. It was converted and checked by hand in pull request #108; this comparison confirms it with the same tool as the other parts.

| | |
|---|---|
| Published version | DASH-IF IOP-7 V5.1.0, 24 November 2026; address in `publication/parts.yaml` |
| Clauses | All present with the published numbers. The CSV counts 5.5.2 twice, because its number and title are on separate lines in the PDF |
| Sentences with modal verbs | 73: 69 identical, 4 changed, 0 missing (Campaign 12) |
| Captions | 6 of 6, same numbers. The tool marks Tables 4 and 5 "check", because the PDF text of these captions is broken up; they were checked by eye |

[differences.md](differences.md) explains the 4 changed sentences and the corrections.

Campaign 12 (editor decision FR-05): the subclause "Document Status" of Annex A, which the published PDF does not have, was removed. Annex A is again "Annex A (informative): Change History", as in the PDF. The anchors `annex` and `document-status` lead to `change-history` (`publication/anchors/moved.yaml`). Its open topics are kept in [the work items](../../governance/part07-work-items.md).

Open editorial points of the published text are issues #111 to #117; see [the work items](../../governance/part07-work-items.md). The agreed content of v5.1.0 is not reopened.
