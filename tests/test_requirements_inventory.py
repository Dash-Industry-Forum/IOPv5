#!/usr/bin/env python3
"""Requirement identifiers stay stable when a specification part is reorganised.

The tests run tools/reconciliation/requirements_inventory.py on a synthetic part of two
included files in a temporary directory (they do not depend on the text of any real part):

* clause numbering continues across included files;
* a clause moves, also into the other file: every identifier keeps its sentence;
* the same text in two clauses: the identifiers follow the clause, not the order;
* a sentence moves to another clause: `check` reports it, `register` records it;
* a new requirement gets the next free identifier;
* a reworded sentence: `check` fails, `rebind` keeps the identifier and its history;
* a copy into another clause, or a renamed clause anchor: the identifiers stay;
* a retired text that reappears gets a new identifier (identifiers are never reused);
* the same text twice in one clause is an error;
* validator codes and annotations are tied to known, active identifiers.

It also checks every part configured in tools/reconciliation/inventory-parts.yaml.

Usage:
    python tests/test_requirements_inventory.py
"""
from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "reconciliation"))
import requirements_inventory as inventory  # noqa: E402

KW = "<span class=modal-keyword>{}</span>"
SHARED = f"The Segment duration {KW.format('shall')} be constant."
FILE_A = f"""# Scope # {{#scope}}

This part is a test fixture.

# Timing # {{#timing}}

## Clocks ## {{#clocks}}

The service {KW.format('shall')} provide a time source.

The client {KW.format('should')} synchronise its clock before playback.

Note: A note with a {KW.format('shall')} is not counted.

## Addressing A ## {{#addressing-a}}

{SHARED}

- A list item {KW.format('may')} carry a requirement.
"""
FILE_B = f"""# Updates # {{#updates}}

## Addressing B ## {{#addressing-b}}

{SHARED}

<div class=example>
An example with a {KW.format('shall')} is not counted.
</div>

## Refresh ## {{#refresh}}

The client {KW.format('shall not')} refresh more often than needed. A second sentence {KW.format('must')} count separately.
"""
VALIDATOR = '''REQUIREMENTS = {
    "T_TIME_SOURCE": ("T-R001",),
    "T_REFRESH": ("T-R006", "T-R007"),
}
'''


def plain_text(text: str) -> str:
    return inventory.plain(text)


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        result = function(*args)
    return result, out.getvalue()


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "spec").mkdir()
        (self.tmp / "spec" / "a.inc.md").write_text(FILE_A, encoding="utf-8")
        (self.tmp / "spec" / "b.inc.md").write_text(FILE_B, encoding="utf-8")
        (self.tmp / "validator.py").write_text(VALIDATOR, encoding="utf-8")
        config = {"root": ".", "parts": {"test": {
            "title": "Test part", "prefix": "T-R", "specs": ["spec/a.inc.md", "spec/b.inc.md"],
            "inventory": "inv/requirements.yaml", "matrix": "inv/traceability.md",
            "validator": "validator.py", "validator_codes": r"T_[A-Z0-9_]+",
            "sources": {"none": "No source found"}}}}
        self.config = self.tmp / "parts.yaml"
        self.config.write_text(yaml.safe_dump(config), encoding="utf-8")
        self.part = inventory.load_parts(self.config)["test"]
        quiet(self.part.cmd_register)
        quiet(self.part.cmd_matrix)
        self.before = self.active()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # helpers
    def active(self) -> dict[str, dict]:
        return {r["id"]: r for r in self.part.load()["requirements"] if r.get("status") != "retired"}

    def edit(self, name: str, old: str, new: str) -> None:
        path = self.tmp / "spec" / name
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def check(self) -> tuple[int, str]:
        return quiet(self.part.cmd_check)

    def by_text(self, start: str) -> str:
        return next(rid for rid, r in self.before.items() if r["text"].startswith(start))


