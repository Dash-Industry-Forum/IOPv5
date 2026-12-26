# Part 7: differences from the published version 5.1.0

## Rows in requirements.csv

| Row | Clause | Difference | Class |
|---|---|---|---|
| R002 | IPR | Identical since Campaign 12: the web edition prints the published address, see the [guide](../README.md) | Resolved |
| R020 | 5.3, `Accessibility` | `@schemIdUri` corrected to `@schemeIdUri`; "IOPS Only" to "IOPs only" | Correction, #117 |
| R021 | 5.3, `Role` | `@schemIdUri` corrected to `@schemeIdUri` | Correction, #117 |
| R024, R026 | 5.4.1 | The PDF breaks the URN over two lines | Form only |

`@schemIdUri` does not exist in MPEG-DASH, so the correction does not change the requirement.

## Corrected citations

The PDF cites by number, and some numbers point to the wrong entry of its own list. The web edition cites the document that the text names (#116):

| Place | PDF | Web edition |
|---|---|---|
| 5.4.1, text next to R024 and R026 | [12] and [14] | ISO/IEC 23091-2 and ISO/IEC 13818-1 |
| 6.3.2 | CTA-5003-B [15] | CTA-5003-B |

## Errors of the web edition, corrected on 2026-12-21

An independent review of the changed sentences found these. They came from the conversion in #108.

- 5.3, `Accessibility`: the CEA-608 scheme was listed as a value of the Role scheme. It is again the second of the "two schemes", at the same level as the Role scheme.
- The numbers of Tables 1 to 6 had been replaced by "table below". The published numbers are back, as links.
- Caption of Table 4: the word "field" was missing. Table 6 had an empty third column.

## Annex A (Campaign 12)

| Place | PDF | Web edition | Class |
|---|---|---|---|
| Annex A heading | "Annex A (informative): Change History" | Same heading. Until Campaign 12 the web edition had "Annex A (informative)" with two subclauses, an added "Document Status" (open topics) and "Change History". The added subclause was removed (FR-05) | Resolved |
| Change history, first row | Template row "&lt;Month year&gt; &lt;#&gt; &lt;Changes made are listed in this cell&gt;" | Left out | Form only (template residue) |
| Change history table | No caption | Caption "Part 7 Video - Change History" | Form only |
| 6.3.2, after Table 5 | "Note that Media Capabilities API does not provide ..." | Bikeshed note: "Note: Media Capabilities API does not provide ..." | Form only |

## Kept as published

All typed clause numbers, also the wrong ones (#111).
