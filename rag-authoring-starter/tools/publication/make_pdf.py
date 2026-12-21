"""Make a PDF from a built specification page, with page numbers in the contents list.

    python tools/publication/make_pdf.py ../dist/part01-overview.html

Needs Chrome, Edge or Chromium (set CHROME to choose one) and network access for the
Mermaid diagrams. The page is printed twice: the first PDF gives the page of each
heading, the second one contains the finished contents list.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader

CANDIDATES = [
    os.environ.get("CHROME"),
    "google-chrome", "chromium", "chromium-browser", "chrome", "msedge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def browser() -> str:
    for name in filter(None, CANDIDATES):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("No Chrome, Edge or Chromium found. Set CHROME to its path.")


def print_page(chrome: str, page: Path, pdf: Path) -> None:
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run(
            [chrome, "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
             "--generate-pdf-document-outline", "--virtual-time-budget=20000",
             f"--print-to-pdf={pdf}", page.as_uri()],
            check=True, timeout=120, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not pdf.is_file():
        sys.exit(f"{chrome} did not write {pdf}")


def heading_pages(pdf: Path) -> dict[str, int]:
    reader = PdfReader(pdf)
    return {name.lstrip("/"): reader.get_destination_page_number(dest) + 1
            for name, dest in reader.named_destinations.items()}


def add_page_numbers(html: str, pages: dict[str, int]) -> tuple[str, list[str]]:
    missing: list[str] = []

    def entry(m: re.Match[str]) -> str:
        page = pages.get(m[1])
        if page is None:
            missing.append(m[1])
            return m[0]
        return f'{m[0][:-4]}<span class="pg">{page}</span></a>'

    start = html.index('data-fill-with="table-of-contents"')
    end = html.index("</nav>", start)
    toc = re.sub(r'<a href="#([^"]+)">.*?</a>', entry, html[start:end], flags=re.S)
    return html[:start] + toc + html[end:], missing


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", type=Path)
    ap.add_argument("--out", type=Path, help="default: next to the HTML file")
    args = ap.parse_args()
    source = args.html.resolve()
    target = (args.out or source.with_suffix(".pdf")).resolve()
    chrome = browser()
    # Next to the source, so that relative image paths work.
    numbered = source.with_name(f"_{source.stem}.print.html")
    try:
        print_page(chrome, source, target)
        before = heading_pages(target)
        text, missing = add_page_numbers(source.read_text(encoding="utf-8"), before)
        numbered.write_text(text, encoding="utf-8")
        print_page(chrome, numbered, target)
    finally:
        numbered.unlink(missing_ok=True)
    after = heading_pages(target)
    moved = [k for k in before if after.get(k) != before[k]]
    if missing or moved:
        print(f"ERROR: wrong page numbers. No page found: {missing}; moved: {moved}", file=sys.stderr)
        return 1
    print(f"{target}: {len(PdfReader(target).pages)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
