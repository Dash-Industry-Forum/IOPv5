"""Make a PDF from a built specification page, with page numbers in the contents list.

    python publication/tools/make_pdf.py dist/part01-overview.html

Needs Chrome, Edge or Chromium (set CHROME to choose one). The PDF is made from the built
HTML page itself, so HTML and PDF come from the same Bikeshed source and build; nothing else
is read. Mermaid is the file next to the page (build_all.py copies it), so no network is needed.
The page is printed at least twice: the first PDF gives the page of each heading, the next one
contains the contents list with these numbers.

Links to other parts lead to their permanent addresses (site in publication/parts.yaml), and
links to a published PDF to the address of that version (/IOPv5/part-N/<version>/), because a
PDF is read without the other files of the build. The PDF fails if Chrome had to scale the
pages down because something was wider than the page, and if it does not show the same
version, status and date as the page (check_pdf.py).
"""
from __future__ import annotations

import argparse
import collections
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader

import check_pdf
import template

COVER_TEXT_PT = 9.5                                       # size of the document data on the cover, iop.css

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
    for attempt in (1, 2):                                # Chrome sometimes does not exit; then try once more
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            try:
                subprocess.run(
                    [chrome, "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
                     "--generate-pdf-document-outline", "--virtual-time-budget=20000",
                     f"--print-to-pdf={pdf}", page.as_uri()],
                    check=True, timeout=150, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                break
            except subprocess.TimeoutExpired:
                pdf.unlink(missing_ok=True)
                if attempt == 2:
                    raise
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


def permanent_links(html: str) -> str:
    """Links to the other files of the build, as written by build_all.py, become permanent addresses."""
    data = template.catalogue()
    for doc in data["parts"] + data["companions"]:
        home = template.permanent(data, doc)
        html = html.replace(f'href="{doc["folder"]}.html#', f'href="{home}#').replace(f'href="{doc["folder"]}.html"', f'href="{home}"')
        html = html.replace(f'href="index.html#{template.anchor(doc)}"', f'href="{home}versions/"')
        for item in template.versions(doc):
            html = html.replace(f'href="{item["url"]}"', f'href="{home}{item["version"]}/"')
    return html.replace('href="index.html"', f'href="{data["site"]}"')


def scale(pdf: Path) -> float:
    """How much Chrome scaled the pages: the size of the document data on the cover, relative to iop.css.

    Measured on the label "Latest published version" of the document data; if it is not found, on the most
    frequent text of the cover (a web edition also has the published notice there, in a smaller size).
    """
    sizes: collections.Counter[float] = collections.Counter()
    label: list[float] = []

    def visit(text, cm, tm, font, size):
        shown = round(abs(size * (tm[3] * cm[3] + tm[1] * cm[2])), 1)
        sizes[shown] += len(text.strip())
        if "Latest published version" in text:
            label.append(shown)
    PdfReader(pdf).pages[0].extract_text(visitor_text=visit)
    if label:
        return label[0] / COVER_TEXT_PT
    return sizes.most_common(1)[0][0] / COVER_TEXT_PT if sizes else 1.0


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
        html = source.read_text(encoding="utf-8")
        printed = permanent_links(html)
        numbered.write_text(printed, encoding="utf-8")
        print_page(chrome, numbered, target)
        after = heading_pages(target)
        for _ in range(3):                                # until the page numbers no longer change
            before = after
            text, missing = add_page_numbers(printed, before)
            numbered.write_text(text, encoding="utf-8")
            print_page(chrome, numbered, target)
            after = heading_pages(target)
            moved = [k for k in before if after.get(k) != before[k]]
            if not moved:
                break
    finally:
        numbered.unlink(missing_ok=True)
    diagrams = html.count("class=mermaid") + html.count('class="mermaid')
    if diagrams and re.search(r"%%\{|flowchart (TD|LR|TB|RL)|sequenceDiagram|graph (TD|LR|TB)",
                              "".join(p.extract_text() for p in PdfReader(target).pages)):
        print("ERROR: a Mermaid diagram was not drawn. Check the network connection.", file=sys.stderr)
        return 1
    if missing or moved:
        print(f"ERROR: wrong page numbers. No page found: {missing}; moved: {moved}", file=sys.stderr)
        return 1
    factor = scale(target) if "iop-cover" in html else 1.0
    if factor < 0.97:
        print(f"ERROR: the pages are scaled down to {factor:.0%}, because something is wider than the page "
              "(a table, a long code or link without a break, an image).", file=sys.stderr)
        return 1
    different = check_pdf.compare(html, target)
    if different:
        print("ERROR: the PDF does not show the same document as the page:\n  " + "\n  ".join(different), file=sys.stderr)
        return 1
    if target.parent == source.parent:                    # now the page can offer the PDF
        text, found = re.subn(r'<span\b[^>]*\bid="?iop-pdf"?[^>]*>.*?</span>',
                              f'<span id="iop-pdf"><a href="{target.name}">PDF</a></span>', html, count=1)
        if "iop-nav" in html and not found:
            print("ERROR: no place for the link to the PDF in the page.", file=sys.stderr)
            return 1
        source.write_text(text, encoding="utf-8")
    print(f"{target}: {len(PdfReader(target).pages)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
