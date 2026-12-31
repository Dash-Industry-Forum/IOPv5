"""Tests of the publication architecture (docs/publication/architecture.md). No build, no network.

    python tests/test_publication.py

- versions: each part has its own version line; development candidates are 5.x.y-draft.N;
- identity: drafts, errata candidates and unconfirmed web editions are marked as not being a
  DASH-IF publication and are not indexed; a release is not marked;
- legal notices: both variants of parts.yaml "legal", default the wording of the published PDFs;
- stable clause links: check_anchors.py finds removed anchors and accepts moved ones;
- version archives: a release cannot change a version folder that is on the site;
- supplementary HTML (D4): opt-in; unused, it changes no output; used, it adds a folder beside the
  version folder and changes no published file;
- separation: the publication tools name no path of the RAG or research material, and the
  template loads nothing from another server.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import assemble_site  # noqa: E402
import check_anchors  # noqa: E402
import check_pdf  # noqa: E402
import template  # noqa: E402

REAL = template.catalogue()


def doc(data: dict, folder: str) -> dict:
    return next(d for d in data["parts"] + data["companions"] if d["folder"] == folder)


class Catalogue:
    """Use a changed copy of parts.yaml inside a with block."""

    def __init__(self, change=None):
        self.data = copy.deepcopy(REAL)
        if change:
            change(self.data)

    def __enter__(self):
        self.saved = template.catalogue
        template.catalogue = lambda: self.data
        return self.data

    def __exit__(self, *_):
        template.catalogue = self.saved


def set_part7(**fields):
    def change(data):
        doc(data, "part07-video").update(fields)
    return change


class Versions(unittest.TestCase):
    def test_draft_of_a_part_never_published(self):
        for d in REAL["parts"]:
            if "published" not in d:
                revision = template.bs_metadata(d["folder"])["Revision"][0]
                self.assertRegex(revision, r"^0\.\d+$", d["folder"])
                self.assertEqual(template.version(d), f"5.0.0-draft.{int(revision.split('.')[1])}")
                self.assertEqual(template.kind(d), "candidate")

    def test_web_edition_keeps_the_published_version(self):
        part7 = doc(REAL, "part07-video")
        self.assertEqual(template.version(part7), str(part7["published"]["version"]))
        self.assertEqual(template.kind(part7), "web-edition")
        self.assertEqual(template.canonical(REAL, part7), "https://dashif.org/IOPv5/part-7/draft/")

    def test_errata_candidate(self):
        with Catalogue(set_part7(version="5.1.1-draft.1", status="Working Draft")) as data:
            part7 = doc(data, "part07-video")
            self.assertEqual(template.kind(part7), "candidate")
            self.assertEqual(template.identity(data, part7, "2026-12-25"), "DASH-IF IOP-7 V5.1.1-draft.1 (2026-12-25)")

    def test_release(self):
        with Catalogue(set_part7(status="Published")) as data:
            part7 = doc(data, "part07-video")
            self.assertEqual(template.kind(part7), "release")
            self.assertEqual(template.canonical(data, part7), "https://dashif.org/IOPv5/part-7/5.1.0/")

    def test_every_version_is_semver(self):
        for d in REAL["parts"]:
            for item in template.versions(d):
                self.assertRegex(str(item["version"]), template.SEMVER)
            self.assertRegex(template.version(d), template.SEMVER)

    def test_base_address(self):
        self.assertEqual(REAL["site"], "https://dashif.org/IOPv5/")
        for d in REAL["parts"]:
            self.assertEqual(template.permanent(REAL, d), f"https://dashif.org/IOPv5/part-{d['number']}/")


class Identity(unittest.TestCase):
    MARK = "not a DASH-IF publication"

    def header(self, change=None) -> str:
        with Catalogue(change):
            return template.header("part07-video")

    def test_candidate_is_marked_and_not_indexed(self):
        page = self.header(set_part7(version="5.1.1-draft.1", status="Working Draft"))
        self.assertIn("Development candidate — not a DASH-IF publication", page)
        self.assertIn('name="robots" content="noindex, nofollow"', page)
        self.assertRegex(page, r'@bottom-left \{ content: "Development candidate')   # the foot of every printed page
        self.assertIn('name="iop-kind" content="candidate"', page)

    def test_draft_part_is_marked(self):
        with Catalogue():
            page = template.header("part02-core-cmaf")
        self.assertIn("Development candidate — not a DASH-IF publication", page)
        self.assertIn("noindex", page)

    def test_web_edition_is_marked(self):
        page = self.header()
        self.assertIn(self.MARK, page)
        self.assertIn("noindex", page)

    def test_release_is_not_marked(self):
        page = self.header(set_part7(status="Published"))
        self.assertNotIn(self.MARK, page)
        self.assertNotIn("noindex", page)
        self.assertNotRegex(page, r'@bottom-left \{ content: "[^"]')
        self.assertIn('src="../latest.js"', page)              # says so when a newer version exists

    def test_release_is_dated_by_its_publication(self):
        # The cover of a release shows "5.1.0, published 24 November 2026"; the date that check_pdf.py
        # compares with the PDF must be the same, not the date of the last change of the sources.
        page = self.header(set_part7(status="Published"))
        published = str(doc(REAL, "part07-video")["published"]["date"])
        self.assertIn(f'name="iop-date" content="{published}"', page)
        self.assertIn(f"published {template.long_date(published)}", page)

    def test_one_font_stack(self):
        css = (template.TEMPLATE / "iop.css").read_text(encoding="utf-8")
        self.assertIn(f"--iop-font: {template.FONT};", css)
        self.assertIn(template.FONT, template.landing([]))
        self.assertIn(template.FONT, assemble_site.STYLE)

    def test_pdf_facts_are_read_in_either_attribute_order(self):
        page = ('<title>T  x</title><meta content="DASH-IF IOP-7 V5.1.0 (2026-11)" name="iop-identity">'
                '<meta name="iop-status" content="Published">')
        self.assertEqual(check_pdf.facts(page), {"identity": "DASH-IF IOP-7 V5.1.0 (2026-11)", "status": "Published", "title": "T x"})


class SeriesAndTitles(unittest.TestCase):
    """Editor decision D1: the series is "DASH-IF Interoperability Guidelines, Version 5" (IOPv5); a
    reproduction of a published edition keeps the series name and title printed in its PDF."""
    SERIES = "DASH-IF Interoperability Guidelines, Version 5"
    HISTORICAL = "DASH-IF Interoperability Points;"

    def test_series_name(self):
        self.assertEqual(REAL["series"], self.SERIES)

    def test_every_published_version_names_its_pdf_series_and_title(self):
        for d in REAL["parts"]:
            for item in template.versions(d):
                self.assertTrue(item.get("series") and item.get("title"), (d["folder"], item["version"]))
                if str(item["date"]) < "2027":                     # every version published before the decision
                    self.assertEqual(item["series"], self.HISTORICAL, (d["folder"], item["version"]))
        self.assertEqual(doc(REAL, "part05-ad-insertion")["published"]["title"], "Ad Insertion in DASH")
        self.assertEqual(doc(REAL, "part06-content-protection")["published"]["title"], "Content Protection")

    def test_web_edition_shows_the_historical_names(self):
        with Catalogue():
            page = template.header("part05-ad-insertion")
        self.assertIn(f'<p class="iop-series">{self.HISTORICAL}</p>', page)
        self.assertIn("Ad Insertion in DASH", page)
        cover = page.split('<header class="head iop-cover')[1].split("</header>")[0]
        self.assertNotIn("Content Replacement", cover)          # the navigation of the site keeps the present titles
        self.assertRegex(page, r"<title>DASH-IF IOP-5 Part 5: Ad Insertion in DASH \[")

    def test_release_of_a_published_version_shows_the_historical_names(self):
        with Catalogue(set_part7(status="Published")):
            page = template.header("part07-video")
        self.assertIn(f'<p class="iop-series">{self.HISTORICAL}</p>', page)

    def test_new_documents_use_the_series_name(self):
        with Catalogue(set_part7(version="5.2.0-draft.1", status="Working Draft")):
            for folder in ("part02-core-cmaf", "part07-video", "part13-feature-inventory"):
                self.assertIn(f'<p class="iop-series">{self.SERIES}</p>', template.header(folder), folder)
        home = template.landing([], release=True)
        self.assertIn(f"<h1>{self.SERIES}</h1>", home)
        self.assertIn("Published as “Ad Insertion in DASH”", home)

    def test_version_page_names_the_document_as_its_pdf(self):
        part5 = doc(REAL, "part05-ad-insertion")
        page = assemble_site.version_page(part5, part5["published"], "x.pdf")
        self.assertIn("<h1>Part 5: Ad Insertion in DASH</h1>", page)
        self.assertIn(f"<p>{self.HISTORICAL}</p>", page)

    def test_cover_elements_follow_the_pdfs(self):
        # Decision Q8.4: Part 6 5.1.0 is dated 2025-12-08. Part 8 5.1.0 and Part 10 5.0.0 carry no designation.
        self.assertEqual(str(doc(REAL, "part06-content-protection")["published"]["date"]), "2025-12-08")
        for folder in ("part08-audio", "part10-events"):
            self.assertNotIn("designation", doc(REAL, folder)["published"], folder)


class Legal(unittest.TestCase):
    SHARED = (template.BOILERPLATE / "ipr.inc.md").read_text(encoding="utf-8")

    def test_default_is_the_published_wording(self):
        self.assertEqual(template.legal(REAL), {"ipr_address": "published", "cover_notice": "published"})
        part7, part6, part2 = (doc(REAL, f) for f in ("part07-video", "part06-content-protection", "part02-core-cmaf"))
        self.assertEqual(template.ipr_address(REAL, part7), "http://dashif.org/")
        self.assertEqual(template.ipr_address(REAL, part6), "https://www.dashif.org/")
        self.assertIsNone(template.ipr_address(REAL, part2))
        text = template.ipr(self.SHARED, "http://dashif.org/")
        self.assertIn("IPR Policy can be obtained at [http://dashif.org/](http://dashif.org/)", text)
        self.assertEqual(len(text.split("https://www.dashif.org/")), len(self.SHARED.split("https://www.dashif.org/")) - 2)

    def test_cover_notice_of_the_published_pdf(self):
        notice = template.cover_notice(REAL, doc(REAL, "part07-video"))
        for words in ("3855 SW 153rd Dr.", "Important notice", "http://www.dashif.org/guidelines"):
            self.assertIn(words, notice)
        self.assertEqual(template.designation(REAL, doc(REAL, "part07-video")), "TECHNICAL SPECIFICATION")
        self.assertEqual(template.designation(REAL, doc(REAL, "part10-events")), "")
        self.assertEqual(template.cover_notice(REAL, doc(REAL, "part02-core-cmaf")), "")
        self.assertEqual(template.designation(REAL, doc(REAL, "part02-core-cmaf")), "")

    def test_other_variant(self):
        with Catalogue(lambda d: d.update(legal={"ipr_address": "harmonised", "cover_notice": "none"})) as data:
            part7 = doc(data, "part07-video")
            self.assertIsNone(template.ipr_address(data, part7))
            self.assertEqual(template.cover_notice(data, part7), "")
            self.assertEqual(template.designation(data, part7), "")
            self.assertEqual(template.ipr(self.SHARED, None).count("https://www.dashif.org/"), self.SHARED.count("https://www.dashif.org/"))

    def test_unknown_variant_is_refused(self):
        with self.assertRaises(ValueError):
            template.legal({"legal": {"ipr_address": "something else"}})


class Anchors(unittest.TestCase):
    OLD = '<h2 id="scope">S</h2><h3 id="hdr">H</h3><dfn id="term-x">x</dfn><table id="tab-1"></table><h3 id="ref-for-x">r</h3>'

    def test_stable_anchors_only(self):
        self.assertEqual(check_anchors.anchors(self.OLD), {"scope", "hdr", "term-x", "tab-1"})

    def test_removed_anchor_is_found(self):
        new = '<h2 id="scope">S</h2><h3 id="hdr-new">H</h3><dfn id="term-x">x</dfn><table id="tab-1"></table>'
        self.assertEqual(check_anchors.removed(check_anchors.anchors(self.OLD), new, {}), (["hdr"], []))

    def test_moved_or_kept_anchor_is_accepted(self):
        new = '<h2 id="scope">S</h2><h3 id="hdr-new">H</h3><dfn id="term-x">x</dfn><table id="tab-1"></table>'
        self.assertEqual(check_anchors.removed(check_anchors.anchors(self.OLD), new, {"hdr": "hdr-new"}), ([], []))
        kept = new + '<span id="hdr"></span>'
        self.assertEqual(check_anchors.removed(check_anchors.anchors(self.OLD), kept, {}), ([], []))

    def test_move_to_nowhere_is_found(self):
        new = '<h2 id="scope">S</h2><dfn id="term-x">x</dfn><table id="tab-1"></table>'
        self.assertEqual(check_anchors.removed(check_anchors.anchors(self.OLD), new, {"hdr": "gone"}), ([], ["hdr -> gone"]))

    def test_baselines_exist_for_published_parts(self):
        for d in REAL["parts"]:
            baseline = check_anchors.BASELINES / f"{d['folder']}.txt"
            self.assertEqual(baseline.is_file(), "published" in d, d["folder"])

    def test_moved_map_is_written_into_the_page(self):
        with tempfile.TemporaryDirectory() as folder:
            saved = template.PUBLICATION
            (Path(folder) / "anchors").mkdir()
            (Path(folder) / "anchors" / "moved.yaml").write_text("part07-video: {old-id: new-id}\n", encoding="utf-8")
            template.PUBLICATION = Path(folder)
            try:
                self.assertEqual(template.moved_anchors("part07-video"), {"old-id": "new-id"})
            finally:
                template.PUBLICATION = saved


class Archive(unittest.TestCase):
    """assemble_site.py with --previous: version folders never change."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.dist = self.tmp / "dist"
        self.dist.mkdir()
        (self.dist / "index.html").write_text(template.landing(["part07-video"], "Not released yet", release=True), encoding="utf-8")
        shutil.copy2(template.TEMPLATE / template.LOGO, self.dist / template.LOGO)
        (self.dist / "part07-video.html").write_text('<meta content="x" name="iop-identity"><h2 id="scope">Part 7</h2>', encoding="utf-8")
        self.released = {"part07-video"}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pdfs(self, name: str, changed: str = "") -> Path:
        folder = self.tmp / name
        folder.mkdir()
        for d in REAL["parts"]:
            for item in template.versions(d):
                file = item["url"].rsplit("/", 1)[1]
                (folder / file).write_bytes(f"PDF {file}{changed if file.startswith('DASH-IF-IOP-Part-7') else ''}".encode())
        return folder

    def site(self, name: str, pdfs: Path | None = None, previous: Path | None = None) -> Path:
        out = self.tmp / name
        assemble_site.assemble(self.dist, out, pdfs, self.released, previous)
        return out

    def test_unchanged_release_keeps_the_archive(self):
        pdfs = self.pdfs("pdfs")
        first = self.site("first", pdfs)
        second = self.site("second", pdfs, previous=first)
        for folder in [p for p in first.glob("*/*") if template.SEMVER.fullmatch(p.name)]:
            self.assertTrue(assemble_site.same_tree(folder, second / folder.relative_to(first)), folder)
        self.assertEqual(assemble_site.check(second), [])

    def test_version_page_does_not_name_the_latest_version(self):
        first = self.site("first", self.pdfs("pdfs"))
        old = (first / "part-7/5.0.0/index.html").read_text(encoding="utf-8")
        self.assertNotIn("5.1.0", old)                        # the notice comes from latest.js
        self.assertIn('"5.1.0"', (first / "part-7/latest.js").read_text(encoding="utf-8"))

    def test_changed_pdf_is_refused(self):
        first = self.site("first", self.pdfs("pdfs"))
        with self.assertRaises(assemble_site.Immutable):
            self.site("second", self.pdfs("pdfs2", changed=" changed"), previous=first)

    def test_version_missing_from_the_catalogue_is_refused(self):
        first = self.site("first", self.pdfs("pdfs"))
        shutil.copytree(first / "part-7/5.1.0", first / "part-7/5.9.9")
        with self.assertRaises(assemble_site.Immutable):
            self.site("second", self.pdfs("pdfs2"), previous=first)

    def test_release_goes_to_its_version_folder(self):
        with Catalogue(set_part7(status="Published")):
            first = self.site("first")
            self.assertFalse((first / "part-7/draft").exists())
            self.assertIn("iop-identity", (first / "part-7/5.1.0/index.html").read_text(encoding="utf-8"))
            made = json.loads((first / "part-7/5.1.0/release.json").read_text(encoding="utf-8"))
            self.assertEqual(made["version"], "5.1.0")
            # The same sources again: allowed, and the folder stays as it was.
            self.site("second", previous=first)
            # The same text with another catalogue or template (every later release changes parts.yaml): allowed,
            # and the folder on the site is kept byte for byte.
            kept = (first / "part-7/5.1.0/release.json").read_text(encoding="utf-8")
            other = json.loads(kept)
            other["sources"]["publication/parts.yaml"] = "1" * 40
            other["sources"]["publication/template"] = "2" * 40
            (first / "part-7/5.1.0/release.json").write_text(json.dumps(other), encoding="utf-8")
            fourth = self.site("fourth", previous=first)
            self.assertTrue(assemble_site.same_tree(first / "part-7/5.1.0", fourth / "part-7/5.1.0"))
            (first / "part-7/5.1.0/release.json").write_text(kept, encoding="utf-8")
            # Other sources for the same version: refused.
            made["sources"]["specs/part07-video"] = "0" * 40
            (first / "part-7/5.1.0/release.json").write_text(json.dumps(made), encoding="utf-8")
            with self.assertRaises(assemble_site.Immutable):
                self.site("third", previous=first)

    def test_release_folder_has_one_pdf(self):
        # The page of a release offers the published PDF of the catalogue, not a print of the release job.
        (self.dist / "part07-video.pdf").write_bytes(b"PDF printed by the release job")
        page = (self.dist / "part07-video.html").read_text(encoding="utf-8")
        (self.dist / "part07-video.html").write_text(page + '<span id="iop-pdf"><a href="part07-video.pdf">PDF</a></span>', encoding="utf-8")
        with Catalogue(set_part7(status="Published")):
            out = self.site("first", self.pdfs("pdfs"))
        folder = out / "part-7/5.1.0"
        self.assertEqual(sorted(p.name for p in folder.glob("*.pdf")), ["DASH-IF-IOP-Part-7-v5.1.0-Video.pdf"])
        self.assertIn('<span id="iop-pdf"><a href="DASH-IF-IOP-Part-7-v5.1.0-Video.pdf">PDF</a>', (folder / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(assemble_site.check(out), [])

    def test_release_links_other_parts_by_their_stable_address(self):
        # A version folder never changes, so its links must outlive the draft/ folders of other parts.
        (self.dist / "part07-video.html").write_text(
            '<meta content="x" name="iop-identity"><h2 id="scope">Part 7</h2><a href="part02-core-cmaf.html#timing">Part 2</a>', encoding="utf-8")
        (self.dist / "part02-core-cmaf.html").write_text('<meta content="x" name="iop-identity"><h2 id="timing">Timing</h2>', encoding="utf-8")
        with Catalogue(set_part7(status="Published")):
            self.released = {"part07-video", "part02-core-cmaf"}
            first = self.site("first", self.pdfs("pdfs"))
            page = (first / "part-7/5.1.0/index.html").read_text(encoding="utf-8")
            self.assertIn('href="../../part-2/#timing"', page)
            self.assertNotIn("part-2/draft/", page)
            self.assertEqual(assemble_site.check(first), [])
            # The Part 2 draft is withdrawn: the kept version folder still links to a page that exists.
            self.released = {"part07-video"}
            second = self.site("second", self.pdfs("pdfs2"), previous=first)
            self.assertFalse((second / "part-2/draft").exists())
            self.assertTrue((second / "part-2/index.html").is_file())
            self.assertEqual(assemble_site.check(second), [])

    def test_clause_behind_a_forwarding_page_is_checked(self):
        (self.dist / "part07-video.html").write_text(
            '<meta content="x" name="iop-identity"><h2 id="scope">Part 7</h2><a href="part02-core-cmaf.html#gone">Part 2</a>', encoding="utf-8")
        (self.dist / "part02-core-cmaf.html").write_text('<meta content="x" name="iop-identity"><h2 id="timing">Timing</h2>', encoding="utf-8")
        with Catalogue(set_part7(status="Published")):
            self.released = {"part07-video", "part02-core-cmaf"}
            found = assemble_site.check(self.site("first", self.pdfs("pdfs")))
        self.assertEqual(found, [f"{Path('part-7/5.1.0/index.html')}: no anchor for ../../part-2/#gone"])

    def test_pdf_only_version_is_recorded(self):
        # D3: a published part whose web edition is not released is published with its PDF only, and
        # its version archive says that the HTML edition is missing.
        self.released = {"part07-video"}
        out = self.site("first", self.pdfs("pdfs"))
        self.assertFalse((out / "part-5/draft").exists())
        self.assertEqual(sorted(p.name for p in (out / "part-5/5.0.0").iterdir()), ["DASH-IF-IOP-Part5-v5.0.0.pdf", "index.html"])
        history = (out / "part-5/versions/index.html").read_text(encoding="utf-8")
        self.assertIn("PDF only; no HTML edition", history)
        self.assertNotIn("../draft/", history)
        self.assertEqual(assemble_site.check(out), [])

    def test_release_without_any_web_edition(self):
        # D3: the first release may carry the published PDFs only, with no web edition at all.
        (self.dist / "index.html").write_text(template.landing([], "Not released yet", release=True), encoding="utf-8")
        self.released = set()
        out = self.site("first", self.pdfs("pdfs"))
        self.assertEqual(sorted(p.relative_to(out).as_posix() for p in out.glob("*/draft")), [])
        for d in REAL["parts"]:
            for item in template.versions(d):
                self.assertTrue((out / template.address(d) / str(item["version"]) / "index.html").is_file())
        self.assertNotIn("PDF and HTML", (out / "part-7/versions/index.html").read_text(encoding="utf-8"))
        self.assertEqual(assemble_site.check(out), [])

    def test_version_archive_knows_the_kept_html_editions(self):
        with Catalogue(set_part7(status="Published")):
            first = self.site("first", self.pdfs("pdfs"))
            self.assertIn("V5.1.0</a><td>2026-11-24<td>Published<td>PDF and HTML",
                          (first / "part-7/versions/index.html").read_text(encoding="utf-8"))
        # The next release has no web edition of Part 7, but the kept folder of 5.1.0 still holds one.
        self.released = {"part02-core-cmaf"}
        (self.dist / "part02-core-cmaf.html").write_text('<meta content="x" name="iop-identity"><h2 id="t">T</h2>', encoding="utf-8")
        second = self.site("second", self.pdfs("pdfs2"), previous=first)
        history = (second / "part-7/versions/index.html").read_text(encoding="utf-8")
        self.assertIn("V5.1.0</a><td>2026-11-24<td>Published<td>PDF and HTML", history)
        self.assertIn("V5.0.0</a><td>2022-05-31<td>Superseded<td>PDF only; no HTML edition", history)

    def test_web_edition_over_a_pdf_version_is_refused(self):
        first = self.site("first", self.pdfs("pdfs"))
        with Catalogue(set_part7(status="Published")):
            with self.assertRaises(assemble_site.Immutable):
                self.site("second", previous=first)


def with_html(k: int = 1, status: str = "Published"):
    """Part 5 5.0.0 (published as PDF only) gets the confirmed HTML representation number k (D4)."""
    def change(data):
        part5 = doc(data, "part05-ad-insertion")
        part5["status"] = status
        part5["published"]["html"] = {"k": k, "date": "2027-02-01", "reference": "test"}
    return change


def tree_digest(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


class Supplements(unittest.TestCase):
    """Supplementary HTML representation of a version published as PDF only (editor decision D4,
    docs/publication/supplementary-html-design.md): opt-in, never changes a published file."""

    setUp, tearDown, pdfs = Archive.setUp, Archive.tearDown, Archive.pdfs

    def make(self, name: str, pdfs: Path | None = None, previous: Path | None = None, supplements: bool = False) -> Path:
        out = self.tmp / name
        assemble_site.assemble(self.dist, out, pdfs, self.released, previous, supplements)
        return out

    def part5_page(self, text: str = "Part 5") -> None:
        (self.dist / "part05-ad-insertion.html").write_text(
            f'<meta content="x" name="iop-identity"><h2 id="scope">{text}</h2>'
            '<span id="iop-pdf"><a href="part05-ad-insertion.pdf">PDF</a></span>', encoding="utf-8")
        (self.dist / "part05-ad-insertion.pdf").write_bytes(b"PDF printed from the page")

    def first_release(self) -> Path:
        """The first release: Part 7 with its web edition, Part 5 as PDF only."""
        self.released = {"part07-video"}
        return self.make("first", self.pdfs("pdfs"))

    def test_the_catalogue_lists_no_representation(self):
        self.assertEqual([s for d in REAL["parts"] + REAL["companions"] for s in template.supplement_folders(d)], [])
        self.assertNotIn("supplement", {template.kind(d) for d in REAL["parts"] + REAL["companions"]})

    def test_unused_mechanism_changes_nothing(self):
        # The first release, a PDF-only release and a preview are byte for byte the same with the option on or off.
        pdfs = self.pdfs("pdfs")
        for d in REAL["parts"] + REAL["companions"]:                         # a preview has every page
            if not (self.dist / f"{d['folder']}.html").is_file():
                (self.dist / f"{d['folder']}.html").write_text(f'<h2 id="scope">{d["folder"]}</h2>', encoding="utf-8")
        for n, released in enumerate([{"part07-video"}, set(), None]):
            self.released = released
            off = self.make(f"off{n}", pdfs)
            on = self.make(f"on{n}", pdfs, supplements=True)
            self.assertEqual(tree_digest(off), tree_digest(on), released)
            again = self.make(f"again{n}", pdfs, previous=off, supplements=True)
            self.assertEqual(tree_digest(self.make(f"again-off{n}", pdfs, previous=off)), tree_digest(again), released)

    def test_header_is_unchanged_without_a_representation(self):
        for d in REAL["parts"] + REAL["companions"]:
            self.assertNotEqual(template.kind(d), "supplement")
            self.assertNotIn("-html.", template.canonical(REAL, d))

    def test_entry_without_the_option_is_refused(self):
        first = self.first_release()
        self.part5_page()
        self.released = {"part05-ad-insertion"}
        with Catalogue(with_html()):
            with self.assertRaises(assemble_site.Immutable):
                self.make("second", self.pdfs("pdfs2"), previous=first)

    def test_supplement_is_added_beside_the_unchanged_version_folder(self):
        first = self.first_release()
        before = tree_digest(first)
        self.part5_page()
        self.released = {"part05-ad-insertion"}
        with Catalogue(with_html()):
            second = self.make("second", self.pdfs("pdfs2"), previous=first, supplements=True)
            self.assertEqual(tree_digest(first), before)                       # the deployed site is only read
            for folder in [p for p in first.glob("*/*") if template.SEMVER.fullmatch(p.name)]:
                self.assertEqual(tree_digest(folder), tree_digest(second / folder.relative_to(first)), folder)
            here = second / "part-5/5.0.0-html.1"
            made = json.loads((here / "supplement.json").read_text(encoding="utf-8"))
            self.assertEqual((made["represents"], made["pdf"]), ("5.0.0", "DASH-IF-IOP-Part5-v5.0.0.pdf"))
            self.assertEqual(sorted(p.name for p in here.iterdir()), ["index.html", "supplement.json"])   # no PDF of its own
            self.assertIn('<a href="../5.0.0/DASH-IF-IOP-Part5-v5.0.0.pdf">', (here / "index.html").read_text(encoding="utf-8"))
            self.assertIn('href="../5.0.0-html.1/">HTML representation</a> added 2027-02-01',
                          (second / "part-5/versions/index.html").read_text(encoding="utf-8"))
            self.assertIn('window.IOP_HTML = {"5.0.0": "5.0.0-html.1"}', (second / "part-5/latest.js").read_text(encoding="utf-8"))
            self.assertIn('"5.0.0-html.1/"', (second / "part-5/index.html").read_text(encoding="utf-8"))   # #clause links
            self.assertFalse((second / "part-5/draft").exists())
            self.assertEqual(assemble_site.check(second), [])

    def test_first_release_cannot_carry_a_supplement(self):
        self.part5_page()
        self.released = {"part05-ad-insertion"}
        with Catalogue(with_html()):
            with self.assertRaises(assemble_site.Immutable):
                self.make("first", self.pdfs("pdfs"), supplements=True)

    def test_deployed_supplement_is_immutable(self):
        first = self.first_release()
        self.part5_page()
        self.released = {"part05-ad-insertion"}
        with Catalogue(with_html()):
            second = self.make("second", self.pdfs("pdfs2"), previous=first, supplements=True)
            third = self.make("third", self.pdfs("pdfs3"), previous=second, supplements=True)
            self.assertEqual(tree_digest(second / "part-5/5.0.0-html.1"), tree_digest(third / "part-5/5.0.0-html.1"))
            # Other sources for the same representation: refused; a correction is the next html.k.
            made = json.loads((second / "part-5/5.0.0-html.1/supplement.json").read_text(encoding="utf-8"))
            made["sources"]["specs/part05-ad-insertion"] = "0" * 40
            (second / "part-5/5.0.0-html.1/supplement.json").write_text(json.dumps(made), encoding="utf-8")
            with self.assertRaises(assemble_site.Immutable):
                self.make("fourth", self.pdfs("pdfs4"), previous=second, supplements=True)
        # The catalogue drops the representation that is on the site: refused.
        self.released = {"part07-video"}
        with self.assertRaises(assemble_site.Immutable):
            self.make("fifth", self.pdfs("pdfs5"), previous=third)

    def test_corrected_representation_gets_its_own_folder(self):
        first = self.first_release()
        self.part5_page()
        self.released = {"part05-ad-insertion"}
        with Catalogue(with_html(1)):
            second = self.make("second", self.pdfs("pdfs2"), previous=first, supplements=True)
        self.part5_page("Part 5, corrected representation")
        with Catalogue(with_html(2)):
            third = self.make("third", self.pdfs("pdfs3"), previous=second, supplements=True)
            self.assertEqual(tree_digest(second / "part-5/5.0.0-html.1"), tree_digest(third / "part-5/5.0.0-html.1"))
            self.assertIn("corrected", (third / "part-5/5.0.0-html.2/index.html").read_text(encoding="utf-8"))
            self.assertEqual(tree_digest(second / "part-5/5.0.0"), tree_digest(third / "part-5/5.0.0"))
            self.assertEqual(assemble_site.check(third), [])

    def test_cover_of_a_supplement(self):
        with Catalogue(with_html()) as data:
            page = template.header("part05-ad-insertion")
            self.assertEqual(template.canonical(data, doc(data, "part05-ad-insertion")), "https://dashif.org/IOPv5/part-5/5.0.0-html.1/")
        self.assertIn('name="iop-kind" content="supplement"', page)
        self.assertIn("HTML representation of the published version 5.0.0", page)
        self.assertIn("is the DASH-IF specification", page)
        self.assertNotIn("not a DASH-IF publication", page)
        self.assertIn('name="iop-identity" content="DASH-IF IOP-5 V5.0.0 (2021-11)"', page)

    def test_deployed_site_check_knows_the_supplement_folders(self):
        import check_deployed
        self.assertFalse(any("-html." in f for f in check_deployed.version_folders()))
        with Catalogue(with_html()):
            self.assertIn("part-5/5.0.0-html.1", check_deployed.version_folders())

    def test_malformed_entry_is_refused(self):
        def bad(data):
            doc(data, "part05-ad-insertion")["published"]["html"] = {"k": 0}
        with Catalogue(bad) as data:
            with self.assertRaises(ValueError):
                template.supplement_folders(doc(data, "part05-ad-insertion"))


class Tracked(unittest.TestCase):
    """Everything the template reads must be in Git, or a clean checkout cannot build.

    specs/_boilerplate/cover-notice.html once matched the ignore rule specs/**/*.html and was never
    committed; the build passed only in the worktree that had the file.
    """

    REQUIRED = [template.BOILERPLATE / "ipr.inc.md", template.BOILERPLATE / "cover-notice.html",
                template.TEMPLATE / "iop.css", template.TEMPLATE / "iop.js", template.TEMPLATE / template.LOGO,
                template.VENDOR / template.MERMAID, template.VENDOR / "SHA256SUMS", template.PUBLICATION / "parts.yaml",
                template.PUBLICATION / "anchors" / "moved.yaml"]

    @staticmethod
    def tracked(*folders: str) -> set[str]:
        out = subprocess.run(["git", "ls-files", "--", *folders], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        return set(out.splitlines())

    @unittest.skipUnless((ROOT / ".git").exists(), "needs a Git checkout")
    def test_required_files_are_in_git(self):
        names = self.tracked("specs/_boilerplate", "publication")
        missing = [p.relative_to(ROOT).as_posix() for p in self.REQUIRED if p.relative_to(ROOT).as_posix() not in names]
        self.assertEqual(missing, [], "required by the publication build but not in Git")

    @unittest.skipUnless((ROOT / ".git").exists(), "needs a Git checkout")
    def test_no_untracked_file_in_the_shared_folders(self):
        """A file on disk in these folders that Git does not track would be missing from a clean checkout."""
        names = self.tracked("specs/_boilerplate", "publication/template", "publication/anchors", "publication/parts.yaml")
        on_disk = [p.relative_to(ROOT).as_posix() for folder in (template.BOILERPLATE, template.TEMPLATE, template.PUBLICATION / "anchors")
                   for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        self.assertEqual(sorted(set(on_disk) - names), [])

    def test_anchor_baselines_are_in_git(self):
        if not (ROOT / ".git").exists():
            self.skipTest("needs a Git checkout")
        names = self.tracked("publication/anchors")
        for d in REAL["parts"]:
            if "published" in d:
                self.assertIn(f"publication/anchors/{d['folder']}.txt", names)


class Separation(unittest.TestCase):
    PATHS = re.compile(r"""["'](?:\./)?(?:rag|archive|research|dist-validation|rag-authoring-starter)[/\\]|_assets""")

    def test_tools_name_no_rag_or_research_path(self):
        found = []
        for py in sorted((ROOT / "publication" / "tools").glob("*.py")):
            if py.name == "check_independence.py":                 # the check names what it forbids
                continue
            for n, line in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
                if self.PATHS.search(line):
                    found.append(f"{py.name}:{n}: {line.strip()}")
        self.assertEqual(found, [])

    def test_sources_include_nothing_from_rag(self):
        include = re.compile(r"""^\s*path\s*:\s*\S*(?:rag|archive)/|<pre\s+class=include[^>]*\b(?:rag|archive)/""", re.M | re.I)
        found = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "specs").rglob("*"))
                 if p.suffix in (".bs", ".md") and include.search(p.read_text(encoding="utf-8", errors="replace"))]
        self.assertEqual(found, [])

    def test_template_loads_nothing_from_another_server(self):
        for path in (template.TEMPLATE / "iop.js", template.TEMPLATE / "iop.css", ROOT / "publication/tools/template.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?:import\(|src=|url\()\s*['\"]?https?://", path.name)
        self.assertNotIn("cdn.", template.MERMAID)

    def test_independence_check_knows_what_is_forbidden(self):
        import check_independence as ci
        out = ROOT / "scratch-out"
        self.assertFalse(ci.forbidden(str(ROOT / "specs/part07-video/part07-video.bs"), out))
        self.assertFalse(ci.forbidden(str(ROOT / "publication/parts.yaml"), out))
        self.assertFalse(ci.forbidden(str(out / "part07-video.html"), out))
        for path in ("rag/reports/x.md", "archive/x.pdf", "dist-validation/x", "docs/editor-candidate/x.md", "tools/x.py"):
            self.assertTrue(ci.forbidden(str(ROOT / path), out), path)
        self.assertTrue(ci.forbidden(str(ROOT.parent / "_assets" / "iopv5" / "x.pdf"), out))

    def test_vendored_files_match_their_checksums(self):
        sums = (template.VENDOR / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        listed = dict(reversed(line.split("  ")) for line in sums if line.strip())
        self.assertIn(template.MERMAID, listed)
        for name, digest in listed.items():
            self.assertEqual(hashlib.sha256((template.VENDOR / name).read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
