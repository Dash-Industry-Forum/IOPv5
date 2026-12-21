#!/usr/bin/env python3
"""
Basic publication checks over authored Markdown/Bikeshed sources in specs/.

Current checks (stdlib only, no network by default):
- Relative link targets exist on disk.
- Figure/image references resolve, in Markdown and HTML, with exact case
  (Windows ignores case, the Linux build and the web server do not).
- Duplicate top-level headings within a file.
- Reports counts of normative modal verbs (shall/should/may/must) per file,
  which DASH-IF authoring guidelines care about.

Usage:
    python tools/publication/check_links.py
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "specs"

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
NOT_RENDERED = re.compile(r"<!--.*?-->|```.*?```|`[^`\n]*`", re.S)
HTML_IMAGE = re.compile(r"""<img\b[^>]*?\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^"'\s>]+))""", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
MODALS = ("shall", "should", "may", "must", "shall not", "should not")


def is_external(target: str) -> bool:
    return target.startswith(("http://", "https://", "mailto:", "#"))


def exists_exact(base: Path, target: str) -> bool:
    current = base
    for name in Path(unquote(target)).parts:
        if name == "..":
            current = current.parent
        elif name not in {p.name for p in current.iterdir()} if current.is_dir() else True:
            return False
        else:
            current = current / name
    return True


def check_file(path: Path) -> list[str]:
    issues: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    rel = path.relative_to(ROOT)

    headings: Counter[str] = Counter()
    for line in text.splitlines():
        m = HEADING.match(line.strip())
        if m:
            headings[m.group(2).strip().lower()] += 1
    for title, count in headings.items():
        if count > 1:
            issues.append(f"{rel}: duplicate heading '{title}' ({count}x)")

    for match in LINK.finditer(text):
        target = match.group(1).split(" ")[0].split("#")[0]
        if not target or is_external(target):
            continue
        if not exists_exact(path.parent, target):
            issues.append(f"{rel}: broken link target -> {target}")
    for match in HTML_IMAGE.finditer(NOT_RENDERED.sub("", text)):
        target = next(g for g in match.groups() if g is not None)
        if not is_external(target) and not target.startswith("data:") and not exists_exact(path.parent, target):
            issues.append(f"{rel}: missing image -> {target}")

    modal_counts = Counter()
    lowered = text.lower()
    for modal in MODALS:
        modal_counts[modal] = len(re.findall(rf"\b{re.escape(modal)}\b", lowered))
    total_modals = sum(modal_counts.values())
    if total_modals:
        summary = ", ".join(f"{k}={v}" for k, v in modal_counts.items() if v)
        print(f"[modals] {rel}: {summary}")

    return issues


def main() -> None:
    if not SPECS.exists():
        print("No specs/ directory found.")
        return

    md_files = sorted(SPECS.rglob("*.md")) + sorted(SPECS.rglob("*.bs"))
    if not md_files:
        print("No authored specs (*.md / *.bs) found under specs/ yet.")
        return

    all_issues: list[str] = []
    for path in md_files:
        all_issues.extend(check_file(path))

    print()
    if all_issues:
        print(f"Found {len(all_issues)} issue(s):")
        for issue in all_issues:
            print(f"  - {issue}")
        raise SystemExit(1)
    print(f"OK: checked {len(md_files)} file(s), no issues found.")


if __name__ == "__main__":
    main()
