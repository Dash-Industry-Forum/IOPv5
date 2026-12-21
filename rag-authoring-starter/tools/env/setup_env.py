#!/usr/bin/env python3
"""Create the IOPv5 authoring environment (Windows, Linux, macOS).

Creates rag-authoring-starter/.venv, installs the hash-locked dependencies from
requirements.lock and registers the DASH-IF Bikeshed boilerplate. Safe to re-run.

Usage (from any directory, Python 3.12 or later):
    python tools/env/setup_env.py              # create or update .venv
    python tools/env/setup_env.py --no-venv    # install into the current Python (CI)
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VENV = ROOT / ".venv"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-venv", action="store_true", help="install into the running interpreter")
    args = parser.parse_args()

    if sys.version_info < (3, 12):
        print(f"Python 3.12 or later is required, found {sys.version.split()[0]}", file=sys.stderr)
        return 1

    if args.no_venv:
        python = Path(sys.executable)
    else:
        python = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not python.exists():
            print(f"[setup] creating {VENV}")
            venv.create(VENV, with_pip=True)

    steps = [
        [str(python), "-m", "pip", "install", "--disable-pip-version-check", "--quiet",
         "--require-hashes", "-r", str(ROOT / "requirements.lock")],
        [str(python), "-m", "pip", "check"],
        [str(python), str(ROOT / "tools" / "env" / "install_dashif_boilerplate.py")],
    ]
    for step in steps:
        print("[setup]", " ".join(step[1:]))
        result = subprocess.run(step, stdin=subprocess.DEVNULL)
        if result.returncode != 0:
            print(f"[setup] failed with exit code {result.returncode}", file=sys.stderr)
            return result.returncode
    print(f"[setup] ready: {python}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
