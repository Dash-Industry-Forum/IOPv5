#!/usr/bin/env python3
"""Part 12: map the findings of the repository validators to Part 12 outcomes.

Usage:
  python tools/conformance/map_findings.py MPD [--validator NAME ...] [--json REPORT]

A validator applies the rules of its part (the Part 4 validator treats every MPD as a live MPD),
so the backends are chosen for the input: --validator, or for a repository example the
validators that tests/mpd-expectations.yaml lists for it.

The repository validators (tools/validation/validate_part*.py) report codes with their own
severity and know nothing about conformance classes. Part 12 maps (coordinator decision Q9):
docs/reconciliation/part12/checks.csv gives, for every validator code, the statements it checks,
the severity of each check, the mapping (full, part, related) and the method (exact, approximate);
tools/conformance/part12_outcomes.py turns them into outcomes. An experimental statement never
fails, whatever the validator reports.

For every statement checked by a validator that ran: the outcome of its findings, or, without a
finding, pass for a full mapping and inconclusive for a partial one. The verdict is "does not
conform", "incomplete" or "conforms" (Part 12 #reporting). Exit status: 1 if a result is fail,
2 for unusable input, else 0.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import part12_outcomes as po  # noqa: E402

ROOT = HERE.parents[1]
CHECKS = ROOT / "docs" / "reconciliation" / "part12" / "checks.csv"
EXPECTATIONS = ROOT / "tests" / "mpd-expectations.yaml"
VALIDATORS = ROOT / "tools" / "validation"
TOOL_VERSION = "0.1"
RANK = {o: i for i, o in enumerate(("fail", "warn", "inconclusive", "observation", "not-run", "pass", "not-applicable"))}
INPUT_ERRORS = {"MPD_XML_PARSE_ERROR", "MPD_ROOT_NOT_MPD"}


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_validator(name: str):
    spec = importlib.util.spec_from_file_location(name[:-3], VALIDATORS / name)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses of the validators look their module up
    spec.loader.exec_module(mod)
    return mod


def statements() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in read_csv(po.CATALOGUE):
        s = out.setdefault(r["proposed_statement_id"], {
            "rev": int(r["statement_rev"]), "class": r["agreement_status"], "direction": r["direction"] or None,
            "severity": r["severity"], "refers_to": r["part_revision"], "state": r["statement_state"], "requirements": []})
        if r["requirement_id"]:
            s["requirements"].append(r["requirement_id"])
    return out


def default_validators(mpd: Path) -> list[str]:
    import yaml
    try:
        rel = mpd.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return []
    exp = yaml.safe_load(EXPECTATIONS.read_text(encoding="utf-8")) or {}
    return sorted(v for v, files in exp.items() if rel in (files or {}))


def run(mpd: Path, validators: list[str] | None = None) -> dict:
    checks = read_csv(CHECKS)
    names = validators or default_validators(mpd)
    if not names:
        raise ValueError(f"{mpd}: no validator given and none listed in tests/mpd-expectations.yaml; use --validator")
    stm = statements()
    results, unmapped, tool_errors = [], [], []
    for name in names:
        findings = load_validator(name).validate_mpd(mpd)
        found = {}
        for f in findings:
            found.setdefault(f.code, []).append(f)
        if INPUT_ERRORS & set(found):
            tool_errors.append({"backend": name, "codes": sorted(INPUT_ERRORS & set(found))})
        mine = [c for c in checks if c["validator"] == name]
        by_sid: dict[str, list[dict]] = {}
        for c in mine:
            if c["statement_id"]:
                by_sid.setdefault(c["statement_id"], []).append(c)
            elif c["code"] in found:
                unmapped.extend({"backend": name, "code": c["code"], "severity": f.severity, "message": f.message,
                                 "reason": c["basis"]} for f in found[c["code"]])
        for sid, cs in sorted(by_sid.items()):
            st = stm[sid]
            hits = [(c, f) for c in cs for f in found.get(c["code"], [])]
            if tool_errors and tool_errors[-1]["backend"] == name:
                outcome, evidence, message = "inconclusive", "", "the input could not be read as an MPD"
            elif hits:
                c, f = min(hits, key=lambda h: RANK[h[0]["outcome_on_finding"]])
                outcome, evidence, message = c["outcome_on_finding"], f"{name} {f.severity} {f.code}", f.message
            else:
                full = any(c["mapping"] == "full" for c in cs)
                outcome = "pass" if full else "inconclusive"
                evidence = f"{name}: no finding of " + " ".join(sorted({c['code'] for c in cs}))
                message = "no finding" if full else "no finding; the validator checks only a part of the statement"
            results.append({"statement": sid, "rev": st["rev"], "requirements": st["requirements"], "class": st["class"],
                            "direction": st["direction"], "refers_to": st["refers_to"], "severity": st["severity"],
                            "outcome": outcome, "location": str(mpd.name), "message": message, "backend": name,
                            "evidence": evidence})
    return {"tool": "iopv5-part12-map-findings", "version": TOOL_VERSION, **po.catalogue_revision(),
            "input": {"mpd": mpd.name, "sha256": po.sha256_text(mpd), "hash_basis": "MPD with LF line endings"},
            "editions": {"refers_to": sorted({r["refers_to"] for r in results if r["refers_to"]}),
                         "schema": "not checked by this tool; see tests/test_mpd_schema.py (5th and 6th edition)"},
            "backends": names, "verdict": po.verdict(results),
            "summary": {o: sum(1 for r in results if r["outcome"] == o) for o in po.OUTCOMES if any(r["outcome"] == o for r in results)},
            "summary_by_class": po.summary_by_class(results),
            "editor_resolved_failures": po.editor_resolved_failures(results),
            "not_covered_by_verdict": po.unresolved_normative(results),
            "tool_errors": tool_errors, "unmapped_findings": unmapped, "results": results}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mpd", type=Path)
    ap.add_argument("--validator", action="append", help="validator file name (default: all)")
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    args = ap.parse_args(argv)
    if not args.mpd.is_file():
        print(f"error: {args.mpd} not found", file=sys.stderr)
        return 2
    try:
        report = run(args.mpd, args.validator)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in report["results"]:
        if r["outcome"] not in ("pass", "inconclusive"):
            tag = r["class"] + (f" {r['direction']}" if r["direction"] else "") + f", {r['severity']}"
            print(f"{r['outcome']:>14}  {r['statement']}@{r['rev']}  [{tag}]  {r['evidence']}: {r['message']}")
    print("summary:", json.dumps(report["summary"], sort_keys=True))
    print("verdict:", report["verdict"])
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 1 if any(r["outcome"] == "fail" for r in report["results"]) else 0


if __name__ == "__main__":
    sys.exit(main())
