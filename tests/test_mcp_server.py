#!/usr/bin/env python3
"""Functional tests for mcp-server/server.py over the real MCP stdio transport.

Every tool is invoked through a client session. The server runs from a temporary
copy of the tracked files, so tools that write (builds, wrap_modals) cannot change
the working tree.

Usage:
    python tests/test_mcp_server.py -v
"""
from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

REPO = Path(__file__).resolve().parents[2]
PART = "part11-additional-technologies"   # smallest part
CALL_TIMEOUT = 120                        # a hanging tool must fail the test, not block it

READ_ONLY_CALLS = {
    "list_parts": ({}, "parts"),
    "list_documents": ({"part": PART}, "documents"),
    "search_iop": ({"query": "Scope", "limit": 2}, "hits"),
    "search_part": ({"part": PART, "query": "thumbnail"}, "hits"),
    "read_clause": ({"path": "README.md", "start_line": 1, "end_line": 2}, "text"),
    "read_open_issues": ({"part": PART}, None),
    "read_change_history": ({"part": PART}, None),
    "part_status_report": ({"part": PART}, None),
    "modal_keyword_report": ({"part": PART}, "files"),
    "search_rag_reports": ({"query": "Metanorma", "limit": 2}, "hits"),
    "metanorma_status": ({}, None),
    "generate_issue_seed": ({"part": PART, "topic": "Test"}, None),
    "find_broken_refs": ({}, "issues"),
    "git_status": ({}, "branch"),
}
BUILD_TOOLS = {"build_iop", "build_part", "build_and_validate_part", "build_publication_bundle",
               "validate_links", "wrap_modals"}


class McpServerTest(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory(prefix="iopv5-mcp-", ignore_cleanup_errors=True)
        cls.root = Path(cls.tmp.name) / "repo"
        listed = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=REPO, stdin=subprocess.DEVNULL, capture_output=True, check=True,
        ).stdout.decode("utf-8")
        for name in filter(None, listed.split("\0")):
            if (REPO / name).is_file():
                target = cls.root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(REPO / name, target)
        subprocess.run(["git", "init", "-q", "-b", "test"], cwd=cls.root, stdin=subprocess.DEVNULL, check=True)
        cls.specs = cls.root / "rag-authoring-starter" / "specs"
        cls.dist = cls.root / "rag-authoring-starter" / "dist"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    async def call(self, *calls: tuple[str, dict]) -> list[dict]:
        """Invoke tools in one session and return their decoded JSON results."""
        params = StdioServerParameters(command=sys.executable, args=[str(self.root / "mcp-server" / "server.py")])
        out = []
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            self.tools = {tool.name for tool in (await session.list_tools()).tools}
            for name, arguments in calls:
                result = await asyncio.wait_for(session.call_tool(name, arguments), CALL_TIMEOUT)
                self.assertFalse(result.isError, f"{name}: {result.content}")
                out.append(json.loads(result.content[0].text))
        return out

    async def test_read_only_tools(self) -> None:
        results = await self.call(*((n, a) for n, (a, _) in READ_ONLY_CALLS.items()))
        self.assertEqual(self.tools, set(READ_ONLY_CALLS) | BUILD_TOOLS, "a tool has no functional test")
        for (name, (_, key)), result in zip(READ_ONLY_CALLS.items(), results):
            with self.subTest(tool=name):
                self.assertNotIn("error", result)
                if key:
                    self.assertTrue(result[key] or name == "find_broken_refs", result)

    async def test_read_clause_stays_inside_repository(self) -> None:
        [result] = await self.call(("read_clause", {"path": "../outside.txt"}))
        self.assertIn("error", result)

    async def test_build_one_part(self) -> None:
        """Regression: builds hung because the child inherited the protocol stream."""
        built, combined, unknown = await self.call(
            ("build_part", {"part": PART}),
            ("build_and_validate_part", {"part": PART}),
            ("build_iop", {"part": "no-such-part"}),
        )
        self.assertEqual(built["returncode"], 0, built)
        self.assertGreater((self.dist / f"{PART}.html").stat().st_size, 10_000)
        self.assertEqual(combined["build"]["returncode"], 0, combined)
        self.assertEqual(combined["validate_links"]["returncode"], 0, combined)
        self.assertIn("error", unknown)

    async def test_failed_build_is_reported(self) -> None:
        source = self.specs / PART / f"{PART}.bs"
        original = source.read_bytes()
        try:
            source.write_bytes(original.replace(b"Group: dashif", b"Group: no-such-group"))
            self.assertNotEqual(source.read_bytes(), original)
            [result] = await self.call(("build_part", {"part": PART}))
        finally:
            source.write_bytes(original)
        self.assertNotEqual(result["returncode"], 0, result)
        self.assertIn("build failed", result["stdout"] + result["stderr"])

    async def test_full_builds_and_source_tools(self) -> None:
        parts = {p.name for p in self.specs.glob("part*")}
        everything, bundle, links, modals = await self.call(
            ("build_iop", {}), ("build_publication_bundle", {}), ("validate_links", {}), ("wrap_modals", {}))
        for result in (everything, bundle, links, modals):
            self.assertEqual(result["returncode"], 0, result)
        self.assertEqual({p.stem for p in self.dist.glob("part*.html")}, parts)
        self.assertEqual({p.stem for p in (self.root / "dist").glob("part*.html")}, parts)


if __name__ == "__main__":
    unittest.main()
