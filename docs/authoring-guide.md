# DASH-IF IOP v5 authoring guide

How to edit, build and review the parts of the **DASH-IF Interoperability
Guidelines, Version 5 (IOP v5)**.

The [README](../README.md) shows the folders of the repository. All commands run
from the repository root.

---

## Status of the parts

- Title, status and published version of every part: [`publication/parts.yaml`](../publication/parts.yaml).
- How each text compares with its published version: [reconciliation matrix](publication/reconciliation-matrix.md).
- What Parts 2, 3, 11, 12 and the feature inventory still need: [maturity assessment](reconciliation/maturity-parts-2-3-11-12-13.md).

---

## Building

Build the 12 parts and the feature-inventory companion into `dist/`:

```powershell
.venv\Scripts\python publication/tools/build_all.py --template --out dist
```

`--template` uses the publication layout; see [`publication/template.md`](publication/template.md).

Build one part in place:

```powershell
./build.ps1 part02-core-cmaf
```

---

## Local setup

```powershell
python tools/env/setup_env.py
```

This creates `.venv`, installs the hash-locked dependencies and registers the
DASH-IF Bikeshed boilerplate. Python 3.12 or later is required. See
[`building.md`](building.md) for Linux, updates and troubleshooting.

---

## Authoring rules

- For a part with a published version, that version is the baseline. Keep its
  requirements, clause numbers and errors. Record errors and new ideas separately,
  as described in the [reconciliation guide](reconciliation/README.md).
- Style, order of clauses, figures and tables: see the style rules in
  [`publication/template.md`](publication/template.md).
- Set `Date` in the `.bs` file when the text changes.
- Edit `.bs` and `.inc.md` source files, not generated HTML.
- Every `.bs` file must have `!Repository:`, `!Issue Tracking:`, and
  `!Document Status:` custom metadata fields.
- Every section that has subsections must **not** have hanging paragraphs.
  Add `### General ### {#section-id-general}` if needed.
- Modal keywords (`shall`, `should`, `may`) must be wrapped in
  `<span class=modal-keyword>` tags.
- `@schemeIdUri` values must reference the
  [DASH-IF Identifier Registry](https://dashif.org/identifiers/introduction/).
- `@codecs` strings must reference the
  [DASH-IF Codec Registry](https://dashif.org/codecs/introduction/).
- Images go in `images/`, `Images/`, or `Diagrams/` inside the part folder.
  Root-level PNGs in the part folder are also copied by `build_all.py`.

---

## Issue tracking

File issues at: https://github.com/Dash-Industry-Forum/IOPv5/issues

Use title prefix `[Part N]:` (e.g. `[Part 2]: Add SegmentTemplate table`).

After filing, assign the issue to the appropriate **per-part GitHub Project**
under the [Dash-Industry-Forum organization](https://github.com/orgs/Dash-Industry-Forum/projects):

| Part | Project name |
|------|-------------|
| 1 | Part 1: Overview, Architecture and Interfaces |
| 2 | Part 2: Core Principles and CMAF Mapping |
| 3 | Part 3: On-Demand Services |
| 4 | Part 4: Live and Low-Latency Services |
| 5 | Part 5: Ad Insertion and Content Replacement |
| 6 | Part 6: Content Protection and Security |
| 7 | Part 7: Video |
| 8 | Part 8: Audio |
| 9 | Part 9: Text (Subtitle) |
| 10 | Part 10: Events |
| 11 | Part 11: Additional Functionalities |
| 12 | Part 12: Conformance and Reference Tools |

---

## Older status reports

These describe the state of July 2026 and are kept for reference:

```text
rag/reports/iop-v5-authoring-status.md
rag/reports/project-status-update-2026-07-21.md
rag/reports/editorial-backlog.md
rag/reports/part05-f0010-issue-index.md
```

---

## Public/private content policy

Many corpus documents are access-controlled and intentionally gitignored.
Do **not** commit:

- Unpublished DASH-IF drafts
- Proprietary MPEG documents
- Text extracts, indexes or summaries of such documents
- Extracted binary images unless publication rights are confirmed

Published DASH-IF documents and MPEG publicly available documents may be
committed to `rag/corpus/published/` if their licence permits redistribution.
