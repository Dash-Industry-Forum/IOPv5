# ADR 0006: Pinned, reproducible toolchain

- Status: accepted for the maintenance branch; pending review
- Date: 2026-12-21
- Supersedes: ADR 0003

## Context

Dependencies were unpinned, so a fresh install picked up new major versions that
do not work here:

- Bikeshed 9.0.0 fails on all 13 documents with `Unknown Group 'DASHIF'`. It
  reads a cached group list that the boilerplate installer does not update.
- mcp 2.x removed `mcp.server.fastmcp`, which `mcp-server/server.py` imports.

`bikeshed update` also replaces the data files that hold the DASH-IF
registration, so the result depended on the order of the setup steps. The CA
bundle of ADR 0003 was specific to one corporate network.

## Decision

- Pin `bikeshed==8.0.3` and `mcp==1.30.0`, and lock all packages with hashes in
  `requirements.lock`.
- Use one environment for the build, the tests and the MCP server, created by
  `tools/env/setup_env.py` on Windows, Linux and CI.
- Fetch the boilerplate from a fixed DASH-IF-IOP commit and verify its checksum.
- Reset Bikeshed's reference data to the snapshot shipped with 8.0.3 during setup,
  and build with `--no-update`.
- Remove `build_ca_bundle.py` and every step that depended on it.
- Keep the pull-request gate at `--die-on warning`.

## Consequences

- Builds are repeatable, but reference data ages with the pinned version. New
  references may need a local biblio entry or a Bikeshed upgrade.
- Moving to Bikeshed 9 or mcp 2 is a deliberate change with its own tests.
- Networks that intercept TLS use the standard environment variables described
  in [building.md](../building.md).
