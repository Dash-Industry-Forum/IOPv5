#!/usr/bin/env python3
"""Part 2: account for every requirement sentence of the baseline (commit 3cbcab9).

Part 2 is the one part reconciled from a baseline before the reconciliation. This tool
uses the generic inventory (`requirements_inventory.py`, part `part02` in
`inventory-parts.yaml`) and adds what only Part 2 needs:

    baseline [REV]   write docs/reconciliation/part02/baseline-reconciliation.md
    tm-coverage --tm DIR
                     Timing Model statements with SHALL/SHOULD/MAY that have no similar
                     sentence in Parts 2 and 4 (a research aid; prints only)

The baseline needs the git history (in CI: checkout with fetch-depth 0).
"""
from __future__ import annotations

import copy
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_inventory import CONFIG, ROOT, SKIP_PARA, blocks, load_parts, plain, sentences, shingles  # noqa: E402

BASELINE = "3cbcab9"  # Part 2 before the reconciliation (merge of PR #123)
BASELINE_REPORT = ROOT / "docs/reconciliation/part02/baseline-reconciliation.md"
PROPOSAL = re.compile(r"PC-P2-0\d")
DIRECTION = re.compile(r"Editor directions? ([A-H])")
# Editor directions of 2026-12-24 that resolved each proposal (docs/editor-candidate/part02-resolution-log.md)
RESOLVED_BY = {"PC-P2-01": "D", "PC-P2-02": "E", "PC-P2-03": "C", "PC-P2-04": "C", "PC-P2-05": "C",
               "PC-P2-06": "C", "PC-P2-07": "B", "PC-P2-08": "A"}
GENERATOR = "python tools/reconciliation/part02_baseline.py baseline"


def part():
    return load_parts(CONFIG)["part02"]


