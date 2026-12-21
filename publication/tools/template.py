"""Publication template: cover page, series navigation and landing page.

Everything is generated from publication/parts.yaml and the metadata of each .bs
file. The specification sources are not changed: build_all.py stages the files made
here next to the .bs file and removes them after the build.
"""
from __future__ import annotations

import datetime
import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PUBLICATION = ROOT / "publication"
TEMPLATE = PUBLICATION / "template"
LOGO = "https://dashif.org/img/dashif-logo-283x100_new.jpg"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@10.9.3/dist/mermaid.esm.min.mjs"

# Reader-facing statuses: CSS class and the sentence shown on the cover.
STATUS = {
    "Working Draft": ("draft", "This draft is under development in the DASH-IF Working Group. It can change at "
                               "any time and is not an approved DASH-IF specification."),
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


def link(url: str, text: str) -> str:
    return f'<a href="{html.escape(url)}">{html.escape(text)}</a>'


def label(doc: dict) -> str:
    return f"Part {doc['number']}: {doc['title']}" if "number" in doc else doc["title"]


def editor(entry: str) -> str:
    fields = [f.strip() for f in entry.split(",")]
    name = link(fields[2], fields[0]) if len(fields) > 2 else html.escape(fields[0])
    return name + (f" ({html.escape(fields[1])})" if len(fields) > 1 else "")


def published(doc: dict) -> str:
    if "published" in doc:
        p = doc["published"]
        return link(p["url"], f"V{p['version']} (PDF)") + f", {p['date']}"
    if "related" in doc:
        return "None yet. See " + link(doc["related"]["url"], doc["related"]["label"])
    return "None yet"


def navigation(data: dict, folder: str) -> str:
    parts = data["parts"]
    index = next((i for i, d in enumerate(parts) if d["folder"] == folder), None)
    links = [link("index.html", "IOP v5 home")]
    if index is not None:
        if index > 0:
            links.append(link(f"{parts[index - 1]['folder']}.html", f"← Part {parts[index - 1]['number']}"))
        if index < len(parts) - 1:
            links.append(link(f"{parts[index + 1]['folder']}.html", f"Part {parts[index + 1]['number']} →"))
    items = "".join(
        f"<li aria-current=page>{html.escape(d['title'])}" if d["folder"] == folder
        else f"<li>{link(d['folder'] + '.html', d['title'])}" for d in parts)
    return (f'<nav class="iop-nav" aria-label="IOP v5 parts">{"".join(links)}'
            f"<details><summary>All parts</summary><ol>{items}</ol></details></nav>")


def header(folder: str) -> str:
    data = catalogue()
    doc = next(d for d in data["parts"] + data["companions"] if d["folder"] == folder)
    meta = bs_metadata(folder)
    version = meta["Revision"][0]
    css_class, sentence = STATUS[doc["status"]]
    doc_id = f"{data['short']}-{doc['number']}" if "number" in doc else data["short"]
    title = html.escape(label(doc))
    issues = f"{data['repository']}/issues"
    number = doc.get("number")
    new_issue = f"{issues}/new" + (f"?title=%5BPart+{number}%5D%3A+" if number else "")
    rows = [
        ("Version", f"{version}, <time datetime=\"[ISODATE]\">[DATE]</time>"),
        ("Latest published version", published(doc)),
        ("Editors" if len(meta["Editor"]) > 1 else "Editor", "<br>".join(editor(e) for e in meta["Editor"])),
        ("Feedback", f"{link(new_issue, 'Report an issue')} or see the {link(issues, 'open issues')}"),
        ("Source", link(data["repository"], "Dash-Industry-Forum/IOPv5")),
        ("Publisher", link("https://dashif.org/", "DASH Industry Forum") + ", " + link("mailto:admin@dashif.org", "admin@dashif.org")),
    ]
    rows_html = "".join(f"<dt>{k}<dd>{v}" for k, v in rows)
    built_on = meta.get("Date", [datetime.date.today().isoformat()])[0]
    css = (TEMPLATE / "iop.css").read_text(encoding="utf-8")
    running = f"{doc_id} V{version} {doc['status']} ({built_on})"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{doc_id} {title} [{doc['status']} {version}]</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style data-fill-with="stylesheet"></style>
  <script type="module">
    if (document.querySelector('.mermaid')) {{
      const {{default: mermaid}} = await import('{MERMAID}');
      mermaid.initialize({{startOnLoad: false}});
      await mermaid.run();
      // The shared diagram styles stretch every diagram to the text width; keep the drawn size.
      for (const svg of document.querySelectorAll('.mermaid svg[viewBox]'))
        svg.style.setProperty('max-width', `min(100%, ${{svg.viewBox.baseVal.width}}px)`, 'important');
    }}
    document.documentElement.dataset.ready = 'yes';
  </script>
</head>
<body class="h-entry">
<a class="skip" href="#content">Skip to content</a>
{navigation(data, folder)}
<header class="head iop-cover">
  <p class="logo"><a href="https://dashif.org/"><img src="{LOGO}" width="283" height="100" alt="DASH Industry Forum"></a></p>
  <p class="iop-id"><b>{doc_id}</b> V{version} (<time datetime="[ISODATE]">[ISODATE]</time>)</p>
  <p class="iop-series">{html.escape(data['series'])}</p>
  <h1 id="title" class="p-name no-ref">{title}</h1>
  <div class="iop-status {css_class}"><p><strong>{doc['status']}.</strong> {sentence}</div>
  <dl class="iop-meta">{rows_html}</dl>
</header>
<div class="iop-front p-summary" data-fill-with="abstract"></div>
<nav data-fill-with="table-of-contents" id="toc"></nav>
<main id="content">
<style>
{css}
@media print {{ @page {{ @top-right {{ content: "{running}"; font: 9pt sans-serif; }} }} }}
</style>
"""


def ipr(shared: str) -> str:
    """The shared IPR text with unnumbered headings, so that Scope is clause 1."""
    def heading(m: re.Match[str]) -> str:
        level = len(m[1]) + 1
        return f'<h{level} class="no-num" id="{m[3]}">{m[2]}</h{level}>'
    return re.sub(r"^(#+) (.+?) #+ \{#([\w-]+)\}\s*$", heading, shared, flags=re.M)


def stage(spec_dir: Path) -> list[Path]:
    """Write the template files into spec_dir; the caller deletes them."""
    head = spec_dir / "header.include"
    head.write_text(header(spec_dir.name), encoding="utf-8")
    shared = spec_dir / "_shared-ipr.inc.md"
    shared.write_text(ipr(shared.read_text(encoding="utf-8")), encoding="utf-8")
    return [head]


def landing(built: list[str]) -> str:
    data = catalogue()

    def row(doc: dict) -> str:
        folder = doc["folder"]
        name = link(f"{folder}.html", doc["title"]) if folder in built else html.escape(doc["title"])
        version = bs_metadata(folder)["Revision"][0]
        draft = f"{doc['status']} {version}" + ("" if folder in built else " (not in this build)")
        return (f"<tr><td class=no>{doc.get('number', '')}<th scope=row>{name}<p>{html.escape(doc['summary'])}</p>"
                f"<td data-l=\"Published\">{published(doc)}<td data-l=\"In development\">{draft}")

    table = "<table><thead><tr><th scope=col>Part<th scope=col>Title<th scope=col>Published<th scope=col>In development<tbody>{}</table>"
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data['series'])}</title>
<style>
body {{ font: 1rem/1.5 system-ui, sans-serif; color: #1b1f24; max-width: 68rem; margin: 0 auto; padding: 1.5rem 1rem 3rem; }}
a {{ color: #0b57d0; }}
h1 {{ font-size: clamp(1.6rem, 4.5vw, 2.3rem); line-height: 1.2; margin: 1.5rem 0 .5rem; }}
h2 {{ margin: 2.5rem 0 .5rem; font-size: 1.3rem; }}
.lead {{ max-width: 46rem; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ text-align: left; vertical-align: top; padding: .7rem .75rem; border-bottom: 1px solid #d0d7de; }}
thead th {{ border-bottom: 2px solid #8c959f; }}
tbody th {{ font-weight: 600; }}
tbody th p {{ margin: .1rem 0 0; font-weight: 400; color: #57606a; }}
td:nth-child(n+3) {{ width: 13rem; }}
@media (max-width: 44rem) {{
  thead {{ position: absolute; left: -999em; }}
  tr {{ display: grid; grid-template-columns: 2rem 1fr; padding: .75rem 0; border-bottom: 1px solid #d0d7de; }}
  th, td {{ border: 0; padding: .1rem 0; }}
  td:nth-child(n+3) {{ grid-column: 2; width: auto; }}
  td[data-l]::before {{ content: attr(data-l) ": "; color: #57606a; }}
}}
</style>
<a href="https://dashif.org/"><img src="{LOGO}" width="200" height="71" alt="DASH Industry Forum"></a>
<main>
<h1>{html.escape(data['series'])}</h1>
<p class=lead>IOP v5 describes how to use MPEG-DASH (ISO/IEC 23009-1) with CMAF content (ISO/IEC 23000-19) so that
services and players work together. It has 12 parts, and each part has its own version.</p>
<p class=lead><strong>To implement IOP v5, use the published versions.</strong> The versions in development can change at any time.</p>
<h2>Parts</h2>
{table.format("".join(row(d) for d in data["parts"]))}
<h2>Companion documents</h2>
{table.format("".join(row(d) for d in data["companions"]))}
<h2>Feedback</h2>
<p>{link(data['repository'] + '/issues', 'Report an issue')} and name the part in the title, for example “[Part 4]”.
More about IOP on {link(data['website'], 'dashif.org')}.</p>
</main>
"""
