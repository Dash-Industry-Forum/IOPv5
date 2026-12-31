"""Stable clause links: a new version keeps every anchor of the latest published one.

    python publication/tools/check_anchors.py BUILD                      check a build against the baselines
    python publication/tools/check_anchors.py BUILD --update FOLDER ...  write the baseline of FOLDER from BUILD
    python publication/tools/check_anchors.py --compare OLD.html NEW.html

A link such as https://dashif.org/IOPv5/part-7/#hdr-signalling must keep working in every later
version of the part. The anchors that count are those a reader links to: the ids of headings,
definitions (dfn), figures and tables. Anchors that Bikeshed numbers by itself (ref-for-...,
issue-..., example-...) are not part of the promise.

Baselines: publication/anchors/<folder>.txt holds the anchors of the latest published version of
a part, one per line; only parts with a published version have one. Until a part is released
as HTML, the baseline is its web edition of the published version, which carries the clause
structure of the PDF. A release writes the new baseline (release-checklist.md).

An anchor of the baseline that the candidate lacks is removed. Each removed anchor needs one of

- the old id kept in the source (for example an empty <span id="old-id"></span> in the clause), or
- an entry old-id: new-id for the part in publication/anchors/moved.yaml. The template writes
  these into the page, and the page then sends a link with the old #id to the new clause.

The check fails if an anchor is removed without either, or if a moved anchor points to an id that
does not exist. New anchors are always allowed.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

import template

BASELINES = template.PUBLICATION / "anchors"
MOVED = BASELINES / "moved.yaml"
GENERATED = re.compile(r"(ref-for-|issue-|example-|termref-|biblio-|index-term-|infopanel-|dfn-panel-)")
TAGS = re.compile(r"<(h[1-6]|dfn|figure|table)\b[^>]*?\sid=\"?([^\s\">]+)", re.I)


def anchors(page: str) -> set[str]:
    """The anchors readers link to: ids of headings, definitions, figures and tables."""
    return {i for _, i in TAGS.findall(page) if not GENERATED.match(i)}


def all_ids(page: str) -> set[str]:
    return {a or b for a, b in re.findall(r'\sid=(?:"([^"]+)"|([^\s">]+))', page)}


def moved(folder: str) -> dict[str, str]:
    data = yaml.safe_load(MOVED.read_text(encoding="utf-8")) if MOVED.is_file() else None
    return dict((data or {}).get(folder) or {})


def removed(old: set[str], new_page: str, renames: dict[str, str]) -> tuple[list[str], list[str]]:
    """Anchors of old that new_page lacks without a rename, and renames that lead nowhere."""
    present = all_ids(new_page)
    lost = sorted(a for a in old - present if a not in renames)
    broken = sorted(f"{a} -> {b}" for a, b in renames.items() if a in old and a not in present and b not in present)
    return lost, broken


def read_baseline(path: Path) -> set[str]:
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")}


def write_baseline(folder: str, page: str) -> Path:
    doc = template.document(folder)
    found = sorted(anchors(page))
    ident = re.search(r'content="([^"]*)" name="iop-identity"|name="iop-identity" content="([^"]*)"', page)
    path = BASELINES / f"{folder}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    head = (f"# Anchors of {(ident[1] or ident[2]) if ident else folder}, the reference for stable clause links of\n"
            f"# {template.label(doc)}. Made by publication/tools/check_anchors.py --update; do not edit by hand.\n")
    path.write_text(head + "".join(f"{a}\n" for a in found), encoding="utf-8", newline="\n")
    return path


def report(name: str, lost: list[str], broken: list[str]) -> bool:
    for a in lost:
        print(f"{name}: anchor #{a} removed; keep the id or add it to publication/anchors/moved.yaml")
    for b in broken:
        print(f"{name}: moved anchor {b} leads to no anchor")
    return not lost and not broken


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build", nargs="?", type=Path, help="folder of a template build")
    ap.add_argument("--update", nargs="+", metavar="FOLDER", help="write the baselines of these documents from BUILD")
    ap.add_argument("--compare", nargs=2, type=Path, metavar=("OLD", "NEW"), help="compare two pages")
    args = ap.parse_args()
    if args.compare:
        old, new = (p.read_text(encoding="utf-8") for p in args.compare)
        folder = next((d["folder"] for d in template.catalogue()["parts"] + template.catalogue()["companions"]
                       if args.compare[1].stem == d["folder"]), "")
        lost, broken = removed(anchors(old), new, moved(folder))
        ok = report(args.compare[1].name, lost, broken)
        print(f"{len(anchors(old))} anchors compared; {len(lost)} removed, {len(broken)} moved to nowhere")
        return 0 if ok else 1
    if not args.build:
        ap.error("BUILD or --compare is needed")
    if args.update:
        for folder in args.update:
            print(f"wrote {write_baseline(folder, (args.build / f'{folder}.html').read_text(encoding='utf-8'))}")
        return 0
    ok, counted, checked = True, 0, 0
    for baseline in sorted(BASELINES.glob("*.txt")):
        page = args.build / f"{baseline.stem}.html"
        if not page.is_file():
            continue                                      # not in this build
        old = read_baseline(baseline)
        lost, broken = removed(old, page.read_text(encoding="utf-8"), moved(baseline.stem))
        ok &= report(baseline.stem, lost, broken)
        counted += len(old)
        checked += 1
    print(f"{checked} document(s), {counted} anchors of the latest published versions checked: "
          + ("all kept" if ok else "anchors removed"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
