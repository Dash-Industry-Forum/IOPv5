#!/usr/bin/env python3
"""Requirement identifiers of Part 2 stay stable when the text is reorganised.

Each test edits a temporary copy of the Part 2 source and of
docs/reconciliation/part02/requirements.yaml, then runs the generic inventory tool
(tools/reconciliation/requirements_inventory.py, part `part02`) on it. The generic tool has
its own tests on a small fixture (tests/test_requirements_inventory.py); these run the same
cases on the real Part 2 text:

* a clause moves: every identifier keeps its sentence; nothing is added;
* a sentence moves to another clause: `check` reports the move, `register` records the
  new clause, the identifier stays;
* a new requirement is inserted: it gets the next free identifier, the others keep theirs;
* a sentence is reworded: `check` fails, `rebind` keeps the identifier and its history;
* the same text in two clauses: the identifiers follow the clause, not the order;
* a sentence is copied into another clause, or a clause anchor is renamed: the existing
  identifiers stay, only the copy gets a new one;
* a retired sentence reappears: it gets a new identifier (identifiers are never reused);
* the same text twice in one clause: an error.

It also checks the accounting from the baseline (commit 3cbcab9) to the active requirements:
every baseline sentence has exactly one identifier, and
docs/reconciliation/part02/baseline-reconciliation.md (written by
tools/reconciliation/part02_baseline.py) is up to date. That needs the git
history (in CI: checkout with fetch-depth 0).

Usage:
    python tests/test_part02_inventory.py
"""
from __future__ import annotations

import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "reconciliation"))
import part02_baseline as baseline  # noqa: E402
import requirements_inventory  # noqa: E402


class Inventory:
    """The generic tool on part02, with the specification and inventory files replaceable."""

    def __init__(self):
        self.part = requirements_inventory.load_parts(requirements_inventory.CONFIG)["part02"]
        self.plain = requirements_inventory.plain

    @property
    def SPEC(self) -> Path:
        return self.part.specs[0]

    def check(self):
        return self.part.cmd_check()

    def register(self):
        return self.part.cmd_register(None)

    def rebind(self, change):
        return self.part.cmd_rebind(change, None)

    def matrix(self):
        return self.part.cmd_matrix()

    def load(self):
        return self.part.load()

    def extract(self):
        return self.part.extract()


inventory = Inventory()

HEADING = re.compile(r"^(#+) .+? #+ \{#([^}]+)\}")
DUPLICATED = "The SegmentTemplate@media attribute shall contain"


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args)
    return result, out.getvalue()


def section(lines: list[str], anchor: str) -> tuple[int, int]:
    """Start and end (exclusive) line index of the clause with this anchor, subclauses included."""
    start = next(i for i, line in enumerate(lines) if (m := HEADING.match(line)) and m.group(2) == anchor)
    level = len(HEADING.match(lines[start]).group(1))
    end = next((i for i in range(start + 1, len(lines))
                if (m := HEADING.match(lines[i])) and len(m.group(1)) <= level), len(lines))
    return start, end


