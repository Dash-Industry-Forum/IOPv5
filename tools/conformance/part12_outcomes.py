#!/usr/bin/env python3
"""Part 12 result vocabulary, mapping of tool findings to outcomes, verdict and report header.

Part 12 is validator-independent (editor direction H, coordinator decision Q9): the repository
validators, the DASH-IF Conformance Software and dashcheck report findings in their own terms,
and Part 12 decides the outcome from the class of the statement and the severity of the check
(#result-vocabulary). This module is the one implementation of that rule; it is used by the
proof of concept (check_ondemand_segments.py), by map_findings.py and by part12_catalogue.py,
which writes the per-check table docs/reconciliation/part12/checks.csv.
"""
from __future__ import annotations

import collections
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / "docs" / "reconciliation" / "part12" / "check-catalogue.csv"
PART12_BS = ROOT / "specs" / "part12-conformance-reference-tools" / "part12-conformance-reference-tools.bs"

OUTCOMES = ("pass", "fail", "warn", "observation", "not-applicable", "not-run", "inconclusive")
NORMATIVE = ("agreed", "editor-resolved")
# How a tool check relates to a statement (checks.csv column "mapping"):
#   full     the check decides the whole statement: a finding is a failure of it, no finding is a pass
#   part     the check tests a necessary part (for example the MPD side of an MPD-against-Segment
#            statement): a finding is a failure, no finding does not show that the statement is met
#   related  the check tests something related or broader: neither result can be used
MAPPINGS = ("full", "part", "related")
# How the check method relates to the rule: exact, or approximate (a stated bound replaces what the
# input does not contain, #executable-checks); a finding of an approximate method is never a fail.
METHODS = ("exact", "approximate")


def finding_outcome(cls: str, severity: str, mapping: str = "full", method: str = "exact") -> str:
    """Outcome of a check that reported a finding (the statement is not met, as far as the check sees)."""
    if mapping == "related":
        return "inconclusive"
    if cls not in NORMATIVE or severity not in ("error", "warning"):
        return "observation"  # experimental statement, permission or informative statement: never a failure
    if method == "approximate":
        return "warn"
    return "fail" if severity == "error" else "warn"


def quiet_outcome(mapping: str = "full") -> str:
    """Outcome of a check that ran and reported nothing for the statement."""
    return "pass" if mapping == "full" else "inconclusive"


def verdict(results: list[dict]) -> str:
    """R12-10: 'does not conform' if any result fails; 'incomplete' if a normative result could not be
    used (not-run, inconclusive) or no normative result was obtained at all; otherwise 'conforms' (to
    the statements reported)."""
    if any(r["outcome"] == "fail" for r in results):
        return "does not conform"
    normative = [r for r in results if r.get("class") in NORMATIVE and r["outcome"] != "not-applicable"]
    if not normative or any(r["outcome"] in ("not-run", "inconclusive") for r in normative):
        return "incomplete"
    return "conforms"


def summary_by_class(results: list[dict]) -> dict[str, dict[str, int]]:
    out: dict[str, collections.Counter] = {}
    for r in results:
        out.setdefault(r.get("class") or "-", collections.Counter())[r["outcome"]] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def editor_resolved_failures(results: list[dict]) -> list[dict]:
    return [{"statement": r["statement"], "rev": r.get("rev"), "direction": r.get("direction"), "location": r.get("location")}
            for r in results if r.get("class") == "editor-resolved" and r["outcome"] in ("fail", "warn")]


def unresolved_normative(results: list[dict]) -> list[dict]:
    """R12-10: the applicable normative statements that a verdict does not cover (not-run, inconclusive)."""
    return [{"statement": r["statement"], "outcome": r["outcome"], "location": r.get("location"), "message": r.get("message")}
            for r in results if r.get("class") in NORMATIVE and r["outcome"] in ("not-run", "inconclusive")]


def sha256_text(path: Path) -> str:
    """SHA-256 of a text file with LF line endings (the hash basis of the vector registry)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def catalogue_revision() -> dict[str, str]:
    """R12-09: the catalogue revision a report uses: the Part 12 revision and the SHA-256 of the
    catalogue (LF basis), so that a report names the exact statement set it was made with."""
    m = re.search(r"^Revision:\s*(\S+)", PART12_BS.read_text(encoding="utf-8"), re.M)
    return {"part12_revision": f"Part 12 {m.group(1)}" if m else "",
            "catalogue": "docs/reconciliation/part12/check-catalogue.csv",
            "catalogue_sha256": sha256_text(CATALOGUE)}
