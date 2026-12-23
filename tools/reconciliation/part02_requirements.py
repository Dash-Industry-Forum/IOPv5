"""Requirement inventory of Part 2: extract, check and match requirement sentences.

    python tools/reconciliation/part02_requirements.py check
    python tools/reconciliation/part02_requirements.py list
    python tools/reconciliation/part02_requirements.py register [--html BUILT]  # add new sentences
    python tools/reconciliation/part02_requirements.py annotate        # merge part02_annotations.tsv, write the matrix
    python tools/reconciliation/part02_requirements.py matrix          # write traceability.md only
    python tools/reconciliation/part02_requirements.py baseline [REV]  # account for every baseline sentence
    python tools/reconciliation/part02_requirements.py match --tm DIR --v43 FILE

A requirement sentence is a sentence of running text that contains a marked modal
keyword (<span class=modal-keyword>...</span>). Notes, Issues, Advisements, examples,
figures and tables are not counted, as in docs/reconciliation/maturity-parts-2-3-11-12-13.md.

Each sentence has a stable identifier (P2-R001 ...) in
docs/reconciliation/part02/requirements.yaml. The identifier is tied to the sentence by a
fingerprint of its normalised text. `check` fails if a sentence in the specification has
no entry, or an entry has no sentence any more: a changed sentence must be re-registered
(keep its identifier and record the change, or retire the identifier).

`match` compares each sentence with the public DASH-IF Timing Model and IOP v4.3 by
shared word sequences. A match shows where to look; it is not proof of origin.
"""
from __future__ import annotations

import hashlib
import html
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "specs/part02-core-cmaf/01-core-cmaf.inc.md"
INVENTORY = ROOT / "docs/reconciliation/part02/requirements.yaml"
MATRIX = ROOT / "docs/reconciliation/part02/traceability.md"
ANNOTATIONS = ROOT / "tools/reconciliation/part02_annotations.tsv"
VALIDATOR = ROOT / "tools/validation/validate_part2_core_cmaf_mpd.py"
FIELDS = ["source", "classification", "topic", "testability", "disposition", "depends_on", "contradicts", "rationale"]
SOURCES = {
    "tm": "DASH-IF Timing Model (Guidelines-TimingModel, commit 6202416)",
    "v43": "DASH-IF IOP v4.3 (2018-11-15)",
    "r8": "DASH-IF CR Low-latency Modes for DASH, r8",
    "dash": "Restates ISO/IEC 23009-1; edition 2026 text not checked",
    "none": "No source found",
}
KEYWORD = re.compile(r"<span class=modal-keyword>(\w+(?: not)?)</span>(\s+not\b)?", re.I)
SKIP_PARA = re.compile(r"^(Note|Issue|Advisement|NOTE):", re.I)


def shown(path: Path) -> Path:
    return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path