class InventoryStability(Fixture):
    def test_fixture_is_consistent(self):
        self.assertEqual(self.check()[0], 0, self.check()[1])
        self.assertEqual(len(self.before), 7)
        self.assertEqual(sorted(self.before), [f"T-R{n:03d}" for n in range(1, 8)])

    def test_numbering_continues_across_files(self):
        clauses = {r["anchor"]: r["clause"] for r in self.before.values()}
        self.assertEqual(clauses["clocks"], "2.1")
        self.assertEqual(clauses["addressing-b"], "3.1")
        self.assertEqual(clauses["refresh"], "3.2")
        files = {r["anchor"]: r["file"] for r in self.before.values()}
        self.assertEqual(files["clocks"], "spec/a.inc.md")
        self.assertEqual(files["refresh"], "spec/b.inc.md")

    def test_keywords_and_skipped_blocks(self):
        texts = [r["text"] for r in self.before.values()]
        self.assertFalse(any("not counted" in t for t in texts))
        refresh = self.active()[self.by_text("The client shall not")]
        self.assertEqual(refresh["keywords"], ["shall not"])

    def test_clause_moves_into_the_other_file(self):
        block = f"## Clocks ## {{#clocks}}\n\nThe service {KW.format('shall')} provide a time source.\n\n" \
                f"The client {KW.format('should')} synchronise its clock before playback.\n\n" \
                f"Note: A note with a {KW.format('shall')} is not counted.\n\n"
        self.edit("a.inc.md", block, "")
        self.edit("b.inc.md", "## Refresh ## {#refresh}", block + "## Refresh ## {#refresh}")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("clause clocks moved from spec/a.inc.md to spec/b.inc.md; run register", out)
        _, out = quiet(self.part.cmd_register)
        self.assertIn("0 added", out)
        after = self.active()
        self.assertEqual({k: (v["anchor"], v["text"]) for k, v in after.items()},
                         {k: (v["anchor"], v["text"]) for k, v in self.before.items()})
        self.assertEqual(after[self.by_text("The service shall")]["file"], "spec/b.inc.md")
        quiet(self.part.cmd_matrix)
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_duplicated_text_follows_its_clause(self):
        ids = {r["anchor"]: rid for rid, r in self.before.items() if r["text"].startswith("The Segment duration")}
        self.assertEqual(set(ids), {"addressing-a", "addressing-b"})
        # swap the order: move clause B's copy before clause A
        self.edit("b.inc.md", f"## Addressing B ## {{#addressing-b}}\n\n{SHARED}\n\n", "")
        self.edit("a.inc.md", "## Addressing A ## {#addressing-a}",
                  f"## Addressing B ## {{#addressing-b}}\n\n{SHARED}\n\n## Addressing A ## {{#addressing-a}}")
        quiet(self.part.cmd_register)
        after = self.active()
        for anchor, rid in ids.items():
            self.assertEqual(after[rid]["anchor"], anchor)

    def test_sentence_moves_to_another_clause(self):
        rid = self.by_text("The client should")
        sentence = f"The client {KW.format('should')} synchronise its clock before playback.\n\n"
        self.edit("a.inc.md", sentence, "")
        self.edit("b.inc.md", "## Refresh ## {#refresh}\n\n", "## Refresh ## {#refresh}\n\n" + sentence)
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"{rid}: moved from clocks to refresh", out)
        _, out = quiet(self.part.cmd_register)
        self.assertIn("0 added", out)
        self.assertEqual(self.active()[rid]["anchor"], "refresh")
        quiet(self.part.cmd_matrix)
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_inserted_requirement_gets_next_identifier(self):
        self.edit("a.inc.md", "## Clocks ## {#clocks}\n\n",
                  f"## Clocks ## {{#clocks}}\n\nAn inserted sentence {KW.format('shall')} get the next identifier.\n\n")
        code, out = self.check()
        self.assertIn("not registered", out)
        _, out = quiet(self.part.cmd_register)
        self.assertIn("1 added", out)
        after = self.active()
        new = [rid for rid in after if rid not in self.before]
        self.assertEqual(new, ["T-R008"])
        for rid, r in self.before.items():
            self.assertEqual((after[rid]["anchor"], after[rid]["text"]), (r["anchor"], r["text"]), rid)

    def test_reworded_sentence_is_rebound(self):
        rid = self.by_text("The service shall")
        self.edit("a.inc.md", "provide a time source.", "provide a time source in the MPD.")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"{rid}: sentence no longer in the specification", out)
        quiet(self.part.cmd_rebind, "test: reworded")
        after = self.active()
        self.assertTrue(after[rid]["text"].endswith("in the MPD."))
        self.assertEqual(after[rid]["history"][-1]["previous_text"], self.before[rid]["text"])
        self.assertEqual(set(after), set(self.before))

    def test_copy_into_another_clause_keeps_the_original_identifier(self):
        rid = self.by_text("The service shall")
        self.edit("b.inc.md", "## Refresh ## {#refresh}\n\n",
                  f"## Refresh ## {{#refresh}}\n\nThe service {KW.format('shall')} provide a time source.\n\n")
        code, out = self.check()
        self.assertIn(f"{rid}: same text, fingerprint changed", out)
        self.assertNotIn(f"{rid}: sentence no longer", out)
        _, out = quiet(self.part.cmd_register)
        self.assertIn("1 added", out)
        after = self.active()
        self.assertEqual(after[rid]["anchor"], "clocks")
        copy = [k for k, v in after.items() if v["text"] == self.before[rid]["text"] and k != rid]
        self.assertEqual([after[k]["anchor"] for k in copy], ["refresh"])

    def test_renamed_anchor_keeps_identifiers(self):
        ids = {rid for rid, r in self.before.items() if r["anchor"] == "addressing-a"}
        self.edit("a.inc.md", "{#addressing-a}", "{#addressing-first}")
        _, out = quiet(self.part.cmd_register)
        self.assertIn("0 added", out)
        after = self.active()
        self.assertEqual(set(after), set(self.before))
        for rid in ids:
            self.assertEqual(after[rid]["anchor"], "addressing-first")

    def test_retired_text_gets_a_new_identifier(self):
        rid = self.by_text("The client should")
        self.edit("a.inc.md", f"The client {KW.format('should')} synchronise its clock before playback.\n\n", "")
        quiet(self.part.cmd_retire, [rid], "test: removed")
        self.edit("b.inc.md", "## Refresh ## {#refresh}\n\n",
                  f"## Refresh ## {{#refresh}}\n\nThe client {KW.format('should')} synchronise its clock before playback.\n\n")
        _, out = quiet(self.part.cmd_register)
        self.assertIn(f"has the text of retired {rid}", out)
        after = self.active()
        self.assertNotIn(rid, after)
        self.assertIn("T-R008", after)

    def test_same_fragment_in_two_list_items_of_one_clause(self):
        fragment = f"If unknown, it {KW.format('may')} be omitted."
        self.edit("a.inc.md", "- A list item", f"- First item. {fragment}\n- Second item. {fragment}\n- A list item")
        _, out = quiet(self.part.cmd_register)
        self.assertIn("2 added", out)
        copies = [r for r in self.active().values() if r["text"] == plain_text(fragment)]
        self.assertEqual(len({r["fingerprint"] for r in copies}), 2)
        self.edit("a.inc.md", "- First item.", "- First item, now longer.")
        code, out = self.check()
        self.assertEqual(code, 1, "a changed item start changes the fingerprint of its fragment")

    def test_same_text_twice_in_one_clause_is_an_error(self):
        self.edit("a.inc.md", f"{SHARED}\n", f"{SHARED}\n\n{SHARED}\n")
        with self.assertRaises(SystemExit):
            self.part.extract()

    def test_validator_and_annotation_links(self):
        self.assertEqual(self.part.validator_codes(), {"T-R001": ["T_TIME_SOURCE"], "T-R006": ["T_REFRESH"],
                                                       "T-R007": ["T_REFRESH"]})
        (self.tmp / "validator.py").write_text(VALIDATOR.replace("T-R007", "T-R099"), encoding="utf-8")
        code, out = self.check()
        self.assertIn("validator names an unknown identifier T-R099", out)
        (self.tmp / "validator.py").write_text(VALIDATOR, encoding="utf-8")
        quiet(self.part.cmd_retire, ["T-R007"], "test")
        self.assertIn("validator names the retired identifier T-R007", self.check()[1])
        with self.assertRaises(SystemExit):
            self.part.cmd_retire(["T-R100"], "unknown")

    def test_annotations_are_required_once_configured(self):
        cfg = yaml.safe_load(self.config.read_text(encoding="utf-8"))
        cfg["parts"]["test"]["annotations"] = "annotations.tsv"
        self.config.write_text(yaml.safe_dump(cfg), encoding="utf-8")
        rows = [f"T-R00{n}\tnone\tnormative\ttopic\tMPD\tkeep\t-\t-\ttest rationale D-P2-01" for n in range(1, 8)]
        (self.tmp / "annotations.tsv").write_text("\n".join(rows[:-1]) + "\n", encoding="utf-8")
        part = inventory.load_parts(self.config)["test"]
        self.assertIn("T-R007: no annotation", quiet(part.cmd_check)[1])
        (self.tmp / "annotations.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        quiet(part.cmd_annotate)
        self.assertEqual(quiet(part.cmd_check)[0], 0, quiet(part.cmd_check)[1])
        self.assertIn("D-P2-01", (self.tmp / "inv" / "traceability.md").read_text(encoding="utf-8"))


class ConfiguredParts(unittest.TestCase):
    def test_every_configured_part_is_consistent(self):
        code, out = quiet(inventory.main, ["all", "check"])
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
