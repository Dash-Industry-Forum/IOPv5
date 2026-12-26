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
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import part12_outcomes as po  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reconciliation"))
import requirements_inventory as ri  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P12 = ROOT / "docs" / "reconciliation" / "part12"
CATALOGUE = P12 / "check-catalogue.csv"
LEDGER = P12 / "id-ledger.csv"
CODE_LINKS = P12 / "code-links.csv"
OUT_CHECKS = P12 / "checks.csv"
C8 = P12 / "campaign8"
ISSUES = P12 / "upstream-issues.csv"
EDITIONS = P12 / "editions.csv"
OUT_CROSSWALK = P12 / "crosswalk.csv"
OUT_VECTORS = P12 / "vectors.csv"
OUT_FEATURES = P12 / "feature-coverage.csv"
OUT_ISO = P12 / "iso-pending.csv"
OUT_INCLUDE = ROOT / "specs" / "part12-conformance-reference-tools" / "02-catalogue-crosswalk.inc.md"
FEATURE_REVIEW = ROOT / "docs" / "editor-candidate" / "feature-inventory-review.csv"
EXPECTATIONS = ROOT / "tests" / "mpd-expectations.yaml"
VALIDATORS = ROOT / "tools" / "validation"
POC = ROOT / "tools" / "conformance"

# Parts with a requirement inventory (docs/reconciliation/partNN/requirements.yaml). Adding a part
# here, or new IDs to an inventory, is a data update: run `sync`, then `generate`.
INVENTORY_PARTS = {2: "part02-core-cmaf", 3: "part03-on-demand", 4: "part04-live-low-latency",
                   11: "part11-additional-technologies"}
SPEC_DIRS = {2: "part02-core-cmaf", 3: "part03-on-demand", 4: "part04-live-low-latency",
             5: "part05-ad-insertion", 7: "part07-video", 8: "part08-audio", 9: "part09-text",
             10: "part10-events", 11: "part11-additional-technologies"}

CURATED = ["proposed_statement_id", "part", "requirement_id", "iopv5_clause", "iopv5_anchor",
           "iopv5_source", "check_class", "agreement_status", "validator_code", "coverage",
           "conf_module", "conf_file_line", "conf_statement", "conf_spec_version_section",
           "mapping_note", "proposed_part12_row"]
ADDED = ["statement_state", "statement_rev", "requirement_state", "requirement_fingerprint",
         "part_revision", "severity", "direction", "class_override", "class_reason", "replaced_by",
         "retired_because", "revision_note", "feature_ids", "title", "revision_basis", "severity_keywords",
         "severity_basis", "iso_verification"]
COLUMNS = CURATED + ADDED

KIND_PREFIX = {"mpd": "MPD", "segment": "SEG", "cross": "XV", "client": "CLI", "manual": "MAN"}
CLASSES = ("agreed", "editor-resolved", "experimental")
SEVERITIES = ("error", "warning", "permission", "info")
MAPPINGS = ("covered", "partial", "missing", "outside", "not-assessed")
SID = re.compile(r"^P12-(\d+)-(MPD|SEG|XV|CLI|MAN)-(\d\d)$")
SID_ANY = re.compile(r"P12-\d+-(?:MPD|SEG|XV|CLI|MAN)-\d\d")
RID = re.compile(r"^P(\d+)-R(\d{3})$")
REGISTER = re.compile(r"\b(D-P\d+-\d+|D-T-\d+[a-z]?|PC-P\d-\d+|D-P3-\d+)\b")

