# DASH-IF IOP v5 Authoring Workspace

This repository is the DASH Industry Forum workspace for authoring, migrating,
building, and reviewing the multi-part **DASH-IF Interoperability Guidelines,
Version 5 (IOP v5)**.

The current authoring path is **Bikeshed-first**: each part is maintained as
Markdown/Bikeshed source and built to HTML. A Metanorma/AsciiDoc proof of concept
is being evaluated for possible DOC/PDF generation, but Bikeshed Markdown remains
the canonical source unless the project decides otherwise.

## Quick Links

| Resource | URL |
|----------|-----|
| Official publication | https://dashif.org/Guidelines/iop-v5/ |
| Issue tracker | https://github.com/Dash-Industry-Forum/IOPv5/issues |
| DASH-IF Identifier Registry | https://dashif.org/identifiers/introduction/ |
| DASH-IF Codec Registry | https://dashif.org/codecs/introduction/ |

## What is in this repository

```text
specs/                         specification sources
  _boilerplate/                shared IPR/modal-verbs text and diagram/table CSS
  part01-overview/             Part 1: Overview, Architecture and Interfaces
  part02-core-cmaf/            Part 2: Core Principles and CMAF Mapping
  part03-on-demand/            Part 3: On-Demand Services
  part04-live-low-latency/     Part 4: Live and Low-Latency Services
  part05-ad-insertion/         Part 5: Ad Insertion and Content Replacement
  part06-content-protection/   Part 6: Content Protection and Security
  part07-video/                Part 7: Video
  part08-audio/                Part 8: Audio
  part09-text/                 Part 9: Text (Subtitle)
  part10-events/               Part 10: Events
  part11-additional-technologies/
                               Part 11: Additional Functionalities
  part12-conformance-reference-tools/
                               Part 12: Conformance and Reference Tools
  part13-feature-inventory/    candidate informative companion (not a published part)

publication/                   everything needed to build and publish
  parts.yaml                   catalogue: versions and status of all documents
  template/                    page layout
  tools/                       build, link check, PDF, site assembly

tests/                         MPD example tests, MCP tests, executable examples
tools/                         environment setup, MPD validators, Metanorma export
docs/                          guides, publication plans, decisions, governance

rag/                           research support; never needed to build or publish
  sources.yaml                 source manifest
  corpus/, chunks/, indexes/   source documents and derived data (not in Git)
  features/, reports/          feature data and status reports
  tools/                       text extraction, index, search, comparison

mcp-server/                    MCP server for authoring assistants
archive/                       superseded documents kept for provenance
```

## Current part status

All 12 parts are in the Bikeshed authoring workspace as Working Draft documents.
The workspace also builds `part13-feature-inventory`, a candidate informative
companion document. It is not one of the 12 parts of the published architecture;
adding it would need Working Group agreement.
The publication infrastructure (CI workflow, `build_all.py`, shared boilerplate,
image copying) is operational.

| Part | Title | Published | Text in this repository |
|------|-------|-----------|--------|
| 1 | Overview, Architecture and Interfaces | 5.0.0 | Follows the published version; new informative annexes Y and Z |
| 2 | Core Principles and CMAF Mapping | – | Working draft |
| 3 | On-Demand Services | – | Working draft |
| 4 | Live and Low-Latency Services | – | Working draft; low latency reconciled with change request r8 |
| 5 | Ad Insertion and Content Replacement | 5.0.0 | Follows the published version |
| 6 | Content Protection and Security | 5.1.0 | Follows the published version |
| 7 | Video | 5.1.0 | Follows the published version |
| 8 | Audio | 5.1.0 | Follows the published version |
| 9 | Text | 5.0.0 | Follows the published version |
| 10 | Events and Timed Metadata | 5.0.0 | Follows the published version |
| 11 | Additional Functionalities | – | Outline |
| 12 | Conformance and Reference Tools | – | Working draft |

The PDF is the DASH-IF specification until the part's editor has confirmed the web
edition. [`docs/reconciliation/`](docs/reconciliation/README.md) has the comparison,
the known errors and the open proposals for each part.

An older status report with checklists:

```text
rag/reports/iop-v5-authoring-status.md
```

## Authoring conventions

Each part follows this structure:

```text
specs/<part-folder>/
  <part-folder>.bs        Bikeshed metadata, bibliography, shared includes
  NN-*.inc.md             authored prose in Bikeshed-flavoured Markdown
  images/ or Images/      static images and triaged extracted images
  Diagrams/               Mermaid/PlantUML/draw.io sources where applicable
```

