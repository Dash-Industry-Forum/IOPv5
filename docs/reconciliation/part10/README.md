# Part 10: Events and Timed Metadata

`specs/part10-events/` now has the complete text of DASH-IF IOP-10 v5.0.0 (2023-01, published 26 January 2023, 19 pages): clauses 1 to 11, the front clauses and Annex A. The earlier draft text was replaced; it is kept in `proposals.md`.

Source: [DASH-IF-IOP-Part10-v5.0.0.pdf](https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part10-v5.0.0.pdf). No other source was used.

## Result of the comparison

```text
clauses: 59, in draft 57, same number 22; published words kept 99.3%
sentences with modal verbs: 123; identical 121, changed 2, missing 0
draft sentences not in the published version: changed 0, new 0
figure and table captions: 2, found 2, to check 0
```

- Clauses 57 of 59: the other two are the lists "Tables" and "Examples" after the contents.
- Same number 22: the numbers of 37 clauses are pictures in the PDF, so the tool does not see them. They were read from the page images. All 57 clause numbers and titles in the HTML are the same as in the PDF.
- The two changed sentences are captions. The tool counts the typed number "Table 6-1" or "Table 7- 1" as words.
- Words kept 99.3 %: the rest is typed table and example numbers, and terms and abbreviations that the tool does not read (see below). A second comparison of all words, numbers and punctuation from the executive summary to the annex found no difference except clause, list, table and example numbers and list marks. The strings in code font were compared too.

| | PDF | HTML |
|---|---|---|
| Tables with a caption | 4 (6-1, 6-2, 7-1, 10-1) | 4 |
| Change history table | 1, no caption | 1, with a caption |
| Examples | 2 (9-1, 9-2) | 2 |
| Figures | 0 | 0 |
| Images | 75 | 0 |

The 75 images are the logo on the cover, 37 clause numbers in the contents and the same 37 numbers in the headings. None has a formula, a symbol or a figure.

## How the checks were run

`publication/parts.yaml` does not enable the template for Part 10, so `--template` has no effect and the shared IPR clause takes number 1. For the check, the template was switched on from outside, without a change to the repository. With the template the clause numbers are those of the PDF; without it they are one higher.

## Open

1. The numbers of tables and examples differ: the text says "Table 6-1", the generated caption says "Table 1" (with the template) or has no number. See `differences.md`.
2. The title is still "Part 10: Events". The published title is "Events and Timed Metadata". It is in the `.bs` file and in `publication/parts.yaml`.
3. The abstract in the `.bs` file is not from the published version, and "Working Draft 0.4" is still the number of the earlier draft.
4. The errors in `defects.md`, above all D01 and D07.
5. The proposals in `proposals.md`, above all where the text on MPD validity expiration and on DASH Callback events belongs.
6. The editor has to confirm the comparison. The PDF names no editor.

## Anchors

Kept: `scope`, `doc-references`, `terms` (was all of clause 3, now 3.1), `mpd-events` (now clause 7), `timed-metadata` (clause 9), `timed-metadata-general` (9.1), `timed-metadata-timing` (9.2.2), `timed-metadata-signalling` (9.2.5), `change-history`.

Removed:

| Anchor | Suggested target |
|---|---|
| `events-overview` | `events-introduction` (clause 4) |
| `inband` | Clause on MPD validity in Part 4; or `inband-event-authoring` (clause 6), which has other content |
| `callback-events` | `dash-events-support` (clause 10) |
| `open-issues` | none |
| `mpd-event` (term) | `mpd-events` |
| `inband-event` (term) | `inband-event-authoring` |
| `timed-metadata-track` (term) | `timed-metadata` |

## References from other files

No file in the repository links to an anchor of this part, and none uses its three former terms. Links to the page itself (Parts 1 and 13) still work. These typed references no longer fit:

| File | Text | Problem |
|---|---|---|
| `specs/part05-ad-insertion/05-ad-insertion.inc.md`, line 1509 to 1513 | "The general DASH event model, including MPD events, inband events, and the `urn:mpeg:dash:event:callback:2015` scheme, is specified in Part 10" | Part 10 only lists the callback scheme in Table 10-1 and refers to ISO/IEC 23009-1 |
| `rag/reports/dash-if-iop-legacy-issues-analysis.md`, lines 39 to 41 | "Part 10 §3 (Update Signaling via In-Band Events)", "Part 10 §3", "Part 10 §2 (DASH Events Overview) and §3" | These clauses no longer exist. Issues #264, #259 and #233 are no longer answered by Part 10 |
| `rag/reports/dash-if-iop-legacy-issues-analysis.md`, line 64 | "Part 10 §4 (Timed Metadata Tracks) covers `@mimeType` but `@codecs` needs clarification" (#290) | Now clause 9.2.5, which does define `@codecs` |
| `docs/publication/reconciliation-matrix.md`, "Part 10: Events" | Lists the clauses that are missing | Out of date with this conversion |

The Part 5 change history (version 0.13) says that IF-6 was aligned with the "Part 10 event guidance"; that guidance was the earlier draft.

## Tool

Three points in `tools/reconciliation/compare_published.py` (not changed here):

- `read_html` removes every element whose class contains `dfn-panel`. Bikeshed gives each `<dfn>` the class `dfn-paneled`, so all defined terms are lost. This is why "Terms" shows 93 % and "Abbreviations" 81 %.
- The caption pattern does not accept a space inside a number. "Table 7- 1" and "Table 10 - 1" are not in `figures.csv`; they were checked by eye. Captions of examples are never listed.
- An abbreviation "DASH-IF" at the start of a line is dropped as a running header.