# Validator codes whose check method approximates the rule (R12-05). The rule is settled, but the
# input of the check does not contain what the rule compares, so the check uses a stated bound or
# an assumption, and a finding is reported as warn, never as fail (Part 12 #executable-checks;
# resolution log H-11). The statement keeps its class and severity. Part 2 (P2-R175, P2-R176,
# P2-R180, #producer-reference-time) compares mappings within the duration of one sample; the MPD
# does not give the sample duration, so both validators use a 2 ms bound (D-T-03 working value).
# P4-R208 has an exception that depends on the intent of the service, which an MPD does not show.
APPROXIMATE_CODES = {
    "P2_PRFT_MAPPING_DIFFERS": "MPD-only bound of 2 ms for 'within one sample' (P2-R176; D-T-03 working value)",
    "P4_LL_PRFT_MAPPING_DIFFERS": "MPD-only bound of 2 ms for 'within one sample' (P4-R094; D-T-03 working value)",
    "P4_LL_PRFT_MAPPING_CONFLICT": "MPD-only bound of 2 ms for 'within one sample' (P2-R176; D-T-03 working value)",
    "P4_LL_LEAP_SECOND_INFORMATION_MISSING": "the exception of P4-R208 (presentation not meant to remain accessible across "
                                             "a possible leap second) depends on the intent of the service",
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
    for rid, v in iso_pending(req).items():
        req[rid]["_iso_pending"] = v
    return req


# Qualification B1-2 (campaign 12): a requirement whose ISO claim is not yet verified carries a Bikeshed note
# that starts exactly "Note: ISO verification pending (V-NN): " after it. The note is matched here, in the
# source, not in a hand-kept list.
ISO_NOTE = re.compile(r"^Note: ISO verification pending \((V-\d+)\)")
LIST_ITEM = re.compile(r"^([-*]|\d+\.) ")


def iso_pending(req: dict[str, dict], root: Path | None = None) -> dict[str, str]:
    """Requirement ID -> V-numbers of the 'ISO verification pending' notes that follow it.

    A note belongs to the requirement it follows, in the same clause: to the requirement sentences of the
    nearest preceding paragraph that holds a requirement, or, if that text is a list item, to the last
    requirement sentence of the item (a list item can hold nested items and paragraphs; a note at its end
    follows its last requirement). Other notes, and paragraphs without a requirement (an explanation of
    the rule just stated), are passed over; a list item without a requirement and a heading end the search.
    Examples, figures, tables and comments are not text blocks (requirements_inventory.blocks). The rule
    is positional: a note meant for several requirements of a list follows each of them. A note that finds
    no requirement is reported by `unattached_iso_notes`; every match is listed in iso-pending.csv."""
    root = root or ROOT
    by_file: dict[str, list[dict]] = collections.defaultdict(list)
    for r in req.values():
        if r.get("status") != "retired" and r.get("file"):
            by_file[r["file"]].append(r)
    out: dict[str, list[str]] = collections.defaultdict(list)
    for file, recs in by_file.items():
        for vno, hit, _line in _iso_notes(root / file, recs):
            for rid in hit:
                if vno not in out[rid]:
                    out[rid].append(vno)
    return {rid: " ".join(sorted(v, key=lambda x: int(x[2:]))) for rid, v in out.items()}


def _iso_notes(path: Path, recs: list[dict]):
    """(V-number, requirement IDs, line) per 'ISO verification pending' note of one source file."""
    if not path.exists():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    prev: list[tuple] = []  # text blocks of the current clause: (text, is_list_item)
    last_anchor = None
    for line_no, anchor, _title, _number, text in ri.blocks(lines):
        if anchor != last_anchor:
            prev, last_anchor = [], anchor
        m = ISO_NOTE.match(text)
        if not m:
            prev.append((text, bool(LIST_ITEM.match(lines[line_no - 1].strip()))))
            continue
        hit: list[str] = []
        for b_text, is_item in reversed(prev):
            if ri.SKIP_PARA.match(b_text):
                continue
            body = ri.plain(b_text)
            hit = [rid for _pos, rid in sorted((body.find(r["text"]), r["id"]) for r in recs
                                               if r.get("anchor") == anchor and r["text"] and r["text"] in body)]
            if is_item:
                hit = hit[-1:]
            if hit or is_item:
                break
        yield m.group(1), hit, line_no


ISO_COLUMNS = ["file", "line", "v_number", "requirement_ids", "statement_ids", "held_experimental", "remark"]


def iso_table(rows: list[dict], req: dict[str, dict]) -> list[dict]:
    """One row per 'ISO verification pending' note of the inventoried parts: the requirements it belongs to,
    their active statements and those held experimental by qualification B1-2."""
    by_rid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        if r["statement_state"] == "active" and r["requirement_id"]:
            by_rid[r["requirement_id"]].append(r)
    out = []
    for file in sorted({q["file"] for q in req.values() if q.get("file")}):
        recs = [q for q in req.values() if q.get("file") == file and q.get("status") != "retired"]
        for vno, hit, line in _iso_notes(ROOT / file, recs):
            sids = sorted({r["proposed_statement_id"] for rid in hit for r in by_rid[rid]}, key=sid_key)
            held = sorted({r["proposed_statement_id"] for rid in hit for r in by_rid[rid]
                           if r["class_reason"].startswith("ISO verification pending")}, key=sid_key)
            out.append({"file": file, "line": str(line), "v_number": vno, "requirement_ids": " ".join(hit),
                        "statement_ids": " ".join(sids), "held_experimental": " ".join(held),
                        "remark": "" if hit else "follows no requirement sentence (informative note)"})
    return out


def unattached_iso_notes(req: dict[str, dict], root: Path | None = None) -> list[str]:
    root = root or ROOT
    out = []
    files = sorted({r["file"] for r in req.values() if r.get("file")})
    for file in files:
        recs = [r for r in req.values() if r.get("file") == file and r.get("status") != "retired"]
        for vno, hit, line in _iso_notes(root / file, recs):
            if not hit:
                out.append(f"{file}:{line}: note {vno} follows no requirement sentence")
    return out


def classify(r: dict) -> tuple[str, str, str]:
    """(class, reason, direction) of a check of requirement r, from the inventory's agreement."""
    a = (r.get("agreement") or "").strip().lower()
    src = r.get("source") or {}
    if a.startswith("editor-resolved"):
        return "editor-resolved", "", direction_of(r)
    # FR-03 (campaign 12): the class follows the status of the requirement in its part. Part 4 and Part 11
    # record that status in `disposition` (agreed, editor-resolved, open); `agreement` names the source and
    # its agreement. A requirement whose source text is agreed but that the part resolved by an editor
    # direction is editor-resolved, not agreed.
    if str(r.get("disposition") or "").strip().lower() == "editor-resolved":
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
    # The source document and locator are read last (Part 11 records the direction there, for example
    # "EDITOR-DIRECTIONS.md, direction A" with the locator "c10-B/D-P11-05").
    texts = [r.get("rationale") or ""] + [h.get("change", "") for h in r.get("history") or []] \
        + [str(src.get("document") or ""), loc]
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
    # FR-03 (campaign 12): Part 4 records the directions of a requirement in depends_on (dir-A to dir-H).
    # They are read only when the source, the rationale and the history name no direction, so that the
    # direction of every other editor-resolved requirement stays as it was.
    if not d:
        deps = [str(x) for x in r.get("depends_on") or []]
        for x in deps:
            m = re.fullmatch(r"dir-([A-H])", x)
            if m:
                d = m.group(1)
                break
        for reg in REGISTER.findall(" ".join(deps)):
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

def statement_keywords(r: dict, q: dict | None) -> list[str]:
    """Keywords a statement tests: severity_keywords (';'-separated) when a requirement that mixes
    keywords is split into several statements (R12-04), else all keywords of the requirement."""
    own = [k.strip() for k in (r.get("severity_keywords") or "").split(";") if k.strip()]
    return own or list((q or {}).get("keywords") or [])


# Sources whose agreed DASH-IF text is a basis of a requirement independent of the ISO standard.
INDEPENDENT_SOURCES = ("tm", "v43", "r8", "l2v")


def iso_rule(r: dict, q: dict, links: list[dict]) -> str:
    """Reason why a statement is held experimental by qualification B1-2, or ''.

    A statement of a requirement that carries an 'ISO verification pending' note is never error-capable on
    the ISO claim alone. It is held experimental when (1) it would be normative and could fail: severity
    error, or a validator code linked to it with check severity error (code-links.csv); and (2) the
    requirement has no agreed DASH-IF source of its own (Timing Model, IOP v4.3, CR r8, live2vod): it
    restates ISO/IEC 23009-1, or it is an editor resolution or an interim rule. A statement with an
    independent agreed source keeps its class (the note then records an ISO question about a rule that
    applies as DASH-IF text whatever the answer), and a warning, permission or informative statement keeps
    its class because it cannot fail."""
    v = q.get("_iso_pending")
    if not v:
        return ""
    if (q.get("source") or {}).get("id") in INDEPENDENT_SOURCES:
        return ""
    sid = r["proposed_statement_id"]
    sev = severity_of(statement_keywords(r, q))
    hard = any(x.get("statement_id") == sid and x.get("action") == "link" and x.get("check_severity") == "error"
               for x in links)
    if sev != "error" and not hard:
        return ""
    return (f"ISO verification pending ({v}): a check that could fail on an unverified ISO claim alone is "
            "experimental until the claim is verified (qualification B1-2)")


def sync(rows: list[dict], req: dict[str, dict]) -> tuple[list[dict], list[str]]:
    log: list[str] = []
    rows = [dict(r) for r in rows]
    links = load_code_links()
    linked: dict[str, list[str]] = collections.defaultdict(list)
    unlinked: dict[str, set[str]] = collections.defaultdict(set)
    for x in links:
        if x["action"] == "link":
            linked[x["statement_id"]].append(x["code"])
        elif x["action"] == "unlink":
            unlinked[x["statement_id"]].add(x["code"])
    first_row: dict[str, dict] = {}
    for r in rows:
        first_row.setdefault(r["proposed_statement_id"], r)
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
    by_sid_rows: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid_rows[r["proposed_statement_id"]].append(r)
    class_bumped: dict[str, bool] = {}
    # B1-2: statements that would fail on an unverified ISO claim alone (see iso_rule).
    iso_held: dict[str, str] = {}
    for r in rows:
        q = req.get(r["requirement_id"])
        if q is not None and q.get("status") != "retired":
            why = iso_rule(r, q, links)
            if why:
                iso_held.setdefault(r["proposed_statement_id"], why)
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
            # The notes of earlier revisions are kept (revision history), the new one appended.
            note = f"requirement text changed (fingerprint {r['requirement_fingerprint']} -> {fp})"
            r["revision_note"] = f"{r['revision_note']}; rev {r['statement_rev']}: {note}" if r["revision_note"] else note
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
        r["iso_verification"] = f"pending {q['_iso_pending']}" if q.get("_iso_pending") else ""
        if sid in iso_held and cls != "experimental":
            cls, reason, direction = "experimental", iso_held[sid], ""
        if cls != r["agreement_status"]:
            log.append(f"{sid}: class {r['agreement_status'] or '-'} -> {cls}")
            # A class change of an existing active statement is a new statement revision (FR-03): its
            # outcomes are reported under the new class from that revision on.
            if r["agreement_status"] and r["statement_state"] == "active" and not class_bumped.get(sid):
                prev = r["agreement_status"]
                for x in by_sid_rows[sid]:
                    x["statement_rev"] = str(int(x["statement_rev"] or "1") + 1)
                    # The note of the earlier revision is kept (revision history), the new one appended.
                    note = (f"rev {x['statement_rev']}: class {prev} -> {cls}: "
                            + (reason or "the class follows the status of the requirement in its part"))
                    x["revision_note"] = f"{x['revision_note']}; {note}" if x["revision_note"] else note
                class_bumped[sid] = True
                log.append(f"{sid} rev {r['statement_rev']}: class changed")
        r["agreement_status"], r["direction"] = cls, direction
        if not r["class_override"]:
            r["class_reason"] = reason
        r["severity"] = severity_of(statement_keywords(r, q))
        codes = r["validator_code"].split()
        for c in q.get("tests") or []:
            if c not in codes and r["statement_state"] == "active" and c not in unlinked.get(sid, ()):
                codes.append(c)
                log.append(f"{sid}: validator code {c} added from {rid}")
        r["validator_code"] = " ".join(codes)
    for r in rows:  # curated links and unlinks of code-links.csv (R12-14, R12-15, handoff fix4)
        sid = r["proposed_statement_id"]
        codes = [c for c in r["validator_code"].split() if c not in unlinked.get(sid, ())]
        if r is first_row.get(sid):
            for c in linked.get(sid, ()):
                if c not in codes:
                    codes.append(c)
        if codes != r["validator_code"].split():
            log.append(f"{sid}: validator codes {r['validator_code'] or '-'} -> {' '.join(codes) or '-'} (code-links.csv)")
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

FINDING = re.compile(r'"(ERROR|WARNING|INFO)",\s*"([A-Z][A-Z0-9_]+)"')


def validator_inventory() -> dict[str, dict[str, set[str]]]:
    """code -> validator file name -> severities with which the validator emits the code."""
    out: dict[str, dict[str, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
    for f in sorted(VALIDATORS.glob("validate_part*.py")):
        text = f.read_text(encoding="utf-8")
        for sev, code in FINDING.findall(text):
            out[code][f.name].add(sev)
        for code in re.findall(r'^\s*"([A-Z][A-Z0-9_]+)":\s*(?:\(|PLAUSIBILITY|SCHEMA|")', text, re.M):
            out[code].setdefault(f.name, set())
    return out


def validator_codes() -> set[str]:
    return set(validator_inventory())


CODE_LINK_COLUMNS = ["validator", "code", "statement_id", "action", "mapping", "check_severity", "reason"]


def load_code_links() -> list[dict]:
    return read_csv(CODE_LINKS) if CODE_LINKS.exists() else []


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


# --------------------------------------------------------------------------- checks (validator findings -> statements)

SHALL = {"shall", "shall not", "must", "must not"}
SHOULD = {"should", "should not"}


def checks_table(rows: list[dict], req: dict[str, dict]) -> list[dict]:
    """One row per (validator, code, statement): how a finding of a repository validator maps to a
    Part 12 outcome (coordinator decision Q9: the validators stay class-blind, Part 12 maps). Codes
    that test no IOP v5 statement are listed with action none and the reason."""
    inv = validator_inventory()
    links = {(x["code"], x["statement_id"]): x for x in load_code_links() if x["action"] == "link"}
    none = {x["code"]: x for x in load_code_links() if x["action"] == "none"}
    by_sid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid[r["proposed_statement_id"]].append(r)
    out = []
    for code in sorted(inv):
        for validator, sevs in sorted(inv[code].items()):
            hits = [sid for sid, rs in by_sid.items() if rs[0]["statement_state"] == "active"
                    and any(code in r["validator_code"].split() for r in rs)]
            for sid in sorted(hits, key=sid_key):
                r0 = by_sid[sid][0]
                x = links.get((code, sid), {})
                mapping = x.get("mapping") or ("full" if r0["check_class"] == "mpd" else "part")
                sev = x.get("check_severity") or r0["severity"]
                method = "approximate" if code in APPROXIMATE_CODES else "exact"
                basis = x.get("reason") or (APPROXIMATE_CODES.get(code) or "")
                if not x:
                    rids = [r["requirement_id"] for r in by_sid[sid] if r["requirement_id"]]
                    basis = basis or ("requirement tests: " + " ".join(rids) if rids else "catalogue")
                out.append({"validator": validator, "code": code, "validator_severity": " ".join(sorted(sevs)),
                            "statement_id": sid, "statement_rev": r0["statement_rev"], "class": r0["agreement_status"],
                            "statement_severity": r0["severity"], "check_severity": sev, "mapping": mapping,
                            "method": method,
                            "outcome_on_finding": po.finding_outcome(r0["agreement_status"], sev, mapping, method),
                            "outcome_without_finding": po.quiet_outcome(mapping), "basis": basis})
            if not hits:
                x = none.get(code, {})
                out.append({"validator": validator, "code": code, "validator_severity": " ".join(sorted(sevs)),
                            "statement_id": "", "statement_rev": "", "class": "", "statement_severity": "",
                            "check_severity": "", "mapping": "", "method": "",
                            "outcome_on_finding": "none" if x else "UNLINKED", "outcome_without_finding": "",
                            "basis": x.get("reason", "")})
    return out


CHECK_COLUMNS = ["validator", "code", "validator_severity", "statement_id", "statement_rev", "class",
                 "statement_severity", "check_severity", "mapping", "method", "outcome_on_finding",
                 "outcome_without_finding", "basis"]


def code_rules(rows: list[dict], req: dict[str, dict], checks: list[dict]) -> list[str]:
    """R12-04, R12-06, R12-14: every finding code of a repository validator is linked to a statement
    or excluded with a reason; per-check severities and split requirements are consistent."""
    errs = []
    inv = validator_inventory()
    by_sid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid[r["proposed_statement_id"]].append(r)
    for x in load_code_links():
        if x["code"] not in inv:
            errs.append(f"code-links.csv: {x['code']} not emitted by any validator")
        if x["action"] not in ("link", "unlink", "none"):
            errs.append(f"code-links.csv: {x['code']}: action {x['action']!r}")
        if x["action"] == "none" and (x["statement_id"] or not x["reason"]):
            errs.append(f"code-links.csv: {x['code']}: action none needs a reason and no statement")
        if x["action"] in ("link", "unlink") and x["statement_id"] not in by_sid:
            errs.append(f"code-links.csv: {x['code']}: statement {x['statement_id']} does not exist")
        if x["mapping"] and x["mapping"] not in po.MAPPINGS:
            errs.append(f"code-links.csv: {x['code']}: mapping {x['mapping']!r}")
        if x["check_severity"] and (x["check_severity"] not in SEVERITIES or not x["reason"]):
            errs.append(f"code-links.csv: {x['code']}: check_severity needs one of {SEVERITIES} and a reason")
    for c in checks:
        if c["outcome_on_finding"] == "UNLINKED":
            errs.append(f"{c['validator']}: code {c['code']} is linked to no active statement; link it or record "
                        "it in code-links.csv with action none and the reason")
    by_req: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        if r["requirement_id"] and r["statement_state"] == "active":
            by_req[r["requirement_id"]].append(r)
        q = req.get(r["requirement_id"])
        own = [k.strip() for k in r["severity_keywords"].split(";") if k.strip()]
        if own and q is not None and not set(own) <= set(q.get("keywords") or []) and not r["severity_basis"]:
            errs.append(f"{r['proposed_statement_id']}: severity_keywords {own} not in {r['requirement_id']} "
                        "without a severity_basis")
    for rid, rs in by_req.items():
        k = set(req[rid].get("keywords") or [])
        if k & SHALL and k & SHOULD:
            fams = []
            for r in rs:
                own = set(statement_keywords(r, req[rid]))
                if own & SHALL and own & SHOULD:
                    errs.append(f"{r['proposed_statement_id']}: {rid} mixes shall and should; split it into one "
                                "statement per keyword (severity_keywords, R12-04)")
                fams.append("shall" if own & SHALL else "should" if own & SHOULD else "may")
            if not {"shall", "should"} <= set(fams):
                errs.append(f"{rid}: mixes shall and should, but its statements do not cover both ({fams})")
    return errs


# --------------------------------------------------------------------------- vectors

def negative_links(checks: list[dict]) -> dict[tuple[str, str], set[str]]:
    """(validator, code) -> statements a vector with that finding is negative for (R12-13): only checks
    whose finding has a failing or observing outcome for a rule that can be violated; a permission or
    an informative statement has no failing outcome, and a 'related' check proves nothing."""
    out: dict[tuple[str, str], set[str]] = collections.defaultdict(set)
    for c in checks:
        if c["statement_id"] and c["mapping"] != "related" and c["check_severity"] in ("error", "warning"):
            out[(c["validator"], c["code"])].add(c["statement_id"])
    return out


def statement_index(rows: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rows:
        out.setdefault(r["proposed_statement_id"], r)
    return out


def forward(sids, idx: dict[str, dict], negative: bool = False) -> list[str]:
    """Statement links of a vector (R12-13): retired statements are forwarded to their successors; a
    negative link to a permission or informative statement is dropped (it has no failing outcome)."""
    out: set[str] = set()
    todo = list(sids)
    while todo:
        s = todo.pop()
        r = idx.get(s)
        if r is None:
            continue
        if r["statement_state"] != "active":
            todo += [x for x in r["replaced_by"].split() if x not in out]
            continue
        if negative and r["severity"] in ("permission", "info"):
            continue
        out.add(s)
    return sorted(out, key=sid_key)


def stem_tokens(path: str) -> list[str]:
    return Path(path).stem.split("-")


def repo_vectors(rows: list[dict], checks: list[dict]) -> list[dict]:
    """Example MPDs of the repository with their expected validator codes (tests/mpd-expectations.yaml).
    Negative for the statements whose checks report the codes (negative_links). Positive (R12-13) for a
    statement S when the validator that implements S with a full mapping ran on the vector, reported no
    code of S, and the vector is the named counterpart of a negative vector of S: same folder, same
    validator, and its file name shares the first two words with that negative vector."""
    exp = yaml.safe_load(EXPECTATIONS.read_text(encoding="utf-8"))
    neg = negative_links(checks)
    full: dict[str, set[str]] = collections.defaultdict(set)   # validator -> statements implemented in full
    codes_of: dict[tuple[str, str], set[str]] = collections.defaultdict(set)
    for c in checks:
        if c["statement_id"]:
            codes_of[(c["validator"], c["statement_id"])].add(c["code"])
            if c["mapping"] == "full" and c["check_severity"] in ("error", "warning"):
                full[c["validator"]].add(c["statement_id"])
    out = []
    for validator, files in sorted(exp.items()):
        entries = []
        for path, res in sorted((files or {}).items()):
            res = res or {}
            found = (res.get("errors") or []) + (res.get("warnings") or [])
            entries.append((path, found, {s for c in found for s in neg.get((validator, c), ())}))
        for path, found, sids in entries:
            positive = set()
            for npath, _, nsids in entries:
                if npath == path or Path(npath).parent != Path(path).parent or stem_tokens(npath)[:2] != stem_tokens(path)[:2]:
                    continue
                for s in nsids & full[validator]:
                    if s not in sids and not codes_of[(validator, s)] & set(found):
                        positive.add(s)
            p = ROOT / path
            out.append({"vector_id": "repo:" + re.sub(r"^specs/|\.mpd$", "", path), "set": "repo", "path": path,
                        "segments": "no", "sha256": sha256_text_file(p) if p.exists() else "MISSING",
                        "hash_basis": "LF", "checked_by": validator, "expected": " ".join(found) or "accepted",
                        "negative_for": " ".join(sorted(sids, key=sid_key)),
                        "positive_for": " ".join(sorted(positive, key=sid_key)), "origin": "tests/mpd-expectations.yaml"})
    for v in out:  # curated notes on repository vectors (for example two-snapshot vectors)
        x = VECTOR_NOTES.get(v["vector_id"])
        if x:
            v.update({k: val for k, val in x.items() if k != "note"})
            v["origin"] += "; " + x["note"]
    return out


# Repository vectors that the single-MPD expectation cannot describe (handoff fix4).
VECTOR_NOTES = {
    "repo:part04-live-low-latency/examples/per-rule/live-end-published-late": {
        "kind": "cross", "negative_for": "P12-4-XV-44", "expected": "cross-snapshot: needs the previous MPD (no single-MPD finding)",
        "note": "two-snapshot vector of P4-R270 (end minus MUP of the previous MPD); the single-MPD validator reports nothing"},
}


def poc_vectors(rows: list[dict]) -> list[dict]:
    """Proof-of-concept vectors, with the outcomes of an actual run of the checker: negative for the
    statements that fail, warn or give an observation, positive for those that pass at every location (R12-13)."""
    sys.path.insert(0, str(POC))
    import check_ondemand_segments as chk  # noqa: E402
    import make_test_vectors as mk  # noqa: E402
    idx = statement_index(rows)
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, mpd in sorted(mk.write_all(Path(tmp)).items()):
            seg = mpd.with_suffix(".mp4")
            res = chk.run(mpd).results
            neg = forward({r["statement"] for r in res if r["outcome"] in ("fail", "warn", "observation")}, idx, True)
            not_met = {r["statement"] for r in res if r["outcome"] != "pass"}
            pos = forward({r["statement"] for r in res if r["outcome"] == "pass"} - not_met, idx)
            out.append({"vector_id": f"poc:{name}", "set": "poc", "path": f"make_test_vectors.py {name}",
                        "segments": "yes" if seg.exists() else "no", "sha256": sha256_text_file(mpd),
                        "media_sha256": sha256_bytes(seg.read_bytes()) if seg.exists() else "",
                        "hash_basis": "LF; media bytes", "checked_by": "check_ondemand_segments.py",
                        "expected": " ".join(f"{s}:{o}" for s, o in sorted(mk.EXPECTED[name].items(), key=lambda kv: sid_key(kv[0])))
                        or "pass", "negative_for": " ".join(neg), "positive_for": " ".join(pos),
                        "origin": "tools/conformance/make_test_vectors.py"})
    return out


def campaign_vectors(c: dict, rows: list[dict], poc: list[dict]) -> list[dict]:
    """Vectors of a campaign snapshot. One hash basis (R12-20): sha256 is the LF form; the value the
    campaign computed on the served bytes is kept as served_sha256 with its line endings."""
    idx = statement_index(rows)
    folder = P12 / c["folder"]
    neg: dict[str, set[str]] = collections.defaultdict(set)
    pos: dict[str, set[str]] = collections.defaultdict(set)
    expanded = {x["key"]: x["p12_ids"] for x in read_csv(C8_EXPANDED)} if c["campaign"] == "8" and C8_EXPANDED.exists() else {}
    for x in read_csv(folder / "comparison.csv"):
        vid = f"{c['vector_prefix']}:" + x["key"].split("#")[0]
        target = {"DETECT": neg, "NODETECT": pos}.get(x["expected"])
        if target is not None:
            target[vid].update((expanded.get(x["key"]) or x["p12_ids"]).split())
    lf = {x["vector_id"]: x for x in read_csv(C8_LF)} if c["campaign"] == "8" and C8_LF.exists() else {}
    poc_by_crlf = {}
    for v in poc:
        poc_by_crlf[v["vector_id"]] = v
    out = []
    for v in read_csv(folder / "vectors.csv"):
        vid = v["vector_id"]
        sha, served, endings = v["sha256"], v.get("served_sha256", v["sha256"]), v.get("served_line_endings", "")
        if vid in lf:
            sha, endings = lf[vid]["sha256_lf"], lf[vid]["served_line_endings"]
        same = v.get("repo_vector_id", "")
        if not same:
            same = next((p["vector_id"] for p in poc if p["sha256"] == sha), "")
        media = v["path"].startswith("assets:")
        out.append({"vector_id": vid, "set": c["vector_prefix"], "path": v["path"],
                    "segments": "yes" if v["segments"] == "1" else "no", "sha256": sha,
                    "media_sha256": v.get("media_sha256", ""), "hash_basis": "LF; media bytes" if media else "LF",
                    "served_sha256": served, "served_line_endings": endings, "same_content_as": same,
                    "checked_by": f"Conformance Software {c['conformance'].split()[-1]}; dashcheck {c['dashcheck']}",
                    "expected": f"see {c['folder']}/comparison.csv",
                    "negative_for": " ".join(forward(neg.get(vid, ()), idx, True)),
                    "positive_for": " ".join(forward(pos.get(vid, ()), idx)),
                    "origin": f"campaign {c['campaign']} (commit {c['commit']})"
                              + ("; real-media vector of tools/conformance/media_vectors/make_media_vectors.py" if media else "")})
    return out


VECTOR_COLUMNS = ["vector_id", "set", "path", "kind", "segments", "sha256", "media_sha256", "hash_basis", "served_sha256",
                  "served_line_endings", "same_content_as", "checked_by", "expected", "negative_for", "positive_for", "origin"]


# --------------------------------------------------------------------------- crosswalk

def mapped(v: str) -> bool:
    return v in ("covered", "partial")


def best(values: list[str]) -> str:
    order = ["covered", "partial", "missing", "outside", "out-of-scope", "not-assessed"]
    vals = [("outside" if v == "out-of-scope" else v) for v in values if v]
    return min(vals, key=order.index) if vals else "not-assessed"


def load_issues() -> list[dict]:
    return read_csv(ISSUES)


def campaign_data(c: dict) -> tuple[dict[str, list[dict]], dict[str, list[dict]], dict[str, str]]:
    """Coverage rows and comparison rows per statement, and the statement revision each campaign
    assessed (campaign 8: revision 1 for all; later campaigns: the catalogue at their commit)."""
    folder = P12 / c["folder"]
    cov: dict[str, list[dict]] = collections.defaultdict(list)
    revs: dict[str, str] = {}
    for x in read_csv(folder / "coverage.csv"):
        cov[x["proposed_statement_id"]].append(x)
        revs[x["proposed_statement_id"]] = x.get("statement_rev") or "1"
    comp: dict[str, list[dict]] = collections.defaultdict(list)
    expanded = {x["key"]: x["p12_ids"] for x in read_csv(C8_EXPANDED)} if c["campaign"] == "8" and C8_EXPANDED.exists() else {}
    for x in read_csv(folder / "comparison.csv"):
        for sid in (expanded.get(x["key"]) or x["p12_ids"]).split():
            comp[sid].append(x)
    return cov, comp, revs


SOURCE_EDITION = {"tm": "TM", "v43": "IOP43", "r8": "LL-r8", "l2v": "L2V", "dash": "DASH-5"}


def editions_of(rs: list[dict], req: dict[str, dict]) -> str:
    """R12-18: the editions a statement refers to (IDs of editions.csv)."""
    part = int(rs[0]["part"])
    out = [f"IOP5-P{part}" if part in INVENTORY_PARTS or part == 10 else "IOP5-P5-P9"]
    for r in rs:
        q = req.get(r["requirement_id"]) or {}
        src = (q.get("source") or {}).get("id", "")
        texts = " ".join([str((q.get("source") or {}).get("locator") or ""), q.get("rationale") or ""])
        if src == "ed":  # the original source is named in the rationale ("Original source v43#...")
            m = re.search(r"Original source (\w+)#", texts)
            src = m.group(1) if m else ""
        e = SOURCE_EDITION.get(src)
        if e and e not in out:
            out.append(e)
    return " ".join(out)


def crosswalk(rows: list[dict], req: dict[str, dict], vectors: list[dict]) -> list[dict]:
    """Per statement: class, severity, editions and the evidence of the latest campaign. Campaign
    results count only for a statement whose revision is the one the campaign assessed (R12-19); a
    statement revised since, or added after the campaign, is not assessed at its current revision."""
    camp = latest_campaign()
    cov, comp, camp_rev = campaign_data(camp)
    issues = load_issues()
    neg: dict[str, int] = collections.Counter()
    pos: dict[str, int] = collections.Counter()
    for v in vectors:
        for s in v["negative_for"].split():
            neg[s] += 1
        for s in v["positive_for"].split():
            pos[s] += 1
    by_sid: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_sid[r["proposed_statement_id"]].append(r)
    out = []
    n = camp["campaign"]
    for sid in sorted(by_sid, key=sid_key):
        rs = by_sid[sid]
        r0 = rs[0]
        reqs = [r["requirement_id"] for r in rs if r["requirement_id"]]
        rev = r0["statement_rev"] or "1"
        cs = cov.get(sid, [])
        if not cs:
            basis = f"added after campaign {n}: not assessed"
        elif camp_rev.get(sid) != rev:
            basis = (f"campaign {n} assessed revision {camp_rev.get(sid)}; statement now at revision {rev}: "
                     "not assessed at the current revision")
            cs = []
        else:
            basis = f"campaign {n}, revision {rev}"
        assessed = bool(cs)
        cmp_rows = comp.get(sid, []) if assessed else []
        conf_map = best([c["conf_mapping"] for c in cs]) if assessed else "not-assessed"
        dc_map = best([c["dc_mapping"] for c in cs]) if assessed else "not-assessed"
        if r0["check_class"] in ("client", "manual"):
            conf_map = "outside" if conf_map == "not-assessed" else conf_map
            dc_map = "outside" if dc_map == "not-assessed" else dc_map
        ran = [c for c in cmp_rows if c["agreement"] in ("agree", "disagree")]
        agree = collections.Counter(c["agreement"] for c in ran)
        correct = collections.Counter(c["correct_tool"] for c in cmp_rows if c["correct_tool"])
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
        codes = sorted({c for r in rs for c in r["validator_code"].split()})
        out.append({
            "statement_id": sid, "statement_rev": rev, "statement_state": r0["statement_state"],
            "part": r0["part"], "requirement_ids": " ".join(reqs), "check_kind": r0["check_class"],
            "class": r0["agreement_status"], "direction": r0["direction"], "severity": r0["severity"],
            "refers_to": r0["part_revision"], "editions": editions_of(rs, req), "local_validator_codes": " ".join(codes),
            "approximate_codes": " ".join(c for c in codes if c in APPROXIMATE_CODES),
            "conformance_mapping": conf_map,
            "conformance_test_case": " || ".join(x for x in (r["conf_statement"] for r in rs) if x),
            "conformance_where": " ".join(x for x in (r["conf_file_line"] for r in rs) if x),
            "conformance_executed": "yes" if any(c["conf_executed"] == "yes" for c in cs) else ("no" if assessed else ""),
            "conformance_verified": "yes" if any(c["conf_verified"] == "yes" for c in cs) else ("no" if assessed else ""),
            "dashcheck_mapping": dc_map,
            "dashcheck_rules": " ".join(sorted({x for c in cs for x in c["dc_rules"].split()})),
            "dashcheck_executed": "yes" if any(c["dc_executed"] == "yes" for c in cs) else ("no" if assessed else ""),
            "dashcheck_verified": "yes" if any(c["dc_verified"] == "yes" for c in cs) else ("no" if assessed else ""),
            "coverage_bucket": bucket,
            "comparison": f"{agree.get('agree', 0)} agree, {agree.get('disagree', 0)} disagree, {len(cmp_rows)} rows" if cmp_rows else "",
            "correct_tool": "; ".join(f"{k} {v}" for k, v in sorted(correct.items())),
            "confirmed_defects": " ".join(defects), "upstream_issues": " ".join(iss),
            "campaign": n if assessed else "", "campaign_basis": basis,
            "negative_vectors": str(neg.get(sid, 0)), "positive_vectors": str(pos.get(sid, 0)),
            "replaced_by": r0["replaced_by"], "feature_ids": " ".join(sorted({f for r in rs for f in r["feature_ids"].split()})),
            "iso_verification": " ".join(sorted({v for r in rs for v in r["iso_verification"].replace("pending", "").split()},
                                                key=lambda x: int(x[2:]))),
        })
    return out


CROSS_COLUMNS = ["statement_id", "statement_rev", "statement_state", "part", "requirement_ids", "check_kind", "class",
                 "direction", "severity", "refers_to", "editions", "local_validator_codes", "approximate_codes",
                 "conformance_mapping", "conformance_test_case", "conformance_where", "conformance_executed",
                 "conformance_verified", "dashcheck_mapping", "dashcheck_rules", "dashcheck_executed",
                 "dashcheck_verified", "coverage_bucket", "comparison", "correct_tool", "confirmed_defects",
                 "upstream_issues", "campaign", "campaign_basis", "negative_vectors", "positive_vectors", "replaced_by",
                 "feature_ids", "iso_verification"]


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
    "mpd-availability-end-time": "informative note in Part 4 (#availability-window) without a requirement; "
                                 "the ISO/IEC 23009-1 semantics apply unchanged",
    "mpd-min-buffer-time": "used as ISO/IEC 23009-1 defines it; Part 2 (#bandwidth-signalling) adds no "
                           "requirement, only an informative note",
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
    camp = latest_campaign()
    n, cs, dc = camp["campaign"], camp["conformance"].split()[-1], camp["dashcheck"]
    out = ["<!-- Generated by tools/conformance/part12_catalogue.py generate. Do not edit by hand. -->", "",
           '<h2 class="no-num" id="annex-crosswalk">Annex A (informative): Statement catalogue and validator crosswalk (generated)</h2>', "",
           "This annex is generated from `docs/reconciliation/part12/check-catalogue.csv`, the requirement "
           "inventories of Parts 2, 3, 4 and 11, the latest committed validator campaign snapshot "
           f"(campaign {n}, `docs/reconciliation/part12/{camp['folder']}/`, run on commit {camp['commit']}; "
           "all snapshots are listed in `docs/reconciliation/part12/campaigns.csv`) and the test vector registry. The per-statement data "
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
    pend = [c for c in cross if c["statement_state"] == "active" and c["iso_verification"]]
    held = [c for c in pend if c["class"] == "experimental"]
    out += ["", f"{len(pend)} active statements check a requirement that carries a note \"ISO verification pending\" "
            "in its part (column ISO of [[#annex-crosswalk-table]]; the notes are listed in "
            "`docs/reconciliation/part12/iso-pending.csv`). Their source-agreement class does not say that the ISO claim "
            f"was checked. {len(held)} of them are experimental; a statement that could fail on the unverified ISO "
            "claim alone is always experimental ([[#iso-verification-pending]])."]
    out += ["", '<h3 class="no-num" id="annex-crosswalk-coverage">A.2 Coverage by the DASH-IF Conformance Software and dashcheck</h3>', "",
            f"A tool covers a statement here when its campaign {n} mapping is <i>covered</i> or <i>partial</i>. "
            "A mapping is read from the tool source and is not an executed check; the executed and verified "
            f"columns are from the campaign {n} runs. The evidence of a campaign is used only for a statement "
            f"whose revision has not changed since commit {camp['commit']}: a statement added or revised since then "
            "is <i>not assessed</i> at its current revision.", ""]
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
    out.append(table(f"Active statements by tool coverage (campaign {n} data; mapping, execution and verification).",
                     ["Class", "Statements", "Both tools", "Conformance Software only", "dashcheck only", "Neither",
                      "Outside automated validation", "Not assessed", "Conformance executed", "dashcheck executed",
                      "Verified by a tool"], body))
    vc = collections.Counter(v["set"] for v in vectors)
    vrows = [["repo", str(vc.get("repo", 0)), "example MPDs of the repository with expected validator codes"],
             ["poc", str(vc.get("poc", 0)), "synthetic on-demand vectors of the proof of concept"]]
    for c in load_campaigns():
        nm = sum(1 for v in vectors if v["set"] == c["vector_prefix"] and v["path"].startswith("assets:"))
        vrows.append([c["vector_prefix"], str(vc.get(c["vector_prefix"], 0)),
                      f"campaign {c['campaign']} validator comparison vectors (commit {c['commit']})"
                      + (f"; {nm} of them real-media vectors (MPD and Segments)" if nm else "")])
    out += ["", '<h3 class="no-num" id="annex-crosswalk-vectors">A.3 Test vectors</h3>', "",
            table("Registered test vectors (docs/reconciliation/part12/vectors.csv).", ["Set", "Vectors", "Source"], vrows)]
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
            "E = editor-resolved with its direction, X = experimental); severity (error, warning, permission, info); "
            "the mapping of the Conformance Software and of dashcheck (c = covered, p = partial, m = missing, "
            f"o = outside automated validation, i = informative only, n = not assessed; a plus sign marks a check that ran in campaign {n}, "
            f"a star a check verified on a positive and a negative vector); campaign {n} agreement of the two tools; "
            "upstream issues; ISO: the V-numbers of the \"ISO verification pending\" notes of its requirements.", ""]
    letter = collections.defaultdict(lambda: "?", {"covered": "c", "partial": "p", "missing": "m", "outside": "o",
                                                   "info": "i", "informative": "i", "not-assessed": "n"})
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
                     c["severity"], conf, dc, h(c["comparison"].replace(" rows", "")), h(iss), c["iso_verification"], state])
    out.append(table(f"Part 12 statements and their coverage by the DASH-IF Conformance Software ({cs}) and dashcheck ({dc}).",
                     ["Statement", "Rev", "Requirements", "Kind", "Class", "Severity", "Conformance Software", "dashcheck",
                      f"Campaign {n} agreement", "Issues", "ISO", "State"], body))
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------- campaign import

CAMPAIGN_FILES = ("coverage-both.csv", "comparison-results.csv", "tools/vectors.tsv", "tools/vectors-derived.tsv",
                  "tools/vectors-chunked.tsv", "tools/vectors-media.tsv", "COVERAGE-BOTH-VALIDATORS.md", "COMPARISON.md")
CAMPAIGNS = P12 / "campaigns.csv"
CAMPAIGN_COLUMNS = ["campaign", "folder", "vector_prefix", "commit", "conformance", "dashcheck", "statement_revisions",
                    "snapshot_sha256", "source"]
C8_EXPANDED = P12 / "campaign8-p12-ids.csv"
C8_LF = P12 / "campaign8-lf-sha256.csv"
COVERAGE_KEEP = ["proposed_statement_id", "requirement_id", "agreement_status", "conf_mapping", "conf_executed",
                 "conf_verified", "conf_verified_detail", "dc_mapping", "dc_rules", "dc_executed", "dc_verified",
                 "dc_verified_detail", "dc_note", "comparison_rows", "confirmed_defects_c6"]
SID_PART = re.compile(r"^(P12-\d+-(?:MPD|SEG|XV|CLI|MAN)-)(\d\d)(?:\.\.-?(\d\d))?$")
SID_SHORT = re.compile(r"^-(\d\d)(?:\.\.-?(\d\d))?$")


def expand_ids(text: str) -> list[str]:
    """Statement IDs of a campaign cell, including abbreviated lists (R12-12): 'P12-4-MPD-52, -54',
    'P12-4-MPD-32, -42, -44' and ranges 'P12-4-MPD-36..40'. Parenthesised notes are ignored."""
    out, pre = [], None
    for tok in re.split(r"[,;\s]+", re.sub(r"\([^)]*\)", " ", text or "")):
        m, n = SID_PART.match(tok), None
        if m:
            pre, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
        elif pre and (n := SID_SHORT.match(tok)):
            a, b = int(n.group(1)), int(n.group(2) or n.group(1))
        else:
            continue
        out += [f"{pre}{i:02d}" for i in range(a, b + 1) if f"{pre}{i:02d}" not in out]
    return out


def snapshot_sha256(folder: Path) -> str:
    """SHA-256 over the files of a committed campaign snapshot (name and LF content), R12-21."""
    h = hashlib.sha256()
    for f in sorted(p for p in folder.iterdir() if p.is_file()):
        h.update(f.name.encode() + b"\0" + norm(f.read_bytes().decode("utf-8")).encode("utf-8") + b"\0")
    return h.hexdigest()


def load_campaigns() -> list[dict]:
    return sorted(read_csv(CAMPAIGNS), key=lambda c: int(c["campaign"])) if CAMPAIGNS.exists() else []


def latest_campaign() -> dict:
    return load_campaigns()[-1]


def campaign_rules() -> list[str]:
    errs = []
    for c in load_campaigns():
        folder = P12 / c["folder"]
        if not folder.is_dir():
            errs.append(f"campaigns.csv: campaign {c['campaign']}: {c['folder']} missing")
        elif snapshot_sha256(folder) != c["snapshot_sha256"]:
            errs.append(f"{c['folder']}: content differs from the SHA-256 recorded in campaigns.csv; campaign snapshots are "
                        "imported, never edited (re-import with import-campaign)")
        if not re.fullmatch(r"[0-9a-f]{7,40}", c["commit"]):
            errs.append(f"campaigns.csv: campaign {c['campaign']}: commit {c['commit']!r}")
    return errs


def git_blob(commit: str, path: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True, check=True,
                          stdin=subprocess.DEVNULL).stdout


def provenance(src: Path, campaign: int, required: bool) -> list[dict]:
    sums = {}
    for line in (src / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            d, f = line.split(None, 1)
            sums[f.strip()] = d
    prov = []
    for f in CAMPAIGN_FILES:
        if not (src / f).is_file():
            if required:
                raise SystemExit(f"{src / f}: missing")
            continue
        d = sha256_bytes((src / f).read_bytes())
        listed = sums.get(f)
        if listed and listed != d:
            raise SystemExit(f"{f}: SHA-256 differs from SHA256SUMS")
        prov.append({"file": f"campaign{campaign}/validator-comparison/{f}", "sha256": d,
                     "in_SHA256SUMS": "yes" if listed else "no"})
    return prov


def register_campaign(campaign: int, commit: str, conformance: str, dashcheck: str, basis: str, source: str) -> None:
    rows = [c for c in load_campaigns() if int(c["campaign"]) != campaign]
    folder = f"campaign{campaign}"
    rows.append({"campaign": str(campaign), "folder": folder, "vector_prefix": f"c{campaign}", "commit": commit,
                 "conformance": conformance, "dashcheck": dashcheck, "statement_revisions": basis,
                 "snapshot_sha256": snapshot_sha256(P12 / folder), "source": source})
    rows.sort(key=lambda c: int(c["campaign"]))
    write_if_changed(CAMPAIGNS, csv_text(rows, CAMPAIGN_COLUMNS))


def import_campaign8(src: Path) -> None:
    """Campaign 8 (commit 4263a03). The snapshot in campaign8/ is frozen: this import reproduces it byte
    for byte. Abbreviated statement lists that the snapshot keeps only in part (R12-12) are written in
    full to campaign8-p12-ids.csv, next to the snapshot."""
    missing = [f for f in ("SHA256SUMS", "coverage-both.csv", "comparison-results.csv") if not (src / f).is_file()]
    if missing:
        raise SystemExit(f"{src}: not a validator-comparison folder in the campaign 8 layout; missing: " + ", ".join(missing))
    out_dir, commit = C8, "4263a03"
    prov = provenance(src, 8, required=True)
    cov = [{k: r[k] for k in COVERAGE_KEEP} for r in read_csv(src / "coverage-both.csv")]
    comp, full = [], []
    for r in read_csv(src / "comparison-results.csv"):
        comp.append({"key": r["key"], "candidate": r["candidate"], "classification": r["classification"],
                     "p12_ids": " ".join(SID_ANY.findall(r["p12_ids"])),
                     "req_ids": " ".join(re.findall(r"P\d+-R\d{3}", r["req_ids"])), "check": r["check"],
                     "expected": r["expected"], "conf_outcome": r["conf_outcome"], "dc_outcome": r["dc_outcome"],
                     "agreement": r["agreement"], "conf_correct": r["conf_correct"], "dc_correct": r["dc_correct"],
                     "correct_tool": r["correct_tool"], "note": r["note"]})
        full.append({"key": r["key"], "p12_ids": " ".join(expand_ids(r["p12_ids"]))})
    assets = src.parents[1]
    ports = {"9000": assets / "campaign6" / "conformance-verification",
             "9001": assets / "campaign6" / "integration-p4-r015-r016" / "vectors",
             "9002": assets / "campaign6" / "prft-artefacts" / "artefacts",
             "9004": src / "vectors" / "p12-poc"}
    vec, lf = [], []
    for lst, f in (("primary", "vectors.tsv"), ("derived", "vectors-derived.tsv"), ("chunked", "vectors-chunked.tsv")):
        for r in csv.DictReader(open(src / "tools" / f, encoding="utf-8", newline=""), delimiter="\t"):
            path, port = r["path"], r.get("port", "")
            if port == "9003" or r.get("source") == "repo":
                digest, basis = sha256_bytes(git_blob(commit, f"specs/{path}")), f"git blob at {commit} (LF), as served from IOPv5-part12/specs"
            else:
                fp = src / "vectors" / "cs-mpd-sd" / path[len("C8-SD/"):] if path.startswith("C8-SD/") else ports[port] / path
                digest, basis = sha256_bytes(fp.read_bytes()), "MPD bytes as served"
            vec.append({"vector_id": "c8:" + r["id"], "list": lst, "source": r["source"], "path": path,
                        "segments": r["seg"], "modules": r["modules"].strip('"'), "sha256": digest, "hash_basis": basis})
            data = git_blob(commit, f"specs/{path}") if basis.startswith("git") else fp.read_bytes()
            lf.append({"vector_id": "c8:" + r["id"], "sha256_lf": sha256_bytes(data.replace(b"\r\n", b"\n")),
                       "served_line_endings": "CRLF" if b"\r\n" in data else "LF"})
    write_if_changed(out_dir / "coverage.csv", csv_text(cov, COVERAGE_KEEP))
    write_if_changed(out_dir / "comparison.csv", csv_text(comp, list(comp[0])))
    write_if_changed(out_dir / "vectors.csv", csv_text(vec, list(vec[0])))
    write_if_changed(out_dir / "provenance.csv", csv_text(prov, list(prov[0])))
    write_if_changed(C8_EXPANDED, csv_text(full, ["key", "p12_ids"]))
    write_if_changed(C8_LF, csv_text(lf, ["vector_id", "sha256_lf", "served_line_endings"]))
    register_campaign(8, commit, "development 59d220b", "3904445", "all statements at revision 1",
                      "campaign8/validator-comparison (owner's assets)")
    print(f"campaign 8 snapshot ({out_dir.relative_to(ROOT)}): {len(cov)} coverage rows, {len(comp)} comparison rows, "
          f"{len(vec)} vectors")


# Columns kept from comparison-results.csv; the vector ID (c<N>:<key before '#'>), the requirement IDs and
# the check name follow from the key and the catalogue, and the tool evidence stays in the owner's assets.
C9_COMPARISON = ["key", "p12_ids", "expected", "conf_outcome", "dc_outcome", "agreement", "correct_tool",
                 "comparison_class", "cause_class", "upstream_issue"]


MEDIA_VECTOR_COLUMNS = ["vector_id", "path", "segments", "modules", "repo_vector_id", "sha256", "served_sha256",
                        "served_line_endings", "hash_basis", "media_sha256"]


def tsv_rows(path: Path) -> list[dict]:
    """Rows of a run list (tools/*.tsv). The fields are written for the shell (modules as "IOP MPD" "Low Latency MPD"),
    so they are read without CSV quoting."""
    return list(csv.DictReader(open(path, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))


def module_list(field: str) -> str:
    """The Conformance modules of a run-list field, as "IOP MPD; Low Latency MPD"."""
    return "; ".join(shlex.split(field))


def assets_rel(src: Path) -> str:
    """Path of a campaign folder below the owner's assets root: from the nearest ancestor named campaign<N> (campaign 10:
    campaign10/validator-comparison; campaign 11, a stream folder: campaign11/validation/validator-comparison)."""
    for p in (src, *src.parents):
        if re.fullmatch(r"campaign\d+", p.name):
            return src.relative_to(p.parent).as_posix()
    return src.name


def media_vectors(src: Path, tag: str) -> list[dict]:
    """Real-media vectors of a campaign (campaign 10 onward): tools/vectors-media.tsv of the validator-comparison
    folder, served from the campaign's vectors/ folder next to it (port 9010). The MPD SHA-256 is that of the file in
    the vectors folder (for a dynamic MPD the template with the placeholders that the campaign's HTTP router replaces
    at request time); it must equal the vectors folder's SHA256SUMS. media_sha256 is the SHA-256 of the SHA256SUMS
    lines of all files of the vector's folder, so that it identifies the media without listing every file."""
    tsv = src / "tools" / "vectors-media.tsv"
    if not tsv.is_file():
        return []
    folder = src.parent / "vectors"
    sums = {}
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            d, f = line.split(None, 1)
            sums[f.strip()] = d
    out = []
    for r in tsv_rows(tsv):
        if r.get("port") != "9010":
            raise SystemExit(f"{r['id']}: media vectors are served on port 9010")
        listed = sums.get(r["path"])
        if not listed or listed != r["sha256"] or sha256_bytes((folder / r["path"]).read_bytes()) != listed:
            raise SystemExit(f"{r['id']}: MPD SHA-256 differs between tools/vectors-media.tsv, the file and vectors/SHA256SUMS")
        top = r["path"].split("/")[0] + "/"
        lines = "".join(f"{d}  {f}\n" for f, d in sorted(sums.items()) if f.startswith(top))
        out.append({"vector_id": f"{tag}:" + r["id"], "path": f"assets:{assets_rel(src.parent)}/vectors/{r['path']}",
                    "segments": r["seg"], "modules": module_list(r["modules"]), "repo_vector_id": "", "sha256": listed,
                    "served_sha256": "", "served_line_endings": "", "media_sha256": sha256_bytes(lines.encode("utf-8")),
                    "hash_basis": "MPD bytes in the vectors folder (LF; dynamic MPDs: template before the router's "
                                  "placeholder substitution); media: SHA-256 of the folder's SHA256SUMS lines"})
    return out


def import_campaign(src: Path, campaign: int, commit: str) -> None:
    """Campaign 9 or later (R-4 of campaign 9): its own folder campaign<N>/, its own vector prefix c<N>:,
    repository vectors read as git blobs of the commit the campaign served (--commit, required), and the
    statement revisions of that commit, so that the crosswalk credits evidence only to statements whose
    revision has not changed since (R12-19)."""
    missing = [f for f in ("SHA256SUMS", "coverage-both.csv", "comparison-results.csv", "tools/vectors.tsv")
               if not (src / f).is_file()]
    if missing:
        raise SystemExit(f"{src}: not a validator-comparison folder in the campaign 9 layout; missing: " + ", ".join(missing))
    try:
        full_commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{commit}^{{commit}}"],
                                     capture_output=True, text=True, check=True).stdout.strip()
    except subprocess.CalledProcessError:
        raise SystemExit(f"--commit {commit}: not a commit of this repository")
    commit = full_commit[:7]
    out_dir, tag = P12 / f"campaign{campaign}", f"c{campaign}"
    prov = provenance(src, campaign, required=False)
    old = {}
    for r in csv.DictReader(io.StringIO(git_blob(commit, "docs/reconciliation/part12/check-catalogue.csv").decode("utf-8"))):
        old.setdefault(r["proposed_statement_id"], r["statement_rev"])
    cov = []
    for r in read_csv(src / "coverage-both.csv"):
        x = {k: r[k] for k in COVERAGE_KEEP}
        x["statement_rev"] = old.get(r["proposed_statement_id"], "")
        cov.append(x)
    comp = []
    for r in read_csv(src / "comparison-results.csv"):
        ids = expand_ids(r["p12_ids"])
        if not ids or r["agreement"] in ("", "both not run"):
            continue  # unmapped findings and rows without a result of either external tool
        comp.append({"key": r["key"], "p12_ids": " ".join(ids), "expected": r["expected"], "conf_outcome": r["conf_outcome"], "dc_outcome": r["dc_outcome"],
                     "agreement": r["agreement"], "correct_tool": r["correct_tool"],
                     "comparison_class": r.get("comparison_class", ""), "cause_class": r.get("cause_class", ""),
                     "upstream_issue": r.get("upstream_issue", "")})
    vec = media_vectors(src, tag)
    for r in tsv_rows(src / "tools" / "vectors.tsv"):
        if r.get("port") != "9003":
            raise SystemExit(f"{r['id']}: only repository vectors (port 9003) are supported for campaign {campaign}")
        blob = git_blob(commit, f"specs/{r['path']}")
        digest, crlf = sha256_bytes(blob), sha256_bytes(blob.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        served = r.get("sha256") or ""
        if served and served not in (digest, crlf):
            raise SystemExit(f"{r['id']}: neither the LF nor the CRLF form of the file at {commit} has the SHA-256 of "
                             "the campaign's tools/vectors.tsv")
        # One hash basis (R12-20): sha256 is the LF form (the git blob); the campaign's own value is kept
        # as served_sha256, with the line endings it was computed on.
        vec.append({"vector_id": f"{tag}:" + r["id"], "path": "specs/" + r["path"], "segments": r["seg"],
                    "modules": module_list(r["modules"]), "repo_vector_id": r.get("repo_vector_id", ""), "sha256": digest,
                    "served_sha256": served, "served_line_endings": "" if not served else "LF" if served == digest else "CRLF",
                    "hash_basis": f"git blob at {commit} (LF)", "media_sha256": ""})
    vec.sort(key=lambda v: (v["path"].startswith("assets:"), v["vector_id"]))  # repository vectors first, as before
    out_dir.mkdir(parents=True, exist_ok=True)
    write_if_changed(out_dir / "coverage.csv", csv_text(cov, COVERAGE_KEEP + ["statement_rev"]))
    write_if_changed(out_dir / "comparison.csv", csv_text(comp, C9_COMPARISON))
    write_if_changed(out_dir / "vectors.csv", csv_text(vec, MEDIA_VECTOR_COLUMNS if any(v["media_sha256"] for v in vec)
                                                       else [c for c in MEDIA_VECTOR_COLUMNS if c != "media_sha256"]))
    write_if_changed(out_dir / "provenance.csv", csv_text(prov, list(prov[0])))
    register_campaign(campaign, commit, "development 59d220b", "3904445", f"statement revisions of the catalogue at {commit}",
                      f"{assets_rel(src)} (owner's assets)")
    print(f"campaign {campaign} snapshot ({out_dir.relative_to(ROOT)}): {len(cov)} coverage rows, {len(comp)} comparison "
          f"rows, {len(vec)} vectors (commit {commit})")


# --------------------------------------------------------------------------- main

EDITION_COLUMNS = ["edition_id", "document", "edition_or_revision", "role_in_part12", "used_by"]


def editions_table() -> list[dict]:
    """R12-18: editions.csv. The rows of the IOP v5 parts take their revision from the .bs files; the
    other rows (external editions) are curated."""
    rows = read_csv(EDITIONS)
    for r in rows:
        m = re.fullmatch(r"IOP5-P(\d+)", r["edition_id"])
        if m:
            p = int(m.group(1))
            r["edition_or_revision"] = f"revision {part_revision(p).split()[-1]} ({SPEC_DIRS[p]}.bs; generated)"
        elif r["edition_id"] == "IOP5-P5-P9":
            r["edition_or_revision"] = "; ".join(part_revision(p) for p in (5, 7, 8, 9)) + " (from the .bs files; generated)"
    return rows


def generated(rows: list[dict], req: dict[str, dict]) -> dict[Path, str]:
    checks = checks_table(rows, req)
    poc = poc_vectors(rows)
    vectors = repo_vectors(rows, checks) + poc
    for c in load_campaigns():
        vectors += campaign_vectors(c, rows, poc)
    cross = crosswalk(rows, req, vectors)
    features = feature_coverage(rows)
    return {OUT_CROSSWALK: csv_text(cross, CROSS_COLUMNS), OUT_VECTORS: csv_text(vectors, VECTOR_COLUMNS),
            OUT_CHECKS: csv_text(checks, CHECK_COLUMNS),
            OUT_FEATURES: csv_text(features, FEATURE_COLUMNS),
            OUT_ISO: csv_text(iso_table(rows, req), ISO_COLUMNS),
            OUT_INCLUDE: include_text(rows, cross, vectors, features),
            EDITIONS: csv_text(editions_table(), EDITION_COLUMNS)}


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
            if not args.commit:
                ap.error("import-campaign needs --commit, the commit whose files the campaign served (R12-21)")
            import_campaign(args.source, args.campaign, args.commit)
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
        for path, text in generated(synced, req).items():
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
    problems += campaign_rules()
    gen = generated(synced, req)
    problems += code_rules(synced, req, [r for r in csv.DictReader(io.StringIO(gen[OUT_CHECKS]))])
    for path, text in gen.items():
        if not path.exists() or norm(path.read_text(encoding="utf-8")) != text:
            problems.append(f"{path.relative_to(ROOT)} is stale; run generate")
    for p in problems:
        print("ERROR:", p)
    print(f"part12 catalogue check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
