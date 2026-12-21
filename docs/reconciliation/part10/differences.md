# Part 10: differences from the published version 5.0.0

No sentence of clauses 1 to 11 was added, removed or changed. No error of the published text was corrected (see `defects.md`).

| No. | Place | Published | Here | Class |
|---|---|---|---|---|
| 1 | Captions of Tables 6-1 and 7-1 (R015 and R072 in `requirements.csv`), 6-2 and 10-1 | Number typed in the caption: "Table 6-1 Recommended usage ..." | Number is generated | editorial |
| 2 | References to tables and examples | "Table 6-1", "Example 9-1" | The same words, as a link. The generated numbers are different, see below | editorial |
| 3 | 7.2.1 | "Same as 6.2.1." | Link that shows the number and the title: "§ 6.2.1 Dispatch mode selection" | editorial |
| 4 | Citations | [1] to [4], [i.1], [i.2] | [MPEGDASH], [ISOBMFF], [MPEGCMAF], [MPEGB18], [SCTE35], [SCTE214-1]. The lists in clause 2 keep the published order and wording | editorial |
| 5 | Lists marked with "-" (6.2.1, 7.3) | Dash | Bullet | editorial |
| 6 | 7.1, Table 7-1 | The sentence "Table 7-1 recommends ..." and the table stand between items 1 and 2 of the list | Same place; the list is interrupted and continues with 2 | editorial |
| 7 | Table 6-2, row `emsg.id` | Row is split over two pages | One row | editorial |
| 8 | Annex A | Table without a caption and with an empty last row | Caption "Change History"; no empty row | editorial |
| 9 | Contents, "Tables", "Examples" | Lists with page numbers | Contents are generated. There is no list of tables and of examples | editorial |
| 10 | Foreword | Between IPR and modal verbs | After the shared IPR clause, which includes the modal verbs | editorial |
| 11 | Examples 9-1 and 9-2 | XML in a box, with spaces at the ends of lines | Same characters and line breaks, without spaces at the ends of lines | editorial |

## Shared IPR clause

The disclaimer and the modal verbs clause come from `specs/_boilerplate/ipr.inc.md`, which is the same for all parts. It is not the text of Part 10 v5.0.0. Someone has to decide this for all parts together:

- **Lost paragraph:** "Note that technologies included in this document and for which no test and conformance material is provided, are only published as candidate technologies, and may be removed if no test material is provided before releasing a new version of this guidelines document. For the availability of test material, please check https://www.dashif.org."
- **Added:** a note with the address of the IPR declarations.
- **Changed:** "clause 3.2 of the ETSI Drafting Rules" is now "the ETSI Drafting Rules", without the link; "deliverables" is now "DASH-IF deliverables"; "third party rules" is now "third-party rules"; some commas; the link is https instead of http; "pe mitted" is "permitted".

## Numbers of tables and examples

| Published | Generated number |
|---|---|
| Table 6-1 | Table 1 |
| Table 6-2 | Table 2 |
| Table 7-1 | Table 3 |
| Table 10-1 | Table 4 |
| (change history) | Table 5 |
| Example 9-1 | Example 1 |
| Example 9-2 | Example 2 |

The text keeps the published numbers, so a reader sees "Table 6-1" in the text and "Table 1" in the caption; the link leads to the right table. Two ways to solve this: the template prints published numbers, or the text says "the table below" as in Part 7. This should be the same in all parts, so it was not decided here.

## Metadata

`Revision` is 5.0.0 and `Document Status` names the published version. The biblio entry DVBDASH was removed, because the published version does not cite it. ISO/IEC 14496-12 and ISO/IEC 23001-18 are cited without a date, so their entries have no date. For ISO/IEC 23000-19, also cited without a date, the existing entry (2024) was kept. "Edition" of ISO/IEC 23009-1: the PDF cites the 5th edition; the existing entry (2022) was kept.
