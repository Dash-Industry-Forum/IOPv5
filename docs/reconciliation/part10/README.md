# Part 10: Events and Timed Metadata

`specs/part10-events/` now has the complete text of DASH-IF IOP-10 v5.0.0 (2023-01, published 26 January 2023, 19 pages): clauses 1 to 11, the front clauses and Annex A. The earlier draft text was replaced; it is kept in `proposals.md`.

Source: [DASH-IF-IOP-Part10-v5.0.0.pdf](https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part10-v5.0.0.pdf). No other source was used.

## Result of the comparison

```text
clauses: 63, in draft 63, same number 26; published words kept 93.3%
sentences with modal verbs: 131; identical 129, changed 2, missing 0
draft sentences not in the published version: changed 0, new 0
figure and table captions: 4, found 4, to check 0
```

- Same number 26: the numbers of 37 clauses are pictures in the PDF, so the tool does not see them. They were read from the page images. All clause numbers and titles in the HTML are the same as in the PDF.
- The two changed sentences are captions. The address of the IPR policy (R002) is identical since Campaign 12, see the [guide](../README.md). The tool counts the typed number "Table 6-1" or "Table 7- 1" as words.
- Words kept 93.3 %: the rest is the IPR text, see the note in the [guide](../README.md), and typed table and example numbers. A second comparison of all words, numbers and punctuation from the executive summary to the annex found no difference except clause, list, table and example numbers and list marks. The strings in code font were compared too.

| | PDF | HTML |
|---|---|---|
| Tables with a caption | 4 (6-1, 6-2, 7-1, 10-1) | 4 |
| Change history table | 1, no caption | 1, no caption |
| Examples | 2 (9-1, 9-2) | 2 |
| Figures | 0 | 0 |
| Images | 75 | 0 |

The 75 images are the logo on the cover, 37 clause numbers in the contents and the same 37 numbers in the headings. None has a formula, a symbol or a figure.

## How the checks were run

The CSV files were made on 2026-12-21 with `compare_published.py` from the build with `--template`. In a build without it, the IPR text is clause 1 and every clause number is one higher.

## Open

1. The abstract in the `.bs` file is not from the published version, and "Working Draft 0.4" is still the number of the earlier draft.
2. The errors in `defects.md`, above all D01 and D07.
3. The proposals in `proposals.md`, above all where the text on MPD validity expiration and on DASH Callback events belongs.
4. The editor has to confirm the comparison. The PDF names no editor.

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
| `rag/reports/dash-if-iop-legacy-issues-analysis.md`, lines 39 to 41 | "Part 10 §3 (Update Signaling via In-Band Events)", "Part 10 §3", "Part 10 §2 (DASH Events Overview) and §3" | These clauses no longer exist. Issues #264, #259 and #233 are no longer answered by Part 10 |
| `rag/reports/dash-if-iop-legacy-issues-analysis.md`, line 64 | "Part 10 §4 (Timed Metadata Tracks) covers `@mimeType` but `@codecs` needs clarification" (#290) | Now clause 9.2.5, which does define `@codecs` |

## Tool

One point is open in `tools/reconciliation/compare_published.py`: an abbreviation "DASH-IF" at the start of a line is dropped as a running header.
