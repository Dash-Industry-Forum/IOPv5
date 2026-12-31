"""Publication template: cover page, series navigation and landing page.

Everything is generated from publication/parts.yaml and the metadata of each .bs
file. The specification sources are not changed: build_all.py stages the files made
here next to the .bs file and removes them after the build.
"""
from __future__ import annotations

import datetime
import html
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PUBLICATION = ROOT / "publication"
TEMPLATE = PUBLICATION / "template"
LOGO = "dashif-logo.jpg"
# Mermaid is stored in the repository (publication/template/vendor/, MIT licence), so that pages and
# PDFs draw their diagrams without a network. The file is copied next to every page that has a diagram.
MERMAID = "mermaid-10.9.3.min.js"
VENDOR = TEMPLATE / "vendor"
BOILERPLATE = ROOT / "specs" / "_boilerplate"
OLD_ADDRESS = "https://dashif.org/Guidelines/iop-v5/"     # written in the sources for links between the parts
WEB_EDITIONS = ("Unconfirmed Web Edition", "Published")   # statuses of a web edition of a published version
DRAFT_REVISION = re.compile(r"0\.(\d+)")                    # Revision of a part that was never published
SEMVER = re.compile(r"5\.\d+\.\d+(?:-draft\.\d+)?")         # version of a part: 5.x.y, or 5.x.y-draft.N
# Folder of a supplementary HTML representation of a published version (editor decision D4, Campaign 12;
# docs/publication/supplementary-html-design.md): part-1/5.0.0-html.1/. It is outside SEMVER, so it is
# never taken for a version folder. Opt-in: only a catalogue entry "html" and assemble_site.py
# --supplements make one; without both, every output is the same as without the mechanism.
SUPPLEMENT = re.compile(r"(5\.\d+\.\d+)-html\.([1-9]\d*)")
FONT = 'Arial, Helvetica, "Liberation Sans", sans-serif'    # the one font stack of HTML, PDF, home and archive pages

# A page of a published version names no later version, so that it never has to change. It finds
# the latest one in ../latest.js (assemble_site.py), and says so if it is superseded.
SUPERSEDED = """<script src="../latest.js"></script>
<script>
addEventListener('DOMContentLoaded', () => {
  const here = document.querySelector('meta[name="iop-version"]')?.content ?? document.documentElement.dataset.version;
  const box = document.getElementById('iop-latest');
  if (box && window.IOP_LATEST && here !== window.IOP_LATEST) {
    box.innerHTML = `<strong>Superseded.</strong> The latest published version is <a href="../${window.IOP_LATEST}/">V${window.IOP_LATEST}</a>.`;
    box.hidden = false;
  }
});
</script>
"""

# Shown on every page of a build that is not a DASH-IF publication: on screen at the top of the
# page and in the cover, in print in the cover and the foot of every page. Absent from a release.
BANNER = {
    "candidate": "Development candidate — not a DASH-IF publication",
    "web-edition": "Unconfirmed web edition — not a DASH-IF publication; the published PDF is the specification",
}

# Reader-facing statuses: CSS class and the sentence shown on the cover.
STATUS = {
    "Working Draft": ("draft", "This draft is under development in the DASH-IF Working Group. It can change at "
                               "any time and is not an approved DASH-IF specification."),
    "Unconfirmed Web Edition": ("review", "This is a web edition of the published version. Its editor has not yet "
                                          "confirmed that it matches the PDF. Until then, the PDF is the DASH-IF "
                                          "specification."),
    "WG Review": ("draft", "This draft is complete for this version and is being reviewed by the DASH-IF Working "
                           "Group. It is not an approved DASH-IF specification."),
    "Community Review": ("review", "This document is technically stable and open for public comment. It will be "
                                   "replaced by a published version after the review period."),
    "Published": ("published", "This document is approved and published by DASH-IF."),
    "Superseded": ("draft", "A newer version replaces this document. It is kept for reference."),
    "Withdrawn": ("draft", "DASH-IF no longer maintains or recommends this document."),
}


def catalogue() -> dict:
    data = yaml.safe_load((PUBLICATION / "parts.yaml").read_text(encoding="utf-8"))
    for doc in data["parts"] + data["companions"]:
        if doc["status"] not in STATUS:
            raise ValueError(f"{doc['folder']}: unknown status {doc['status']!r}")
    return data


