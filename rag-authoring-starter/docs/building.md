# Building and testing

The toolchain is pinned. The same commands work on Windows and Linux; only the
path of the virtual-environment Python differs.

## Set up

Requirements: Git, Python 3.12 or later, and network access to PyPI and GitHub.

From `rag-authoring-starter/`:

```text
python tools/env/setup_env.py
```

The script creates `.venv`, installs `requirements.lock` with hash checking, and
registers the DASH-IF Bikeshed boilerplate from a fixed DASH-IF-IOP commit. It
can be run again at any time.

On Debian and Ubuntu, `python3-venv` must be installed and the command is
`python3`.

## Build and test

Windows (PowerShell), from `rag-authoring-starter/`:

```powershell
$py = ".venv\Scripts\python"
& $py tools/publication/check_links.py
& $py tools/publication/build_all.py --out ../dist --die-on warning
& $py tests/run_mpd_tests.py
& $py tests/test_mcp_server.py
```

Linux, from `rag-authoring-starter/`:

```bash
py=.venv/bin/python
$py tools/publication/check_links.py
$py tools/publication/build_all.py --out ../dist --die-on warning
$py tests/run_mpd_tests.py
$py tests/test_mcp_server.py
```

Every command exits with a nonzero code on failure. Open `dist/index.html` to
read the result.

| Command | What it checks |
|---|---|
| `check_links.py` | Local links, images (exact case), duplicate headings |
| `build_all.py --die-on warning` | All parts build without a Bikeshed warning; pull requests must pass this |
| `run_mpd_tests.py` | Each example MPD is accepted, or rejected with exactly the expected findings (`tests/mpd-expectations.yaml`) |
| `test_mcp_server.py` | Every MCP tool answers over the stdio protocol |

To build one part, add `--part part04-live-low-latency`. On Windows,
`./build.ps1 part04-live-low-latency -Watch` rebuilds in place on every save.

## Change a dependency

1. Edit the version in `requirements.txt` or `../mcp-server/requirements.txt`.
2. Regenerate the lock with [uv](https://docs.astral.sh/uv/), from
   `rag-authoring-starter/`:

   ```text
   uv pip compile requirements.txt ../mcp-server/requirements.txt --universal --python-version 3.12 --generate-hashes --custom-compile-command "see docs/building.md" -o requirements.lock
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
