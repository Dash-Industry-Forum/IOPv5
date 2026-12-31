# Knowledge base: update after the editor's candidate

Checked on branch `integration/register-reconciliation` (base 38b1ca2). No knowledge-base file
was regenerated or committed, and `rag/reports/` was not touched.

## Findings

- **The knowledge base does not index `specs/`.** The pipeline in `AGENTS.md` works only on the
  manifest sources (`rag/sources.yaml`):
  - `rag/tools/extract_text.py` reads `rag/corpus/` and writes `*.extracted.txt`/`.json`;
  - `rag/tools/chunk.py` reads every `*.extracted.json` under `rag/corpus/` and writes
    `rag/chunks/*.jsonl`;
  - `rag/tools/build_index.py` reads `rag/chunks/*.jsonl` and writes `rag/indexes/index.json`.

  The Bikeshed sources of Parts 2, 3, 4, 12 and 13 are not inputs, so the changes of the editor's
  candidate do not make the index stale.
- **The outputs are not tracked.** `rag/chunks/*.jsonl`, `rag/indexes/*.json` and the extracted
  corpus text are in `.gitignore`. Rebuilding them would produce no committable file.
- **The inputs are not in this worktree.** The corpus documents (`rag/corpus/{published,drafts,
  change-requests,legacy-v4,mpeg,external}`) are access-controlled and ignored by Git. Only
  `rag/corpus/tutorials/DASH-Tutorial-MHV-2022.pdf` is present. A rebuild here would index one
  tutorial and nothing else.
- **No CI step runs the knowledge-base tools.** `.github/workflows/` does not call `rag/tools/`.
- **`docs/document-inventory.md` is generated but not reproducible here.**
  `rag/tools/build_inventory.py` writes the column "Local file" from the presence of each corpus
  file on the machine that runs it. A run in this worktree marks 16 sources "missing" that the
  committed file (df04897) shows as "present". The run was reverted and not committed.

  The same run shows one stale field in the committed file: `cr-low-latency-live-r8` has status
  `agreed` in `rag/sources.yaml` (since e44560b), but `draft` in `docs/document-inventory.md`.

## Required commands (on a machine that holds the corpus)

Run with the project virtual environment (`tools/env/setup_env.py`), from the repository root:

```text
python rag/tools/build_inventory.py   # docs/document-inventory.md (commit it: r8 status "agreed")
python rag/tools/extract_text.py      # needs python-docx and pypdf; corpus -> *.extracted.*
python rag/tools/chunk.py             # -> rag/chunks/*.jsonl (not committed)
python rag/tools/build_index.py       # -> rag/indexes/index.json (not committed)
```

Only `docs/document-inventory.md` is committed from this sequence. Check its diff: every corpus
file must still show "present", and only the r8 status should change.

## Not done, needs an owner decision

Adding the editor's candidate itself (the `specs/` sources, or the built HTML) to the knowledge
base would be a change to `rag/sources.yaml` and to the extraction tools. It is not a rebuild,
so it was not done here.
