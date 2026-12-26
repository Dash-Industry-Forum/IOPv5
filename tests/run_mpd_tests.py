#!/usr/bin/env python3
"""Run every MPD example against its validator and compare with the expected result.

Expectations are in tests/mpd-expectations.yaml: per file the exact set of finding
codes by severity. A file with ERROR codes must be rejected (exit code 1), a file
without must be accepted (exit code 0). The run fails if an outcome differs, a file
crashes its validator, or an .mpd file under specs/ has no expectation (or vice versa).

Usage:
    python tests/run_mpd_tests.py [-v]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTATIONS = ROOT / "tests" / "mpd-expectations.yaml"
FINDING = re.compile(r"\b(ERROR|WARNING|INFO)\b[\s:\[\]-]*([A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+)")


def observe(validator: str, mpd: str) -> dict:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "validation" / validator), mpd],
        cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
        encoding="utf-8", errors="replace", timeout=60,
    )
    found = {"ERROR": set(), "WARNING": set(), "INFO": set()}
    for severity, code in FINDING.findall(proc.stdout):
        found[severity].add(code)
    return {"exit": proc.returncode, "crash": "Traceback" in proc.stderr, "output": proc.stdout + proc.stderr,
            "errors": sorted(found["ERROR"]), "warnings": sorted(found["WARNING"])}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-v", "--verbose", action="store_true", help="list passing files too")
    args = parser.parse_args()

    groups = yaml.safe_load(EXPECTATIONS.read_text(encoding="utf-8"))
    cases = [(validator, mpd, expected or {}) for validator, files in groups.items() for mpd, expected in files.items()]
    listed = {mpd for _, mpd, _ in cases}
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "specs").rglob("*.mpd")}

    failures = [f"no expectation recorded: {m}" for m in sorted(on_disk - listed)]
    failures += [f"file missing: {m}" for m in sorted(listed - on_disk)]
    cases = [c for c in cases if c[1] in on_disk]
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda c: observe(c[0], c[1]), cases))

    accepted = rejected = 0
    for (validator, mpd, expected), got in zip(cases, results):
        errors, warnings = sorted(expected.get("errors", [])), sorted(expected.get("warnings", []))
        problems = []
        if got["crash"]:
            problems.append("validator crashed")
        if got["exit"] != (1 if errors else 0):
            problems.append(f"exit code {got['exit']}, expected {1 if errors else 0}")
        if got["errors"] != errors:
            problems.append(f"errors {got['errors']}, expected {errors}")
        if got["warnings"] != warnings:
            problems.append(f"warnings {got['warnings']}, expected {warnings}")
        if problems:
            failures.append(f"{mpd} ({validator}): " + "; ".join(problems))
        else:
            accepted, rejected = accepted + (not errors), rejected + bool(errors)
            if args.verbose:
                print(f"ok  {'rejected' if errors else 'accepted'}  {mpd}")

    for failure in failures:
        print("FAIL", failure)
    print(f"MPD tests: {accepted + rejected} of {len(cases)} as expected "
          f"({accepted} accepted, {rejected} rejected), {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
