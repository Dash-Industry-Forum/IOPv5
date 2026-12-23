"""The specification build must not depend on the RAG knowledge base (rag/).

Checked statically: no build or publication tool opens a path under rag/, and no Bikeshed source
includes a file from rag/. Prose that names a rag/ file is allowed (it is not read by the build).
A full check was done once by building with rag/ deleted: the outputs were byte-identical.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_REF = re.compile(r"""(?:["'](?:\./)?rag[/\\])|(?:/\s*["']rag["'])""")
INCLUDE = re.compile(r"""^\s*(?:path|Path)\s*:\s*\S*rag/|<pre\s+class=include[^>]*\brag/""", re.M)


class BuildIndependence(unittest.TestCase):
    def test_publication_tools_do_not_read_rag(self):
        offenders = []
        for py in sorted((ROOT / "publication" / "tools").glob("*.py")):
            for n, line in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
                if CODE_REF.search(line):
                    offenders.append(f"{py.relative_to(ROOT)}:{n}: {line.strip()}")
        self.assertEqual([], offenders)

    def test_bikeshed_sources_do_not_include_rag(self):
        offenders = []
        for src in sorted((ROOT / "specs").rglob("*")):
            if src.suffix in (".bs", ".md") and src.is_file():
                if INCLUDE.search(src.read_text(encoding="utf-8", errors="replace")):
                    offenders.append(str(src.relative_to(ROOT)))
        self.assertEqual([], offenders)


if __name__ == "__main__":
    unittest.main()
