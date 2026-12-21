# Local MCP server for DASH-IF IOP v5

This is a very small local MCP server intended for AI-assisted authoring in the
IOPv5 repository. It is deliberately simple: a Python script running on your
machine and exposing a few repository-specific tools.

## Tools

### Core tools

- `search_iop(query, limit=10)`
  Search authored source files under `rag-authoring-starter/specs/`.
- `read_clause(path, start_line=None, end_line=None)`
  Read a specific clause/source file or a line range.
- `build_iop(part=None)`
  Run the local Bikeshed build (`build.ps1`).
- `build_part(part)`
  Build one part by folder name.
- `git_status()`
  Return a concise git status summary.

### Next-step authoring tools

- `list_parts()`
  List available part directories.
- `list_documents(part=None)`
  List authored `.bs`/`.md` source documents, optionally filtered by part.
- `search_part(part, query, limit=10)`
  Search within one specific part only.
- `read_open_issues(part)`
  Return the open-issues/work-items section for a part when present.
- `modal_keyword_report(part=None)`
  Return modal keyword counts across authored files.
- `validate_links()`
  Run the repository publication checker.
- `find_broken_refs(limit=100)`
  Return broken relative links and duplicate headings from authored specs.
- `search_rag_reports(query, limit=10)`
  Search Markdown reports under `rag-authoring-starter/rag/reports/`.
- `build_and_validate_part(part)`
  Build one part and run publication checks.
- `build_publication_bundle()`
  Build the publication bundle into repository-root `dist/`.
- `wrap_modals()`
  Run the modal-keyword normalization helper.
- `generate_issue_seed(part, topic)`
  Generate a simple GitHub issue title/body seed from part context.
- `read_change_history(part)`
  Return the change-history section for a part when present.
- `part_status_report(part)`
  Summarize documents, open issues, change history, and modal counts for one part.
- `metanorma_status()`
  Return the current status of the local Metanorma experiment/report.

## Setup

The server uses the same environment as the specification build, because its
build tools call Bikeshed. Create it once, from the repository root:

```powershell
python rag-authoring-starter/tools/env/setup_env.py
```

## Test

```powershell
cd mcp-server
./self_test.ps1
```

This runs `smoke_test.py`, which calls the Python functions directly, and
`rag-authoring-starter/tests/test_mcp_server.py`, which starts the server and
calls every tool over the stdio protocol, including the build tools. On Linux,
run the two scripts with `rag-authoring-starter/.venv/bin/python`.

## Use from an MCP client

Copy `vscode-mcp-config.example.json` into the client's configuration and replace
`<path-to-IOPv5>` with your checkout. `command` must point at the Python in
`rag-authoring-starter/.venv`; on Linux that is `.venv/bin/python`. A different
Python lacks the pinned packages.

The client starts the server itself. `./start.ps1` starts it by hand, which is
only useful for debugging: the server then waits for protocol messages on
standard input.

## Notes

- This server is local-only. It is not intended as a shared or deployed service.
- It assumes the canonical authored source currently lives under
  `rag-authoring-starter/` on the working branch.
- The first version intentionally exposes only read/build/status tools to keep
  the agent interaction predictable.
