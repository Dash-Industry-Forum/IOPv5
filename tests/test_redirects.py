"""Check the prepared forwarding of superseded documents (publication/redirects/).

    python tests/test_redirects.py

Every target clause must exist in the source of its part, so that a renamed anchor in Part 2
or Part 4 is noticed before the forwarding is used. Nothing is deployed.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import make_redirect  # noqa: E402
import template  # noqa: E402

SPECS = sorted((ROOT / "publication" / "redirects").glob("*.yaml"))


def anchors(folder: str) -> list[str]:
    found = []
    for src in (ROOT / "specs" / folder).glob("*.md"):
        text = src.read_text(encoding="utf-8")
        found += re.findall(r"\{#([\w-]+)\}", text)
        found += [a or b for a, b in re.findall(r'\sid=(?:"([^"]+)"|([\w-]+))', text)]
    return found


class Redirects(unittest.TestCase):
    def test_targets_exist_once(self):
        self.assertTrue(SPECS)
        for path in SPECS:
            spec = make_redirect.load(path)
            for old, (number, anchor) in make_redirect.targets(spec).items():
                with self.subTest(file=path.name, anchor=old or "(default)"):
                    self.assertEqual(1, anchors(make_redirect.part(number)["folder"]).count(anchor))

    def test_timing_model_lists_all_its_anchors(self):
        spec = make_redirect.load(ROOT / "publication" / "redirects" / "timing-model.yaml")
        self.assertEqual(59, len(spec["anchors"]))     # all {#...} anchors of Guidelines-TimingModel 6202416

    def test_page_maps_every_anchor_to_a_permanent_address(self):
        site = template.catalogue()["site"]
        for path in SPECS:
            spec = make_redirect.load(path)
            page = make_redirect.page(spec)
            for old in spec["anchors"]:
                self.assertIn(f'"{old}": "{site}part-', page)
            self.assertIn('<meta name="robots" content="noindex">', page)


if __name__ == "__main__":
    unittest.main()
