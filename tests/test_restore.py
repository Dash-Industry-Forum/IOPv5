"""Test publication/tools/restore_site.py with a small made-up site. Nothing is published.

    python tests/test_restore.py
"""
import hashlib
import io
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import restore_site  # noqa: E402

SITE = {"index.html": b"<p>home", "previews/x/Images/a.png": b"A", "previews/x/images/a.png": b"a"}


def archive(folder: Path, files: dict, extra: list | None = None) -> Path:
    path = folder / "site.tar.gz"
    with tarfile.open(path, "w:gz") as t:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        for info in extra or []:
            t.addfile(info)
    return path


class Restore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        lists = self.dir / "lists"
        lists.mkdir()
        (lists / "site-2000-01-01.sha256").write_text(
            "".join(f"{hashlib.sha256(d).hexdigest()}  {n}\n" for n, d in SITE.items()), encoding="utf-8")
        self.old, restore_site.LISTS = restore_site.LISTS, lists

    def tearDown(self):
        restore_site.LISTS = self.old
        self.tmp.cleanup()

    def found(self, files, extra=None):
        return restore_site.problems(restore_site.expected("site-2000-01-01"),
                                     restore_site.members(archive(self.dir, files, extra)))

    def test_exact_copy_passes(self):
        self.assertEqual(self.found(SITE), [])

    def test_wrong_archives_are_refused(self):
        self.assertIn("changed: index.html", self.found({**SITE, "index.html": b"<p>other"}))
        self.assertIn("not in the list: extra.html", self.found({**SITE, "extra.html": b""}))
        merged = {k: v for k, v in SITE.items() if "Images" not in k}           # what a Windows copy does
        self.assertIn("missing: previews/x/Images/a.png", self.found(merged))
        link = tarfile.TarInfo("index.html")
        link.type, link.linkname = tarfile.SYMTYPE, "/etc/passwd"
        with self.assertRaises(SystemExit):
            self.found({}, [link])
        with self.assertRaises(SystemExit):
            self.found({**SITE, "../evil": b"x"})

    def test_list_from_a_release_with_dot_slash(self):
        lists = restore_site.LISTS
        (lists / "site-2000-01-02.sha256").write_text(
            "".join(f"{hashlib.sha256(d).hexdigest()}  ./{n}\n" for n, d in SITE.items()), encoding="utf-8")
        self.assertEqual(restore_site.problems(restore_site.expected("site-2000-01-02"),
                                               restore_site.members(archive(self.dir, SITE))), [])

    def test_only_listed_names(self):
        for name in ("../x", "site-2000-01-01/../x", "other"):
            with self.assertRaises(SystemExit):
                restore_site.expected(name)

    def test_real_list_is_well_formed(self):

        restore_site.LISTS = self.old
        want = restore_site.expected("site-2026-08-13")
        self.assertEqual(len(want), 42)
        self.assertTrue(all(len(h) == 64 for h in want.values()))


if __name__ == "__main__":
    unittest.main()
