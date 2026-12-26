"""Assemble the complete IOP v5 site locally: drafts, published versions, history, redirects.

    python publication/tools/build_all.py --template --out dist
    python publication/tools/assemble_site.py dist SITE [--pdfs FOLDER] [--only FILE] [--previous OLD]

This only writes files; it does not publish anything. A Pages deployment always
replaces the whole site, so the whole site is made here and every internal link is
checked. FOLDER holds copies of the published PDFs under their original file names.
Without it, the version pages link to the PDFs' present addresses.

Addresses (docs/publication/architecture.md, "Addresses"), base https://dashif.org/IOPv5/:

    part-N/            forwards to the latest published version (or to draft/ if there is none)
    part-N/<version>/  one published version, never changed once it is on the site
    part-N/draft/      the development candidate or unconfirmed web edition, if released
    part-N/versions/   the version archive of the part, from the catalogue in parts.yaml
    part-N/latest.js   the only file of a part that names its latest version; the pages of older
                       versions use it to show that they are superseded, so they need not change

--only FILE: a release. FILE lists the folders whose web edition is released, as written by
check_approvals.py --released. Of the other documents a published part keeps its PDF pages,
and a draft is left out; links to them go to the published version or to the home page. An
empty FILE is a PDF-only release: the home page and the version pages with the published PDFs.

--previous OLD: the site as it is deployed now (for example the unpacked rollback point of the
last release). Version folders are immutable: every part-N/<version>/ of OLD is copied unchanged,
and the assembly stops if this release would put other content there (another PDF, or a release
of the same version from changed sources), or if the catalogue no longer lists a version of OLD.

--supplements: opt-in, off by default (editor decision D4, Campaign 12; supplementary-html-design.md).
A version published as PDF only may get a confirmed HTML representation later, in its own folder
part-N/<version>-html.<k>/, without a new version number and without touching part-N/<version>/.
The catalogue names it ("html" in the version entry) and the part is released with status Published.
Without this option such a catalogue entry stops the assembly, and nothing else changes: with no
"html" entry the site is byte for byte the same with or without the option. Supplement folders of OLD
are as immutable as version folders.
"""
from __future__ import annotations

import argparse
import filecmp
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
STYLE = f"""body{{font:1rem/1.5 {template.FONT};color:#1b1f24;max-width:46rem;margin:0 auto;padding:1.5rem 1rem 3rem}}
a{{color:#0b57d0}}h1{{font-size:clamp(1.5rem,4.5vw,2.1rem);line-height:1.2}}table{{border-collapse:collapse;width:100%}}
th,td{{text-align:left;padding:.5rem .75rem .5rem 0;border-bottom:1px solid #d0d7de}}
.old{{background:#fff8e1;border:1px solid #d9a400;padding:.6rem .9rem}}"""
RELEASE = "release.json"                                   # in a version folder made from HTML: what it was made from
SUPPLEMENT = "supplement.json"                             # in a supplement folder: what it represents and was made from
SUPERSEDED = template.SUPERSEDED


address = template.address
versions = template.versions


class Immutable(Exception):
    """A release would change a version folder that is already on the site."""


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
                f'<link rel="canonical" href="{target}">\n<meta name="robots" content="noindex">\n'
                f"<script>location.replace((location.hash ? {json.dumps(clause or target)} : {json.dumps(target)}) + location.hash)</script>\n")


def version_page(doc: dict, item: dict, pdf: str) -> str:
    """The page of a version published as PDF only. It does not change when a newer version appears.

    It names the document as its PDF does: the series name and title printed in that PDF (D1)."""
    name = html.escape(template.label(doc, item))
    return page(f"{template.label(doc, item)}, V{item['version']}",
                f'<p><a href="../../">IOPv5 home</a></p><p>{html.escape(template.series(template.catalogue(), item))}</p>'
                f'<h1>{name}</h1><p class="old" id="iop-latest" hidden></p>'
                f"<p>Version {item['version']}, published {item['date']}</p>"
                f'<p><a href="{html.escape(pdf)}">Read the specification (PDF)</a></p>'
                f'<p><a href="../versions/">All versions of this part</a></p>',
                SUPERSEDED).replace(
                    '<html lang="en">', f'<html lang="en" data-version="{html.escape(str(item["version"]))}">', 1)


