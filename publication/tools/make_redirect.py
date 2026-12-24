"""Make a forwarding page for a document that IOP v5 supersedes. Prepared; nothing is deployed here.

    python publication/tools/make_redirect.py publication/redirects/timing-model.yaml OUT [--check DIST]

Writes OUT/index.html. A browser that opens the old address with a #clause goes to the IOP v5
clause listed for it; without a #clause, or with one that is not listed, to the default. The
page also shows the notice and a link, for readers without JavaScript. The targets are the
permanent addresses of the parts (site in publication/parts.yaml), which keep the #clause when
they forward to the current version.

--check DIST: every target clause must exist in the built parts in DIST (build_all.py output).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

import yaml

import template


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def part(number: int) -> dict:
    return next(d for d in template.catalogue()["parts"] if d["number"] == number)


def targets(spec: dict) -> dict[str, tuple[int, str]]:
    """Old anchor -> (part number, IOP v5 anchor); "" is the default."""
    default = (spec["default"]["part"], spec["default"]["anchor"])
    found = {"": default}
    for old, new in spec["anchors"].items():
        found[old] = default if new == "default" else (new["part"], new["anchor"])
    return found


def url(number: int, anchor: str) -> str:
    return f"{template.permanent(template.catalogue(), part(number))}#{anchor}"


def page(spec: dict) -> str:
    mapping = {old: url(*target) for old, target in targets(spec).items()}
    default = mapping[""]
    parts = sorted({n for n, _ in targets(spec).values()})
    names = ", ".join(html.escape(template.label(part(n))) for n in parts)
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<link rel="canonical" href="{html.escape(default)}">
<title>{html.escape(spec['title'])}</title>
<script>
const map = {json.dumps(mapping, indent=0, sort_keys=True)};
location.replace(map[decodeURIComponent(location.hash.slice(1))] || map[""]);
</script>
<p>This document is superseded by DASH-IF IOP v5: {names}.
Continue to <a href="{html.escape(default)}">{html.escape(default)}</a>.</p>
"""


def ids(path: Path) -> set[str]:
    return {a or b for a, b in re.findall(r'\sid=(?:"([^"]+)"|([^\s">]+))', path.read_text(encoding="utf-8"))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--check", type=Path, metavar="DIST")
    args = ap.parse_args()
    spec = load(args.spec)
    if args.check:
        missing = []
        for old, (number, anchor) in sorted(targets(spec).items()):
            built = args.check / f"{part(number)['folder']}.html"
            if not built.is_file() or anchor not in ids(built):
                missing.append(f"{old or '(default)'} -> Part {number} #{anchor}")
        if missing:
            print("Targets that the built parts do not have:\n" + "\n".join(f"  {m}" for m in missing), file=sys.stderr)
            return 1
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "index.html").write_text(page(spec), encoding="utf-8")
    print(f"{args.out / 'index.html'}: {len(spec['anchors'])} anchors forwarded; nothing deployed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
