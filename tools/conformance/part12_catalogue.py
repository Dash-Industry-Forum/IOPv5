#!/usr/bin/env python3
"""Part 12 statement catalogue, test vector registry and validator crosswalk.

The Part 12 conformance framework (editor direction H) keeps one statement catalogue,
docs/reconciliation/part12/check-catalogue.csv. Its curated columns (check kind, validator
codes, tool mappings, notes, retirements) are edited by hand; its derived columns (conformance
class, severity, requirement state and fingerprint, statement revision, part revision,
direction) follow the requirement inventories of the parts and are maintained by `sync`.

Commands:
  sync                 add statements for new requirement IDs, retire statements of retired
                       requirements, recompute the derived columns (writes the catalogue)
  generate             write the generated files: crosswalk.csv, vectors.csv,
                       feature-coverage.csv and the Part 12 include 02-catalogue-crosswalk.inc.md
  check                fail (exit 1) if the catalogue is not in sync, a generated file is stale,
                       or a catalogue rule is broken; writes nothing
  import-campaign8 DIR refresh the committed campaign 8 snapshot (docs/reconciliation/part12/
                       campaign8/) from the validator-comparison folder DIR of the owner's assets
  import-campaign DIR --campaign N [--commit SHA]
                       the same for a later campaign with the campaign 8 file layout; writes
                       docs/reconciliation/part12/campaign<N>/. Repository vectors (port 9003 or
                       source "repo") are hashed from the git blob at SHA. The crosswalk keeps
                       reading campaign 8 until the new snapshot is reviewed (see README)

`check` and `generate` read only files of the repository, so they are reproducible on any
checkout. Only the import commands read the assets folder. Standard library and PyYAML only.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
P12 = ROOT / "docs" / "reconciliation" / "part12"
CATALOGUE = P12 / "check-catalogue.csv"
LEDGER = P12 / "id-ledger.csv"
C8 = P12 / "campaign8"
ISSUES = P12 / "upstream-issues.csv"
EDITIONS = P12 / "editions.csv"
OUT_CROSSWALK = P12 / "crosswalk.csv"
OUT_VECTORS = P12 / "vectors.csv"
OUT_FEATURES = P12 / "feature-coverage.csv"
OUT_INCLUDE = ROOT / "specs" / "part12-conformance-reference-tools" / "02-catalogue-crosswalk.inc.md"
FEATURE_REVIEW = ROOT / "docs" / "editor-candidate" / "feature-inventory-review.csv"
EXPECTATIONS = ROOT / "tests" / "mpd-expectations.yaml"
VALIDATORS = ROOT / "tools" / "validation"
POC = ROOT / "tools" / "conformance"

# Parts with a requirement inventory (docs/reconciliation/partNN/requirements.yaml). Adding a part
# here, or new IDs to an inventory, is a data update: run `sync`, then `generate`.
INVENTORY_PARTS = {2: "part02-core-cmaf", 3: "part03-on-demand", 4: "part04-live-low-latency"}
SPEC_DIRS = {2: "part02-core-cmaf", 3: "part03-on-demand", 4: "part04-live-low-latency",
             5: "part05-ad-insertion", 7: "part07-video", 8: "part08-audio", 9: "part09-text"}

CURATED = ["proposed_statement_id", "part", "requirement_id", "iopv5_clause", "iopv5_anchor",
           "iopv5_source", "check_class", "agreement_status", "validator_code", "coverage",
           "conf_module", "conf_file_line", "conf_statement", "conf_spec_version_section",
           "mapping_note", "proposed_part12_row"]
ADDED = ["statement_state", "statement_rev", "requirement_state", "requirement_fingerprint",
         "part_revision", "severity", "direction", "class_override", "class_reason", "replaced_by",
         "retired_because", "revision_note", "feature_ids", "title", "revision_basis"]
COLUMNS = CURATED + ADDED

KIND_PREFIX = {"mpd": "MPD", "segment": "SEG", "cross": "XV", "client": "CLI", "manual": "MAN"}
CLASSES = ("agreed", "editor-resolved", "experimental")
SEVERITIES = ("error", "warning", "permission", "info")
MAPPINGS = ("covered", "partial", "missing", "outside", "not-assessed")
SID = re.compile(r"^P12-(\d+)-(MPD|SEG|XV|CLI|MAN)-(\d\d)$")
SID_ANY = re.compile(r"P12-\d+-(?:MPD|SEG|XV|CLI|MAN)-\d\d")
RID = re.compile(r"^P(\d+)-R(\d{3})$")
REGISTER = re.compile(r"\b(D-P\d-\d+|D-T-\d+[a-z]?|PC-P\d-\d+|D-P3-\d+)\b")

# Validator codes whose check method approximates the rule. The rule itself is settled, but an
# MPD-only check cannot evaluate it exactly, so a finding above the bound is reported as a warning
# ("warn"), never as a failure (Part 12 #executable-checks). Part 2 (P2-R175, P2-R176, P2-R180,
# #producer-reference-time) compares mappings within the duration of one sample; the MPD does
# not give the sample duration, so both validators use a 2 ms bound (D-T-03 working value).
# The summation of @availabilityTimeOffset over BaseURL levels (P4_AVAILABILITY_WINDOW_DIFFERS,
# P4_LL_CHUNKED_ATO_INVALID) is no longer listed: under P2-R171, cited by Part 4 0.6, at most one
# level carries the attribute, so the sum equals the effective value on conforming content.
EXPERIMENTAL_CODES = {
    "P2_PRFT_MAPPING_DIFFERS": "MPD-only bound of 2 ms for 'within one sample' (P2-R176; D-T-03 working value)",
    "P4_LL_PRFT_MAPPING_DIFFERS": "MPD-only bound of 2 ms for 'within one sample' (P2-R175; D-T-03 working value)",
    "P4_LL_PRFT_MAPPING_CONFLICT": "MPD-only bound of 2 ms for 'within one sample' (P2-R176; D-T-03 working value)",
}


# --------------------------------------------------------------------------- small helpers

def norm(text: str) -> str:
    return text.replace("\r\n", "\n")


def sha256_text_file(path: Path) -> str:
    """SHA-256 of a text file with LF line endings, as stored in git (independent of checkout)."""
    return hashlib.sha256(norm(path.read_bytes().decode("utf-8")).encode("utf-8")).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def csv_text(rows: list[dict], columns: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n", extrasaction="raise")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in columns})
    return buf.getvalue()


def write_if_changed(path: Path, text: str) -> bool:
    old = norm(path.read_text(encoding="utf-8")) if path.exists() else None
    if old == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def sid_key(sid: str) -> tuple:
    m = SID.match(sid)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (99, sid, 0)


def rid_key(rid: str) -> tuple:
    m = RID.match(rid or "")
    return (int(m.group(1)), int(m.group(2))) if m else (99, 0)


# --------------------------------------------------------------------------- requirements

def part_revision(part: int) -> str:
    d = SPEC_DIRS.get(part)
    if not d:
        return ""
    bs = ROOT / "specs" / d / f"{d}.bs"
    if not bs.exists():
        return ""
    m = re.search(r"^Revision:\s*(\S+)", bs.read_text(encoding="utf-8"), re.M)
    return f"Part {part} {m.group(1)}" if m else ""


def load_requirements() -> dict[str, dict]:
    req = {}
    for p, _ in INVENTORY_PARTS.items():
        y = yaml.safe_load((ROOT / "docs" / "reconciliation" / f"part{p:02d}" / "requirements.yaml")
                           .read_text(encoding="utf-8"))
        for r in y["requirements"]:
            r["_part"] = p
            req[r["id"]] = r
    return req


def classify(r: dict) -> tuple[str, str, str]:
    """(class, reason, direction) of a check of requirement r, from the inventory's agreement."""
    a = (r.get("agreement") or "").strip().lower()
    src = r.get("source") or {}
    if a.startswith("editor-resolved"):
        return "editor-resolved", "", direction_of(r)
    if a == "open":
        return "experimental", "tests an open item of the part", ""
    if a.startswith("not agreed"):
        return "experimental", "requirement has no agreed or editor-resolved status in the inventory", ""
    if "not agreed for iop v5" in a:
        return ("experimental", "the inventory records the source as published but not agreed for IOP v5 "
                "(Part 3 classification pending)", "")
    if a.startswith(("agreed", "published", "change request r8", "pre-published")):
        return "agreed", "", ""
    raise ValueError(f"{r['id']}: agreement value {r.get('agreement')!r} has no Part 12 class; "
                     "add a rule to classify() (source id {src.get('id')!r})")


