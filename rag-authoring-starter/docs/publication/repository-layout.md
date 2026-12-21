# Moving production files out of `rag-authoring-starter/` (proposal)

This is a separate proposal. Nothing has been moved. It details the direction accepted in [ADR 0005](../decisions/0005-publication-previews-and-repository-layout.md).

## Target

| Now | Then | Content |
|---|---|---|
| `rag-authoring-starter/specs/` | `specs/` | Specification sources |
| `rag-authoring-starter/publication/` | `publication/` | Catalogue and template |
| `rag-authoring-starter/tools/publication/`, `tools/env/` | `tools/publication/`, `tools/env/` | Build and setup |
| `rag-authoring-starter/tests/` | `tests/` | MPD and MCP tests |
| `rag-authoring-starter/docs/` | `docs/` | Decisions and guides |
| `rag-authoring-starter/requirements.*` | `requirements.*` | Locked environment |
| `rag-authoring-starter/rag/`, `authoring/`, other tools | `research/` | Source list, reports, RAG tools |
| `rag-authoring-starter/rag/corpus/` and derived data (not in Git) | Outside the repository, `IOP_CORPUS_DIR` | Licensed documents |
| `mcp-server/` | unchanged | |

This differs from ADR 0005 in one point: RAG tools and reports go together into `research/`, so that `specs/`, `publication/` and `tools/` hold only what a publication needs.

## Size

About 300 tracked files move. 37 files mention `rag-authoring-starter`, 96 times in total: workflows, scripts, the MCP server, README and guides. One mention is in specification text (Part 1, A.5.5) and needs an editorial change.

## Steps

1. Merge or close the open pull requests that touch the folder, at least #108 and #38.
2. Announce a short freeze.
3. One commit with only moves, so that Git recognizes the renames. A second commit changes the paths.
4. Check: the HTML of all 13 parts is byte-identical to the build before the move, apart from the revision id. All tests pass from a fresh clone, on Windows and Linux.
5. Keep `rag-authoring-starter/README.md` with a pointer to the new location for one release.

Going back is a revert of the two commits.

## When

After #108 is merged and before the template is rolled out to all parts. That way each specification file changes place once, and the rollout pull requests already use the final paths.

## Decisions needed

1. Is `research/` acceptable, or should `rag/` stay at the top level as ADR 0005 says?
2. The 53 reports under `rag/reports/` are public today and discuss licensed documents. Someone who knows the licence terms should check them. Moving them does not settle that question.
