# Part 6 (Content protection): comparison with version 5.1.0

**Result:** all 143 sentences with modal verbs are in the draft: 125 identical, 18 with small differences, none missing. The draft is **not yet complete**: the executive summary and clause 2 are missing, two example values are damaged, and the three figures are older drawings. This work was limited to the points under "Changed"; the rest is listed and not corrected.

| Source | |
|---|---|
| Published version | DASH-IF IOP-6 V5.1.0 (2025-12), [PDF](https://github.com/user-attachments/files/24056674/DASH-IF-IOPv5.1.0-Part6.pdf), 26 pages |
| Earlier draft | `specs/part06-content-protection` at commit 637da81 |
| Compared on | 2026-12-21, with `compare_published.py`, a word-by-word comparison of the full text, and by eye for figures |

Files: [differences](differences.md), [defects in the published text](defects.md), [text moved out](proposals.md), and the four CSV files.

## Changed

- `Revision` is 5.1.0. The document status names the published version 5.1.0; the old draft number 0.1 is removed.
- The Introduction is restored. The whole clause was missing, not only one sentence, so all of it was taken from the PDF.
- The two published rows were added to the change history. The two draft rows stay.
- Three notes on DVB-DASH, their bibliography entry and clause 12, "Migration Notes", are now in [proposals.md](proposals.md). Clauses 13 and 14 became 12 and 13.

Anchors: `migration-notes` and `biblio-dvbdash` removed, `introduction` new.

## Clause numbers

The numbers match the PDF from clause 3 on only because the IPR clause has number 1 and pushes the Scope to 2. With the publication template the IPR clause has no number. All clauses would then be one too low, until clause 2, References, is added. The template is not enabled for Part 6 in `publication/parts.yaml`.

## Source files that no build uses

`part06-content-protection.bs` includes only `01-spec-text.inc.md` and `06-content-protection.inc.md`. These files in `specs/part06-content-protection` are not used by the text. They were not deleted.

- `01-intro.inc.md`, `10-general.inc.md`, `40-license-request-model.inc.md`, `60-client-workflows.inc.md`, `80-misc.inc.md`, `90-enhanced-clear-key.inc.md`
- `biblio.json`
- `Diagrams/`: all 16 files, 8 `.png` and 8 `.wsd`
- `Images/`: `AuthzTokenSharingAndSelection.graphml` and `.png`, `CapabilityNegotiation.graphml` and `.png`, `DASH-IF.png`, `KeyHierarchy-NightlyUpdates.graphml`, `SelectionAlgorithm-SystemConfigurations.graphml` and `.png`

The build copies both image folders to the output, also the files that no page shows. `Diagrams/DrmBigPicture.png` and `Diagrams/SoftwareComponents.png` are identical to the used files in `Images/`, so their `.wsd` files are probably the sources of the used figures.

## Open

1. Correct the lines marked "lost by mistake" in [differences.md](differences.md).
2. The editor confirms the comparison.
3. The Working Group decides on the [proposals](proposals.md) and the [defects](defects.md).
