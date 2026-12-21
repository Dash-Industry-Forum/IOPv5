# Part 5: remaining differences from version 5.0.0

There is no **agreed change**, no **new proposal** and nothing known as **lost by mistake** in the specification text. All differences below are **editorial**.

## Rows in `requirements.csv` that are not identical

| Row | Clause | Result | Reason |
|---|---|---|---|
| R009, R012 | 3.1 | missing | The text is there. The tool skips the defined terms (see README, point 5), and it reads several definitions as one sentence |
| R010, R011 | 3.1 | changed | Same reason |
| R164 | 5.6.5, Table 4, `@profiles` | changed | The narrow PDF cell breaks the values ("da shif", "201 9"). The line break is repaired |
| R185 | 5.6.5 | changed | Caption of Figure 6. The number is generated |
| R233 | 5.7.3 | changed | The list mark "ii." is generated, so the tool ends the sentence earlier |

## Differences in presentation

| Place | Published | Here | Reason |
|---|---|---|---|
| Title | Part 5: Ad Insertion in DASH | Part 5: Ad Insertion and Content Replacement | Title in `publication/parts.yaml`. Open point |
| Cover, version line | V5.0.0 (2021-11) | Metadata of the Bikeshed edition | Template |
| Contents, list of tables | Typed lists | Generated contents, no list of tables | Bikeshed does not make a list of tables |
| Intellectual Property Rights | Text in the PDF | Shared text of all parts | `specs/_boilerplate/ipr.inc.md` is not part of this comparison. The shared text also has a subclause "Modal Verbs Terminology", so the subject appears twice |
| 3.1 | "term – definition" | Definition list without the dash | Terms can be linked |
| 3.1, second "DASH ad resolver" | Entry like the others | Bold text without an anchor | A term can be defined only once |
| Citations | [1], [i.1] | [MPEGDASH], … | Named references. The order and numbers in 2.1 and 2.2 are kept |
| References at the end | – | Generated list | Bikeshed adds it. Titles and dates are those in 2.1 and 2.2 |
| Lists | "1)", "a)", "i." | "1.", "a.", "i." | Generated list marks. The first number of the list in 5.7.1 stays 3 |
| Figures and tables | Typed numbers | Generated numbers | Same numbers |
| Figures 1, 3 to 7 | Vector drawing | The same drawing as SVG | Lettering is stored as outlines, so it cannot be searched. The alternative text describes the figure |
| Figure 2 | Bitmap | The same bitmap | – |
| Annex A | Table | Table without caption | The PDF has no caption either |

References to wrong clauses, figures or tables are not linked, with one exception: "clause 5.6.7" is a valid number and is linked, although 5.6.5 is probably meant. See `defects.md`.

## Changes in the reference data (`part05-ad-insertion.bs`)

The earlier draft gave ISO/IEC 23009-1 the year 2022 and ISO/IEC 23000-19 the year 2024. The published version cites both without a year, so the years are removed. Web addresses that the published list does not have are removed too.
