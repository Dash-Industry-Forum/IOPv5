# Repository layout and restructuring

Status: approved by the project owner and carried out on the branch `restructure/repository-layout`. Not yet on `main`. The move details the direction of [ADR 0005](../decisions/0005-publication-previews-and-repository-layout.md).

## Goals

1. The name `rag-authoring-starter` disappears.
2. Four areas are separate: specifications, publication, tools, and RAG.
3. Publishing never needs the RAG area.

## New layout

| Folder | Content | Comes from (`rag-authoring-starter/`) |
|---|---|---|
| `specs/` | Specification sources | `specs/` |
| `publication/` | Catalogue, template, and `publication/tools/`: build, link check, PDF, site | `publication/`, `tools/publication/` |
| `tools/` | Environment setup, MPD validators, Metanorma export | `tools/env/`, `tools/validation/`, `tools/metanorma/` |
| `tools/archive/` | Three scripts that were used once | `tools/fix_*.py`, `tools/update_bs_metadata.py` |
| `tests/` | MPD and MCP tests, list of executable examples, low-latency smoke test | `tests/`, `rag/examples/`, `tools/ll_dash_smoketest.bat` |
| `rag/` | Source list, reports, feature inventory data, and `rag/tools/`: text extraction, index, search, comparison | `rag/`, `tools/ingest/`, `tools/rag/`, `tools/migration/`, `tools/features/` |
| `docs/` | Guides and decisions. The old README becomes `docs/authoring-guide.md` | `docs/`, `README.md` |
| `authoring/`, `dist-validation/` | Generated Metanorma files and a test page. Candidates for removal | the same |
| `mcp-server/`, `.github/` | Unchanged place, new paths inside | – |

Allowed dependencies:

```text
publication → specs            builds the documents
tools, tests → specs           check the examples
rag → specs                    reads and compares
mcp-server → all of the above
```

`specs/` and `publication/` depend on nothing in `rag/`. The build proves it: it also runs in a checkout without `rag/`, `mcp-server/` and `docs/`.

## Licensed documents

- The corpus and everything derived from it stay outside Git, as today. After the move they also leave the working folder; the RAG tools find them through `IOP_CORPUS_DIR`. This needs a small change in the RAG tools, separate from the move.
- Two documents are in public Git today:
  - `DASH-IF-IOPv5.0-Part8-DRAFT-20210701.docx`. Decided: kept in `archive/` for its history, not used as a source. The published Part 8 replaced it.
  - `rag/corpus/tutorials/DASH-Tutorial-MHV-2022.pdf`. The file has no licence statement. Do not distribute it further until its author has confirmed the rights.
- Deleting a file does not remove it from the Git history. Removing it from the history rewrites the repository and should be done only if there is a legal need.
- The 53 reports in `rag/reports/` discuss licensed documents. Someone who knows the licence terms should check them.

## Rehearsal result

| Check | Result |
|---|---|
| Moves | 313 files, all recognized by Git as unchanged renames |
| Path changes | 40 text files, in a second commit |
| Built documents | 114 files, identical to the build before the move, apart from the revision id |
| Links; MPD examples; MCP tests | 42 files OK; 45 of 45; 5 of 5 |
| Build and site without `rag/`, `mcp-server/`, `docs/` | 13 of 13 documents, 78 pages, no broken link |

The real move was also checked on Linux, with the same result. The RAG tools need the corpus and were not run.

Left for hand editing in the rehearsal, because a script gets them wrong. Done in the real move:

- `cd rag-authoring-starter` in `README.md` (4 places) and `AGENTS.md`, and other prose in the guides.
- The build workflow must also start on changes in `publication/`.
- Three specification texts name the old folder: Part 1 (A.5.5), Part 4 (low latency) and Part 13 (two links). This is an editorial change for the part editors.

## Steps

1. Preconditions: the plan and the layout prototype are approved, and #38 is settled. Pull request #108 is merged.
2. Announce a freeze of one day. Editors push their work.
3. Commit 1: only moves. Commit 2: only paths. Commit 3: hand edits.
4. Run all checks above on Windows and in the pull request on GitHub. Compare the built documents with the last build before the move.
5. Merge with a merge commit, not a squash. Otherwise Git no longer recognizes the renames and the file history breaks off.
6. Leave `rag-authoring-starter/README.md` with a pointer to the new place for one release.
7. Bring the move to `main` together with the next planned merge. It touches `specs/`, so today it would publish the site at once. Step 1 of the [migration plan](migration.md) must therefore come first.

Going back: revert the merge commit.

## Order with the other work

1. This move, 2. template rollout, 3. switch of the public site. The reconciliation of individual parts can start now, but pull requests that are open during the move have to be updated.

## Decision needed

1. May the generated Metanorma files and `dist-validation/` be deleted?
