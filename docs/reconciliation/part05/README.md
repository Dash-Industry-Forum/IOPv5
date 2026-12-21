# Part 5: comparison with the published version 5.0.0

The specification text is now the published text of version 5.0.0, word for word. The part is not "Published" in HTML: its editor has not confirmed this comparison yet.

## Sources

- Published version: `DASH-IF-IOP-Part5-v5.0.0.pdf`, 41 pages (address in `publication/parts.yaml`)
- Earlier draft: `specs/part05-ad-insertion/05-ad-insertion.inc.md` at commit `637da81`

## Result

| Check | Earlier draft | Now |
|---|---|---|
| Published words kept | 31.9 % | 95.9 % |
| Sentences with a modal verb (260 published) | 36 identical, 85 changed, 139 missing | 253 identical, 5 changed, 2 missing |
| Clause numbers (build with `--template`) | – | all numbered clauses as published |
| Figures | 7 redrawn, with other content | 7 originals |
| Tables | 4 rebuilt, 1 as plain example | 5 as published |

The 2 "missing" and 5 "changed" sentences are present; `differences.md` explains each of them. The missing words are mainly labels inside figures, defined terms that the tool skips, and the list of tables.

A second comparison looked at every character except spaces (letters, case, numbers, punctuation), including the XML in Table 3 and all table cells. It found no difference in the numbered clauses apart from the points in `differences.md`. All 51 citations point to the same reference as in the PDF. Figures, tables and layout were compared by eye.

No text of the draft was kept as new informative text, so there is no new annex. It is in `proposals.md`.

## Files

- `clauses.csv`, `requirements.csv`, `additions.csv`, `figures.csv`: output of the tool. The nine "check" rows in `figures.csv` are sentences that mention a figure or a table, not captions
- `differences.md`: remaining differences
- `defects.md`: errors in the published text
- `proposals.md`: text that was only in the draft

## Anchors

Clauses with the same subject keep their anchor. `terms` is now clause 3.1 and `symbols-abbreviations` is clause 3.3.

Removed, with a possible target for a redirect:

| Removed | Target |
|---|---|
| `terms-general` | `terms` |
| `ad-architectures-general` | `ad-architectures` |
| `ad-interfaces-general` | `ad-interfaces` |
| `requirements` | none |
| `open-issues` | none |

No other part links to an anchor in Part 5.

## Open

1. The editor of Part 5 confirms the comparison.
2. The Working Group decides on `proposals.md` and `defects.md`.
3. Title: the PDF says "Ad Insertion in DASH", the repository says "Ad Insertion and Content Replacement" (`publication/parts.yaml`).
4. Other parts name things in Part 5 that do not fit:
   - Part 10 refers twice to a section "IF-3 Opportunity Metadata and SCTE-35 MPD Events". The published title is "IF-3: Ad Avail Signalling".
   - Part 12 expects tests for IF-7 URL parameters and remote Periods. The published clause 5.9 is informational only.
5. The tool `compare_published.py` skips defined terms: it drops every element with a class that contains `dfn-panel`, and this also matches `dfn-paneled`. With an exact match on the class, the terms in 3.1 and 3.3 compare as identical.
6. Printed from a browser (Edge), the last row of Table 4 overlaps the next line, and the header row of a table repeats above the key. On the screen the tables are correct.
