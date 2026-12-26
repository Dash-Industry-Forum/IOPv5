"""Make a PDF from a built specification page, with page numbers in the contents list.

    python publication/tools/make_pdf.py dist/part01-overview.html

Needs Playwright's Chromium of the pinned build (PLAYWRIGHT_VERSION below; install it with
`npx playwright@<version> install chromium`), or the browser that CHROME names; an installed Chrome or
Edge is refused. Each print uses a new temporary profile that is deleted afterwards. The PDF is made from the built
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
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pypdf import PdfReader

import check_pdf
import template

COVER_TEXT_PT = 9.5                                       # size of the document data on the cover, iop.css

# The browser (docs/publication/pdf-browser.md): Playwright's own Chromium, the build pinned by PLAYWRIGHT_VERSION.
# Installed Chrome and Edge are never used: on a personal computer they can attach a new profile to the user's
# account. CI installs the same Playwright version, so local and CI PDFs come from the same Chromium build.
PLAYWRIGHT_VERSION = "1.64.1"          # Chromium 156.0.8078.4, Playwright build 1248
PLAYWRIGHT_BUILD = 1248
TIMEOUT = 150                          # seconds for one print
INSTALLED = re.compile(r"(google[\\/]chrome[\\/]application|microsoft[\\/]edge|google chrome\.app|"
                       r"/opt/google/chrome|/usr/bin/google-chrome|msedge)", re.I)
FLAGS = ["--headless=new", "--disable-gpu", "--no-sandbox",        # local build pages only (as Playwright's default)
         "--no-first-run", "--no-default-browser-check", "--disable-sync", "--disable-extensions",
         "--disable-background-networking", "--disable-component-update", "--disable-features=Translate,MediaRouter",
         "--no-pdf-header-footer", "--generate-pdf-document-outline", "--virtual-time-budget=20000"]


def playwright_root() -> Path:
    if os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        return Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"])
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "ms-playwright"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "ms-playwright"
    return Path.home() / ".cache" / "ms-playwright"


def browser() -> str:
    """Playwright's Chromium of the pinned build, or the one CHROME names (never an installed Chrome or Edge)."""
    named = os.environ.get("CHROME")
    if named:
        found = shutil.which(named) or (named if Path(named).is_file() else None)
        if not found:
            sys.exit(f"CHROME={named} was not found.")
        if INSTALLED.search(found):
            sys.exit(f"CHROME={named} is an installed Chrome or Edge, which make_pdf.py does not use. "
                     f"Install Playwright's Chromium: npx playwright@{PLAYWRIGHT_VERSION} install chromium")
        return found
    exe = {"win32": ("chrome-win64/chrome.exe", "chrome-win/chrome.exe"),
           "darwin": ("chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
                      "chrome-mac/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
                      "chrome-mac/Chromium.app/Contents/MacOS/Chromium")}.get(sys.platform, ("chrome-linux64/chrome", "chrome-linux/chrome"))
    folder = playwright_root() / f"chromium-{PLAYWRIGHT_BUILD}"
    for rel in exe:
        if (folder / rel).is_file():
            return str(folder / rel)
    sys.exit(f"Playwright Chromium build {PLAYWRIGHT_BUILD} not found in {playwright_root()}. "
             f"Install it: npx playwright@{PLAYWRIGHT_VERSION} install chromium")


def _kill(proc: subprocess.Popen) -> None:
    """End Chromium with all its child processes (they hold the profile open).

    On Windows a forced end can take a minute or more before the process is gone; wait for it (up to 180 s).
    """
    if proc.poll() is not None:
        return
    for _ in range(18):
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
        else:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        try:
            proc.wait(timeout=10)
            return
        except subprocess.TimeoutExpired:
            continue
    raise RuntimeError(f"Chromium (process {proc.pid}) did not end; end it by hand")


def _remove_profile(profile: Path) -> None:
    """Delete the temporary profile; Windows may release its files late after Chromium ended (up to 180 s)."""
    deadline = time.monotonic() + 180
    while True:
        shutil.rmtree(profile, ignore_errors=True)
        if not profile.exists():
            return
        if time.monotonic() > deadline:
            raise RuntimeError(f"temporary browser profile NOT deleted, delete it by hand: {profile}")
        time.sleep(1)


def print_page(chrome: str, page: Path, pdf: Path) -> None:
    """Print one page with a new temporary profile, which is deleted afterwards, also after an error."""
    pdf.unlink(missing_ok=True)
    for attempt in (1, 2):                                # Chromium sometimes does not exit; then try once more
        profile = Path(tempfile.mkdtemp(prefix="make-pdf-"))
        proc = None
        try:
            proc = subprocess.Popen([chrome, *FLAGS, f"--user-data-dir={profile}", f"--print-to-pdf={pdf}", page.as_uri()],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    start_new_session=sys.platform != "win32")
            try:
                proc.wait(timeout=TIMEOUT)
                break
            except subprocess.TimeoutExpired:
                pdf.unlink(missing_ok=True)
                if attempt == 2:
                    raise
        finally:
            try:
                if proc is not None:
                    _kill(proc)
            finally:
                _remove_profile(profile)                  # also when the process could not be ended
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
    print(f"browser: {chrome}")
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