def latest_script(doc: dict, supplements: bool = False) -> str:
    newest = versions(doc)[0]["version"] if versions(doc) else ""
    text = f"window.IOP_LATEST = {json.dumps(str(newest))};\n"
    shown = {str(v["version"]): f"{v['version']}-html.{e['k']}" for v in versions(doc) if (e := template.html_entry(v))}
    if supplements and shown:
        # Mutable, read by later pages: which published versions have an HTML representation (S-6).
        text += f"window.IOP_HTML = {json.dumps(shown, sort_keys=True)};\n"
    return text


def history_page(doc: dict, with_draft: bool = True, with_html: frozenset[str] = frozenset(),
                 supplements: dict[str, tuple[str, str]] | None = None) -> str:
    """The version archive of a part. with_html: the versions whose folder on the site holds an HTML
    edition; the others are published as PDF only, and the page says so (D3: the missing HTML
    edition is recorded). supplements: version -> (folder, date) of its latest HTML representation
    on the site (D4); only given with --supplements."""
    def name(v: dict) -> str:
        shown = template.title(doc, v)
        return "" if shown == doc["title"] else f'<br><span class="old">Published as “{html.escape(shown)}”</span>'

    def formats(v: dict, i: int) -> str:
        if supplements and str(v["version"]) in supplements:
            folder, date = supplements[str(v["version"])]
            return f'PDF; <a href="../{folder}/">HTML representation</a> added {date}'
        return "PDF and HTML" if str(v["version"]) in with_html else "PDF only; no HTML edition"
    rows = "".join(f'<tr><td><a href="../{v["version"]}/">V{v["version"]}</a>{name(v)}<td>{v["date"]}'
                   f'<td>{"Published" if i == 0 else "Superseded"}<td>{formats(v, i)}' for i, v in enumerate(versions(doc)))
    if with_draft and template.kind(doc) not in ("release", "supplement"):
        draft = template.version(doc)
        rows += f'<tr><td><a href="../draft/">{draft}</a><td><td>{doc["status"]}, not a DASH-IF publication<td>HTML and PDF'
    return page(f"{template.label(doc)}: versions",
                f'<p><a href="../../">IOPv5 home</a></p><h1>{html.escape(template.label(doc))}: versions</h1>'
                f"<p>Each published version keeps its address for good. Cite a version with its address, for example "
                f"<code>https://dashif.org/IOPv5/{address(doc)}/&lt;version&gt;/#clause</code>.</p>"
                f"<table><tr><th>Version<th>Date<th>Status<th>Formats{rows}</table>")


def web_folder(doc: dict) -> str:
    """Folder of the web edition of doc on the site: part-7/5.1.0/ for a release, part-7/draft/ otherwise."""
    return f"{address(doc)}/{template.folder_name(doc)}/"


def target(doc: dict, released: set[str] | None) -> str:
    """Where a link to the web edition of doc goes: the web edition, the published PDF pages, or home."""
    if released is None or doc["folder"] in released:
        return web_folder(doc)
    return f"{address(doc)}/" if "published" in doc else f"#{template.anchor(doc)}"


