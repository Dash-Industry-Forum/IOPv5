"""Check that a PDF shows the same document as the HTML page it was made from.

    python publication/tools/check_pdf.py dist/part07-video.html dist/part07-video.pdf
    python publication/tools/check_pdf.py dist            (every page of a build that has a PDF next to it)

The HTML and the PDF come from the same Bikeshed build: make_pdf.py prints the built page with
Chrome. This check makes sure nothing went astray between them. It reads the identity that
template.py writes into the page (meta iop-identity, iop-version, iop-status, iop-date, iop-kind)
and fails unless the PDF has

- the same title (PDF document information = HTML <title>);
- on the cover: the identity line, the status, the version and the date of the document;
- in the running header of the second page: the identity line and the status;
- the mark "not a DASH-IF publication" on the cover and in the foot of the pages if, and only
  if, the page is not a release.

make_pdf.py runs it after every PDF it makes.
"""
from __future__ import annotations

import html as html_lib
import re
import sys
from pathlib import Path

from pypdf import PdfReader

import template


def facts(page: str) -> dict[str, str]:
    found = {}
    for tag in re.findall(r"<meta\b[^>]*>", page):                 # Bikeshed writes content before name
        name, content = re.search(r'name="iop-([\w-]+)"', tag), re.search(r'content="([^"]*)"', tag)
        if name and content:
            found[name[1]] = html_lib.unescape(content[1])
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    found["title"] = html_lib.unescape(re.sub(r"\s+", " ", title[1]).strip()) if title else ""
    return found


def squeeze(text: str) -> str:
    """Text without white space, in lower case: PDF text extraction breaks lines and words freely."""
    return re.sub(r"\s+", "", text).lower()


def compare(page: str, pdf: Path) -> list[str]:
    want = facts(page)
    if "identity" not in want:
        return []                                         # not a page of the publication template
    reader = PdfReader(pdf)
    cover = squeeze(reader.pages[0].extract_text())
    second = squeeze(reader.pages[1].extract_text()) if len(reader.pages) > 1 else ""
    problems = []
    title = (reader.metadata.title if reader.metadata else "") or ""
    if re.sub(r"\s+", " ", title).strip() != want["title"]:
        problems.append(f"PDF title {title!r}, HTML title {want['title']!r}")
    for name in ("identity", "status", "version"):
        if squeeze(want[name]) not in cover:
            problems.append(f"the cover of the PDF does not show the {name} {want[name]!r}")
    if want.get("date") and squeeze(template.long_date(want["date"])) not in cover:
        problems.append(f"the cover of the PDF does not show the date {template.long_date(want['date'])!r}")
    if squeeze(f"{want['identity']} {want['status']}") not in second:
        problems.append("the running header of page 2 does not show the identity line and the status")
    banner = template.BANNER.get(want.get("kind", ""), "")
    marked = squeeze("not a DASH-IF publication")
    if banner:
        if marked not in cover:
            problems.append("the cover of the PDF does not say that it is not a DASH-IF publication")
        if squeeze(banner.split(";")[0]) not in second:
            problems.append("the foot of page 2 does not say that it is not a DASH-IF publication")
    elif marked in cover or marked in second:
        problems.append("a release says that it is not a DASH-IF publication")
    return problems


def main() -> int:
    args = [Path(a) for a in sys.argv[1:]]
    if len(args) == 1 and args[0].is_dir():
        pairs = [(h, h.with_suffix(".pdf")) for h in sorted(args[0].glob("*.html")) if h.with_suffix(".pdf").is_file()]
    elif len(args) == 2:
        pairs = [(args[0], args[1])]
    else:
        print(__doc__, file=sys.stderr)
        return 2
    bad = 0
    for page, pdf in pairs:
        problems = compare(page.read_text(encoding="utf-8"), pdf)
        bad += bool(problems)
        print(f"{'OK  ' if not problems else 'FAIL'} {pdf.name}" + "".join(f"\n     {p}" for p in problems))
    print(f"{len(pairs)} PDF(s) checked, {bad} with differences")
    return 1 if bad or not pairs else 0


if __name__ == "__main__":
    sys.exit(main())
