"""Assemble the complete IOP v5 site locally: drafts, published versions, history, redirects.

    python publication/tools/build_all.py --template --out dist
    python publication/tools/assemble_site.py dist SITE [--pdfs FOLDER] [--only FILE]

This only writes files; it does not publish anything. A Pages deployment always
replaces the whole site, so the whole site is made here and every internal link is
checked. FOLDER holds copies of the published PDFs under their original file names.
Without it, the version pages link to the PDFs' present addresses.

--only FILE: a release. FILE lists the folders whose web edition is released, as written by
check_approvals.py --released. Of the other documents a published part keeps its PDF pages,
and a draft is left out; links to them go to the published version or to the home page.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

import template

OLD_ADDRESS = template.OLD_ADDRESS                         # used in links between the parts
WORKSPACE = re.compile(r"(?<![\w.-])rag/[\w./-]*")             # paths of the authoring workspace, not DASH-IF content
OLD_PREVIEW = "previews/tstockhammer-rag-workflow"
REF = re.compile(r'(\s(?:href|src)=)(?:"([^"]*)"|([^\s">]+))')
STYLE = """body{font:1rem/1.5 system-ui,sans-serif;color:#1b1f24;max-width:46rem;margin:0 auto;padding:1.5rem 1rem 3rem}
a{color:#0b57d0}h1{font-size:clamp(1.5rem,4.5vw,2.1rem);line-height:1.2}table{border-collapse:collapse;width:100%}
th,td{text-align:left;padding:.5rem .75rem .5rem 0;border-bottom:1px solid #d0d7de}
.old{background:#fff8e1;border:1px solid #d9a400;padding:.6rem .9rem}"""


address = template.address


def versions(doc: dict) -> list[dict]:
    """Published versions, newest first."""
    return ([doc["published"]] if "published" in doc else []) + doc.get("earlier", [])


def page(title: str, body: str, head: str = "") -> str:
    return (f'<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n{head}'
            f"<title>{html.escape(title)}</title>\n<style>{STYLE}</style>\n{body}\n")


def forward(target: str, title: str, clause: str | None = None) -> str:
    """A page that sends the browser to target and keeps the #clause part of the address.

    clause: where an address with a #clause goes instead. The page of a published version
    only offers the PDF, so clauses are found in the web edition.

    GitHub Pages cannot send HTTP redirects. Without JavaScript the reader gets a link.
    """
    return page(title, f'<p>This document has moved: <a href="{target}">{html.escape(title)}</a></p>',
                f'<link rel="canonical" href="{target}">\n'
                f"<script>location.replace((location.hash ? {json.dumps(clause or target)} : {json.dumps(target)}) + location.hash)</script>\n")


def version_page(doc: dict, item: dict, pdf: str) -> str:
    name, newest = html.escape(template.label(doc)), versions(doc)[0]["version"]
    notice = "" if item["version"] == newest else (
        f'<p class="old"><strong>Superseded.</strong> The latest published version is '
        f'<a href="../{newest}/">V{newest}</a>.</p>')
    return page(f"{template.label(doc)}, V{item['version']}",
                f"<p><a href=\"../../\">IOP v5 home</a></p><h1>{name}</h1>{notice}"
                f"<p>Version {item['version']}, published {item['date']}</p>"
                f'<p><a href="{html.escape(pdf)}">Read the specification (PDF)</a></p>'
                f'<p><a href="../versions/">All versions of this part</a></p>')


def history_page(doc: dict, with_draft: bool = True) -> str:
    rows = "".join(f'<tr><td><a href="../{v["version"]}/">V{v["version"]}</a><td>{v["date"]}'
                   f'<td>{"Published" if i == 0 else "Superseded"}' for i, v in enumerate(versions(doc)))
    if with_draft:
        draft = template.version(doc)
        rows += f'<tr><td><a href="../draft/">{draft}</a><td><td>{doc["status"]}'
    return page(f"{template.label(doc)}: versions",
                f'<p><a href="../../">IOP v5 home</a></p><h1>{html.escape(template.label(doc))}: versions</h1>'
                f"<table><tr><th>Version<th>Date<th>Status{rows}</table>")


def target(doc: dict, released: set[str] | None) -> str:
    """Where a link to the web edition of doc goes: the web edition, the published PDF pages, or home."""
    if released is None or doc["folder"] in released:
        return f"{address(doc)}/draft/"
    return f"{address(doc)}/" if "published" in doc else f"#{template.anchor(doc)}"


def rewrite(text: str, up: str, docs: list[dict], released: set[str] | None = None) -> str:
    """Point links between the built files to the new addresses."""
    for doc in docs:
        text = text.replace(f'href="{OLD_ADDRESS}{doc["folder"]}.html', f'href="{doc["folder"]}.html')
        if released is not None and doc["folder"] not in released:
            # Not released: the clause is not on the site, so the link goes to the document as a whole.
            text = re.sub(rf'href="{re.escape(doc["folder"])}\.html(?:#[^"]*)?"', f'href="{up}{target(doc, released)}"', text)
        text = text.replace(f'href="{doc["folder"]}.html', f'href="{up}{address(doc)}/draft/')
        text = text.replace(f'href="index.html#{template.anchor(doc)}"', f'href="{up}{address(doc)}/versions/"')
        for item in versions(doc):
            text = text.replace(f'href="{html.escape(item["url"])}"', f'href="{up}{address(doc)}/{item["version"]}/"')
            text = text.replace(f">V{item['version']} (PDF)<", f">V{item['version']}<")
    return text.replace('href="index.html"', f'href="{up}"')


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def assemble(dist: Path, site: Path, pdfs: Path | None, released: set[str] | None = None) -> None:
    """released: folders whose web edition goes on the site; None = all (a preview)."""
    data = template.catalogue()
    docs = data["parts"] + data["companions"]
    write(site / "index.html", rewrite((dist / "index.html").read_text(encoding="utf-8"), "./", docs, released))
    shutil.copy2(dist / template.LOGO, site / template.LOGO)
    write(site / "404.html", page("Page not found", '<h1>Page not found</h1><p>See the <a href="/IOPv5/">list of all parts</a>.</p>'))
    for doc in docs:
        folder, here = doc["folder"], site / address(doc)
        web = released is None or folder in released
        if not web and "published" not in doc:
            # A draft that is not released: only the addresses in use before stay, and lead home.
            write(site / f"{folder}.html", forward(f"./#{template.anchor(doc)}", data["series"]))
            write(site / OLD_PREVIEW / f"{folder}.html", forward(f"../../#{template.anchor(doc)}", data["series"]))
            continue
        if web:
            source = (dist / f"{folder}.html").read_text(encoding="utf-8")
            write(here / "draft/index.html", rewrite(source, "../../", docs, released))
            for _, quoted, bare in REF.findall(source):
                name = unquote(html.unescape(quoted or bare)).split("#")[0]
                if name and not re.match(r"\w+:|/|\.\.", name) and not name.endswith(".html") and (dist / name).is_file():
                    (here / "draft" / name).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dist / name, here / "draft" / name)
        for item in versions(doc):
            pdf, name = item["url"], item["url"].rsplit("/", 1)[1]
            if pdfs:
                (here / item["version"]).mkdir(parents=True, exist_ok=True)
                shutil.copy2(pdfs / name, here / item["version"] / name)
                pdf = name
            write(here / item["version"] / "index.html", version_page(doc, item, pdf))
        write(here / "versions/index.html", history_page(doc, web))
        latest = f"{doc['published']['version']}/" if "published" in doc else "draft/"
        clause = "draft/" if web else latest
        write(here / "index.html", forward(latest, template.label(doc), clause))
        # Addresses in use before this structure existed.
        write(site / f"{folder}.html", forward(f"{address(doc)}/", template.label(doc), f"{address(doc)}/{clause}"))
        write(site / OLD_PREVIEW / f"{folder}.html", forward(f"../../{address(doc)}/{clause}", template.label(doc)))
    write(site / OLD_PREVIEW / "index.html", forward("../../", data["series"]))


def check(site: Path) -> list[str]:
    """Every relative link must lead to a file, and every #anchor in a link must exist."""
    problems: list[str] = []
    pages = {p: p.read_text(encoding="utf-8") for p in site.rglob("*.html")}
    anchors = {p: {a or b for a, b in re.findall(r'\s(?:id|name)=(?:"([^"]+)"|([^\s">]+))', t)} for p, t in pages.items()}
    for path, text in pages.items():
        text = re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.S)
        for _, quoted, bare in REF.findall(text):
            ref = html.unescape(quoted or bare)
            if not ref or re.match(r"\w+:|/", ref):
                continue
            file, _, anchor = ref.partition("#")
            target = (path.parent / unquote(file)).resolve() if file else path
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                problems.append(f"{path.relative_to(site)}: no file for {ref}")
            elif anchor and target in anchors and unquote(anchor) not in anchors[target]:
                problems.append(f"{path.relative_to(site)}: no anchor for {ref}")
    return problems


def workspace_mentions(site: Path) -> list[str]:
    """Readers must not see paths of the authoring workspace (rag/...): they are not part of the publication."""
    found = []
    for path in sorted(site.rglob("*.html")):
        text = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
        text = html.unescape(re.sub(r"<[^>]+>", "", text))
        names = sorted(set(WORKSPACE.findall(text)))
        if names:
            found.append(f"{path.relative_to(site)}: {len(names)} workspace path(s), e.g. {names[0]}")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dist", type=Path)
    ap.add_argument("site", type=Path, help="new folder for the assembled site")
    ap.add_argument("--pdfs", type=Path, help="folder with the published PDFs")
    ap.add_argument("--only", type=Path, help="file with the released folders (a release); default: all (a preview)")
    args = ap.parse_args()
    site = args.site.resolve()
    if site.exists() and any(site.iterdir()):
        print(f"{site} is not empty. Choose a new folder.", file=sys.stderr)
        return 2
    released = set(args.only.read_text(encoding="utf-8").split()) if args.only else None
    if released is not None:
        unknown = released - {d["folder"] for d in template.catalogue()["parts"] + template.catalogue()["companions"]}
        if unknown or not released:
            print(f"--only: unknown or no folders: {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
    assemble(args.dist.resolve(), site, args.pdfs and args.pdfs.resolve(), released)
    problems = check(site)
    mentions = workspace_mentions(site)
    print("\n".join(problems))
    if mentions:
        print(("Workspace paths, not allowed in a release:\n" if released is not None
               else "Workspace paths that must go before a release:\n") + "\n".join(f"  {m}" for m in mentions))
    print(f"{len(list(site.rglob('*.html')))} pages in {site}; {len(problems)} broken link(s); "
          f"{len(mentions)} page(s) with workspace paths")
    return 1 if problems or (released is not None and mentions) else 0


if __name__ == "__main__":
    sys.exit(main())