def rewrite(text: str, up: str, docs: list[dict], released: set[str] | None = None, stable: bool = False) -> str:
    """Point links between the built files to the new addresses.

    stable: the page goes into a version folder and never changes (a release). Its links to other
    parts then use their stable address /part-N/#clause, as its PDF does, and not the folder of
    their present web edition: a draft/ folder goes away when the part is published or its draft
    withdrawn, and a link of a version folder must keep working.
    """
    for doc in docs:
        text = text.replace(f'href="{OLD_ADDRESS}{doc["folder"]}.html', f'href="{doc["folder"]}.html')
        if released is not None and doc["folder"] not in released:
            # Not released: the clause is not on the site, so the link goes to the document as a whole.
            text = re.sub(rf'href="{re.escape(doc["folder"])}\.html(?:#[^"]*)?"', f'href="{up}{target(doc, released)}"', text)
        text = text.replace(f'href="{doc["folder"]}.html', f'href="{up}{address(doc)}/' if stable else f'href="{up}{web_folder(doc)}')
        text = text.replace(f'href="index.html#{template.anchor(doc)}"', f'href="{up}{address(doc)}/versions/"')
        for item in versions(doc):
            text = text.replace(f'href="{html.escape(item["url"])}"', f'href="{up}{address(doc)}/{item["version"]}/"')
            text = text.replace(f">V{item['version']} (PDF)<", f">V{item['version']}<")
    return text.replace('href="index.html"', f'href="{up}"')


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def copy_resources(source: str, dist: Path, folder: Path) -> None:
    """Images and other files that the page uses, from the build into the folder of the page."""
    for _, quoted, bare in REF.findall(source):
        name = unquote(html.unescape(quoted or bare)).split("#")[0]
        if name and not re.match(r"\w+:|/|\.\.", name) and not name.endswith(".html") and (dist / name).is_file():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dist / name, folder / name)
    if template.has_diagrams(source):
        shutil.copy2(template.VENDOR / template.MERMAID, folder / template.MERMAID)


def one_pdf(doc: dict, where: Path) -> None:
    """A version folder holds one PDF: the published file of the catalogue (its SHA-256 is in parts.yaml).

    The web edition of a release offers the PDF that make_pdf.py printed next to the page. In the
    version folder the page links to the published file instead, and the print of the release job
    is left out: it was made later than the approved PDF (another build date and source commit), and
    nobody approved it.
    """
    name = doc["published"]["url"].rsplit("/", 1)[1]
    printed = where / f"{doc['folder']}.pdf"
    if not (where / name).is_file() or not printed.is_file():
        return
    page = where / "index.html"
    text = page.read_text(encoding="utf-8")
    write(page, text.replace(f'<span id="iop-pdf"><a href="{printed.name}">', f'<span id="iop-pdf"><a href="{html.escape(name)}">', 1))
    printed.unlink()


def content_id(doc: dict) -> dict[str, str]:
    """What a release of doc is made from: the Git ids of its sources and of the shared items."""
    items = [f"specs/{doc['folder']}", "specs/_boilerplate", "publication/parts.yaml", "publication/template"]
    return {i: template.git("rev-parse", f"HEAD:{i}") for i in items}


def text_of(sources: dict[str, str]) -> dict[str, str]:
    """The Git ids of the text of a release (specs/<part>, specs/_boilerplate) out of its release.json sources."""
    return {k: v for k, v in sources.items() if k.startswith("specs/")}


def same_tree(a: Path, b: Path) -> bool:
    files_a = sorted(p.relative_to(a).as_posix() for p in a.rglob("*") if p.is_file())
    files_b = sorted(p.relative_to(b).as_posix() for p in b.rglob("*") if p.is_file())
    return files_a == files_b and all(filecmp.cmp(a / f, b / f, shallow=False) for f in files_a)


def keep_supplements(site: Path, previous: Path, docs: list[dict], notes: list[str], problems: list[str]) -> None:
    """Supplement folders (part-N/<version>-html.<k>/) of the deployed site are immutable like version folders (S-5)."""
    listed = {(address(d), s) for d in docs for s in template.supplement_folders(d)}
    for old in sorted(p for p in previous.glob("*/*") if p.is_dir() and template.SUPPLEMENT.fullmatch(p.name)):
        key = (old.parent.name, old.name)
        new = site / key[0] / key[1]
        if key not in listed:
            problems.append(f"{key[0]}/{key[1]}/ is on the site, but parts.yaml no longer lists this HTML representation")
            continue
        made, kept = new / SUPPLEMENT, old / SUPPLEMENT
        if made.is_file() and kept.is_file():
            if text_of(json.loads(made.read_text(encoding="utf-8"))["sources"]) != text_of(json.loads(kept.read_text(encoding="utf-8"))["sources"]):
                problems.append(f"{key[0]}/{key[1]}/ is published already; a corrected HTML representation needs the next html.k")
        elif made.is_file():
            problems.append(f"{key[0]}/{key[1]}/ is on the site without {SUPPLEMENT}; it cannot be replaced")
        if new.exists() and not same_tree(new, old):
            notes.append(f"{key[0]}/{key[1]}/ kept as it is on the site")
        shutil.rmtree(new, ignore_errors=True)
        shutil.copytree(old, new)


