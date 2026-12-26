# Building and testing

The toolchain is pinned. The same commands work on Windows and Linux; only the
path of the virtual-environment Python differs.

## Set up

Requirements: Git, Python 3.12 or later, and network access to PyPI and GitHub.

From the repository root:

```text
python tools/env/setup_env.py
```

The script creates `.venv`, installs `requirements.lock` with hash checking, and
registers the DASH-IF Bikeshed boilerplate from a fixed DASH-IF-IOP commit. It
can be run again at any time.

On Debian and Ubuntu, `python3-venv` must be installed and the command is
`python3`.

## Build and test

Windows (PowerShell), from the repository root:

```powershell
$py = ".venv\Scripts\python"
& $py publication/tools/check_links.py
& $py publication/tools/build_all.py --out dist --die-on warning
& $py tests/run_mpd_tests.py
& $py tests/test_mpd_schema.py
& $py tests/test_requirements_inventory.py
& $py tests/test_mcp_server.py
```

Linux, from the repository root:

```bash
py=.venv/bin/python
$py publication/tools/check_links.py
$py publication/tools/build_all.py --out dist --die-on warning
$py tests/run_mpd_tests.py
$py tests/test_mpd_schema.py
$py tests/test_requirements_inventory.py
$py tests/test_mcp_server.py
```

Every command exits with a nonzero code on failure. Open `dist/index.html` to
read the result.

| Command | What it checks |
|---|---|
| `check_links.py` | Local links, images (exact case), duplicate headings |
| `build_all.py --die-on warning` | All parts build without a Bikeshed warning; pull requests must pass this |
| `run_mpd_tests.py` | Each example MPD is accepted, or rejected with exactly the expected findings (`tests/mpd-expectations.yaml`) |
| `test_mpd_schema.py` | Each example MPD is valid, or invalid as recorded, against the MPD schema of ISO/IEC 23009-1 at pinned commits of MPEGGroup/DASHSchema: the 5th edition (2022) as the primary baseline and the 6th edition (2026) as an additional check. An invalid one must give the exact recorded set of schema errors (`tests/mpd-schema-expectations.yaml`). Schema validity is not IOP conformance: an example that breaks an IOP rule on purpose should still be schema-valid. The schema is downloaded at test time and checked against its SHA-256; it is not stored in this repository |
| `test_part02_inventory.py` | The same identifier-stability cases as `test_requirements_inventory.py`, run with the generic tool on the real Part 2 text; and every sentence of the Part 2 baseline (commit 3cbcab9) is accounted for in `docs/reconciliation/part02/baseline-reconciliation.md`, which `tools/reconciliation/part02_baseline.py baseline` writes. Needs the git history |
| `test_requirements_inventory.py` | The requirement inventory tool (`tools/reconciliation/requirements_inventory.py`) keeps identifiers stable when clauses move (also between included files), sentences are inserted, reworded, copied or retired, and anchors are renamed; and every part configured in `tools/reconciliation/inventory-parts.yaml` is consistent with its specification text |
| `test_mcp_server.py` | Every MCP tool answers over the stdio protocol |

To build one part, add `--part part04-live-low-latency`. On Windows,
`./build.ps1 part04-live-low-latency -Watch` rebuilds in place on every save.

## Change a dependency

1. Edit the version in `requirements.txt` or `mcp-server/requirements.txt`.
2. Regenerate the lock with [uv](https://docs.astral.sh/uv/), from
   the repository root:

   ```text
   uv pip compile requirements.txt mcp-server/requirements.txt --universal --python-version 3.12 --generate-hashes --custom-compile-command "see docs/building.md" -o requirements.lock
   ```

3. Delete `.venv`, run the setup again, and run all four checks above.

Bikeshed 9 and mcp 2 do not work with this repository yet; see
[ADR 0006](decisions/0006-pinned-reproducible-toolchain.md).

## Troubleshooting

- **`Unknown Group 'DASHIF'`**: `bikeshed update` was run and removed the DASH-IF
  registration, or a different Bikeshed is in use. Run the setup again and use
  the `.venv` Python.
- **TLS certificate errors**: the network intercepts TLS. Point
  `REQUESTS_CA_BUNDLE` and `PIP_CERT` at the CA file supplied by your
  administrator. Never disable certificate verification.

## One build at a time

Do not run two builds in the same checkout at the same time, and do not build while the MCP tests run. A build places helper files next to the sources, so the second one fails. Use separate worktrees to build in parallel.