def direction_of(r: dict) -> str:
    src = r.get("source") or {}
    loc = str(src.get("locator") or "")
    d, regs = "", []
    if src.get("id") == "ed":
        m = re.match(r"(?:dir-)?([A-H])(?:/(.*))?$", loc)
        if m:
            d = m.group(1)
            if m.group(2):
                regs.append(m.group(2))
    texts = [r.get("rationale") or ""] + [h.get("change", "") for h in r.get("history") or []]
    if not d:
        for t in texts:
            m = re.search(r"[Dd]irections? ([A-H])\b", t)
            if m:
                d = m.group(1)
                break
    for t in texts:
        for reg in REGISTER.findall(t):
            if reg not in regs:
                regs.append(reg)
    if not d:
        raise ValueError(f"{r['id']}: editor-resolved without a direction (A-H) in source, rationale or history")
    return " ".join([d] + regs[:3])


def severity_of(keywords: list[str]) -> str:
    k = set(keywords or [])
    if k & {"shall", "shall not", "must", "must not"}:
        return "error"
    if k & {"should", "should not"}:
        return "warning"
    if "may" in k:
        return "permission"
    return "info"


def default_kind(r: dict) -> str:
    t = r.get("testability")
    if t == "mpd":
        return "mpd"
    if t == "mpd-dynamic":
        return "cross"
    if t == "media":
        return "cross" if re.search(r"@|\bMPD\b|segment reference|nominal|\belement\b|\bperiod\b|ProducerReferenceTime|Adaptation Set", r.get("text", "")) else "segment"
    if t == "client":
        return "client"
    return "manual"


# --------------------------------------------------------------------------- sync