def new_supplements(site: Path, previous: Path | None, docs: list[dict], problems: list[str]) -> None:
    """A supplement folder is added only for a version that is on the deployed site already (S-4)."""
    for doc in docs:
        for folder in template.supplement_folders(doc):
            if not (site / address(doc) / folder).is_dir():
                continue
            version = template.SUPPLEMENT.fullmatch(folder)[1]
            if previous is None or not (previous / address(doc) / version).is_dir():
                problems.append(f"{address(doc)}/{folder}/: version {version} is not on the deployed site, so it "
                                "has no published PDF to represent (a supplement needs --previous)")


def keep_versions(site: Path, previous: Path, docs: list[dict]) -> list[str]:
    """Version folders are immutable: copy those of the previous site, and refuse to change them.

    Returns notes on what was kept; raises Immutable if this release would change a version folder.
    """
    notes, problems = [], []
    listed = {(address(d), str(v["version"])) for d in docs for v in versions(d)}
    for old in sorted(p for p in previous.glob("*/*") if p.is_dir() and template.SEMVER.fullmatch(p.name)):
        key = (old.parent.name, old.name)
        new = site / key[0] / key[1]
        if key not in listed:
            problems.append(f"{key[0]}/{key[1]}/ is on the site, but parts.yaml no longer lists version {key[1]}")
            continue
        made = new / RELEASE
        if made.is_file() and (old / RELEASE).is_file():
            # A release of this version from HTML: allowed again only from exactly the same text (the sources
            # of the part and the shared text). The catalogue and the template change with every release; the
            # folder on the site is kept as it is anyway (found in the campaign 12 rehearsal: an approval of a
            # released part that stayed in approvals.yaml stopped every later release).
            if text_of(json.loads(made.read_text(encoding="utf-8"))["sources"]) != text_of(json.loads((old / RELEASE).read_text(encoding="utf-8"))["sources"]):
                problems.append(f"{key[0]}/{key[1]}/ is published already; changed sources need a new version number")
        elif made.is_file():
            problems.append(f"{key[0]}/{key[1]}/ is published already as PDF; it cannot be replaced by a new web edition")
        else:
            for pdf in new.glob("*.pdf") if new.is_dir() else []:
                if (old / pdf.name).is_file() and not filecmp.cmp(pdf, old / pdf.name, shallow=False):
                    problems.append(f"{key[0]}/{key[1]}/{pdf.name} differs from the published file")
        if new.exists() and not same_tree(new, old):
            notes.append(f"{key[0]}/{key[1]}/ kept as it is on the site")
        shutil.rmtree(new, ignore_errors=True)
        shutil.copytree(old, new)
    if any(template.supplement_folders(d) for d in docs) or any(
            template.SUPPLEMENT.fullmatch(p.name) for p in previous.glob("*/*") if p.is_dir()):
        keep_supplements(site, previous, docs, notes, problems)
    if problems:
        raise Immutable("\n".join(problems))
    return notes