### Bikeshed metadata

Every `.bs` file uses the following custom metadata fields:

```
!Repository: <a href="https://github.com/Dash-Industry-Forum/IOPv5">Dash-Industry-Forum/IOPv5</a>
!Issue Tracking: File issues at <a href="...">IOPv5 GitHub</a>. Use label <code>Part N</code>.
!Document Status: Working Draft (x.y). See Part 1 §1 for versioning.
```

### Rules of thumb

- Edit `.bs` and `.inc.md` source files, not generated HTML.
- Keep source provenance in comments or `Issue:` notes when migrating from drafts,
  v4.3, MPEG, or other input documents.
- Use local RAG queries before adding normative technical text, and cite source
  ids/chunks in comments or issue notes where useful.
- Use `<table class="data"><caption>...</caption>` for data tables. Do **not**
  wrap data tables in `<figure>`.
- Use `<figure class="diagram">` only for actual diagrams/images. Do not hardcode
  `Figure 1:` in captions; Bikeshed auto-numbers figures.
- Modal keywords such as ***shall***, ***should***, and ***may*** are formatted
  consistently in authored spec text using `<span class=modal-keyword>...</span>`.
  Run `python publication/tools/wrap_modals.py` after broad edits to normalize
  modal-keyword presentation.
- Every section that has subsections **must not** have hanging paragraphs (text
  between the section heading and the first subsection heading). Add a
  `### General ### {#section-id-general}` subsection if needed.
- Cross-part references should eventually use stable anchors throughout the part
  set. This is an open editorial task; avoid inventing conflicting anchor names.
- Add examples where they clarify interoperability behaviour. Missing examples
  should be tracked as issues or in the relevant part's open-issues table.

## DASH-IF Registries

DASH-IF maintains two registries that are authoritative for identifiers and
codecs used in DASH-IF compliant services:

