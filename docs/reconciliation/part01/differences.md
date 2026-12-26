# Part 1: remaining differences from the published version 5.0.0

Compared: the published PDF, pages 4 to 17, and the HTML built with `--template`. All sentences with modal verbs in clauses 1 to 7 and Annex A have the same words in the same order.

## Differences in the published content

| No. | Place | Difference | Class |
|---|---|---|---|
| 1 | IPR | Taken from the shared file `specs/_boilerplate/ipr.inc.md`. The last paragraph of the published disclaimer ("Note that technologies included in this document and for which no test and conformance material is provided, are only published as candidate technologies, ...") was missing there when this record was made; it was restored in commit 16c6ea5 ("Restore the published IPR text, foreword and modal verbs clause"), and the comparison of campaign 11 finds the sentence identical | Resolved (16c6ea5) |
| 2 | IPR | Commas, "permitted" for "pe mitted", "third-party rules", `https://` | Editorial, shared file |
| 3 | Modal verbs terminology | Shared file, too. The record said "the ETSI Drafting Rules" without "clause 3.2" and "DASH-IF deliverables"; the shared file now has the published wording ("clause 3.2 of the ETSI Drafting Rules", "deliverables"), restored in 16c6ea5 | Resolved (16c6ea5) |
| 4 | Foreword | The record said the Foreword came after "Modal verbs terminology". Since 16c6ea5 the shared file has the published order: Foreword, then Modal verbs terminology | Resolved (16c6ea5) |
| 5 | 5.2 | The table has the caption "Reference points of the DASH-based distribution architecture". The PDF has none (D4) | Editorial |
| 6 | Annex A | The table is Table 2, because numbers are generated. The PDF calls it "Table 1" (D4) | Editorial |
| 7 | Annex X | The table has a caption. Three empty rows are left out | Editorial |
| 8 | 5.1, 6 | References to clauses 5.2 and 7 are links that also show the clause title | Editorial |
| 9 | All | Citations show a short name instead of a number. The two reference lists keep the published order. The informative entries are numbered 1 to 10, not i.1 to i.10. A generated list and an index are added at the end | Editorial |
| 10 | 5.2 | The address of the CPIX guidelines is a link. In the PDF it is plain text | Editorial |
| 11 | 4 | Apostrophes in "element's" and "attribute's" are typographic; see also D34 | Editorial |
| 12 | 5.1 | The names of the components are also bold in the HTML, because they are marked as definitions. In the PDF they are only italic | Editorial |

Without `--template` the shared IPR clause has number 1, so every clause number is one higher.

## Additions

| No. | Place | Content | Class |
|---|---|---|---|
| 13 | Annex Y | DASH-IF Registries, from clause "DASH-IF Registries" of the earlier draft, without P1, P2, P3 and P6 | Removed (editor decision D3); kept in the Part 1 development candidate |
| 14 | Annex Z | Document status, workflow, issue reporting, contributing, from "Annex A" of the earlier draft, without P4 and P5 | Removed (editor decision D3); kept in the Part 1 development candidate |

Editor decision D3 (Campaign 12 supplement to ED-12): the two annexes are not in the published 5.0.0 PDF, so they are removed from this web edition and kept in the next technical edition of Part 1. Since then `additions.csv` has no row, and the web edition has no clause that the published version lacks. The rest of this section and the open questions below are the record of the annexes as they were; they now concern the development candidate.

Both annexes started with a note that they are new and informative. The words are those of the earlier draft. Only the numbers changed, and these sentences were added: the two notes, and four sentences that say that a proposal is with the Working Group (Y.1, Y.2.3, Y.4.3, Z.4).

`additions.csv` lists six sentences from these annexes. They describe a process: "recommended entry point" (Y.4.2), "can freely develop" (Z.3), "may be applied directly" (Z.5.3), "may submit feedback" and "if no substantive changes are required" (Z.5.4), "optional but recommended" (Z.5.5). None contains shall or should.

## Open questions about the kept text (now: the development candidate)

1. Y.1 calls the registries "authoritative" and Y.2.1 and Y.3.1 speak of "canonical" values. The published clause 7 only speaks of an online catalogue. This is no requirement, but the Working Group should confirm the words.
2. Z.1 and Z.3 say that drafts have versions 0.x and approved versions 1.x. The published parts use 5.x. `docs/publication/architecture.md` proposes other rules.
3. Z.2 and Z.3 describe a `stable` branch. According to `docs/publication/architecture.md` it was never created.
4. Z.1 says that the change history shows the status of a part. The change history is now the published one and shows only 5.0.0.