def uses_template(folder: str) -> bool:
    data = catalogue()
    return any(d["folder"] == folder and d.get("template") for d in data["parts"] + data["companions"])


def bs_metadata(folder: str) -> dict[str, list[str]]:
    bs = next((ROOT / "specs" / folder).glob("*.bs"))
    block = re.search(r"<pre class=metadata>(.*?)</pre>", bs.read_text(encoding="utf-8"), re.S)[1]
    meta: dict[str, list[str]] = {}
    for key, value in re.findall(r"^(!?[A-Z][\w /-]*):[ \t]*(.*)$", block, re.M):
        meta.setdefault(key, []).append(value.strip())
    return meta


def has_diagrams(page: str) -> bool:
    """The page has a Mermaid diagram, so it needs the Mermaid file next to it."""
    return bool(re.search(r'class="?mermaid\b', page))


def link(url: str, text: str) -> str:
    return f'<a href="{html.escape(url)}">{html.escape(text)}</a>'


def reproduced(doc: dict) -> dict | None:
    """The published version that this build reproduces (a web edition of it), or None."""
    return doc["published"] if web_edition(doc) else None


def title(doc: dict, item: dict | None = None) -> str:
    """Title of the document; of a published version (item), the title printed in its PDF.

    Editor decision D1 (2026-12-25): a reproduction of a published edition keeps its historical
    title and series name. The catalogue copies both from each PDF ("title", "series"); a new title
    applies from the next version of the part.
    """
    return str((item or {}).get("title") or doc["title"])


def series(data: dict, item: dict | None = None) -> str:
    """Series name: "DASH-IF Interoperability Guidelines, Version 5"; of a published version, the
    series name printed in its PDF, exactly as printed ("DASH-IF Interoperability Points;")."""
    return str((item or {}).get("series") or data["series"])


def label(doc: dict, item: dict | None = None) -> str:
    name = title(doc, item)
    return f"Part {doc['number']}: {name}" if "number" in doc else name


def editor(entry: str) -> str:
    fields = [f.strip() for f in entry.split(",")]
    name = link(fields[2], fields[0]) if len(fields) > 2 else html.escape(fields[0])
    return name + (f" ({html.escape(fields[1])})" if len(fields) > 1 else "")


def published(doc: dict) -> str:
    if "published" in doc:
        p = doc["published"]
        return link(p["url"], f"V{p['version']} (PDF)") + f", {long_date(p['date'])}"
    if "related" in doc:
        return "None yet. See " + link(doc["related"]["url"], doc["related"]["label"])
    return "None yet"


def long_date(value) -> str:
    day = datetime.date.fromisoformat(str(value))
    return f"{day.day} {day:%B %Y}"


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""                                         # an exported copy without Git


def revised(folder: str) -> str:
    """Date of the document: "Date" in the .bs file, otherwise the last commit that changed the part.

    This is not the date of the build, which the cover shows separately.
    """
    return bs_metadata(folder).get("Date", [""])[0] or git("log", "-1", "--format=%cs", "--", f"specs/{folder}")


def anchor(doc: dict) -> str:
    return f"part-{doc['number']}" if "number" in doc else doc["folder"]


def address(doc: dict) -> str:
    """Folder of the document on the site: part-7, or feature-inventory for a companion."""
    return f"part-{doc['number']}" if "number" in doc else re.sub(r"^part\d+-", "", doc["folder"])


def document(folder: str) -> dict:
    data = catalogue()
    return next(d for d in data["parts"] + data["companions"] if d["folder"] == folder)


def version(doc: dict) -> str:
    """Version of this build of the document (architecture.md, "Status and version").

    1. "version" in the catalogue, when it is set: for example 5.1.1-draft.1, an errata candidate.
    2. A part that was never published and has Revision 0.N in its .bs file: 5.0.0-draft.N, the
       development candidate of its first version. The counter N continues the present one.
    3. Otherwise "Revision" of the .bs file, for example 5.1.0 for a web edition of a published version.
    """
    if doc.get("version"):
        return str(doc["version"])
    revision = bs_metadata(doc["folder"])["Revision"][0]
    draft = DRAFT_REVISION.fullmatch(revision)
    if draft and "number" in doc and "published" not in doc:
        return f"5.0.0-draft.{int(draft[1])}"
    return revision


