"""Check the edition lists in rag/features/feature-inventory.yaml against the MPD schemas.

    python tools/reconciliation/check_dash_editions.py [--cache FOLDER]

MPEG publishes the MPD schema of every edition of ISO/IEC 23009-1 at
https://github.com/MPEGGroup/DASHSchema. For each listed element or attribute, this finds
the first schema that has it and compares the edition. An item added by an amendment
belongs to the next edition; its comment in the YAML file names the amendment.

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
# Schema versions in order: (name, Git branch or tag, edition whose text first contains its additions)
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


def main() -> int:
    args = sys.argv[1:]
    cache = Path(args[args.index("--cache") + 1]) if "--cache" in args else None
    have = [(n, edition, names(schema(ref, cache))) for n, ref, edition in VERSIONS]
    inventory = yaml.safe_load((ROOT / "rag/features/feature-inventory.yaml").read_text(encoding="utf-8"))
    problems = 0
    for ed in inventory["dash_editions"]["editions"]:
        for item in ed["added_elements_attributes"]:
            first = next(((n, e) for n, e, s in have if item in s), None)
            if not first:
                print(f"not in any schema: {item} (listed for {ed['edition']})")
                problems += 1
            elif first[1] != ed["edition"] and not (ed["edition"] == "1st"):
                print(f"{item}: listed for {ed['edition']}, first in the schema of {first[0]} (edition {first[1]})")
                problems += 1
    print(f"{problems} difference(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