def loose(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def baseline_map(rev: str = BASELINE) -> tuple[list[dict], dict[str, str], list[str]]:
    """Requirement sentences of Part 2 at rev, and for each fingerprint the identifier it has now.

    A sentence is found by its fingerprint, by a fingerprint recorded in a history, or (for
    fingerprints taken with an earlier version of plain()) by its earlier text."""
    p = part()
    spec = p.specs[0]
    source = subprocess.run(["git", "show", f"{rev}:{spec.relative_to(ROOT).as_posix()}"], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout
    then_part = copy.copy(p)
    with tempfile.TemporaryDirectory() as tmp:
        then_part.specs = [Path(tmp) / "baseline.md"]
        then_part.specs[0].write_text(source, encoding="utf-8")
        sentences_then = then_part.extract()
    by_fp, by_text = {}, {}
    for r in p.load().get("requirements", []):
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
    """What retired a record: an editor direction, a proposal accepted by an editor direction, or an
    editorial correction."""
    reason = r.get("retired_because") or ""
    if reason.startswith("Editorial"):
        return "editorial correction"
    if m := DIRECTION.match(reason):
        return f"editor direction {m.group(1)}"
    pcs = sorted(set(PROPOSAL.findall(reason))) or sorted(
        {"PC-P2-" + n for n in re.findall(r"\bD-P2-(0\d)\b", reason + " " + (r.get("rationale") or ""))})
    if not pcs:
        raise SystemExit(f"{r['id']}: retirement reason names no proposal or editor direction and is not editorial")
    return "proposal " + ", ".join(pcs) + " (accepted, editor direction " + ", ".join(
        sorted({RESOLVED_BY[p] for p in pcs})) + ")"


def baseline_text(rev: str = BASELINE) -> str:
    then, mapping, fallback = baseline_map(rev)
    p = part()
    reqs = p.load().get("requirements", [])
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
    proposal_of = lambda r: sorted(set(PROPOSAL.findall(r.get("rationale") or "")) | {
        "direction " + d for d in DIRECTION.findall(r.get("rationale") or "")})
    contingent_new = [r for r in new if active(r) and proposal_of(r)]
    if len(contingent_new) != sum(map(active, new)):
        raise SystemExit("an active new record names no proposal or editor direction: "
                         + ", ".join(r["id"] for r in new if active(r) and not proposal_of(r)))
    by_cause: dict[str, list[str]] = {}
    for r in gone:
        by_cause.setdefault(cause(r), []).append(r["id"])
    kw = sum(len(b["keywords"]) for b in then)
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    n_active = sum(map(active, reqs))
    out = ["# Part 2: from the baseline sentences to the active requirements", "",
           f"Generated by `{GENERATOR}`; do not edit by hand.",
           f"Baseline: `{p.specs[0].relative_to(ROOT).as_posix()}` at commit {rev}. Every requirement sentence of the",
           "baseline, as the inventory's sentence splitter counts them, has exactly one identifier. An identifier",
           "is never reused or renumbered.", "",
           "**Status.** The proposals PC-P2-01 to PC-P2-08 were resolved by the IOPv5 editor directions A to H",
           "of 2026-12-24 (docs/editor-candidate/part02-resolution-log.md). Every retirement and every new record",
           "below comes from an accepted proposal, from an editor direction, or from an editorial correction.", "",
           "| | Count |", "|---|---|",
           f"| Requirement sentences at the baseline ({kw} marked keywords) | {len(then)} |",
           f"| still active, same text | {len(kept) - len(reworded)} |",
           f"| still active, reworded (identifier kept, old text in `history`) | {len(reworded)} |",
           f"| retired | {len(gone)} |"]
    out += [f"| — by {k} | {len(v)} |" for k, v in sorted(by_cause.items())]
    out += [f"| New records since the baseline | {len(new)} |",
            f"| — active, each from a proposal or an editor direction | {len(contingent_new)} |",
            f"| — retired again | {len(new) - sum(map(active, new))} |",
            f"| **Active requirements** ({len(kept)} + {len(contingent_new)}) | **{n_active}** |",
            f"| Retired identifiers now | {len(reqs) - n_active} |", "",
            "The maturity report (`docs/reconciliation/maturity-parts-2-3-11-12-13.md`) counted 139 sentences in",
            f"the same text, with the same {kw} keywords. Its sentence splitter is not in the repository, so the",
            "difference of three is in how keywords are grouped into sentences, not in a missing requirement.",
            "Both counts depend on their splitter.", "",
            "The retirement reason applies to a whole clause. The editors' proposal for each sentence (`disposition`)",
            "is more specific. Of the retired sentences: " + ", ".join(
                f"{n} {d}" for d, n in sorted(Counter(r.get("disposition") for r in gone).items())) + ".", ""]
    if fallback:
        out += ["Found through an earlier text recorded in `history` (fingerprint taken before a change of the",
                "extractor): " + ", ".join(sorted(fallback)) + ".", ""]
    out += ["## Consolidations: what replaced retired sentences", "",
            "| Proposal or editor direction | Retired | New |", "|---|---|---|"]
    for pc in sorted({m for r in gone + new for m in PROPOSAL.findall((r.get("retired_because") or "") + (r.get("rationale") or ""))}):
        g = [r["id"] for r in gone if PROPOSAL.findall(r.get("retired_because") or "")[:1] == [pc]]
        n = [r["id"] for r in new if active(r) and pc in (r.get("rationale") or "")]
        if g or n:
            out.append(f"| {pc} | {', '.join(g) or '—'} | {', '.join(n) or '—'} |")
    for d in "ABCDEFGH":
        g = [r["id"] for r in gone + new if not active(r) and (DIRECTION.match(r.get("retired_because") or "") or [None, None])[1] == d]
        n = [r["id"] for r in new if active(r) and d in DIRECTION.findall(r.get("rationale") or "")
             and not PROPOSAL.findall(r.get("rationale") or "")]
        if g or n:
            out.append(f"| Editor direction {d} | {', '.join(g) or '—'} | {', '.join(n) or '—'} |")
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
    print(f"wrote {BASELINE_REPORT.relative_to(ROOT).as_posix()}")
    return 0


def tm_coverage(tm_dir: Path, threshold: float = 0.5) -> int:
    """Timing Model sentences with SHALL/SHOULD/MAY that have no similar sentence in Parts 2 or 4."""
    ours = []
    for f in [*part().specs, *sorted((ROOT / "specs/part04-live-low-latency").glob("*.inc.md"))]:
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
    args = sys.argv[1:] or ["baseline"]
    if args[0] == "baseline":
        return baseline(args[1] if len(args) > 1 else BASELINE)
    if args[0] == "tm-coverage" and "--tm" in args:
        return tm_coverage(Path(args[args.index("--tm") + 1]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