- **[DASH-IF Identifier Registry](https://dashif.org/identifiers/introduction/)**
  — `@schemeIdUri` values, profile URIs, and other string identifiers.
  Source: [Dash-Industry-Forum/Identifiers](https://github.com/Dash-Industry-Forum/Identifiers)
- **[DASH-IF Codec Registry](https://dashif.org/codecs/introduction/)**
  — `@codecs` strings and CMAF profiles.
  Source: [Dash-Industry-Forum/Codecs](https://github.com/Dash-Industry-Forum/Codecs)

To register a new identifier, use the
[DASH-IF Identifier Registration Form](https://docs.google.com/forms/d/e/1FAIpQLSfoMH4BL-1VwEpnVrYSnlvzwdO_7VAFeP1OfifxKW7nXVeWjg/viewform)
or file an issue at [Dash-Industry-Forum/Identifiers/issues](https://github.com/Dash-Industry-Forum/Identifiers/issues).

The published Part 1 (version 5.0.0, clause 7 "DASH-IF Identifiers") describes the
identifier catalogue. The fuller description and the registration workflow (Annex Y of
earlier drafts) are kept in the next technical edition of Part 1, a development
candidate; they are not part of the published version 5.0.0.

## Contributing and Reviewing

### Filing issues

All issues, bugs, and feature requests for DASH-IF IOP v5 should be submitted
through the single IOPv5 issue tracker:

```text
https://github.com/Dash-Industry-Forum/IOPv5/issues
```

Use the title prefix `[Part N]:` to identify the relevant part
(e.g. `[Part 2]: Clarify @timescale requirement`).

After filing, assign the issue to the appropriate **per-part GitHub Project**:

| Part | Project |
|------|---------|
| 1 | [Part 1: Overview, Architecture and Interfaces](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+1) |
| 2 | [Part 2: Core Principles and CMAF Mapping](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+2) |
| 3 | [Part 3: On-Demand Services](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+3) |
| 4 | [Part 4: Live and Low-Latency Services](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+4) |
| 5 | [Part 5: Ad Insertion and Content Replacement](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+5) |
| 6 | [Part 6: Content Protection and Security](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+6) |
| 7 | [Part 7: Video](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+7) |
| 8 | [Part 8: Audio](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+8) |
| 9 | [Part 9: Text (Subtitle)](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+9) |
| 10 | [Part 10: Events](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+10) |
| 11 | [Part 11: Additional Functionalities](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+11) |
| 12 | [Part 12: Conformance and Reference Tools](https://github.com/orgs/Dash-Industry-Forum/projects?query=Part+12) |

All projects are under the [Dash-Industry-Forum organization](https://github.com/orgs/Dash-Industry-Forum/projects).

### Submitting pull requests

1. Fork the IOPv5 repository.
2. Create a branch from `main` with a descriptive name.
3. Edit the relevant `.inc.md` or `.bs` files in `specs/`.
4. Build locally to verify (see below).
5. Submit a pull request against `main`. Reference the issue(s) the PR addresses.

### Review phases

- **Working Draft**: file issues or PRs at any time.
- **WG Review**: WG members review the release candidate; file issues or PRs.
- **Community Review**: anyone may file issues with label `Community Review`.

The full workflow is in Annex Z.5 (contributing and reviewing) of the next technical
edition of Part 1, a development candidate; it is not part of the published version 5.0.0.

## Local setup

From the repository root:

```powershell
python tools/env/setup_env.py
```

This creates `.venv`, installs the hash-locked dependencies and registers the
DASH-IF Bikeshed boilerplate. Python 3.12 or later is required. See
[`docs/building.md`](docs/building.md) for Linux, updates and troubleshooting.

## Building locally

Build all parts into `dist/`:

```powershell
.venv\Scripts\python publication/tools/build_all.py --out dist
```

Build one part in place:

```powershell
./build.ps1 part02-core-cmaf
```

Open the result:

```text
dist/index.html
```

The generated `dist/` directory and `specs/**/*.html` files are build outputs and
are gitignored.

## Publication checks

Run before committing:

```powershell
.venv\Scripts\python publication/tools/check_links.py
.venv\Scripts\python publication/tools/build_all.py --out dist --die-on warning
.venv\Scripts\python tests/run_mpd_tests.py
.venv\Scripts\python tests/test_mpd_schema.py
.venv\Scripts\python tests/test_requirements_inventory.py
.venv\Scripts\python tests/test_mcp_server.py
```

`check_links.py` checks authored sources for broken local links and images,
duplicate headings, and modal-keyword counts. The strict build is the same gate
that pull requests must pass. The two test runners cover the MPD examples and the
MCP server.

## RAG / migration tooling

The local RAG flow is offline-first and provenance-oriented:

```powershell
python rag/tools/build_inventory.py
python rag/tools/extract_text.py
python rag/tools/extract_images.py
python rag/tools/chunk.py
python rag/tools/build_index.py
python rag/tools/query.py "SegmentTemplate SegmentTimeline" --part part02-core-cmaf
python rag/tools/delta_report.py dashif-iop-v4-3 dashif-iop-v5-part2-draft
```

Many corpus documents are access-controlled and intentionally gitignored. Do not
commit unpublished DASH-IF drafts, proprietary MPEG documents, or extracted
binary images unless publication rights are confirmed.

## Previews and publication

- **Preview:** every pull request builds all documents. Open the run of "Build and
  test" and download `preview` (start with `index.html`) or `site` (the complete site;
  serve it with `python -m http.server`). You can also start the workflow by hand for
  any branch. A preview never changes the public site.
- **Publication:** merging does not publish. The public site changes only through the
  workflow "Release the public site", started by hand from `main` and approved by a
  reviewer. See [`docs/publication/safety.md`](docs/publication/safety.md).
- **Versions and status:** each part has its own version. See
  [`docs/publication/architecture.md`](docs/publication/architecture.md).

## Metanorma / AsciiDoc experiment

A proof-of-concept converter is under:

```text
tools/metanorma/bikeshed_to_adoc.py
```

The intended model is:

```text
Bikeshed Markdown source  ->  generated AsciiDoc  ->  Metanorma HTML/DOC/PDF
```

Bikeshed Markdown remains canonical. Generated AsciiDoc should not become a
second edited source of truth unless the project explicitly changes policy.

## Issue tracking

Use GitHub issues for migration and editorial work. Recommended title format:

```text
[Part 2] Complete SegmentTemplate parameter table
[Part 11] Migrate trick-mode text from v4.3 clause 3.2.9
```

## Status reports

Current status and remaining tasks:

```text
rag/reports/iop-v5-authoring-status.md   ← primary status (2026-07-28)
rag/reports/project-status-update-2026-07-21.md
rag/reports/editorial-backlog.md
rag/reports/part05-f0010-issue-index.md
```

The `iop-v5-authoring-status.md` report contains:
- Per-part done/remaining checklists for all 12 parts
- Infrastructure status table
- Cross-cutting remaining tasks (high/medium/low priority)