def sync(rows: list[dict], req: dict[str, dict]) -> tuple[list[dict], list[str]]:
    log: list[str] = []
    rows = [dict(r) for r in rows]
    revs = {p: part_revision(p) for p in SPEC_DIRS}
    used: dict[str, int] = collections.defaultdict(int)
    for r in rows:
        m = SID.match(r["proposed_statement_id"])
        if m:
            pre = r["proposed_statement_id"][:-3]
            used[pre] = max(used[pre], int(m.group(3)))
    mapped = {r["requirement_id"] for r in rows if r["requirement_id"]}
    for rid in sorted(set(req) - mapped, key=rid_key):
        q = req[rid]
        if q.get("status") == "retired":
            continue
        kind = default_kind(q)
        pre = f"P12-{q['_part']}-{KIND_PREFIX[kind]}"
        used[pre] += 1
        sid = f"{pre}-{used[pre]:02d}"
        src = q.get("source") or {}
        rows.append({"proposed_statement_id": sid, "part": str(q["_part"]), "requirement_id": rid,
                     "iopv5_source": " ".join(str(x) for x in (src.get("id"), src.get("locator")) if x),
                     "check_class": kind, "validator_code": " ".join(q.get("tests") or []),
                     "coverage": "not-assessed", "conf_module": "", "statement_state": "active",
                     "statement_rev": "1", "mapping_note": "", "proposed_part12_row": "-"})
        log.append(f"new statement {sid} for {rid} ({kind})")
    # A statement that tests several requirements loses the row of a retired requirement as long as
    # another of its requirements is active; it is retired only when all of them are retired.
    live: dict[str, int] = collections.defaultdict(int)
    for r in rows:
        q = req.get(r["requirement_id"])
        if q is not None and q.get("status") != "retired":
            live[r["proposed_statement_id"]] += 1
    kept = []
    for r in rows:
        q = req.get(r["requirement_id"])
        if q is not None and q.get("status") == "retired" and live[r["proposed_statement_id"]]:
            log.append(f"{r['proposed_statement_id']}: row of retired {r['requirement_id']} dropped "
                       "(the statement keeps its other requirements)")
            continue
        kept.append(r)
    rows = kept
    for r in rows:
        for c in COLUMNS:
            r.setdefault(c, "")
        sid, rid = r["proposed_statement_id"], r["requirement_id"]
        if r["part"] and revs.get(int(r["part"])):
            r["part_revision"] = revs[int(r["part"])]
        if not rid:
            r["requirement_state"] = "none"
            continue
        q = req.get(rid)
        if q is None:
            raise ValueError(f"{sid}: requirement {rid} is not in any inventory")
        r["iopv5_clause"], r["iopv5_anchor"] = str(q.get("clause") or ""), q.get("anchor") or ""
        state = q.get("status") or "active"
        r["requirement_state"] = state
        if state == "retired" and r["statement_state"] != "retired":
            r["statement_state"] = "retired"
            log.append(f"retired {sid}: requirement {rid} retired")
        if r["statement_state"] == "retired" and not r["retired_because"]:
            r["retired_because"] = f"requirement {rid} retired: {q.get('retired_because', '')}".strip()
        fp = q.get("fingerprint") or ""
        if not r["requirement_fingerprint"]:
            r["requirement_fingerprint"] = fp
        elif r["requirement_fingerprint"] != fp and r["statement_state"] == "active":
            r["statement_rev"] = str(int(r["statement_rev"] or "1") + 1)
            r["revision_note"] = f"requirement text changed (fingerprint {r['requirement_fingerprint']} -> {fp})"
            r["requirement_fingerprint"] = fp
            log.append(f"{sid} rev {r['statement_rev']}: {rid} changed")
        elif r["requirement_fingerprint"] != fp:
            r["requirement_fingerprint"] = fp
        cls, reason, direction = classify(q)
        if r["class_override"] == "experimental" and cls != "experimental":
            cls = "experimental"
            reason = r["class_reason"] or reason
        elif r["class_override"]:
            raise ValueError(f"{sid}: class_override may only be 'experimental'")
        if cls != r["agreement_status"]:
            log.append(f"{sid}: class {r['agreement_status'] or '-'} -> {cls}")
        r["agreement_status"], r["direction"] = cls, direction
        if not r["class_override"]:
            r["class_reason"] = reason
        r["severity"] = severity_of(q.get("keywords"))
        codes = r["validator_code"].split()
        for c in q.get("tests") or []:
            if c not in codes and r["statement_state"] == "active":
                codes.append(c)
                log.append(f"{sid}: validator code {c} added from {rid}")
        r["validator_code"] = " ".join(codes)
    rows.sort(key=lambda r: (int(r["part"]), 0 if r["requirement_id"] else 1, rid_key(r["requirement_id"]),
                             sid_key(r["proposed_statement_id"])))
    return rows, log


# --------------------------------------------------------------------------- identifier ledger

LEDGER_COLUMNS = ["statement_id", "kind", "requirements", "state", "note"]