def versions(doc: dict) -> list[dict]:
    """The version catalogue of a document: its published versions, newest first."""
    return ([doc["published"]] if "published" in doc else []) + doc.get("earlier", [])


def web_edition(doc: dict) -> bool:
    """A web edition of a published version, as opposed to a working draft."""
    return doc["status"] in WEB_EDITIONS and "published" in doc and version(doc) == str(doc["published"]["version"])


def html_entry(item: dict) -> dict | None:
    """The supplementary HTML representation that the catalogue lists for a published version, or None.

    "html": {k: 1, date: ..., reference: ...} in a version entry of parts.yaml says that the confirmed HTML
    representation number k of that version is published at part-N/<version>-html.<k>/ (k = 1, 2, ...;
    a corrected representation gets the next k, and the earlier ones stay)."""
    entry = item.get("html")
    if entry is None:
        return None
    if not isinstance(entry, dict) or not isinstance(entry.get("k"), int) or entry["k"] < 1 or "date" not in entry:
        raise ValueError(f"version {item.get('version')}: html needs k (1, 2, ...) and date, not {entry!r}")
    return entry


def supplement_folders(doc: dict) -> list[str]:
    """Every supplement folder of doc that the catalogue lists, for example ["5.0.0-html.1"]."""
    return [f"{item['version']}-html.{k}" for item in versions(doc) if (entry := html_entry(item))
            for k in range(1, entry["k"] + 1)]


def kind(doc: dict) -> str:
    """release: a DASH-IF publication (status Published, version of the latest published version).
    supplement: a release whose version is published already as PDF only; the confirmed HTML representation
    of that version, at its own folder (the catalogue names it with "html", see html_entry).
    web-edition: an unconfirmed web edition of a published version.
    candidate: everything else, that is a draft, an errata candidate or a version under review.
    """
    if web_edition(doc):
        if doc["status"] != "Published":
            return "web-edition"
        return "supplement" if html_entry(doc["published"]) else "release"
    return "candidate"


def folder_name(doc: dict) -> str:
    """Folder of this build on the site: the version for a release, <version>-html.<k> for a supplement,
    draft/ for anything else."""
    what = kind(doc)
    if what == "supplement":
        return f"{doc['published']['version']}-html.{html_entry(doc['published'])['k']}"
    return str(doc["published"]["version"]) if what == "release" else "draft"


def canonical(data: dict, doc: dict) -> str:
    """Canonical address of the page: /IOPv5/part-7/5.1.0/ for a release, /IOPv5/part-7/draft/ otherwise."""
    return f"{permanent(data, doc)}{folder_name(doc)}/"


def legal(data: dict) -> dict:
    values = {"ipr_address": "published", "cover_notice": "published", **data.get("legal", {})}
    if values["ipr_address"] not in ("published", "harmonised") or values["cover_notice"] not in ("published", "none"):
        raise ValueError(f"parts.yaml legal: unknown value in {values}")
    return values


def ipr_address(data: dict, doc: dict) -> str | None:
    """Address of the IPR policy to print, or None for the address of specs/_boilerplate/ipr.inc.md."""
    if legal(data)["ipr_address"] == "published" and web_edition(doc):
        return doc["published"].get("ipr")
    return None


def designation(data: dict, doc: dict) -> str:
    """Designation printed on the cover of the published PDF ("TECHNICAL SPECIFICATION"), on a web edition of it."""
    if legal(data)["cover_notice"] != "published" or not web_edition(doc):
        return ""
    return str(doc["published"].get("designation") or "")


def cover_notice(data: dict, doc: dict) -> str:
    """Address and "Important notice" of the published PDF (its page 2), on a web edition of it; nothing on others."""
    if legal(data)["cover_notice"] != "published" or not web_edition(doc):
        return ""
    return re.sub(r"<!--.*?-->\s*", "", (BOILERPLATE / "cover-notice.html").read_text(encoding="utf-8"), flags=re.S).strip()


