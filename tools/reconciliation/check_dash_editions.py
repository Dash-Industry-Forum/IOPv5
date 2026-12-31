"""Check the edition lists in rag/features/feature-inventory.yaml against the MPD schemas.

    python tools/reconciliation/check_dash_editions.py [--cache FOLDER]

MPEG publishes the MPD schema of every edition of ISO/IEC 23009-1 at
https://github.com/MPEGGroup/DASHSchema. For each listed element or attribute, this finds
the first schema that has it and compares the edition. An item added by an amendment
belongs to the next edition; its comment in the YAML file names the amendment. It does the
same for the item named in the "checked: schema (...)" field of each candidate feature and
of each feature's timeline entry, and it
reports an item that is missing from a later schema unless the YAML lists it under
schema_gaps.

Limits: items are matched by the type that declares them; inherited attributes are not
followed. A name without "." or "@" matches under any owner; the tool prints a note for it.

The schema is not the text of an edition. This check says nothing about clause numbers.
"""
from __future__ import annotations

import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
XS = "{http://www.w3.org/2001/XMLSchema}"
URL = "https://raw.githubusercontent.com/MPEGGroup/DASHSchema/{}/DASH-MPD.xsd"
# Schema versions in order: (name, Git branch or tag, edition its additions belong to)
VERSIONS = [("1st", "1st-Ed", "1st"), ("2nd", "2nd-Ed", "2nd"), ("2nd Amd1", "2nd-Ed+AMD1", "3rd"),
            ("3rd", "3rd-Ed", "3rd"), ("4th", "FDIS-4th-Ed-20190812", "4th"), ("4th Amd1", "4th-AMD1", "5th"),
            ("5th", "5th-Ed", "5th"), ("5th Amd1", "5th-Ed-AMD1", "6th"), ("6th", "6th-Ed", "6th")]


def schema(ref: str, cache: Path | None) -> bytes:
    if cache and (cache / f"{ref}.xsd").is_file():
        return (cache / f"{ref}.xsd").read_bytes()
    with urllib.request.urlopen(URL.format(urllib.parse.quote(ref)), timeout=60) as r:
        data = r.read()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        (cache / f"{ref}.xsd").write_bytes(data)
    return data


def names(data: bytes) -> set[str]:
    """Type.Element, Type@attribute and bare names, with the Type suffix removed."""
    found: set[str] = set()

    def walk(node, owner):
        for c in node:
            tag, name = c.tag.replace(XS, ""), c.get("name")
            if tag == "element" and name:
                found.add(name)
                if owner:
                    found.add(f"{owner}.{name}")
                for inner in c.findall(XS + "complexType"):
                    walk(inner, f"{owner}.{name}" if owner else name)
            elif tag == "attribute" and name:
                if owner:
                    found.add(f"{owner}@{name}")
            elif tag == "complexType" and name:
                walk(c, re.sub(r"(?i)type$", "", name))
            else:
                walk(c, owner)
    walk(ET.fromstring(data), None)
    return found


def first_and_gaps(item: str, have) -> tuple[tuple[str, str] | None, list[str]]:
    """The first schema that has the item, and the later schemas that lack it."""
    idx = next((i for i, (_, _, s) in enumerate(have) if item in s), None)
    if idx is None:
        return None, []
    return (have[idx][0], have[idx][1]), [n for n, _, s in have[idx + 1:] if item not in s]


def main() -> int:
    args = sys.argv[1:]
    cache = Path(args[args.index("--cache") + 1]) if "--cache" in args else None
    have = [(n, edition, names(schema(ref, cache))) for n, ref, edition in VERSIONS]
    inventory = yaml.safe_load((ROOT / "rag/features/feature-inventory.yaml").read_text(encoding="utf-8"))
    dash = inventory["dash_editions"]
    known_gaps = dash.get("schema_gaps") or {}
    problems = 0

    def check(item: str, edition: str, where: str) -> None:
        nonlocal problems
        first, gaps = first_and_gaps(item, have)
        if not first:
            print(f"not in any schema: {item} ({where})")
            problems += 1
            return
        if first[1] != edition:
            print(f"{item}: {where} says {edition}, first in the schema of {first[0]} (edition {first[1]})")
            problems += 1
        if gaps and item not in known_gaps:
            print(f"{item}: missing from the later schemas {', '.join(gaps)}; list it under schema_gaps")
            problems += 1
        if "." not in item and "@" not in item:
            print(f"note: {item} is matched by name only, under any owner")

    for ed in dash["editions"]:
        for item in ed["added_elements_attributes"]:
            check(item, ed["edition"], f"listed for {ed['edition']}")
    entries = [(f"candidate {f['id']}", f) for f in dash.get("candidate_features") or []]
    entries += [(f"feature {f['id']}", f["timeline"]) for f in inventory.get("features") or [] if f.get("timeline")]
    for where, entry in entries:
        m = re.fullmatch(r"schema \((.+)\)", str(entry.get("checked", "")))
        if m:
            check(m.group(1), str(entry.get("schema_edition", entry["edition"])), where)
    for item in known_gaps:
        if not first_and_gaps(item, have)[1]:
            print(f"{item}: listed under schema_gaps but has no gap")
            problems += 1
    print(f"{problems} difference(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
