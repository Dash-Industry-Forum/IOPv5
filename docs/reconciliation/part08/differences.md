# Part 8: remaining differences from the published version 5.1.0

Every word, number and table cell of the PDF from the foreword to Annex B was compared with the built HTML. These are the differences that remain. There is no agreed change and no new proposal in the text.

## Lines marked "changed" in requirements.csv

| Line | Clause | Class | Reason |
|---|---|---|---|
| R002 | IPR | identical since Campaign 12 | Address of the IPR policy: the web edition prints the published address, see the [guide](../README.md). |
| R076 | Table 5-6 | editorial | The identifier ending in "2012" is broken over two lines in the PDF ("20" and "12"). |

No line is "missing". The lines in `additions.csv` are the same two sentences.

## Table numbers

The template numbers the tables by clause, 4-1 to 4-5 and 5-1 to 5-10. All 15 numbers and titles are the same as in the PDF; this was checked in the printed web edition. The text uses the published numbers as links.

The tables in Annex A and Annex B have no caption in the PDF and none here.

## Other editorial differences

* 5.3.4.2: the second dash before "b_language_indicator" is removed.
* 5.5.4: missing spaces are added after `mpegh3daConfig()` and `MHAConfigurationBox()`. In several places a space is added before a reference number.
* 2.1: the space after the opening quotation mark in [11], [13], [14] and [15] is removed. The list numbers replace [1] to [19]; the reference link follows the title.
* 3.1: the terms are a definition list. The dash between term and definition is dropped.
* 5.3.4.2 and 5.2.2: bitstream field names are in code format; the PDF has normal type.
* Table 5-4: the header row, repeated after the page break in the PDF, is there once.
* Annex B: the empty last row of the table is dropped.
* 4.1 and 6: links to clauses show the clause title after the number.

## Shared front clauses

IPR text, foreword and modal verbs come from `specs/_boilerplate/ipr.inc.md`. They have the published words, except for the address of the IPR policy and the corrected typing error "pe mitted".