def doc_id(data: dict, doc: dict) -> str:
    """DASH-IF IOP-7 for a part; a companion has no number, so its title is part of the name."""
    return f"{data['short']}-{doc['number']}" if "number" in doc else f"{data['short']} {doc['title']}"


def identity(data: dict, doc: dict, day: str) -> str:
    """The line that identifies the document, as on the published PDFs: DASH-IF IOP-7 V5.1.0 (2026-11).

    A web edition carries the month of the published version it reproduces, not the date of
    its last edit, so that it cannot be mistaken for a new version.
    """
    when = str(doc["published"]["date"])[:7] if web_edition(doc) else day
    return f"{doc_id(data, doc)} V{version(doc)}" + (f" ({when})" if when else "")


def permanent(data: dict, doc: dict) -> str:
    """Stable address of the document on the proposed site (architecture.md, "Addresses")."""
    return f"{data['site']}{address(doc)}/"


def state(doc: dict) -> tuple[str, str]:
    """CSS class and short name with version, for example ("draft", "Working Draft 0.3")."""
    return STATUS[doc["status"]][0], f"{doc['status']} {version(doc)}"


def navigation(data: dict, doc: dict) -> str:
    parts = data["parts"]
    index = next((i for i, d in enumerate(parts) if d is doc), None)
    steps = [] if index is None else [i for i in (index - 1, index + 1) if 0 <= i < len(parts)]
    links = "".join(f'<a class=step href="{parts[i]["folder"]}.html">{"← " if i < index else ""}Part {parts[i]["number"]}'
                    f'{" →" if i > index else ""}</a>' for i in steps)
    items = "".join(
        f"<li aria-current=page>{html.escape(d['title'])}" if d is doc
        else f"<li>{link(d['folder'] + '.html', d['title'])}" for d in parts)
    css_class, name = state(doc)
    return (f'<nav class="iop-nav {css_class}" aria-label="IOPv5">{link("index.html", "IOPv5 home")}'
            f'<details><summary>All parts</summary><ol>{items}</ol></details><a class=iop-contents href="#toc">Contents</a>{links}'
            f'<span class=end><b class=iop-pill>{name}</b><span id=iop-pdf hidden></span>'
            f'<a href="index.html#{anchor(doc)}">Versions</a></span></nav>')


def moved_anchors(folder: str) -> dict[str, str]:
    """Anchors that a later version renamed: old id -> new id (publication/anchors/moved.yaml)."""
    path = PUBLICATION / "anchors" / "moved.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None
    return dict((data or {}).get(folder) or {})