def plain(text: str) -> str:
    text = re.sub(r"<sup>([^<]*)</sup>", r"^\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\[\[!?([^\]|]+?)(?: obsolete)?(?:\|[^\]]*)?\]\]", r"[\1]", text)
    text = text.replace("`", "").replace("**", "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def fingerprint(text: str) -> str:
    norm = re.sub(r"[^a-z0-9@$]+", " ", plain(text).lower()).strip()
    return hashlib.sha256(norm.encode()).hexdigest()[:12]


def blocks(lines: list[str]):
    """(line number, heading anchor, heading title, clause number, text) per paragraph or list item."""
    counters = [0] * 7
    anchor = title = number = ""
    skip_div = skip_fig = skip_table = in_comment = False
    buf: list[str] = []
    start = 0

    def flush():
        nonlocal buf
        if buf:
            yield start, anchor, title, number, " ".join(s.strip() for s in buf)
        buf = []

    for i, line in enumerate(lines, 1):
        s = line.strip()
        if in_comment:
            in_comment = "-->" not in s
            continue
        if s.startswith("<!--"):
            in_comment = "-->" not in s
            continue
        m = re.match(r"^(#+) (.+?) #+ \{#([^}]+)\}", s)
        if m:
            yield from flush()
            level = len(m.group(1))
            counters[level - 1] += 1
            counters[level:] = [0] * (7 - level)
            number = ".".join(str(c) for c in counters[:level])
            anchor, title = m.group(3), m.group(2)
            continue
        if s.startswith("<div class=\"example\"") or s.startswith("<div class=example"):
            yield from flush(); skip_div = True; continue
        if skip_div:
            skip_div = s != "</div>"; continue
        if s.startswith("<figure"):
            yield from flush(); skip_fig = "</figure>" not in s; continue
        if skip_fig:
            skip_fig = "</figure>" not in s; continue
        if s.startswith("<table"):
            yield from flush(); skip_table = True; continue
        if skip_table:
            skip_table = "</table>" not in s; continue
        if not s:
            yield from flush(); continue
        if re.match(r"^([-*]|\d+\.) ", s):
            yield from flush()
            start = i
            buf = [re.sub(r"^([-*]|\d+\.) ", "", s)]
            continue
        if not buf:
            start = i
        buf.append(s)
    yield from flush()


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.;:])\s+(?=[A-Z<`(])", text)
    return [p for p in parts if p.strip()]


def extract() -> list[dict]:
    """Requirement sentences in document order, each with its fingerprint.

    The fingerprint depends on the text only, so a sentence keeps its identifier when its
    clause moves or other sentences are inserted. A text that occurs more than once is
    fingerprinted together with its clause anchor, for every occurrence: the identifiers
    then do not depend on which occurrence comes first. The same text twice in one clause
    cannot be told apart and is an error.
    """
    raw = []
    lines = SPEC.read_text(encoding="utf-8").splitlines()
    for line_no, anchor, title, number, text in blocks(lines):
        if SKIP_PARA.match(text):
            continue
        for sent in sentences(text):
            kws = [(k.group(1).lower() + (" not" if k.group(2) else "")) for k in KEYWORD.finditer(sent)]
            # "shall not" written with the keyword "shall not" inside the span
            kws = [k.replace("shall not not", "shall not") for k in kws]
            if kws:
                raw.append((line_no, anchor, title, number, kws, sent))
    counts = Counter(fingerprint(sent) for *_, sent in raw)
    found, seen = [], {}
    for line_no, anchor, title, number, kws, sent in raw:
        fp = fingerprint(sent)
        if counts[fp] > 1:
            fp = fingerprint(f"{anchor} {sent}")
        if fp in seen:
            raise SystemExit(f"{SPEC.name}:{line_no}: the same requirement sentence occurs twice in "
                             f"{anchor} (also line {seen[fp]}); identifiers cannot tell them apart")
        seen[fp] = line_no
        found.append({"line": line_no, "anchor": anchor, "clause": number, "heading": title,
                      "keywords": kws, "text": plain(sent), "fingerprint": fp})
    return found


def load() -> dict:
    if INVENTORY.is_file():
        return yaml.safe_load(INVENTORY.read_text(encoding="utf-8")) or {}
    return {}


def annotations() -> dict[str, dict]:
    rows = {}
    for line in ANNOTATIONS.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        if len(cells) != len(FIELDS) + 1:
            raise SystemExit(f"{ANNOTATIONS.name}: wrong number of fields: {line[:60]}")
        rows[cells[0]] = dict(zip(FIELDS, cells[1:]))
    return rows


def validator_codes() -> dict[str, list[str]]:
    """Requirement id -> validator finding codes, from REQUIREMENTS in the validator."""
    text = VALIDATOR.read_text(encoding="utf-8")
    out: dict[str, list[str]] = {}
    for code, ids in re.findall(r'"(P2_[A-Z0-9_]+)":\s*\(([^)]*)\)', text):
        for rid in re.findall(r"P2-R\d{3}", ids):
            out.setdefault(rid, []).append(code)
    return out


def entry_fields(rid: str, a: dict, codes: dict) -> dict:
    src, _, loc = a["source"].partition("#")
    agreed = {"tm": "Published DASH-IF guideline (Timing Model); not agreed for IOP v5",
              "v43": "Published in IOP v4.3; not agreed for IOP v5",
              "r8": "Agreed change request r8"}.get(src, "Not agreed (Part 2 draft)")
    return {
        "source": {"id": src, "document": SOURCES[src], "locator": loc or None},
        "check_basis": {"tm": "guideline text compared", "v43": "guideline text compared",
                        "r8": "change request text compared",
                        "dash": "standard text not available; not checked"}.get(src, "no source"),
        "classification": a["classification"], "topic": a["topic"], "agreement": agreed,
        "depends_on": [] if a["depends_on"] == "-" else a["depends_on"].split(";"),
        "contradicts": [] if a["contradicts"] == "-" else a["contradicts"].split(";"),
        "testability": a["testability"], "tests": sorted(codes.get(rid, [])),
        "disposition": a["disposition"], "rationale": a["rationale"],
    }


def matrix_text(inv: dict) -> str:
    reqs = inv.get("requirements", [])
    active = [r for r in reqs if r.get("status") != "retired"]
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    out = ["# Part 2 traceability matrix", "",
           "Generated by `python tools/reconciliation/part02_requirements.py annotate` from",
           "`requirements.yaml`; do not edit by hand. Clause numbers are those of the built",
           "document. Source *dash* means the sentence restates ISO/IEC 23009-1, whose 2026",
           "text was not available: it was not checked against the standard. Agreement says",
           "what the source is, not that the Working Group has agreed the sentence for IOP v5.",
           "", f"{len(active)} active requirements; {len(reqs) - len(active)} retired.", "",
           "| ID | Clause | Keywords | Requirement (start) | Source | Class | Topic | Testability | Tests | Disposition | Decision |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in active:
        src = r.get("source") or {}
        loc = f"{src.get('id', '')}" + (f" `{src['locator']}`" if src.get("locator") else "")
        dec = ", ".join(sorted(set(re.findall(r"D-P2-\d+", r.get("rationale") or "")))) or ""
        words = (r.get("text") or "").split()
        out.append("| " + " | ".join(cell(x) for x in [
            r["id"], r.get("clause", ""), "/".join(r.get("keywords", [])),
            " ".join(words[:14]) + (" …" if len(words) > 14 else ""), loc,
            r.get("classification", ""), r.get("topic", ""), r.get("testability", ""),
            ", ".join(c.removeprefix("P2_") for c in r.get("tests", [])), r.get("disposition", ""), dec]) + " |")
    out += ["", "## Retired identifiers", "", "| ID | Clause | Reason |", "|---|---|---|"]
    out += [f"| {r['id']} | {r.get('clause', '')} | {cell(r.get('retired_because', ''))} |" for r in reqs if r.get("status") == "retired"]
    return "\n".join(out) + "\n"


def matrix() -> int:
    MATRIX.write_text(matrix_text(load()), encoding="utf-8", newline="\n")
    print(f"wrote {shown(MATRIX)}")
    return 0


def annotate() -> int:
    inv, rows, codes = load(), annotations(), validator_codes()
    for r in inv.get("requirements", []):
        if r["id"] in rows:
            r.update(entry_fields(r["id"], rows[r["id"]], codes))
    INVENTORY.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    print(f"annotated {sum(r['id'] in rows for r in inv.get('requirements', []))} of {len(inv.get('requirements', []))}")
    return matrix()


def bind(found: list[dict], records: list[dict]) -> dict[int, dict]:
    """Index of a sentence in `found` -> its record among the active `records`.

    First by fingerprint. Then by text, for a sentence whose fingerprint changed form only:
    its text was added to or removed from a second clause, or its clause anchor was renamed.
    A text match is used when it is unique, or unique within the same clause anchor."""
    by_fp = {r["fingerprint"]: r for r in records}
    result: dict[int, dict] = {}
    used: set[str] = set()
    for i, f in enumerate(found):
        r = by_fp.get(f["fingerprint"])
        if r:
            result[i], _ = r, used.add(r["id"])
    for same_clause in (True, False):  # a record in the same clause first, then any unique one
        for i, f in enumerate(found):
            if i in result:
                continue
            same = [r for r in records if r["id"] not in used and fingerprint(r["text"]) == fingerprint(f["text"])
                    and (not same_clause or r.get("anchor") == f["anchor"])]
            if len(same) == 1:
                result[i], _ = same[0], used.add(same[0]["id"])
    return result


def check() -> int:
    inv = load()
    rows, codes = annotations(), validator_codes()
    ids = {r["id"] for r in inv.get("requirements", [])}
    problems = 0
    for rid in sorted(ids - set(rows)):
        print(f"{rid}: no annotation"); problems += 1
    for rid in sorted(set(rows) - ids):
        print(f"{rid}: annotation for an unknown identifier"); problems += 1
    for rid in sorted(set(codes) - ids):
        print(f"validator names an unknown identifier {rid}"); problems += 1
    for r in inv.get("requirements", []):
        if r["id"] in rows and r.get("rationale") != rows[r["id"]]["rationale"] or \
                r["id"] in rows and r.get("tests") != sorted(codes.get(r["id"], [])):
            print(f"{r['id']}: inventory out of date; run annotate"); problems += 1
    if not MATRIX.is_file() or MATRIX.read_text(encoding="utf-8") != matrix_text(inv):
        print(f"{shown(MATRIX)} out of date; run annotate"); problems += 1
    active = [r for r in inv.get("requirements", []) if r.get("status") != "retired"]
    found = extract()
    matched = bind(found, active)
    for i, f in enumerate(found):
        r = matched.get(i)
        if r is None:
            print(f"not registered: line {f['line']} ({f['anchor']}): {f['text'][:100]}")
            problems += 1
        elif r["fingerprint"] != f["fingerprint"]:
            print(f"{r['id']}: same text, fingerprint changed (text now in another clause too, or clause renamed); run register")
            problems += 1
        elif r.get("anchor") != f["anchor"]:
            print(f"{r['id']}: moved from {r.get('anchor')} to {f['anchor']}; run register")
            problems += 1
    for r in active:
        if r["id"] not in {m["id"] for m in matched.values()}:
            print(f"{r['id']}: sentence no longer in the specification")
            problems += 1
    print(f"{len(found)} requirement sentence(s), {problems} problem(s)")
    return 1 if problems else 0


def built_numbers(html_file: Path | None) -> dict[str, str]:
    """Anchor -> clause number as Bikeshed numbers it in the built document."""
    if not html_file:
        return {}
    h = html_file.read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip().rstrip(".")
            for m in re.finditer(r'<h\d[^>]*id="([^"]+)"[^>]*>\s*<span class="secno">([^<]*)</span>', h)}


def register(html_file: Path | None = None) -> int:
    inv = load()
    numbers = built_numbers(html_file)
    reqs = inv.setdefault("requirements", [])
    active = [r for r in reqs if r.get("status") != "retired"]
    retired_text = {fingerprint(r["text"]): r["id"] for r in reqs if r.get("status") == "retired"}
    next_no = max([int(r["id"][4:]) for r in reqs] or [0]) + 1
    found = extract()
    matched = bind(found, active)
    added = 0
    for i, r in enumerate(found):
        r["clause"] = numbers.get(r["anchor"], r["clause"])
        entry = matched.get(i)
        if entry:
            if entry["fingerprint"] != r["fingerprint"]:
                entry.setdefault("history", []).append({
                    "change": "fingerprint form changed (same text in another clause, or clause renamed)",
                    "previous_text": entry["text"], "previous_fingerprint": entry["fingerprint"]})
            entry.update({k: r[k] for k in ("line", "anchor", "clause", "heading", "keywords", "text", "fingerprint")})
            continue
        if fingerprint(r["text"]) in retired_text:
            print(f"note: line {r['line']} has the text of retired {retired_text[fingerprint(r['text'])]}; "
                  f"it gets a new identifier (identifiers are never reused)")
        reqs.append({"id": f"P2-R{next_no:03d}", **r})
        next_no += 1
        added += 1
    INVENTORY.parent.mkdir(parents=True, exist_ok=True)
    INVENTORY.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    print(f"{added} added, {len(reqs)} in the inventory")
    return 0


def rebind(change: str, html_file: Path | None = None) -> int:
    """Keep the identifier of a sentence whose wording changed: same anchor, similar text."""
    inv = load()
    reqs = [r for r in inv.get("requirements", []) if r.get("status") != "retired"]
    found = extract()
    matched = bind(found, reqs)
    orphans = [r for r in reqs if r["id"] not in {m["id"] for m in matched.values()}]
    for new in [f for i, f in enumerate(found) if i not in matched]:
        cands = [(len(shingles(new["text"], 3) & shingles(o["text"], 3)) / max(1, len(shingles(o["text"], 3))), o)
                 for o in orphans if o["anchor"] == new["anchor"]]
        score, old = max(cands, key=lambda c: c[0], default=(0, None))
        if old is None or score < 0.4:
            continue
        old.setdefault("history", []).append({"change": change, "previous_text": old["text"],
                                              "previous_fingerprint": old["fingerprint"]})
        old.update({k: new[k] for k in ("line", "anchor", "keywords", "text", "fingerprint")})
        orphans.remove(old)
        print(f"{old['id']}: rebound ({score:.2f})")
    for o in orphans:
        print(f"{o['id']}: no sentence; retire it or rebind by hand")
    INVENTORY.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    return register(html_file)


def retire(ids: list[str], reason: str) -> int:
    inv = load()
    for r in inv.get("requirements", []):
        if r["id"] in ids:
            r["status"] = "retired"
            r["retired_because"] = reason
            print(f"{r['id']}: retired")
    INVENTORY.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    return 0


def shingles(text: str, n: int = 5) -> set[tuple[str, ...]]:
    words = re.findall(r"[a-z0-9@$]+", plain(text).lower())
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def match(tm_dir: Path, v43: Path) -> int:
    tm = []
    for f in sorted(tm_dir.glob("*.inc.md")):
        for line_no, anchor, _, _, text in blocks(f.read_text(encoding="utf-8").splitlines()):
            for s in sentences(text):
                tm.append((f"{f.name.split('.')[0]}#{anchor}", s))
    v43_text = v43.read_text(encoding="utf-8", errors="replace")
    v43_sh = shingles(v43_text)
    for r in extract():
        sh = shingles(r["text"])
        if not sh:
            continue
        best = max(((len(sh & shingles(s)) / len(sh), loc) for loc, s in tm), default=(0, ""))
        v = len(sh & v43_sh) / len(sh)
        print(f"{r['fingerprint']}\t{best[0]:.2f}\t{best[1]}\t{v:.2f}")
    return 0


def tm_coverage(tm_dir: Path, threshold: float = 0.5) -> int:
    """Timing Model sentences with SHALL/SHOULD/MAY that have no similar sentence in Parts 2 or 4."""
    ours = []
    for f in [SPEC, *sorted((ROOT / "specs/part04-live-low-latency").glob("*.inc.md"))]:
        for *_, text in blocks(f.read_text(encoding="utf-8").splitlines()):
            ours += [shingles(s) for s in sentences(text)]
    total = missing = 0
    for f in sorted(tm_dir.glob("2*.inc.md")):
        for line_no, anchor, _, _, text in blocks(f.read_text(encoding="utf-8").splitlines()):
            if SKIP_PARA.match(text) or "This section is informative" in text:
                continue
            for s in sentences(text):
                if not re.search(r"\b(SHALL|SHOULD|MAY)\b", s):
                    continue
                total += 1
                sh = shingles(s)
                best = max((len(sh & o) / len(sh) for o in ours if sh), default=0)
                if best < threshold:
                    missing += 1
                    print(f"{f.name}:{line_no}\t{anchor}\t{best:.2f}\t{plain(s)[:160]}")
    print(f"{missing} of {total} Timing Model statements have no similar sentence in Parts 2 and 4")
    return 0


BASELINE = "3cbcab9"  # Part 2 before the reconciliation (merge of PR #123)
BASELINE_REPORT = ROOT / "docs/reconciliation/part02/baseline-reconciliation.md"
PROPOSAL = re.compile(r"PC-P2-0\d")


def loose(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def baseline_map(rev: str = BASELINE) -> tuple[list[dict], dict[str, str], list[str]]:
    """Requirement sentences of Part 2 at rev, and for each fingerprint the identifier it has now.

    A sentence is found by its fingerprint, by a fingerprint recorded in a history, or (for
    fingerprints taken with an earlier version of plain()) by its earlier text."""
    global SPEC
    import subprocess
    import tempfile
    source = subprocess.run(["git", "show", f"{rev}:{SPEC.relative_to(ROOT).as_posix()}"], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout
    saved = SPEC
    with tempfile.TemporaryDirectory() as tmp:
        SPEC = Path(tmp) / "baseline.md"
        SPEC.write_text(source, encoding="utf-8")
        try:
            sentences_then = extract()
        finally:
            SPEC = saved
    by_fp, by_text = {}, {}
    for r in load().get("requirements", []):
        for h in [r] + r.get("history", []):
            by_fp.setdefault(h.get("fingerprint") or h.get("previous_fingerprint"), r["id"])
            by_text.setdefault(loose(h.get("text") or h.get("previous_text") or ""), set()).add(r["id"])
    mapping, fallback = {}, []
    for b in sentences_then:
        rid = by_fp.get(b["fingerprint"])
        if not rid and len(by_text.get(loose(b["text"]), ())) == 1:  # earlier text, only if unambiguous
            rid = next(iter(by_text[loose(b["text"])]))
            fallback.append(rid)
        if rid:
            mapping[b["fingerprint"]] = rid
    return sentences_then, mapping, fallback


def cause(r: dict) -> str:
    """What retired a record: a proposal (contingent on its decision) or an editorial correction."""
    reason = r.get("retired_because") or ""
    if reason.startswith("Editorial"):
        return "editorial correction"
    pcs = sorted(set(PROPOSAL.findall(reason))) or sorted(
        {"PC-P2-" + n for n in re.findall(r"\bD-P2-(0\d)\b", reason + " " + (r.get("rationale") or ""))})
    if not pcs:
        raise SystemExit(f"{r['id']}: retirement reason names no proposal and is not editorial")
    return "proposal " + ", ".join(pcs) + " (contingent on " + ", ".join(p.replace("PC-", "D-") for p in pcs) + ")"


def baseline_text(rev: str = BASELINE) -> str:
    then, mapping, fallback = baseline_map(rev)
    reqs = load().get("requirements", [])
    by_id = {r["id"]: r for r in reqs}
    from_baseline = set(mapping.values())
    unmatched = [b for b in then if b["fingerprint"] not in mapping]
    twice = sorted({i for i in mapping.values() if list(mapping.values()).count(i) > 1})
    if unmatched or twice:
        raise SystemExit(f"baseline sentences without a record: {len(unmatched)}; identifiers used twice: {twice}")
    active = lambda r: r.get("status") != "retired"
    kept = [by_id[i] for i in sorted(from_baseline) if active(by_id[i])]
    gone = [by_id[i] for i in sorted(from_baseline) if not active(by_id[i])]
    new = [r for r in reqs if r["id"] not in from_baseline]
    changed = lambda r: any(loose(h.get("previous_text", "")) != loose(r["text"]) for h in r.get("history", []))
    reworded = [r for r in kept if changed(r)]
    proposal_of = lambda r: sorted(set(PROPOSAL.findall(r.get("rationale") or "")))
    contingent_new = [r for r in new if active(r) and proposal_of(r)]
    if len(contingent_new) != sum(map(active, new)):
        raise SystemExit("an active new record names no proposal: " + ", ".join(r["id"] for r in new if active(r) and not proposal_of(r)))
    by_cause: dict[str, list[str]] = {}
    for r in gone:
        by_cause.setdefault(cause(r), []).append(r["id"])
    contingent_gone = sum(len(v) for k, v in by_cause.items() if k.startswith("proposal"))
    kw = sum(len(b["keywords"]) for b in then)
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    n_active = sum(map(active, reqs))
    out = ["# Part 2: from the baseline sentences to the active requirements", "",
           "Generated by `python tools/reconciliation/part02_requirements.py baseline`; do not edit by hand.",
           f"Baseline: `{SPEC.relative_to(ROOT).as_posix()}` at commit {rev}. Every requirement sentence of the",
           "baseline, as the inventory's sentence splitter counts them, has exactly one identifier. An identifier",
           "is never reused or renumbered.", "",
           "**Status.** Almost every retirement and every new record below comes from proposals PC-P2-01 to",
           "PC-P2-08, which the Working Group has not decided (D-P2-01 to D-P2-08). They are contingent. If a",
           "proposal is rejected, its retired sentences return under their old identifiers and its new records are",
           "retired. Only the editorial corrections are independent of a decision.", "",
           "| | Count |", "|---|---|",
           f"| Requirement sentences at the baseline ({kw} marked keywords) | {len(then)} |",
           f"| still active, same text | {len(kept) - len(reworded)} |",
           f"| still active, reworded (identifier kept, old text in `history`) | {len(reworded)} |",
           f"| retired | {len(gone)} |"]
    out += [f"| — by {k} | {len(v)} |" for k, v in sorted(by_cause.items())]
    out += [f"| New records since the baseline | {len(new)} |",
            f"| — active, each from a proposal (contingent) | {len(contingent_new)} |",
            f"| — retired again | {len(new) - sum(map(active, new))} |",
            f"| **Active requirements with all proposals applied** ({len(kept)} + {len(contingent_new)}) | **{n_active}** |",
            f"| Baseline sentences that stay active if every proposal is rejected ({len(then)} − {len(gone) - contingent_gone} editorial) | {len(kept) + contingent_gone} |",
            f"| Retired identifiers now | {len(reqs) - n_active} |", "",
            "The maturity report (`docs/reconciliation/maturity-parts-2-3-11-12-13.md`) counted 139 sentences in",
            f"the same text, with the same {kw} keywords. Its sentence splitter is not in the repository, so the",
            "difference of three is in how keywords are grouped into sentences, not in a missing requirement.",
            "Both counts depend on their splitter.", "",
            "The retirement reason applies to a whole clause. The editors' proposal for each sentence (`disposition`)",
            "is more specific. Of the retired sentences: " + ", ".join(
                f"{n} {d}" for d, n in sorted(__import__("collections").Counter(r.get("disposition") for r in gone).items())) + ".", ""]
    if fallback:
        out += ["Found through an earlier text recorded in `history` (fingerprint taken before a change of the",
                "extractor): " + ", ".join(sorted(fallback)) + ".", ""]
    out += ["## Consolidations: what replaced retired sentences", "",
            "| Proposal | Retired | New |", "|---|---|---|"]
    for pc in sorted({m for r in gone + new for m in PROPOSAL.findall((r.get("retired_because") or "") + (r.get("rationale") or ""))}):
        g = [r["id"] for r in gone if PROPOSAL.findall(r.get("retired_because") or "")[:1] == [pc]]
        n = [r["id"] for r in new if active(r) and pc in (r.get("rationale") or "")]
        if g or n:
            out.append(f"| {pc} | {', '.join(g) or '—'} | {', '.join(n) or '—'} |")
    out += ["", "## Reclassification of the baseline sentences", "",
            "Class from the source check, and what is proposed for the sentence.", "",
            "| Class | Sentences | Active now | Retired |", "|---|---|---|---|"]
    for c in sorted({by_id[i].get("classification") for i in from_baseline}):
        ids = [by_id[i] for i in from_baseline if by_id[i].get("classification") == c]
        out.append(f"| {c} | {len(ids)} | {sum(map(active, ids))} | {len(ids) - sum(map(active, ids))} |")
    out += ["", "## Every baseline sentence", "",
            f"| Line at {rev} | ID | Now | Proposal for the sentence | Start of the sentence at the baseline |",
            "|---|---|---|---|---|"]
    for b in then:
        r = by_id[mapping[b["fingerprint"]]]
        now = ("reworded" if changed(r) else "active") if active(r) else "retired: " + cause(r)
        words = b["text"].split()
        out.append(f"| {b['line']} | {r['id']} | {now} | {r.get('disposition', '')} | "
                   f"{cell(' '.join(words[:12]))}{' …' if len(words) > 12 else ''} |")
    out += ["", "## New records", "", "| ID | Status | Source | Why |", "|---|---|---|---|"]
    out += [f"| {r['id']} | {'active' if active(r) else 'retired'} | {(r.get('source') or {}).get('id', '')} | "
            f"{cell((r.get('rationale') or '')[:120])} |" for r in new]
    return "\n".join(out) + "\n"


def baseline(rev: str = BASELINE) -> int:
    BASELINE_REPORT.write_text(baseline_text(rev), encoding="utf-8", newline="\n")
    print(f"wrote {shown(BASELINE_REPORT)}")
    return 0


def main() -> int:
    args = sys.argv[1:] or ["check"]
    if args[0] == "check":
        return check()
    if args[0] == "register":
        return register(Path(args[args.index("--html") + 1]) if "--html" in args else None)
    if args[0] == "rebind":
        return rebind(args[args.index("--change") + 1], Path(args[args.index("--html") + 1]) if "--html" in args else None)
    if args[0] == "retire":
        return retire([a for a in args[1:] if a.startswith("P2-R")], args[args.index("--reason") + 1])
    if args[0] == "annotate":
        return annotate()
    if args[0] == "matrix":
        return matrix()
    if args[0] == "baseline":
        return baseline(args[1] if len(args) > 1 else BASELINE)
    if args[0] == "list":
        for r in extract():
            print(f"{r['line']}\t{r['clause']}\t{'/'.join(r['keywords'])}\t{r['text'][:110]}")
        return 0
    if args[0] == "tm-coverage":
        return tm_coverage(Path(args[args.index("--tm") + 1]))
    if args[0] == "match":
        return match(Path(args[args.index("--tm") + 1]), Path(args[args.index("--v43") + 1]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
