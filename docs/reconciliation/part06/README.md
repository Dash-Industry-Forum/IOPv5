# Part 6 (Content protection): comparison with version 5.1.0

**Result:** the text follows the published version 5.1.0, with the same clause order and clause numbers. All 143 sentences with modal verbs are identical. The figures are the published drawings. The editor has not yet confirmed the comparison.

| Source | |
|---|---|
| Published version | DASH-IF IOP-6 V5.1.0 (2025-12), [PDF](https://github.com/user-attachments/files/24056674/DASH-IF-IOPv5.1.0-Part6.pdf), 26 pages |
| Earlier draft | `specs/part06-content-protection` at commit 637da81 |
| Compared on | 2026-12-21, with `compare_published.py`, a comparison of the full text word by word, and by eye for figures and layout |

Files: [differences](differences.md), [defects in the published text](defects.md), [text and drawings moved out](proposals.md), and the four CSV files.

## What was changed

- Restored: executive summary, Introduction, clause 2 (References), 3.2 (Symbols), Annex A (it was clause 5.5) and Annex B.
- Restored: the published wording where the draft had corrected or shortened it, and the published example values. In the draft, two PlayReady `cenc:pssh` values had lost one letter each, and one `Representation` element had no end tag.
- The bibliography has the editions that the PDF names.
- Moved to [proposals.md](proposals.md): three notes on DVB-DASH, "Migration Notes", "Open Issues and Work Items", and the draft rows of the change history.
- `Revision` is 5.1.0. The document status names the published version; the old draft number 0.1 is removed.

## How the numbers were checked

`publication/parts.yaml` does not enable the template for Part 6, so `build_all.py --template` has no effect here. The comparison used a build with the template switched on by a temporary script outside the repository. There all 44 clause numbers are the same as in the PDF. In the normal build the IPR clause has number 1, so every clause number is one higher.

The CSV files come from the corrected `compare_published.py` of the branch `restructure/repository-layout`, which no longer drops defined terms.

## Anchors

- Kept: all anchors of clauses 1 to 11. `XMLSchema` is now Annex A, `change-history` is Annex B.
- Removed: `migration-notes`, `open-issues`, `biblio-dvbdash`.
- New: `exec_summary`, `introduction`, `doc-references`, `normative-references`, `informative-references`, `Symbols`, `fig-core-elements`, `fig-client-architecture`, `fig-key-hierarchy`.

## Figures

The three files `Images/part06-*.svg` were cut out of the PDF as vector graphics, pages 8 and 21. Empty text-box images were removed. The result was compared with the PDF by eye, side by side.

## Source files that no page uses

They were not deleted. The build copies both image folders to the output.

- `01-intro.inc.md`, `10-general.inc.md`, `40-license-request-model.inc.md`, `60-client-workflows.inc.md`, `80-misc.inc.md`, `90-enhanced-clear-key.inc.md`, `biblio.json`
- `Diagrams/`: all 16 files
- `Images/`: every file except `part06-*.svg`

## Open

1. The editor confirms the comparison.
2. The Working Group decides on the [proposals](proposals.md) and the [defects](defects.md).
3. Enable the template for Part 6 in `publication/parts.yaml`.