def header(folder: str) -> str:
    data = catalogue()
    doc = next(d for d in data["parts"] + data["companions"] if d["folder"] == folder)
    meta = bs_metadata(folder)
    number_, day = version(doc), revised(folder)
    css_class, sentence = STATUS[doc["status"]]
    ident = identity(data, doc, day)
    edition = reproduced(doc)                      # a web edition shows the series and title of its PDF
    what = kind(doc)
    if what in ("release", "supplement"):
        day = str(doc["published"]["date"])       # a release is dated by its publication, as its cover and PDF show
    if what == "supplement":                      # S-3: the published PDF stays the specification
        p = doc["published"]
        sentence = (f"This is an HTML representation of the published version {p['version']}, confirmed to match its PDF. "
                    f"The published PDF (SHA-256 {p.get('sha256', '')}) is the DASH-IF specification.")
    banner = BANNER.get(what, "")
    name = html.escape(label(doc, edition))
    shown = name if "number" not in doc else (
        f'<span class=no>Part {doc["number"]}</span><span class=sep>: </span>{html.escape(title(doc, edition))}')
    issues = f"{data['repository']}/issues"
    number = doc.get("number")
    new_issue = f"{issues}/new" + (f"?title=%5BPart+{number}%5D%3A+" if number else "")
    use = (f"<p><strong>To implement this part, use the published version {published(doc)}.</strong></p>"
           if "published" in doc and doc["status"] != "Published" else "")
    commit = git("rev-parse", "--short", "HEAD")
    if what == "release":
        shown_version = f"{number_}, published {long_date(doc['published']['date'])}"
    elif what == "supplement":
        entry = html_entry(doc["published"])
        shown_version = (f"{number_}, published {long_date(doc['published']['date'])}. "
                         f"HTML representation {entry['k']}, added {long_date(entry['date'])}")
    elif web_edition(doc):
        shown_version = (f"{number_}, published {long_date(doc['published']['date'])}. "
                         + (f"Web edition, last changed {long_date(day)}" if day else "Web edition"))
    else:
        shown_version = number_ + (f", {long_date(day)}" if day else "")
    rows = [
        ("Version", shown_version),
        ("Latest published version", published(doc)),
        ("Other versions", link(f"index.html#{anchor(doc)}", "All versions of this document")),
        ("Editors" if len(meta["Editor"]) > 1 else "Editor", "<br>".join(editor(e) for e in meta["Editor"])),
        ("Feedback", f"{link(new_issue, 'Report an issue')} or see the {link(issues, 'open issues')}"),
        ("Publisher", link("https://dashif.org/", "DASH Industry Forum") + ", " + link("mailto:admin@dashif.org", "admin@dashif.org")),
        ("This copy", f"Built on {long_date(datetime.date.today())} from "
                      + link(data["repository"] + (f"/tree/{commit}" if commit else ""), f"source {commit}".strip())),
    ]
    rows_html = "".join(f"<dt>{k}<dd>{v}" for k, v in rows)
    css = (TEMPLATE / "iop.css").read_text(encoding="utf-8")
    script = (TEMPLATE / "iop.js").read_text(encoding="utf-8").replace("MERMAID_URL", MERMAID)
    running = f"{ident} {doc['status']}"
    footer = banner.split(";")[0]
    # Machine-readable identity of the build. check_pdf.py compares it with the PDF made from this page.
    facts = {"identity": ident, "version": number_, "status": doc["status"], "date": day, "kind": what,
             "canonical": canonical(data, doc)}
    metas = "".join(f'\n  <meta name="iop-{k}" content="{html.escape(str(v))}">' for k, v in facts.items())
    robots = "" if what in ("release", "supplement") else '\n  <meta name="robots" content="noindex, nofollow">'
    moved = moved_anchors(folder)
    moved_json = (f'\n<script type="application/json" id="iop-moved">{json.dumps(moved, sort_keys=True)}</script>'
                  if moved else "")
    banner_html = (f'\n<p class="iop-banner" role="note"><strong>{html.escape(banner)}</strong></p>' if banner
                   else '\n<p class="iop-banner" id="iop-latest" role="note" hidden></p>')
    latest = "" if banner else "\n  " + SUPERSEDED.replace("\n", "\n  ").rstrip()
    notice = cover_notice(data, doc)
    notice_html = f'\n<div class="iop-legal">{notice}</div>' if notice else ""      # page 2 in print, as published
    designated = designation(data, doc)
    designation_html = f'\n    <p class="iop-designation">{html.escape(designated)}</p>' if designated else ""
    page_foot = (f' @bottom-left {{ content: "{footer}"; font: bold 8pt {FONT}; color: #9a3412; }}'
                 if banner else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{doc_id(data, doc) if "number" in doc else data["short"]} {name} [{doc['status']} {number_}]</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">{robots}{metas}
  <style data-fill-with="stylesheet"></style>
  <script type="module">
{script}  </script>{latest}
</head>
<body class="h-entry iop-{what}{' by-clause' if doc.get('numbering') == 'clause' else ''}">
<a class="skip" href="#content">Skip to content</a>{banner_html}
{navigation(data, doc)}
<header class="head iop-cover {css_class}">
  <p class="logo"><a href="https://dashif.org/"><img src="{LOGO}" width="283" height="100" alt="DASH Industry Forum"></a></p>
  <div class="iop-panel">
    <p class="iop-series">{html.escape(series(data, edition))}</p>
    <h1 id="title" class="p-name no-ref">{shown}</h1>
    <p class="iop-id"><b>{doc_id(data, doc)}</b>{html.escape(ident.removeprefix(doc_id(data, doc)))}</p>{designation_html}
  </div>
  <div class="iop-status">{f'<p class="iop-mark">{html.escape(banner)}</p>' if banner else ''}<p><strong>{doc['status']}.</strong> {sentence}</p>{use}</div>
  <dl class="iop-meta">{rows_html}</dl>
</header>{notice_html}{moved_json}
<div class="iop-front p-summary" data-fill-with="abstract"></div>
<nav data-fill-with="table-of-contents" id="toc"></nav>
<main id="content">
<style>
{css}
@media print {{
  @page {{ @top-left {{ content: "DASH-IF"; font: bold 9pt {FONT}; }} @top-right {{ content: "{running}"; font: 9pt {FONT}; }}{page_foot} }}
  @page :first {{ @top-left {{ content: ""; }} @top-right {{ content: ""; }} @bottom-center {{ content: ""; }} @bottom-left {{ content: ""; }} }}
}}
</style>
"""


IPR_POLICY = re.compile(r"(IPR Policy can be obtained at\s+)\[([^\]]+)\]\(([^)]+)\)")


def ipr(shared: str, address: str | None = None) -> str:
    """The shared IPR text with unnumbered headings, so that Scope is clause 1.

    address: the address of the IPR policy to print instead of the one in the shared text
    (legal.ipr_address in parts.yaml). Only that address changes; the text is the shared one.
    """
    def heading(m: re.Match[str]) -> str:
        level = len(m[1]) + 1
        return f'<h{level} class="no-num" id="{m[3]}">{m[2]}</h{level}>'
    if address:
        shared, found = IPR_POLICY.subn(lambda m: f"{m[1]}[{address}]({address})", shared)
        if found != 1:
            raise ValueError("The address of the IPR policy is not in specs/_boilerplate/ipr.inc.md")
    return re.sub(r"^(#+) (.+?) #+ \{#([\w-]+)\}\s*$", heading, shared, flags=re.M)


def stage(spec_dir: Path) -> list[Path]:
    """Write the template files into spec_dir; the caller deletes them."""
    head = spec_dir / "header.include"
    head.write_text(header(spec_dir.name), encoding="utf-8")
    shared = spec_dir / "_shared-ipr.inc.md"
    data = catalogue()
    shared.write_text(ipr(shared.read_text(encoding="utf-8"), ipr_address(data, document(spec_dir.name))), encoding="utf-8")
    return [head]


def landing(built: list[str], note: str = "Not in this build", release: bool = False) -> str:
    """release: rows of documents that are not built show only their status, nothing from their source."""
    data = catalogue()
    docs = data["parts"] + data["companions"]

    def name(doc: dict, target: str) -> str:
        text = link(target, doc["title"]) if target else html.escape(doc["title"])
        return f"<td class=no>{doc.get('number', '')}<th scope=row>{text}<p>{html.escape(doc['summary'])}</p>"

    def final(doc: dict) -> str:
        p = doc["published"]
        older = "".join(f"<br><span class=old>{link(e['url'], 'V' + e['version'])}, {long_date(e['date'])}, superseded</span>"
                        for e in doc.get("earlier", []))
        as_published = "" if title(doc, p) == doc["title"] else f"<br><span class=old>Published as “{html.escape(title(doc, p))}”</span>"
        return (f"<tr id={anchor(doc)}>{name(doc, p['url'])}<td data-l=Version>{link(p['url'], 'V' + p['version'] + ' (PDF)')}{as_published}{older}"
                f"<br>{link(f'index.html#{anchor(doc)}', 'All versions')}<td data-l=Published>{long_date(p['date'])}")

    def draft(doc: dict) -> str:
        folder = doc["folder"]
        if release and folder not in built:
            day, css_class, text = "", STATUS[doc["status"]][0], doc["status"]
        else:
            day = revised(folder)
            css_class, text = state(doc)
        missing = "" if folder in built else f"<br>{note}"
        base = f"V{doc['published']['version']}" if "published" in doc else (
            link(doc["related"]["url"], doc["related"]["label"]) if "related" in doc else "None yet")
        own = "" if "published" in doc else f" id={anchor(doc)}"
        return (f"<tr{own}>{name(doc, folder + '.html' if folder in built else '')}"
                f'<td data-l=State><span class="pill {css_class}">{text}</span>{missing}'
                f"<td data-l=Changed>{long_date(day) if day else ''}<td data-l=Published>{base}")

    def table(kind: str, heads: list[str], rows: list[str]) -> str:
        cells = "".join(f"<th scope=col>{h}" for h in ["Part", "Title", *heads])
        return f"<table class={kind}><thead><tr>{cells}<tbody>{''.join(rows)}</table>"

    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data['series'])}</title>
<style>
body {{ font: 1rem/1.5 {FONT}; color: #1b1f24; margin: 0; }}
code {{ font-family: Consolas, "Liberation Mono", Menlo, monospace; }}
header > *, main {{ max-width: 68rem; margin: 0 auto; padding: 0 1rem; }}
header .band {{ max-width: none; background: #0a2f6b; color: #fff; }}
header .band > * {{ max-width: 66rem; margin: 0 auto; padding: 0; }}
header img {{ display: block; width: 180px; height: auto; margin: 1rem 0 1rem -10px; }}
a {{ color: #0b57d0; }}
h1 {{ font-size: clamp(1.6rem, 4.5vw, 2.3rem); font-weight: 600; line-height: 1.2; }}
header .band h1 {{ padding: 1.75rem 0 .5rem; }}
header .band p {{ padding-bottom: 1.75rem; }}
h2 {{ margin: 2.5rem 0 .25rem; font-size: 1.4rem; }}
h2 + p {{ margin-top: 0; max-width: 46rem; }}
main {{ padding-bottom: 3rem; }}
table {{ border-collapse: collapse; width: 100%; border-top: 4px solid #b45309; }}
table.final {{ border-top-color: #15803d; }}
th, td {{ text-align: left; vertical-align: top; padding: .7rem .75rem; border-bottom: 1px solid #d0d7de; }}
thead th {{ background: #f6f8fa; }}
tbody th {{ font-weight: 600; }}
tbody th p {{ margin: .1rem 0 0; font-weight: 400; color: #57606a; }}
tr:target {{ background: #e3ecfb; }}
td:nth-child(n+3) {{ width: 10rem; }}
.old {{ color: #57606a; font-size: .9em; }}
.pill {{ padding: .1em .55em; font-size: .85em; font-weight: 600; color: #fff; background: #b45309; white-space: nowrap; }}
.pill.review {{ background: #1d4ed8; }}
.pill.published {{ background: #15803d; }}
@media (max-width: 44rem) {{
  thead {{ position: absolute; left: -999em; }}
  tr {{ display: grid; grid-template-columns: 2rem 1fr; padding: .75rem 0; border-bottom: 1px solid #d0d7de; }}
  th, td {{ border: 0; padding: .1rem 0; }}
  td:nth-child(n+3) {{ grid-column: 2; width: auto; }}
  td[data-l]::before {{ content: attr(data-l) ": "; color: #57606a; }}
}}
</style>
<header>
<div><a href="https://dashif.org/"><img src="{LOGO}" width="283" height="100" alt="DASH Industry Forum"></a></div>
<div class=band><h1>{html.escape(data['series'])}</h1>
<p>How to use MPEG-DASH (ISO/IEC 23009-1) with CMAF content (ISO/IEC 23000-19) so that services and players work together.
IOPv5 has 12 parts, and each part has its own version.</p></div>
</header>
<main>
<h2 id=published>Published specifications</h2>
<p>Approved by DASH-IF. Use these to implement IOPv5.</p>
{table("final", ["Version", "Published"], [final(d) for d in docs if "published" in d])}
<h2 id=drafts>Development candidates</h2>
<p>Work in progress, shown for review: drafts, errata candidates and unconfirmed web editions. They are not
DASH-IF publications, can change at any time and carry the version they will become (5.0.0-draft.N).
Do not implement or cite them.</p>
{table("work", ["State", "Last changed", "Published version"], [draft(d) for d in data["parts"]])}
<h2 id=companions>Companion documents</h2>
<p>Drafts of documents outside the 12 parts.</p>
{table("work", ["State", "Last changed", "Published version"], [draft(d) for d in data["companions"]])}
<h2>Feedback</h2>
<p>{link(data['repository'] + '/issues', 'Report an issue')} and name the part in the title, for example “[Part 4]”.
More about IOP on {link(data['website'], 'dashif.org')}.</p>
</main>
"""


if __name__ == "__main__":
    # Folder names of the documents that use this template, one per line, for scripts.
    print("\n".join(d["folder"] for d in catalogue()["parts"] + catalogue()["companions"] if d.get("template")))