class InventoryStability(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        part = inventory.part
        self.saved = part.root, part.specs, part.inventory, part.matrix_file
        # the same relative paths under a temporary root, so that recorded file names match
        moved = lambda path: self.tmp / path.relative_to(self.saved[0])
        part.root = self.tmp
        part.specs = [moved(self.saved[1][0])]
        part.inventory, part.matrix_file = moved(self.saved[2]), moved(self.saved[3])
        for source, copy in ((self.saved[1][0], part.specs[0]), (self.saved[2], part.inventory),
                             (self.saved[3], part.matrix_file)):
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copy)
        self.before = self.active()
        self.assertEqual(quiet(inventory.check)[0], 0, "the inventory must be consistent before the edit")

    def tearDown(self):
        part = inventory.part
        part.root, part.specs, part.inventory, part.matrix_file = self.saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def active(self) -> dict[str, dict]:
        return {r["id"]: r for r in inventory.load()["requirements"] if r.get("status") != "retired"}

    def lines(self) -> list[str]:
        return inventory.SPEC.read_text(encoding="utf-8").splitlines()

    def write(self, lines: list[str]) -> None:
        inventory.SPEC.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def requirement_paragraph(self, anchor: str) -> tuple[int, int, str]:
        """Line range of the first single-sentence requirement paragraph in a clause, and its id."""
        known = {r["text"]: rid for rid, r in self.before.items() if r["anchor"] == anchor}
        lines = self.lines()
        start, end = section(lines, anchor)
        i = start + 1
        while i < end:
            if lines[i].strip() and not lines[i].lstrip().startswith(("-", "*", "<", "Issue:", "Note:", "#")):
                j = i
                while j < end and lines[j].strip():
                    j += 1
                text = inventory.plain(" ".join(s.strip() for s in lines[i:j]))
                if text in known:
                    return i, j, known[text]
                i = j
            i += 1
        raise AssertionError(f"no single-sentence requirement paragraph in {anchor}")

    def test_clause_moves(self):
        lines = self.lines()
        a, b = section(lines, "explicit-addressing"), section(lines, "simple-addressing")
        self.assertLess(a[1], b[0] + 1)
        first, second = lines[a[0]:a[1]], lines[b[0]:b[1]]
        # swap the two clauses; each contains one of the duplicated sentences
        self.write(lines[:a[0]] + second + lines[a[1]:b[0]] + first + lines[b[1]:])
        self.assertEqual(quiet(inventory.check)[0], 0, quiet(inventory.check)[1])
        _, out = quiet(inventory.register)
        self.assertIn("0 added", out)
        after = self.active()
        self.assertEqual({k: (v["anchor"], v["text"]) for k, v in after.items()},
                         {k: (v["anchor"], v["text"]) for k, v in self.before.items()})
        moved = [k for k in after if after[k]["line"] != self.before[k]["line"]]
        self.assertTrue(moved, "line numbers are updated")

    def test_duplicated_text_follows_its_clause(self):
        ids = {r["anchor"]: rid for rid, r in self.before.items() if r["text"].startswith(DUPLICATED)}
        self.assertEqual(set(ids), {"explicit-addressing", "simple-addressing"})
        self.test_clause_moves()
        after = self.active()
        for anchor, rid in ids.items():
            self.assertEqual(after[rid]["anchor"], anchor)

    def test_sentence_moves_to_another_clause(self):
        start, end, rid = self.requirement_paragraph("timescale-constraints")
        lines = self.lines()
        paragraph = lines[start:end]
        del lines[start:end]
        target = section(lines, "segment-time-mapping")[0] + 1
        self.write(lines[:target] + [""] + paragraph + [""] + lines[target:])
        code, out = quiet(inventory.check)
        self.assertEqual(code, 1)
        self.assertIn(f"{rid}: moved from timescale-constraints to segment-time-mapping", out)
        _, out = quiet(inventory.register)
        self.assertIn("0 added", out)
        after = self.active()
        self.assertEqual(after[rid]["anchor"], "segment-time-mapping")
        self.assertEqual(after[rid]["text"], self.before[rid]["text"])
        code, out = quiet(inventory.check)
        self.assertIn("out of date; run annotate", out, "the matrix shows the clause, so it is stale now")
        quiet(inventory.matrix)
        self.assertEqual(quiet(inventory.check)[0], 0, quiet(inventory.check)[1])

    def test_inserted_requirement_gets_next_identifier(self):
        lines = self.lines()
        at = section(lines, "timescale-constraints")[0] + 1
        new = ("A test sentence inserted by tests/test_part02_inventory.py "
               "<span class=modal-keyword>shall</span> get the next identifier.")
        self.write(lines[:at] + ["", new, ""] + lines[at:])
        code, out = quiet(inventory.check)
        self.assertEqual(code, 1)
        self.assertIn("not registered", out)
        _, out = quiet(inventory.register)
        self.assertIn("1 added", out)
        everything = inventory.load()["requirements"]
        highest = max(int(r["id"][4:]) for r in everything[:-1])
        self.assertEqual(everything[-1]["id"], f"P2-R{highest + 1:03d}")
        after = self.active()
        for rid, r in self.before.items():
            self.assertEqual((after[rid]["anchor"], after[rid]["text"]), (r["anchor"], r["text"]), rid)

    def test_reworded_sentence_is_rebound(self):
        start, end, rid = self.requirement_paragraph("timescale-constraints")
        lines = self.lines()
        lines[end - 1] = lines[end - 1].rstrip().rstrip(".") + ", in every Representation."
        self.write(lines)
        code, out = quiet(inventory.check)
        self.assertEqual(code, 1)
        self.assertIn(f"{rid}: sentence no longer in the specification", out)
        quiet(inventory.rebind, "test: reworded")
        after = self.active()
        self.assertIn(rid, after)
        self.assertTrue(after[rid]["text"].endswith("in every Representation."))
        self.assertEqual(after[rid]["history"][-1]["previous_text"], self.before[rid]["text"])
        self.assertEqual(len(after), len(self.before))

    def test_copy_into_another_clause_keeps_the_original_identifier(self):
        start, end, rid = self.requirement_paragraph("timescale-constraints")
        lines = self.lines()
        paragraph = lines[start:end]
        target = section(lines, "segment-time-mapping")[0] + 1
        self.write(lines[:target] + [""] + paragraph + [""] + lines[target:])
        code, out = quiet(inventory.check)
        self.assertEqual(code, 1)
        self.assertIn(f"{rid}: same text, fingerprint changed", out)
        self.assertNotIn(f"{rid}: sentence no longer in the specification", out)
        _, out = quiet(inventory.register)
        self.assertIn("1 added", out)
        after = self.active()
        self.assertEqual(after[rid]["anchor"], "timescale-constraints")
        copies = [k for k, v in after.items() if v["text"] == self.before[rid]["text"] and k != rid]
        self.assertEqual(len(copies), 1)
        self.assertEqual(after[copies[0]]["anchor"], "segment-time-mapping")
        quiet(inventory.matrix)
        code, out = quiet(inventory.check)
        problems = [line for line in out.splitlines() if not line.endswith("problem(s)")]
        self.assertEqual(problems, [f"[part02] {copies[0]}: no annotation"], "only the new record still needs its annotation")

    def test_renamed_anchor_keeps_identifiers(self):
        ids = {rid for rid, r in self.before.items() if r["anchor"] == "explicit-addressing"}
        lines = [line.replace("{#explicit-addressing}", "{#explicit-addressing-renamed}") for line in self.lines()]
        self.write(lines)
        _, out = quiet(inventory.register)
        self.assertIn("0 added", out)
        after = self.active()
        self.assertEqual(set(after), set(self.before))
        for rid in ids:
            self.assertEqual(after[rid]["anchor"], "explicit-addressing-renamed", rid)
            self.assertEqual(after[rid]["text"], self.before[rid]["text"], rid)

    def test_retired_text_gets_a_new_identifier(self):
        retired = next(r for r in inventory.load()["requirements"]
                       if r.get("status") == "retired" and len(r["keywords"]) == 1 and "shall" in r["keywords"]
                       and "<" not in r["text"] and "[" not in r["text"])
        keyword = retired["keywords"][0]
        sentence = retired["text"].replace(f" {keyword} ", f" <span class=modal-keyword>{keyword}</span> ", 1)
        self.assertIn("modal-keyword", sentence)
        lines = self.lines()
        at = section(lines, "timescale-constraints")[0] + 1
        self.write(lines[:at] + ["", sentence, ""] + lines[at:])
        _, out = quiet(inventory.register)
        self.assertIn("1 added", out)
        self.assertIn(f"has the text of retired {retired['id']}", out)
        record = inventory.load()["requirements"][-1]
        self.assertNotEqual(record["id"], retired["id"])
        self.assertNotIn(record["id"], self.before)

    def test_same_text_twice_in_one_clause_is_an_error(self):
        start, end, _ = self.requirement_paragraph("timescale-constraints")
        lines = self.lines()
        self.write(lines[:end] + [""] + lines[start:end] + lines[end:])
        with self.assertRaises(SystemExit):
            inventory.extract()


class BaselineAccounting(unittest.TestCase):
    def test_every_baseline_sentence_has_one_identifier(self):
        then, mapping, fallback = baseline.baseline_map()
        self.assertEqual(len(mapping), len(then), "a baseline sentence has no record")
        self.assertEqual(len(set(mapping.values())), len(then), "two baseline sentences share an identifier")
        reqs = inventory.load()["requirements"]
        baseline_ids = set(mapping.values())
        numbers = sorted(int(r["id"][4:]) for r in reqs)
        self.assertEqual(numbers, list(range(1, len(reqs) + 1)), "identifiers are consecutive and never reused")
        self.assertEqual({f"P2-R{n:03d}" for n in range(1, len(then) + 1)}, baseline_ids,
                         "the baseline sentences hold the first identifiers; later records are new")
        self.assertLessEqual(set(fallback), baseline_ids)
        for r in reqs:
            if r.get("status") == "retired":
                baseline.cause(r)  # every retirement names a proposal or is editorial

    def test_report_is_up_to_date(self):
        self.assertEqual(baseline.BASELINE_REPORT.read_text(encoding="utf-8"), baseline.baseline_text(),
                         "run: " + baseline.GENERATOR)


if __name__ == "__main__":
    unittest.main(verbosity=1)
