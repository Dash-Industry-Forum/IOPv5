"""Decide which documents may be released: those approved with exactly their present content.

    python publication/tools/check_approvals.py                   shows what a release would contain
    python publication/tools/check_approvals.py --released FILE   writes the released folders to FILE, for the release
    python publication/tools/check_approvals.py --list            shows the present ids, for publication/approvals.yaml

Each document is released on its own. A document without an approval is left out:
a published part then keeps only its PDF pages, a draft is not shown. The release stops
if the shared text (_boilerplate, parts.yaml) is not approved with its present content,
or if an approval no longer matches the content it was given for.

With no document approved, the release is PDF-only (editor decision D3, 2026-12-25): the site
holds the home page and the version pages with the published PDFs (their checksums are part of
the approved parts.yaml), and the version archive of each part records that it has no HTML
edition. The approval of parts.yaml is what releases them.
"""
from __future__ import annotations

import sys

import yaml

import template

FILE = template.PUBLICATION / "approvals.yaml"
SHARED = ("specs/_boilerplate", "publication/parts.yaml")


def documents() -> list[str]:
    data = template.catalogue()
    return [f"specs/{d['folder']}" for d in data["parts"] + data["companions"]]


def items() -> dict[str, str]:
    """Path and Git id of everything a reader of the site sees as DASH-IF content."""
    return {p: template.git("rev-parse", f"HEAD:{p}") for p in [*documents(), *SHARED]}


def decide(present: dict[str, str], approvals: list[dict]) -> tuple[list[str], list[str]]:
    """The documents to release, and the problems that stop the release."""
    found, given = [], {}
    for a in approvals:
        missing = [k for k in ("item", "id", "by", "date", "reference") if not a.get(k)]
        if missing:
            found.append(f"{a.get('item', '?')}: entry without {', '.join(missing)}")
        elif a["item"] not in present:
            found.append(f"{a['item']}: not a document of the site")
        elif a["item"] in given:
            found.append(f"{a['item']}: more than one entry")
        else:
            given[a["item"]] = str(a["id"])
    released = []
    for item, tree in present.items():
        if not tree:
            found.append(f"{item}: no Git id; is it committed?")
        elif item not in given:
            if item in SHARED:
                found.append(f"{item}: not approved; every release needs it")
        elif given[item] != tree:
            found.append(f"{item}: changed since its approval (approved {given[item][:12]}, now {tree[:12]})")
        elif item not in SHARED:
            released.append(item)
    return released, found


def problems(present: dict[str, str], approvals: list[dict]) -> list[str]:
    return decide(present, approvals)[1]


def main() -> int:
    args = sys.argv[1:]
    present = items()
    if "--list" in args:
        print("\n".join(f"{tree}  {item}" for item, tree in present.items()))
        return 0
    if template.git("status", "--porcelain", "--", "specs", "publication"):
        print("Uncommitted changes in specs/ or publication/.")
        return 1
    released, found = decide(present, (yaml.safe_load(FILE.read_text(encoding="utf-8")) or {}).get("approvals") or [])
    if found:
        print("The release stops:\n" + "\n".join(f"  {p}" for p in found))
        return 1
    if released:
        print("Released with their present content:\n" + "\n".join(f"  {r}" for r in released))
    else:
        print("PDF-only release: no web edition is approved. Each published part keeps its PDF pages, and its "
              "version archive says that it has no HTML edition.")
    print("Left out:\n" + "\n".join(f"  {d}" for d in documents() if d not in released))
    if "--released" in args:
        out = args[args.index("--released") + 1]
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(r.removeprefix("specs/") + "\n" for r in released))
    return 0


if __name__ == "__main__":
    sys.exit(main())
