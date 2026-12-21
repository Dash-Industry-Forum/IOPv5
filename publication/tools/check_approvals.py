"""Check that every document of the site was approved with exactly its present content.

    python publication/tools/check_approvals.py          fails if an approval is missing or out of date
    python publication/tools/check_approvals.py --list   shows the present ids, for publication/approvals.yaml
"""
from __future__ import annotations

import sys

import yaml

import template

FILE = template.PUBLICATION / "approvals.yaml"


def items() -> dict[str, str]:
    """Path and Git id of everything a reader of the site sees as DASH-IF content."""
    data = template.catalogue()
    paths = [f"specs/{d['folder']}" for d in data["parts"] + data["companions"]]
    return {p: template.git("rev-parse", f"HEAD:{p}") for p in [*paths, "specs/_boilerplate", "publication/parts.yaml"]}


def problems(present: dict[str, str], approvals: list[dict]) -> list[str]:
    found, given = [], {}
    for a in approvals:
        missing = [k for k in ("item", "id", "by", "date", "reference") if not a.get(k)]
        if missing:
            found.append(f"{a.get('item', '?')}: entry without {', '.join(missing)}")
        elif a["item"] in given:
            found.append(f"{a['item']}: more than one entry")
        else:
            given[a["item"]] = str(a["id"])
    for item, tree in present.items():
        if not tree:
            found.append(f"{item}: no Git id; is it committed?")
        elif item not in given:
            found.append(f"{item}: not approved")
        elif given[item] != tree:
            found.append(f"{item}: changed since its approval (approved {given[item][:12]}, now {tree[:12]})")
    return found


def main() -> int:
    present = items()
    if "--list" in sys.argv[1:]:
        print("\n".join(f"{tree}  {item}" for item, tree in present.items()))
        return 0
    if template.git("status", "--porcelain", "--", "specs", "publication"):
        print("Uncommitted changes in specs/ or publication/.")
        return 1
    found = problems(present, (yaml.safe_load(FILE.read_text(encoding="utf-8")) or {}).get("approvals") or [])
    print("\n".join(found) or f"OK: {len(present)} items approved with their present content")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