def assemble(dist: Path, site: Path, pdfs: Path | None, released: set[str] | None = None,
             previous: Path | None = None, supplements: bool = False) -> list[str]:
    """released: folders whose web edition goes on the site; None = all (a preview).
    supplements: allow supplementary HTML representations (D4); off by default.

    Returns notes; raises Immutable if a version folder of the previous site would change.
    """
    data = template.catalogue()
    docs = data["parts"] + data["companions"]
    asked = [f"{address(d)}/{s}" for d in docs for s in template.supplement_folders(d)]
    if asked and not supplements:
        raise Immutable("parts.yaml lists HTML representations (" + ", ".join(asked) + "), but the supplementary-HTML "
                        "mechanism is off; it needs --supplements (docs/publication/supplementary-html-design.md)")
    write(site / "index.html", rewrite((dist / "index.html").read_text(encoding="utf-8"), "./", docs, released))
    shutil.copy2(dist / template.LOGO, site / template.LOGO)
    write(site / "404.html", page("Page not found", '<h1>Page not found</h1><p>See the <a href="/IOPv5/">list of all parts</a>.</p>'))
    for doc in docs:
        folder, here = doc["folder"], site / address(doc)
        web = released is None or folder in released
        if not web and "published" not in doc:
            # A draft that is not released: its stable address and the addresses in use before stay,
            # and lead to its row on the home page (a version folder may link to /part-N/).
            write(here / "index.html", forward(f"../#{template.anchor(doc)}", data["series"]))
            write(site / f"{folder}.html", forward(f"./#{template.anchor(doc)}", data["series"]))
            write(site / OLD_PREVIEW / f"{folder}.html", forward(f"../../#{template.anchor(doc)}", data["series"]))
            continue
        release = web and template.kind(doc) == "release"
        supplement = web and template.kind(doc) == "supplement"
        if web:
            source = (dist / f"{folder}.html").read_text(encoding="utf-8")
            where = here / template.folder_name(doc)
            write(where / "index.html", rewrite(source, "../../", docs, released, stable=release or supplement))
            copy_resources(source, dist, where)
            if release:
                write(where / RELEASE, json.dumps({"document": folder, "version": template.version(doc),
                                                   "commit": template.git("rev-parse", "HEAD"),
                                                   "sources": content_id(doc)}, indent=1) + "\n")
            if supplement:
                p = doc["published"]
                write(where / SUPPLEMENT, json.dumps({"document": folder, "represents": str(p["version"]),
                                                      "html": template.html_entry(p), "pdf": p["url"].rsplit("/", 1)[1],
                                                      "pdf_sha256": p.get("sha256", ""),
                                                      "commit": template.git("rev-parse", "HEAD"),
                                                      "sources": content_id(doc)}, indent=1, default=str) + "\n")
                supplement_pdf(doc, where)
        for item in versions(doc):
            pdf, name = item["url"], item["url"].rsplit("/", 1)[1]
            folder_v = here / str(item["version"])
            folder_v.mkdir(parents=True, exist_ok=True)
            if pdfs and (pdfs / name).is_file():
                shutil.copy2(pdfs / name, folder_v / name)
                pdf = name
            elif release and str(item["version"]) == template.version(doc) and (dist / f"{folder}.pdf").is_file():
                shutil.copy2(dist / f"{folder}.pdf", folder_v / name)   # the PDF made from this release
                pdf = name
            elif pdfs:
                raise SystemExit(f"{name} is not in {pdfs}")
            if not (release and str(item["version"]) == template.version(doc)):
                write(folder_v / "index.html", version_page(doc, item, pdf))
        if release:
            one_pdf(doc, where)
        write(here / "latest.js", latest_script(doc, supplements))
        latest = f"{doc['published']['version']}/" if "published" in doc else "draft/"
        clause = template.folder_name(doc) + "/" if web else latest
        write(here / "index.html", forward(latest, template.label(doc), clause))
        # Addresses in use before this structure existed.
        write(site / f"{folder}.html", forward(f"{address(doc)}/", template.label(doc), f"{address(doc)}/{clause}"))
        write(site / OLD_PREVIEW / f"{folder}.html", forward(f"../../{address(doc)}/{clause}", template.label(doc)))
    write(site / OLD_PREVIEW / "index.html", forward("../../", data["series"]))
    notes = keep_versions(site, previous, docs) if previous else []
    if asked:
        problems: list[str] = []
        new_supplements(site, previous, docs, problems)
        if problems:
            raise Immutable("\n".join(problems))
    # The version archives last: a version folder kept from the site as deployed may hold an HTML edition.
    for doc in docs:
        here = site / address(doc)
        if not here.is_dir() or not versions(doc) and (released is not None and doc["folder"] not in released):
            continue
        with_html = frozenset(str(v["version"]) for v in versions(doc) if (here / str(v["version"]) / RELEASE).is_file())
        shown = None
        if supplements:
            shown = {str(v["version"]): (f"{v['version']}-html.{e['k']}", str(e["date"])) for v in versions(doc)
                     if (e := template.html_entry(v)) and (here / f"{v['version']}-html.{e['k']}" / SUPPLEMENT).is_file()}
        write(here / "versions/index.html", history_page(doc, released is None or doc["folder"] in released, with_html, shown))
    return notes


