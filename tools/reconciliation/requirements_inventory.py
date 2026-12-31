#!/usr/bin/env python3
"""Requirement inventory of a specification part: extract, register and check requirement sentences.

    python tools/reconciliation/requirements_inventory.py PART check      # PART may be "all"
    python tools/reconciliation/requirements_inventory.py PART list
    python tools/reconciliation/requirements_inventory.py PART register [--html BUILT]
    python tools/reconciliation/requirements_inventory.py PART rebind "CHANGE" [--html BUILT]
    python tools/reconciliation/requirements_inventory.py PART retire ID... --reason "WHY"
    python tools/reconciliation/requirements_inventory.py PART annotate   # merge the annotations, write the matrix
    python tools/reconciliation/requirements_inventory.py PART matrix
    python tools/reconciliation/requirements_inventory.py PART match --tm DIR --v43 FILE

The parts are configured in tools/reconciliation/inventory-parts.yaml (another file with
--config): the specification files in include order, the identifier prefix, the inventory,
matrix and annotation files, the validator whose REQUIREMENTS table names identifiers, and
the source classes.

A requirement sentence is a sentence of running text that contains a marked modal keyword
(<span class=modal-keyword>...</span>). Notes, Issues, Advisements, examples, figures,
tables and HTML comments are not counted.

Each sentence has a stable identifier (for example P4-R001) in the inventory. The
identifier is tied to the sentence by a fingerprint of its normalised text, so it survives
clause moves and insertions. A text that occurs more than once in the part is
fingerprinted together with its clause anchor, for every occurrence. `check` fails if a
sentence has no entry, if an entry has no sentence any more, or if a sentence moved or its
fingerprint changed without being registered again. Identifiers are never reused: a
retired text that comes back gets a new identifier.

`match` compares each sentence with the public DASH-IF Timing Model and IOP v4.3 by shared
word sequences. A match shows where to look; it is not proof of origin.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "tools" / "reconciliation" / "inventory-parts.yaml"
FIELDS = ["source", "classification", "topic", "testability", "disposition", "depends_on", "contradicts", "rationale"]
KEYWORD = re.compile(r"<span class=modal-keyword>(\w+(?: not)?)</span>(\s+not\b)?", re.I)
SKIP_PARA = re.compile(r"^(Note|Issue|Advisement|NOTE):", re.I)
RECORD_KEYS = ("file", "line", "anchor", "clause", "heading", "keywords", "text", "fingerprint")


def plain(text: str) -> str:
    text = re.sub(r"<sup>([^<]*)</sup>", r"^\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\[\[!?([^\]|]+?)(?: obsolete)?(?:\|[^\]]*)?\]\]", r"[\1]", text)
    text = text.replace("`", "").replace("**", "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def fingerprint(text: str) -> str:
    norm = re.sub(r"[^a-z0-9@$]+", " ", plain(text).lower()).strip()
    return hashlib.sha256(norm.encode()).hexdigest()[:12]


def shingles(text: str, n: int = 5) -> set[tuple[str, ...]]:
    words = re.findall(r"[a-z0-9@$]+", plain(text).lower())
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def blocks(lines: list[str], counters: list[int] | None = None):
    """(line number, heading anchor, heading title, clause number, text) per paragraph or list item.

    `counters` carries the clause numbering from one included file to the next."""
    counters = counters if counters is not None else [0] * 7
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


class Part:
    """One configured specification part and its inventory files."""

    def __init__(self, name: str, cfg: dict, root: Path):
        self.name, self.root = name, root
        self.title = cfg.get("title", name)
        self.prefix = cfg["prefix"]
        self.specs = [root / s for s in cfg["specs"]]
        self.inventory = root / cfg["inventory"]
        self.matrix_file = root / cfg["matrix"]
        self.annotations_file = root / cfg["annotations"] if cfg.get("annotations") else None
        self.validator = root / cfg["validator"] if cfg.get("validator") else None
        self.code = re.compile(cfg.get("validator_codes", r"[A-Z0-9]+_[A-Z0-9_]+"))
        self.decision = re.compile(cfg.get("decisions", r"D-P\d+-\d+"))
        self.sources = cfg.get("sources", {})
        self.agreement = cfg.get("agreement", {})
        self.check_basis = cfg.get("check_basis", {})
        self.matrix_note = cfg.get("matrix_note", "")

    # -- files -------------------------------------------------------------------------
    def shown(self, path: Path) -> str:
        return (path.relative_to(self.root) if path.is_relative_to(self.root) else path).as_posix()

    def load(self) -> dict:
        if self.inventory.is_file():
            return yaml.safe_load(self.inventory.read_text(encoding="utf-8")) or {}
        return {}

    def save(self, inv: dict) -> None:
        self.inventory.parent.mkdir(parents=True, exist_ok=True)
        self.inventory.write_text(yaml.safe_dump(inv, sort_keys=False, allow_unicode=True, width=100),
                                  encoding="utf-8", newline="\n")

    def annotations(self) -> dict[str, dict]:
        rows: dict[str, dict] = {}
        if not self.annotations_file or not self.annotations_file.is_file():
            return rows
        for line in self.annotations_file.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.split("\t")
            if len(cells) != len(FIELDS) + 1:
                raise SystemExit(f"{self.annotations_file.name}: wrong number of fields: {line[:60]}")
            rows[cells[0]] = dict(zip(FIELDS, cells[1:]))
        return rows

    def validator_codes(self) -> dict[str, list[str]]:
        """Requirement id -> validator finding codes, from the REQUIREMENTS table of the validator."""
        out: dict[str, list[str]] = {}
        if not self.validator or not self.validator.is_file():
            return out
        text = self.validator.read_text(encoding="utf-8")
        ident = re.escape(self.prefix) + r"\d{3}"
        for code, ids in re.findall(r'"(' + self.code.pattern + r')":\s*\(([^)]*)\)', text):
            for rid in re.findall(ident, ids):
                out.setdefault(rid, []).append(code)
        return out

    # -- extraction --------------------------------------------------------------------
    def extract(self) -> list[dict]:
        """Requirement sentences in document order, each with its fingerprint."""
        raw = []
        counters = [0] * 7
        for spec in self.specs:
            lines = spec.read_text(encoding="utf-8").splitlines()
            for line_no, anchor, title, number, text in blocks(lines, counters):
                if SKIP_PARA.match(text):
                    continue
                for sent in sentences(text):
                    kws = [(k.group(1).lower() + (" not" if k.group(2) else "")) for k in KEYWORD.finditer(sent)]
                    kws = [k.replace("shall not not", "shall not") for k in kws]
                    if kws:
                        lead = " ".join(plain(text).split()[:8])
                        raw.append((self.shown(spec), line_no, anchor, title, number, kws, lead, sent))
        # Text that occurs more than once is qualified by its clause anchor, for every
        # occurrence; text that occurs more than once in one clause also by the start of the
        # paragraph or list item that holds it. Only a repeated item is an error.
        counts = Counter(fingerprint(sent) for *_, sent in raw)
        in_clause = Counter(fingerprint(f"{anchor} {sent}") for _, _, anchor, *_, sent in raw)
        found, seen = [], {}
        for file, line_no, anchor, title, number, kws, lead, sent in raw:
            fp = fingerprint(sent)
            if counts[fp] > 1:
                fp = fingerprint(f"{anchor} {sent}")
                if in_clause[fp] > 1:
                    fp = fingerprint(f"{anchor} {lead} {sent}")
            if fp in seen:
                raise SystemExit(f"{file}:{line_no}: the same requirement sentence occurs twice in {anchor} "
                                 f"(also {seen[fp]}); identifiers cannot tell them apart")
            seen[fp] = f"{file}:{line_no}"
            found.append({"file": file, "line": line_no, "anchor": anchor, "clause": number, "heading": title,
                          "keywords": kws, "text": plain(sent), "fingerprint": fp})
        return found

    # -- matching ----------------------------------------------------------------------
    @staticmethod
    def bind(found: list[dict], records: list[dict]) -> dict[int, dict]:
        """Index of a sentence in `found` -> its record among the active `records`.

        First by fingerprint; then by text, for a sentence whose fingerprint changed form
        only (its text now also occurs in another clause, or no longer does, or its clause
        anchor was renamed). A text match is used when it is unique, first within the same
        clause anchor, then anywhere."""
        by_fp = {r["fingerprint"]: r for r in records}
        result: dict[int, dict] = {}
        used: set[str] = set()
        for i, f in enumerate(found):
            r = by_fp.get(f["fingerprint"])
            if r:
                result[i] = r
                used.add(r["id"])
        for same_clause in (True, False):
            for i, f in enumerate(found):
                if i in result:
                    continue
                same = [r for r in records if r["id"] not in used and fingerprint(r["text"]) == fingerprint(f["text"])
                        and (not same_clause or r.get("anchor") == f["anchor"])]
                if len(same) == 1:
                    result[i] = same[0]
                    used.add(same[0]["id"])
        return result

    # -- annotation and matrix ---------------------------------------------------------
    def entry_fields(self, rid: str, a: dict, codes: dict) -> dict:
        src, _, loc = a["source"].partition("#")
        if src not in self.sources:
            raise SystemExit(f"{rid}: unknown source class {src!r}; configure it under sources")
        return {
            "source": {"id": src, "document": self.sources[src], "locator": loc or None},
            "check_basis": self.check_basis.get(src, "no source"),
            "classification": a["classification"], "topic": a["topic"],
            "agreement": self.agreement.get(src, f"Not agreed ({self.title} draft)"),
            "depends_on": [] if a["depends_on"] == "-" else a["depends_on"].split(";"),
            "contradicts": [] if a["contradicts"] == "-" else a["contradicts"].split(";"),
            "testability": a["testability"], "tests": sorted(codes.get(rid, [])),
            "disposition": a["disposition"], "rationale": a["rationale"],
        }

    def matrix_text(self, inv: dict) -> str:
        reqs = inv.get("requirements", [])
        active = [r for r in reqs if r.get("status") != "retired"]
        cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")  # noqa: E731
        out = [f"# {self.title} traceability matrix", "",
               f"Generated by `python tools/reconciliation/requirements_inventory.py {self.name} annotate` from",
               f"`{self.inventory.name}`; do not edit by hand. Clause numbers are those of the built document."]
        if self.matrix_note:
            out += ["", self.matrix_note.strip()]
        out += ["", f"{len(active)} active requirements; {len(reqs) - len(active)} retired.", "",
                "| ID | Clause | Keywords | Requirement (start) | Source | Class | Topic | Testability | Tests | Disposition | Decision |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in active:
            src = r.get("source") or {}
            loc = f"{src.get('id', '')}" + (f" `{src['locator']}`" if src.get("locator") else "")
            dec = ", ".join(sorted(set(self.decision.findall(" ".join(
                [r.get("rationale") or ""] + list(r.get("depends_on") or [])))))) or ""
            words = (r.get("text") or "").split()
            out.append("| " + " | ".join(cell(x) for x in [
                r["id"], r.get("clause", ""), "/".join(r.get("keywords", [])),
                " ".join(words[:14]) + (" …" if len(words) > 14 else ""), loc,
                r.get("classification", ""), r.get("topic", ""), r.get("testability", ""),
                ", ".join(r.get("tests", [])), r.get("disposition", ""), dec]) + " |")
        out += ["", "## Retired identifiers", "", "| ID | Clause | Reason |", "|---|---|---|"]
        out += [f"| {r['id']} | {r.get('clause', '')} | {cell(r.get('retired_because', ''))} |"
                for r in reqs if r.get("status") == "retired"]
        return "\n".join(out) + "\n"

    # -- commands ----------------------------------------------------------------------
    def cmd_matrix(self) -> int:
        self.matrix_file.parent.mkdir(parents=True, exist_ok=True)
        self.matrix_file.write_text(self.matrix_text(self.load()), encoding="utf-8", newline="\n")
        print(f"wrote {self.shown(self.matrix_file)}")
        return 0

    def cmd_annotate(self) -> int:
        inv, rows, codes = self.load(), self.annotations(), self.validator_codes()
        for r in inv.get("requirements", []):
            if r["id"] in rows:
                r.update(self.entry_fields(r["id"], rows[r["id"]], codes))
        self.save(inv)
        print(f"annotated {sum(r['id'] in rows for r in inv.get('requirements', []))} of "
              f"{len(inv.get('requirements', []))}")
        return self.cmd_matrix()

    def cmd_check(self) -> int:
        inv = self.load()
        rows, codes = self.annotations(), self.validator_codes()
        reqs = inv.get("requirements", [])
        ids = {r["id"] for r in reqs}
        problems = 0

        def problem(message: str) -> None:
            nonlocal problems
            print(f"[{self.name}] {message}")
            problems += 1

        if self.annotations_file:
            for rid in sorted(ids - set(rows)):
                problem(f"{rid}: no annotation")
            for rid in sorted(set(rows) - ids):
                problem(f"{rid}: annotation for an unknown identifier")
        for rid in sorted(set(codes) - ids):
            problem(f"validator names an unknown identifier {rid}")
        for rid in sorted(set(codes) & {r["id"] for r in reqs if r.get("status") == "retired"}):
            problem(f"validator names the retired identifier {rid}")
        for r in reqs:
            if r["id"] in rows and (r.get("rationale") != rows[r["id"]]["rationale"]
                                    or r.get("tests") != sorted(codes.get(r["id"], []))):
                problem(f"{r['id']}: inventory out of date; run annotate")
        if not self.matrix_file.is_file() or self.matrix_file.read_text(encoding="utf-8") != self.matrix_text(inv):
            problem(f"{self.shown(self.matrix_file)} out of date; run annotate (or matrix)")
        active = [r for r in reqs if r.get("status") != "retired"]
        found = self.extract()
        matched = self.bind(found, active)
        for i, f in enumerate(found):
            r = matched.get(i)
            if r is None:
                problem(f"not registered: {f['file']}:{f['line']} ({f['anchor']}): {f['text'][:100]}")
            elif r["fingerprint"] != f["fingerprint"]:
                problem(f"{r['id']}: same text, fingerprint changed (text now in another clause too, "
                        f"or clause renamed); run register")
            elif r.get("anchor") != f["anchor"]:
                problem(f"{r['id']}: moved from {r.get('anchor')} to {f['anchor']}; run register")
            elif r.get("file") != f["file"]:
                problem(f"{r['id']}: clause {f['anchor']} moved from {r.get('file')} to {f['file']}; run register")
        bound = {m["id"] for m in matched.values()}
        for r in active:
            if r["id"] not in bound:
                problem(f"{r['id']}: sentence no longer in the specification")
        print(f"[{self.name}] {len(found)} requirement sentence(s), {len(active)} active identifier(s), "
              f"{problems} problem(s)")
        return 1 if problems else 0

    def cmd_list(self) -> int:
        inv = self.load()
        by_fp = {r["fingerprint"]: r["id"] for r in inv.get("requirements", []) if r.get("status") != "retired"}
        for f in self.extract():
            print(f"{by_fp.get(f['fingerprint'], '-'):8} {f['clause']:10} {f['file']}:{f['line']:<5} "
                  f"{'/'.join(f['keywords']):14} {f['text'][:90]}")
        return 0

    @staticmethod
    def built_numbers(html_file: Path | None) -> dict[str, str]:
        """Anchor -> clause number as Bikeshed numbers it in the built document."""
        if not html_file:
            return {}
        h = html_file.read_text(encoding="utf-8")
        return {m.group(1): m.group(2).strip().rstrip(".")
                for m in re.finditer(r'<h\d[^>]*id="([^"]+)"[^>]*>\s*<span class="secno">([^<]*)</span>', h)}

    def cmd_register(self, html_file: Path | None = None) -> int:
        inv = self.load()
        numbers = self.built_numbers(html_file)
        reqs = inv.setdefault("requirements", [])
        active = [r for r in reqs if r.get("status") != "retired"]
        retired_text = {fingerprint(r["text"]): r["id"] for r in reqs if r.get("status") == "retired"}
        next_no = max([int(r["id"][len(self.prefix):]) for r in reqs] or [0]) + 1
        found = self.extract()
        matched = self.bind(found, active)
        added = 0
        for i, r in enumerate(found):
            r["clause"] = numbers.get(r["anchor"], r["clause"])
            entry = matched.get(i)
            if entry:
                if entry["fingerprint"] != r["fingerprint"]:
                    entry.setdefault("history", []).append({
                        "change": "fingerprint form changed (same text in another clause, or clause renamed)",
                        "previous_text": entry["text"], "previous_fingerprint": entry["fingerprint"]})
                entry.update({k: r[k] for k in RECORD_KEYS})
                continue
            if fingerprint(r["text"]) in retired_text:
                print(f"note: {r['file']}:{r['line']} has the text of retired {retired_text[fingerprint(r['text'])]}; "
                      f"it gets a new identifier (identifiers are never reused)")
            reqs.append({"id": f"{self.prefix}{next_no:03d}", **r})
            next_no += 1
            added += 1
        self.save(inv)
        print(f"{added} added, {len(reqs)} in the inventory")
        return 0

    def cmd_rebind(self, change: str, html_file: Path | None = None) -> int:
        """Keep the identifier of a sentence whose wording changed: same anchor, similar text."""
        inv = self.load()
        reqs = [r for r in inv.get("requirements", []) if r.get("status") != "retired"]
        found = self.extract()
        matched = self.bind(found, reqs)
        orphans = [r for r in reqs if r["id"] not in {m["id"] for m in matched.values()}]
        for new in [f for i, f in enumerate(found) if i not in matched]:
            cands = [(len(shingles(new["text"], 3) & shingles(o["text"], 3)) / max(1, len(shingles(o["text"], 3))), o)
                     for o in orphans if o["anchor"] == new["anchor"]]
            score, old = max(cands, key=lambda c: c[0], default=(0, None))
            if old is None or score < 0.4:
                continue
            old.setdefault("history", []).append({"change": change, "previous_text": old["text"],
                                                  "previous_fingerprint": old["fingerprint"]})
            old.update({k: new[k] for k in ("file", "line", "anchor", "keywords", "text", "fingerprint")})
            orphans.remove(old)
            print(f"{old['id']}: rebound ({score:.2f})")
        for o in orphans:
            print(f"{o['id']}: no sentence; retire it or rebind by hand")
        self.save(inv)
        return self.cmd_register(html_file)

    def cmd_retire(self, ids: list[str], reason: str) -> int:
        inv = self.load()
        known = {r["id"] for r in inv.get("requirements", [])}
        for rid in sorted(set(ids) - known):
            raise SystemExit(f"{rid}: not in the inventory")
        for r in inv.get("requirements", []):
            if r["id"] in ids:
                r["status"] = "retired"
                r["retired_because"] = reason
                print(f"{r['id']}: retired")
        self.save(inv)
        return 0

    def cmd_match(self, tm_dir: Path, v43: Path) -> int:
        tm = []
        for f in sorted(tm_dir.glob("*.inc.md")):
            for _, anchor, _, _, text in blocks(f.read_text(encoding="utf-8").splitlines()):
                for s in sentences(text):
                    tm.append((f"{f.name.split('.')[0]}#{anchor}", shingles(s)))
        v43_sh = shingles(v43.read_text(encoding="utf-8", errors="replace"))
        by_fp = {r["fingerprint"]: r["id"] for r in self.load().get("requirements", []) if r.get("status") != "retired"}
        print("id\tfingerprint\ttm_score\ttm_location\tv43_score")
        for r in self.extract():
            sh = shingles(r["text"])
            if not sh:
                continue
            best = max(((len(sh & s) / len(sh), loc) for loc, s in tm), default=(0, ""))
            print(f"{by_fp.get(r['fingerprint'], '-')}\t{r['fingerprint']}\t{best[0]:.2f}\t{best[1]}\t"
                  f"{len(sh & v43_sh) / len(sh):.2f}")
        return 0


def load_parts(config: Path) -> dict[str, Part]:
    cfg = yaml.safe_load(config.read_text(encoding="utf-8")) or {}
    root = (config.parent / cfg["root"]).resolve() if cfg.get("root") else ROOT
    return {name: Part(name, part, root) for name, part in (cfg.get("parts") or {}).items()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("part", help="configured part, or 'all' (check only)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    sub.add_parser("list")
    sub.add_parser("matrix")
    sub.add_parser("annotate")
    p = sub.add_parser("register"); p.add_argument("--html", type=Path)
    p = sub.add_parser("rebind"); p.add_argument("change"); p.add_argument("--html", type=Path)
    p = sub.add_parser("retire"); p.add_argument("ids", nargs="+"); p.add_argument("--reason", required=True)
    p = sub.add_parser("match"); p.add_argument("--tm", type=Path, required=True); p.add_argument("--v43", type=Path, required=True)
    args = parser.parse_args(argv)

    parts = load_parts(args.config)
    if args.part == "all":
        if args.command != "check":
            parser.error("'all' works with check only")
        if not parts:
            print("no parts configured")
            return 0
        return max(part.cmd_check() for part in parts.values())
    if args.part not in parts:
        parser.error(f"unknown part {args.part!r}; configured: {', '.join(parts) or 'none'}")
    part = parts[args.part]
    if args.command == "check":
        return part.cmd_check()
    if args.command == "list":
        return part.cmd_list()
    if args.command == "matrix":
        return part.cmd_matrix()
    if args.command == "annotate":
        return part.cmd_annotate()
    if args.command == "register":
        return part.cmd_register(args.html)
    if args.command == "rebind":
        return part.cmd_rebind(args.change, args.html)
    if args.command == "retire":
        return part.cmd_retire(args.ids, args.reason)
    return part.cmd_match(args.tm, args.v43)


if __name__ == "__main__":
    sys.exit(main())
