"""Requirement inventory of Part 2: extract, check and match requirement sentences.

    python tools/reconciliation/part02_requirements.py check
    python tools/reconciliation/part02_requirements.py list
    python tools/reconciliation/part02_requirements.py register [--html BUILT]  # add new sentences
    python tools/reconciliation/part02_requirements.py annotate        # merge part02_annotations.tsv, write the matrix
    python tools/reconciliation/part02_requirements.py matrix          # write traceability.md only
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
    found, seen = [], set()
    lines = SPEC.read_text(encoding="utf-8").splitlines()
    para_skip = False
    for line_no, anchor, title, number, text in blocks(lines):
        if SKIP_PARA.match(text):
            continue
        for sent in sentences(text):
            kws = [(k.group(1).lower() + (" not" if k.group(2) else "")) for k in KEYWORD.finditer(sent)]
            # "shall not" written with the keyword "shall not" inside the span
            kws = [k.replace("shall not not", "shall not") for k in kws]
            if not kws:
                continue
            fp = fingerprint(sent)
            if fp in seen:
                fp = fingerprint(f"{anchor} {sent}")
            seen.add(fp)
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
    print(f"wrote {MATRIX.relative_to(ROOT)}")
    return 0


def annotate() -> int:
    inv, rows, codes = load(), annotations(), validator_codes()
    for r in inv.get("requirements", []):
        if r["id"] in rows:
            r.update(entry_fields(r["id"], rows[r["id"]], codes))
    INVENTORY.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    print(f"annotated {sum(r['id'] in rows for r in inv.get('requirements', []))} of {len(inv.get('requirements', []))}")
    return matrix()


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
        print(f"{MATRIX.relative_to(ROOT)} out of date; run annotate"); problems += 1
    known = {r["fingerprint"]: r["id"] for r in inv.get("requirements", []) if r.get("status") != "retired"}
    found = extract()
    present = {r["fingerprint"] for r in found}
    for r in found:
        if r["fingerprint"] not in known:
            print(f"not registered: line {r['line']} ({r['anchor']}): {r['text'][:100]}")
            problems += 1
    for fp, rid in known.items():
        if fp not in present:
            print(f"{rid}: sentence no longer in the specification")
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
    known = {r["fingerprint"]: r for r in reqs}
    next_no = max([int(r["id"][4:]) for r in reqs] or [0]) + 1
    added = 0
    for r in extract():
        r["clause"] = numbers.get(r["anchor"], r["clause"])
        entry = known.get(r["fingerprint"])
        if entry:
            entry.update({k: r[k] for k in ("line", "anchor", "clause", "heading", "keywords", "text")})
            continue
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
    present = {r["fingerprint"] for r in found}
    orphans = [r for r in reqs if r["fingerprint"] not in present]
    known = {r["fingerprint"] for r in reqs}
    for new in [r for r in found if r["fingerprint"] not in known]:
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