def statement_sets(rows: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rows:
        s = out.setdefault(r["proposed_statement_id"], {"kind": r["check_class"], "state": r["statement_state"],
                                                       "requirements": set()})
        if r["requirement_id"]:
            s["requirements"].add(r["requirement_id"])
    return out


def ledger_update(rows: list[dict], ledger: list[dict]) -> tuple[list[dict], list[str]]:
    """The ledger is append-only: a new statement ID is added with its kind and requirement set; an
    active statement that is retired is marked retired. Nothing else is ever changed by the tool."""
    log, out = [], [dict(x) for x in ledger]
    known = {x["statement_id"]: x for x in out}
    for sid, s in sorted(statement_sets(rows).items(), key=lambda kv: sid_key(kv[0])):
        x = known.get(sid)
        if x is None:
            out.append({"statement_id": sid, "kind": s["kind"], "requirements": " ".join(sorted(s["requirements"], key=rid_key)),
                        "state": s["state"], "note": ""})
            log.append(f"ledger: {sid} registered ({s['kind']}, {' '.join(sorted(s['requirements'])) or 'no requirement'})")
        elif x["state"] == "active" and s["state"] == "retired":
            x["state"] = "retired"
            log.append(f"ledger: {sid} retired")
    out.sort(key=lambda x: sid_key(x["statement_id"]))
    return out, log


def ledger_check(rows: list[dict], ledger: list[dict], req: dict[str, dict]) -> list[str]:
    """R12-01: an ID is never deleted, never repointed to another requirement or kind, and never
    brought back from retired to active. The only permitted change of a requirement set is the loss
    of a requirement that was retired in its inventory."""
    errs = []
    cur = statement_sets(rows)
    seen = set()
    for x in ledger:
        sid = x["statement_id"]
        if sid in seen:
            errs.append(f"id-ledger.csv: {sid} listed twice")
        seen.add(sid)
        s = cur.get(sid)
        if s is None:
            errs.append(f"{sid}: in the identifier ledger but not in the catalogue (statement IDs are never deleted)")
            continue
        if s["kind"] != x["kind"]:
            errs.append(f"{sid}: kind {s['kind']} differs from the ledger ({x['kind']}); a new rule needs a new ID")
        first = set(x["requirements"].split())
        added = s["requirements"] - first
        if added:
            errs.append(f"{sid}: requirement(s) {' '.join(sorted(added))} not in its ledger set ({x['requirements'] or 'none'}); "
                        "an ID is never repointed: give the rule a new statement ID")
        lost = [rid for rid in first - s["requirements"] if (req.get(rid) or {}).get("status") != "retired"]
        if lost:
            errs.append(f"{sid}: requirement(s) {' '.join(sorted(lost))} of its ledger set dropped although still active")
        if x["state"] == "retired" and s["state"] != "retired":
            errs.append(f"{sid}: retired in the ledger but active in the catalogue (a retired ID stays retired)")
    for sid in sorted(set(cur) - seen, key=sid_key):
        errs.append(f"{sid}: not in the identifier ledger; run sync")
    return errs


# --------------------------------------------------------------------------- catalogue rules

def validator_codes() -> set[str]:
    codes = set()
    for f in VALIDATORS.glob("*.py"):
        codes.update(re.findall(r"\bP\d+_[A-Z0-9_]+\b", f.read_text(encoding="utf-8")))
    return codes


def rule_check(rows: list[dict]) -> list[str]:
    errs = []
    pairs = collections.Counter((r["proposed_statement_id"], r["requirement_id"]) for r in rows)
    errs += [f"duplicate catalogue row {k}" for k, v in pairs.items() if v > 1]
    by_sid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid[r["proposed_statement_id"]].append(r)
    numbers: dict[str, set[int]] = collections.defaultdict(set)
    codes = validator_codes()
    for sid, rs in by_sid.items():
        m = SID.match(sid)
        if not m:
            errs.append(f"{sid}: not of the form P12-<part>-<kind>-<nn>")
            continue
        numbers[sid[:-3]].add(int(m.group(3)))
        r0 = rs[0]
        for k in ("part", "check_class", "agreement_status", "statement_state", "statement_rev"):
            if len({r[k] for r in rs}) > 1:
                errs.append(f"{sid}: rows differ in {k}")
        if KIND_PREFIX.get(r0["check_class"]) != m.group(2):
            errs.append(f"{sid}: check_class {r0['check_class']} does not match the ID")
        if m.group(1) != r0["part"]:
            errs.append(f"{sid}: part {r0['part']} does not match the ID")
        for r in rs:
            if r["agreement_status"] not in CLASSES:
                errs.append(f"{sid}: class {r['agreement_status']!r}")
            if r["severity"] not in SEVERITIES:
                errs.append(f"{sid}: severity {r['severity']!r}")
            if r["statement_state"] not in ("active", "retired"):
                errs.append(f"{sid}: state {r['statement_state']!r}")
            if r["statement_state"] == "retired" and not r["retired_because"]:
                errs.append(f"{sid}: retired without retired_because")
            if not r["requirement_id"] and (r["agreement_status"] != "experimental" or not r["class_reason"]):
                errs.append(f"{sid}: a statement without a requirement is experimental with a reason")
            if r["agreement_status"] == "editor-resolved" and not r["direction"]:
                errs.append(f"{sid}: editor-resolved without direction")
            if (r["statement_state"] == "active" and r["agreement_status"] == "agreed" and int(r["statement_rev"] or 1) > 1
                    and not re.match(r"(editorial|source):", r["revision_basis"])):
                errs.append(f"{sid}: agreed at revision {r['statement_rev']} needs a revision_basis 'editorial: ...' or "
                            "'source: ...' (a change in substance by an editor direction makes the requirement editor-resolved)")
            if r["coverage"] not in MAPPINGS + ("out-of-scope",):
                errs.append(f"{sid}: coverage {r['coverage']!r}")
            for c in r["validator_code"].split():
                if c not in codes:
                    errs.append(f"{sid}: validator code {c} not found in tools/validation")
            for x in r["replaced_by"].split():
                tgt = by_sid.get(x)
                if not tgt:
                    errs.append(f"{sid}: replaced_by {x} does not exist")
                elif tgt[0]["statement_state"] != "active":
                    errs.append(f"{sid}: replaced_by {x} is not active")
    for pre, nums in numbers.items():
        gaps = sorted(set(range(1, max(nums) + 1)) - nums)
        if gaps:
            errs.append(f"{pre}: numbers {gaps} missing; statement IDs are never deleted (retire them)")
    stm = yaml.safe_load((POC / "statements.yaml").read_text(encoding="utf-8"))["statements"]
    for sid, st in stm.items():
        if sid not in by_sid:
            errs.append(f"tools/conformance/statements.yaml: {sid} not in the catalogue")
        elif sorted(st.get("requirements") or []) != sorted(r["requirement_id"] for r in by_sid[sid] if r["requirement_id"]):
            errs.append(f"tools/conformance/statements.yaml: {sid} requirements differ from the catalogue")
    return errs


# --------------------------------------------------------------------------- vectors

def repo_vectors(rows: list[dict]) -> list[dict]:
    """Example MPDs of the repository with their expected validator codes (tests/mpd-expectations.yaml)."""
    exp = yaml.safe_load(EXPECTATIONS.read_text(encoding="utf-8"))
    code_sids: dict[str, set[str]] = collections.defaultdict(set)
    for r in rows:
        if r["statement_state"] == "active":
            for c in r["validator_code"].split():
                code_sids[c].add(r["proposed_statement_id"])
    out = []
    for validator, files in sorted(exp.items()):
        for path, res in sorted((files or {}).items()):
            res = res or {}
            p = ROOT / path
            errors, warnings = res.get("errors") or [], res.get("warnings") or []
            sids = sorted({s for c in errors + warnings for s in code_sids.get(c, ())}, key=sid_key)
            vid = "repo:" + re.sub(r"^specs/|\.mpd$", "", path)
            out.append({"vector_id": vid, "set": "repo", "path": path, "segments": "no",
                        "sha256": sha256_text_file(p) if p.exists() else "MISSING",
                        "hash_basis": "file with LF line endings", "checked_by": validator,
                        "expected": " ".join(errors + warnings) or "accepted",
                        "negative_for": " ".join(sids), "origin": "tests/mpd-expectations.yaml"})
    return out


def poc_vectors() -> list[dict]:
    sys.path.insert(0, str(POC))
    import make_test_vectors as mk  # noqa: E402
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, mpd in sorted(mk.write_all(Path(tmp)).items()):
            seg = mpd.with_suffix(".mp4")
            out.append({"vector_id": f"poc:{name}", "set": "poc", "path": f"make_test_vectors.py {name}",
                        "segments": "yes", "sha256": sha256_text_file(mpd),
                        "media_sha256": sha256_bytes(seg.read_bytes()),
                        "hash_basis": "MPD with LF line endings; media bytes", "checked_by": "check_ondemand_segments.py",
                        "expected": "pass" if not mk.EXPECTED[name] else "not pass",
                        "negative_for": " ".join(sorted(mk.EXPECTED[name], key=sid_key)),
                        "origin": "tools/conformance/make_test_vectors.py"})
    return out


def c8_vectors(comparison: list[dict]) -> list[dict]:
    neg: dict[str, set[str]] = collections.defaultdict(set)
    pos: dict[str, set[str]] = collections.defaultdict(set)
    for c in comparison:
        vid = "c8:" + c["key"].split("#")[0]
        target = {"DETECT": neg, "NODETECT": pos}.get(c["expected"])
        if target is not None:
            target[vid].update(c["p12_ids"].split())
    out = []
    for v in read_csv(C8 / "vectors.csv"):
        vid = v["vector_id"]
        out.append({"vector_id": vid, "set": "c8", "path": v["path"], "segments": "yes" if v["segments"] == "1" else "no",
                    "sha256": v["sha256"], "hash_basis": v["hash_basis"], "checked_by": "Conformance Software 59d220b; dashcheck 3904445",
                    "expected": "see campaign8/comparison.csv",
                    "negative_for": " ".join(sorted(neg.get(vid, ()), key=sid_key)),
                    "positive_for": " ".join(sorted(pos.get(vid, ()), key=sid_key)),
                    "origin": f"campaign 8 ({v['list']}; {v['source']})"})
    return out


VECTOR_COLUMNS = ["vector_id", "set", "path", "segments", "sha256", "media_sha256", "hash_basis", "checked_by",
                  "expected", "negative_for", "positive_for", "origin"]


# --------------------------------------------------------------------------- crosswalk

def mapped(v: str) -> bool:
    return v in ("covered", "partial")


def best(values: list[str]) -> str:
    order = ["covered", "partial", "missing", "outside", "out-of-scope", "not-assessed"]
    vals = [("outside" if v == "out-of-scope" else v) for v in values if v]
    return min(vals, key=order.index) if vals else "not-assessed"


def load_issues() -> list[dict]:
    return read_csv(ISSUES)


def crosswalk(rows: list[dict]) -> list[dict]:
    cov = collections.defaultdict(list)
    for c in read_csv(C8 / "coverage.csv"):
        cov[c["proposed_statement_id"]].append(c)
    comp = read_csv(C8 / "comparison.csv")
    issues = load_issues()
    by_sid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid[r["proposed_statement_id"]].append(r)
    out = []
    for sid in sorted(by_sid, key=sid_key):
        rs = by_sid[sid]
        r0 = rs[0]
        reqs = [r["requirement_id"] for r in rs if r["requirement_id"]]
        cs = cov.get(sid, [])
        assessed = bool(cs)
        conf_map = best([r["coverage"] for r in rs]) if assessed or any(r["coverage"] != "not-assessed" for r in rs) else "not-assessed"
        dc_map = best([c["dc_mapping"] for c in cs]) if assessed else "not-assessed"
        if r0["check_class"] in ("client", "manual"):
            # campaign 8 rule: client and manual statements are outside automated validation
            conf_map = "outside" if conf_map == "not-assessed" else conf_map
            dc_map = "outside" if dc_map == "not-assessed" else dc_map
        cmp_rows = [c for c in comp if sid in c["p12_ids"].split()]
        agree = collections.Counter(c["agreement"] for c in cmp_rows)
        correct = collections.Counter(c["correct_tool"] for c in cmp_rows)
        defects = sorted({d for c in cs for d in c["confirmed_defects_c6"].split()})
        notes = " ".join(r["mapping_note"] for r in rs)
        iss = []
        for i in issues:
            hit = (set(i["defects"].split()) & set(defects)) or (set(i["requirements"].split()) & set(reqs)) \
                or sid in i["statements"].split()
            if not hit and i["note_pattern"] and re.search(i["note_pattern"], notes):
                hit = True
            if hit:
                iss.append(i["issue"])
        if mapped(conf_map) and mapped(dc_map):
            bucket = "both"
        elif mapped(conf_map):
            bucket = "conformance-only"
        elif mapped(dc_map):
            bucket = "dashcheck-only"
        elif conf_map == "not-assessed" and dc_map == "not-assessed":
            bucket = "not-assessed"
        elif conf_map == "outside" and dc_map in ("outside", "not-assessed"):
            bucket = "outside"
        else:
            bucket = "neither"
        if cmp_rows:
            disagreements = agree.get("disagree", 0)
            agreement = f"{agree.get('agree', 0)} agree, {disagreements} disagree, {len(cmp_rows)} rows"
        else:
            agreement = ""
        codes = sorted({c for r in rs for c in r["validator_code"].split()})
        exp_codes = [c for c in codes if c in EXPERIMENTAL_CODES]
        rev = int(r0["statement_rev"] or 1)
        out.append({
            "statement_id": sid, "statement_rev": r0["statement_rev"], "statement_state": r0["statement_state"],
            "part": r0["part"], "requirement_ids": " ".join(reqs), "check_kind": r0["check_class"],
            "class": r0["agreement_status"], "direction": r0["direction"], "severity": r0["severity"],
            "refers_to": r0["part_revision"], "local_validator_codes": " ".join(codes),
            "experimental_codes": " ".join(exp_codes),
            "conformance_mapping": conf_map,
            "conformance_test_case": " || ".join(x for x in (r["conf_statement"] for r in rs) if x)[:300],
            "conformance_where": " ".join(x for x in (r["conf_file_line"] for r in rs) if x)[:300],
            "conformance_executed": "yes" if any(c["conf_executed"] == "yes" for c in cs) else ("no" if assessed else ""),
            "conformance_verified": "yes" if any(c["conf_verified"] == "yes" for c in cs) else ("no" if assessed else ""),
            "dashcheck_mapping": dc_map,
            "dashcheck_rules": " ".join(sorted({x for c in cs for x in c["dc_rules"].split()})),
            "dashcheck_executed": "yes" if any(c["dc_executed"] == "yes" for c in cs) else ("no" if assessed else ""),
            "dashcheck_verified": "yes" if any(c["dc_verified"] == "yes" for c in cs) else ("no" if assessed else ""),
            "coverage_bucket": bucket, "comparison": agreement,
            "correct_tool": "; ".join(f"{k} {v}" for k, v in sorted(correct.items())),
            "confirmed_defects": " ".join(defects), "upstream_issues": " ".join(iss),
            "campaign8_basis": ("rev 1; requirement changed since, re-evaluate" if assessed and rev > 1
                                else "rev 1" if assessed else ""),
            "replaced_by": r0["replaced_by"], "feature_ids": " ".join(sorted({f for r in rs for f in r["feature_ids"].split()})),
        })
    return out


CROSS_COLUMNS = ["statement_id", "statement_rev", "statement_state", "part", "requirement_ids", "check_kind", "class",
                 "direction", "severity", "refers_to", "local_validator_codes", "experimental_codes",
                 "conformance_mapping", "conformance_test_case", "conformance_where", "conformance_executed",
                 "conformance_verified", "dashcheck_mapping", "dashcheck_rules", "dashcheck_executed",
                 "dashcheck_verified", "coverage_bucket", "comparison", "correct_tool", "confirmed_defects",
                 "upstream_issues", "campaign8_basis", "replaced_by", "feature_ids"]


# --------------------------------------------------------------------------- feature coverage

def feature_coverage(rows: list[dict]) -> list[dict]:
    if not FEATURE_REVIEW.exists():
        return []
    active = {r["proposed_statement_id"] for r in rows if r["statement_state"] == "active"}
    by_req: dict[str, set[str]] = collections.defaultdict(set)
    by_feat: dict[str, set[str]] = collections.defaultdict(set)
    replaced = {r["proposed_statement_id"]: r["replaced_by"].split() for r in rows if r["replaced_by"]}
    for r in rows:
        if r["requirement_id"]:
            by_req[r["requirement_id"]].add(r["proposed_statement_id"])
        for f in r["feature_ids"].split():
            by_feat[f].add(r["proposed_statement_id"])
    out = []
    for f in read_csv(FEATURE_REVIEW):
        fid = f["feature_id"]
        sids = set(f["part12_statement_ids"].split()) | by_feat.get(fid, set())
        for rid in f["requirement_ids"].split():
            sids |= by_req.get(rid, set())
        for s in list(sids):
            sids |= set(replaced.get(s, []))
        act = sorted(sids & active, key=sid_key)
        owner = f["owning_part"]
        homed = bool(re.match(r"P[234]#", owner))
        reason = ""
        if not act:
            reason = NO_STATEMENT.get(fid, "")
        out.append({"feature_id": fid, "status": f["iop_support_status"], "owning_part": owner,
                    "active_statements": " ".join(act), "retired_statements": " ".join(sorted(sids - active, key=sid_key)),
                    "homed_in_parts_2_to_4": "yes" if homed else "no", "no_statement_reason": reason})
    return out


# Features homed in Parts 2 to 4 for which Part 12 records no statement, with the reason.
NO_STATEMENT = {
    "ll-multicast": "placeholder clause in Part 4 without requirements; a statement is added when Part 4 has text",
    "fast-switching": "for further study in Part 4, no requirements; a statement is added when Part 4 has text",
}

FEATURE_COLUMNS = ["feature_id", "status", "owning_part", "homed_in_parts_2_to_4", "active_statements",
                   "retired_statements", "no_statement_reason"]


# --------------------------------------------------------------------------- include file

def h(text: str) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(caption: str, head: list[str], body: list[list[str]], tid: str = "") -> str:
    lines = [f'<table class="data"{f" id={tid}" if tid else ""}>', f"  <caption>{caption}</caption>", "  <thead>",
             "    <tr>" + "".join(f"<th>{x}" for x in head), "  <tbody>"]
    lines += ["    <tr>" + "".join(f"<td>{x}" for x in row) for row in body]
    lines.append("</table>")
    return "\n".join(lines)


def include_text(rows: list[dict], cross: list[dict], vectors: list[dict], features: list[dict]) -> str:
    out = ["<!-- Generated by tools/conformance/part12_catalogue.py generate. Do not edit by hand. -->", "",
           '<h2 class="no-num" id="annex-crosswalk">Annex A: Statement catalogue and validator crosswalk (generated)</h2>', "",
           "This annex is generated from `docs/reconciliation/part12/check-catalogue.csv`, the requirement "
           "inventories of Parts 2, 3 and 4, the committed campaign 8 snapshot "
           "(`docs/reconciliation/part12/campaign8/`) and the test vector registry. The per-statement data "
           "are in `docs/reconciliation/part12/crosswalk.csv`.", "",
           '<h3 class="no-num" id="annex-crosswalk-counts">A.1 Statements by class and state</h3>', ""]
    cnt = collections.Counter((c["part"], c["class"], c["statement_state"]) for c in cross)
    parts = sorted({c["part"] for c in cross}, key=int)
    body = []
    for p in parts + ["all"]:
        sel = lambda cl, st: sum(v for (pp, c, s), v in cnt.items() if (p == "all" or pp == p) and c == cl and s == st)  # noqa: E731
        body.append([f"Part {p}" if p != "all" else "<b>All</b>"] + [str(sel(cl, "active")) for cl in CLASSES]
                    + [str(sum(sel(cl, "retired") for cl in CLASSES))]
                    + [str(sum(sel(cl, st) for cl in CLASSES for st in ("active", "retired")))])
    out.append(table("Part 12 statements by conformance class (active) and retired statements.",
                     ["Statements of", "Agreed", "Editor-resolved", "Experimental", "Retired", "Total"], body))
    out += ["", '<h3 class="no-num" id="annex-crosswalk-coverage">A.2 Coverage by the DASH-IF Conformance Software and dashcheck</h3>', "",
            "A tool covers a statement here when its campaign 8 mapping is <i>covered</i> or <i>partial</i>. "
            "A mapping is read from the tool source and is not an executed check; the executed and verified "
            "columns are from the campaign 8 runs. Statements added after campaign 8 are <i>not assessed</i>.", ""]
    act = [c for c in cross if c["statement_state"] == "active"]
    buckets = ["both", "conformance-only", "dashcheck-only", "neither", "outside", "not-assessed"]
    body = []
    for cl in list(CLASSES) + ["all"]:
        sel = [c for c in act if cl == "all" or c["class"] == cl]
        b = collections.Counter(c["coverage_bucket"] for c in sel)
        body.append([cl if cl != "all" else "<b>All active</b>", str(len(sel))] + [str(b.get(x, 0)) for x in buckets]
                    + [str(sum(1 for c in sel if c["conformance_executed"] == "yes")),
                       str(sum(1 for c in sel if c["dashcheck_executed"] == "yes")),
                       str(sum(1 for c in sel if "yes" in (c["conformance_verified"], c["dashcheck_verified"])))])
    out.append(table("Active statements by tool coverage (campaign 8 data; mapping, execution and verification).",
                     ["Class", "Statements", "Both tools", "Conformance Software only", "dashcheck only", "Neither",
                      "Outside automated validation", "Not assessed", "Conformance executed", "dashcheck executed",
                      "Verified by a tool"], body))
    vc = collections.Counter(v["set"] for v in vectors)
    out += ["", '<h3 class="no-num" id="annex-crosswalk-vectors">A.3 Test vectors</h3>', "",
            table("Registered test vectors (docs/reconciliation/part12/vectors.csv).", ["Set", "Vectors", "Source"],
                  [["repo", str(vc.get("repo", 0)), "example MPDs of Parts 2 to 5 and 9 with expected validator codes"],
                   ["poc", str(vc.get("poc", 0)), "synthetic on-demand vectors of the proof of concept"],
                   ["c8", str(vc.get("c8", 0)), "campaign 8 validator comparison vectors (Conformance Software and dashcheck)"]])]
    if features:
        homed = [f for f in features if f["homed_in_parts_2_to_4"] == "yes"]
        none = [f for f in homed if not f["active_statements"]]
        out += ["", '<h3 class="no-num" id="annex-crosswalk-features">A.4 Feature coverage</h3>', "",
                f"Of the {len(features)} features of Part 13, {len(homed)} are homed in Parts 2 to 4. "
                f"{len(homed) - len(none)} of them have at least one active statement. "
                + ("Without a statement: " + "; ".join(f"`{f['feature_id']}` ({h(f['no_statement_reason'])})" for f in none) + "."
                   if none else "All have at least one active statement.")
                + " The per-feature list is `docs/reconciliation/part12/feature-coverage.csv`."]
    out += ["", '<h3 class="no-num" id="annex-crosswalk-table">A.5 Crosswalk</h3>', "",
            "One row per statement. Retired statements stay listed. Columns: revision; class (A = agreed, "
            "E = editor-resolved with its direction, X = experimental); severity (error, warning, permission); "
            "the mapping of the Conformance Software and of dashcheck (c = covered, p = partial, m = missing, "
            "o = outside automated validation, n = not assessed; a plus sign marks a check that ran in campaign 8, "
            "a star a check verified on a positive and a negative vector); campaign 8 agreement of the two tools; "
            "upstream issues.", ""]
    letter = {"covered": "c", "partial": "p", "missing": "m", "outside": "o", "not-assessed": "n"}
    cls_l = {"agreed": "A", "editor-resolved": "E", "experimental": "X"}
    body = []
    for c in cross:
        cl = cls_l[c["class"]] + (f" {c['direction'].split()[0]}" if c["direction"] else "")
        conf = letter[c["conformance_mapping"]] + ("+" if c["conformance_executed"] == "yes" else "") \
            + ("*" if c["conformance_verified"] == "yes" else "")
        dc = letter[c["dashcheck_mapping"]] + ("+" if c["dashcheck_executed"] == "yes" else "") \
            + ("*" if c["dashcheck_verified"] == "yes" else "")
        state = "" if c["statement_state"] == "active" else "retired" + (f", see {c['replaced_by']}" if c["replaced_by"] else "")
        iss = " ".join(i.replace("DASH-IF-Conformance", "CS").replace("tobbee/dashcheck", "dashcheck") for i in c["upstream_issues"].split())
        body.append([f"{c['statement_id']}", c["statement_rev"], c["requirement_ids"] or "-", c["check_kind"], cl,
                     c["severity"], conf, dc, h(c["comparison"].replace(" rows", "")), h(iss), state])
    out.append(table("Part 12 statements and their coverage by the DASH-IF Conformance Software (59d220b) and dashcheck (3904445).",
                     ["Statement", "Rev", "Requirements", "Kind", "Class", "Severity", "Conformance Software", "dashcheck",
                      "Campaign 8 agreement", "Issues", "State"], body))
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------- campaign 8 import

CAMPAIGN_FILES = ("coverage-both.csv", "comparison-results.csv", "tools/vectors.tsv", "tools/vectors-derived.tsv",
                  "tools/vectors-chunked.tsv", "COVERAGE-BOTH-VALIDATORS.md", "COMPARISON.md")


def import_campaign8(src: Path, campaign: int = 8, commit: str = "4263a03") -> None:
    """Refresh the committed snapshot from the validator-comparison folder of a campaign (8 or later,
    campaign 8 file layout)."""
    missing = [f for f in ("SHA256SUMS", "coverage-both.csv", "comparison-results.csv") if not (src / f).is_file()]
    if missing:
        raise SystemExit(f"{src}: not a validator-comparison folder in the campaign 8 layout; missing: "
                         + ", ".join(missing))
    tag = f"c{campaign}"
    out_dir = P12 / f"campaign{campaign}"
    sums = {}
    for line in (src / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            d, f = line.split(None, 1)
            sums[f.strip()] = d
    prov = []
    for f in CAMPAIGN_FILES:
        if not (src / f).is_file():
            if campaign == 8:
                raise SystemExit(f"{src / f}: missing")
            continue
        d = sha256_bytes((src / f).read_bytes())
        listed = sums.get(f)
        if listed and listed != d:
            raise SystemExit(f"{f}: SHA-256 differs from SHA256SUMS")
        prov.append({"file": f"campaign{campaign}/validator-comparison/{f}", "sha256": d,
                     "in_SHA256SUMS": "yes" if listed else "no"})
    keep = ["proposed_statement_id", "requirement_id", "agreement_status", "conf_mapping", "conf_executed",
            "conf_verified", "conf_verified_detail", "dc_mapping", "dc_rules", "dc_executed", "dc_verified",
            "dc_verified_detail", "dc_note", "comparison_rows", "confirmed_defects_c6"]
    cov = [{k: r[k] for k in keep} for r in read_csv(src / "coverage-both.csv")]
    comp = []
    for r in read_csv(src / "comparison-results.csv"):
        comp.append({"key": r["key"], "candidate": r["candidate"], "classification": r["classification"],
                     "p12_ids": " ".join(SID_ANY.findall(r["p12_ids"])),
                     "req_ids": " ".join(re.findall(r"P\d+-R\d{3}", r["req_ids"])), "check": r["check"],
                     "expected": r["expected"], "conf_outcome": r["conf_outcome"], "dc_outcome": r["dc_outcome"],
                     "agreement": r["agreement"], "conf_correct": r["conf_correct"], "dc_correct": r["dc_correct"],
                     "correct_tool": r["correct_tool"], "note": r["note"]})
    assets = src.parents[1]
    ports = {"9000": assets / "campaign6" / "conformance-verification",
             "9001": assets / "campaign6" / "integration-p4-r015-r016" / "vectors",
             "9002": assets / "campaign6" / "prft-artefacts" / "artefacts",
             "9004": src / "vectors" / "p12-poc"}
    vec = []
    for lst, f in (("primary", "vectors.tsv"), ("derived", "vectors-derived.tsv"), ("chunked", "vectors-chunked.tsv")):
        if not (src / "tools" / f).is_file():
            continue
        for r in csv.DictReader(open(src / "tools" / f, encoding="utf-8", newline=""), delimiter="\t"):
            path, port = r["path"], r.get("port", "")
            if port == "9003" or r.get("source") == "repo":
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:specs/{path}"], capture_output=True,
                                      check=True, stdin=subprocess.DEVNULL).stdout
                digest, basis = sha256_bytes(blob), f"git blob at {commit} (LF), as served from " + ("IOPv5-part12/specs" if campaign == 8 else "specs/")
            else:
                if path.startswith("C8-SD/") and campaign == 8:
                    fp = src / "vectors" / "cs-mpd-sd" / path[len("C8-SD/"):]
                else:
                    fp = ports[port] / path
                digest, basis = sha256_bytes(fp.read_bytes()), "MPD bytes as served"
            vec.append({"vector_id": f"{tag}:" + r["id"], "list": lst, "source": r["source"], "path": path,
                        "segments": r["seg"], "modules": r["modules"].strip('"'), "sha256": digest, "hash_basis": basis})
    out_dir.mkdir(parents=True, exist_ok=True)
    write_if_changed(out_dir / "coverage.csv", csv_text(cov, keep))
    if comp:
        write_if_changed(out_dir / "comparison.csv", csv_text(comp, list(comp[0])))
    if vec:
        write_if_changed(out_dir / "vectors.csv", csv_text(vec, list(vec[0])))
    write_if_changed(out_dir / "provenance.csv", csv_text(prov, list(prov[0])))
    print(f"campaign {campaign} snapshot ({out_dir.relative_to(ROOT)}): {len(cov)} coverage rows, "
          f"{len(comp)} comparison rows, {len(vec)} vectors")


# --------------------------------------------------------------------------- main

def generated(rows: list[dict]) -> dict[Path, str]:
    cross = crosswalk(rows)
    vectors = repo_vectors(rows) + poc_vectors() + c8_vectors(read_csv(C8 / "comparison.csv"))
    features = feature_coverage(rows)
    return {OUT_CROSSWALK: csv_text(cross, CROSS_COLUMNS), OUT_VECTORS: csv_text(vectors, VECTOR_COLUMNS),
            OUT_FEATURES: csv_text(features, FEATURE_COLUMNS),
            OUT_INCLUDE: include_text(rows, cross, vectors, features)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["sync", "generate", "check", "import-campaign8", "import-campaign"])
    ap.add_argument("source", nargs="?", type=Path, help="validator-comparison folder (import commands)")
    ap.add_argument("--campaign", type=int, help="campaign number (import-campaign; 9 or later)")
    ap.add_argument("--commit", default=None, help="commit of the repository examples (import-campaign)")
    args = ap.parse_args(argv)
    if args.command in ("import-campaign8", "import-campaign"):
        if not args.source:
            ap.error(f"{args.command} needs the validator-comparison folder")
        if args.command == "import-campaign8":
            import_campaign8(args.source)
        else:
            if not args.campaign or args.campaign <= 8:
                ap.error("import-campaign needs --campaign 9 or later (use import-campaign8 for campaign 8)")
            import_campaign8(args.source, args.campaign, args.commit or "HEAD")
        return 0
    rows = read_csv(CATALOGUE)
    req = load_requirements()
    synced, log = sync(rows, req)
    ledger = read_csv(LEDGER) if LEDGER.exists() else []
    new_ledger, ledger_log = ledger_update(synced, ledger)
    if args.command == "sync":
        for line in log + ledger_log:
            print(line)
        changed = write_if_changed(CATALOGUE, csv_text(synced, COLUMNS))
        print(f"{CATALOGUE.relative_to(ROOT)}: {'updated' if changed else 'unchanged'}")
        changed = write_if_changed(LEDGER, csv_text(new_ledger, LEDGER_COLUMNS))
        print(f"{LEDGER.relative_to(ROOT)}: {'updated' if changed else 'unchanged'}")
        return 0
    if args.command == "generate":
        for path, text in generated(synced).items():
            print(f"{path.relative_to(ROOT)}: {'updated' if write_if_changed(path, text) else 'unchanged'}")
        return 0
    problems = []
    if norm(CATALOGUE.read_text(encoding="utf-8")) != csv_text(synced, COLUMNS):
        problems.append(f"{CATALOGUE.relative_to(ROOT)} is not in sync with the inventories; run sync: "
                        + "; ".join(log[:8]))
    problems += rule_check(synced)
    if not LEDGER.exists():
        problems.append(f"{LEDGER.relative_to(ROOT)} missing; run sync")
    elif norm(LEDGER.read_text(encoding="utf-8")) != csv_text(new_ledger, LEDGER_COLUMNS):
        problems.append(f"{LEDGER.relative_to(ROOT)} is not up to date; run sync: " + "; ".join(ledger_log[:8]))
    problems += ledger_check(synced, new_ledger, req)
    for path, text in generated(synced).items():
        if not path.exists() or norm(path.read_text(encoding="utf-8")) != text:
            problems.append(f"{path.relative_to(ROOT)} is stale; run generate")
    for p in problems:
        print("ERROR:", p)
    print(f"part12 catalogue check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