def supplement_pdf(doc: dict, where: Path) -> None:
    """A supplement folder holds no PDF: its page links to the published PDF in the version folder (S-3)."""
    p = doc["published"]
    printed = where / f"{doc['folder']}.pdf"
    page = where / "index.html"
    text = page.read_text(encoding="utf-8")
    target = f"../{p['version']}/{html.escape(p['url'].rsplit('/', 1)[1])}"
    write(page, text.replace(f'<span id="iop-pdf"><a href="{printed.name}">', f'<span id="iop-pdf"><a href="{target}">', 1))
    printed.unlink(missing_ok=True)


FORWARD = re.compile(r"location\.replace\(\(location\.hash \? (\"[^\"]*\") : (\"[^\"]*\")\) \+ location\.hash\)")


def followed(target: Path, pages: dict[Path, str]) -> tuple[Path | None, bool]:
    """The page that a link with a #clause to target ends on, following forwarding pages as a browser
    does. The flag is False if a forward leads to an address with its own #part (the home page row of
    an unreleased draft): the browser lands on that page, but not on the clause."""
    for _ in range(5):
        m = FORWARD.search(pages.get(target, ""))
        if not m:
            return target, True
        dest, _, own = json.loads(m.group(1)).partition("#")
        target = (target.parent / unquote(dest)).resolve()
        if target.is_dir():
            target /= "index.html"
        if not target.is_file():
            return None, True
        if own:
            return target, False
    return None, True


def check(site: Path) -> list[str]:
    """Every relative link must lead to a file, and every #anchor in a link must exist.

    A link with a #clause to a forwarding page (for example ../../part-2/#clause) is checked where the
    forwarding ends."""
    site = site.resolve()
    problems: list[str] = []
    pages = {p.resolve(): p.read_text(encoding="utf-8") for p in site.rglob("*.html")}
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
                continue
            if anchor:
                target, exact = followed(target.resolve(), pages)
                if target is None:
                    problems.append(f"{path.relative_to(site)}: forwarding leads nowhere for {ref}")
                    continue
                if not exact:
                    continue
            if anchor and target in anchors and unquote(anchor) not in anchors[target]:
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
    ap.add_argument("--previous", type=Path, help="the site as deployed now; its version folders are kept unchanged")
    ap.add_argument("--supplements", action="store_true",
                    help="allow the supplementary HTML representations that parts.yaml lists (D4; off by default)")
    args = ap.parse_args()
    site = args.site.resolve()
    if site.exists() and any(site.iterdir()):
        print(f"{site} is not empty. Choose a new folder.", file=sys.stderr)
        return 2
    released = set(args.only.read_text(encoding="utf-8").split()) if args.only else None
    if released is not None:
        unknown = released - {d["folder"] for d in template.catalogue()["parts"] + template.catalogue()["companions"]}
        if unknown:
            print(f"--only: unknown folders: {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        if not released:
            print("--only: no web edition is released: a PDF-only release (home page and version pages)")
    try:
        notes = assemble(args.dist.resolve(), site, args.pdfs and args.pdfs.resolve(), released,
                         args.previous and args.previous.resolve(), args.supplements)
    except Immutable as stop:
        print(f"Published versions cannot change:\n{stop}", file=sys.stderr)
        return 1
    print("\n".join(notes))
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
