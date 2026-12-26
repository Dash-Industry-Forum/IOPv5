#!/usr/bin/env python3
"""Check every MPD example under specs/ against the pinned MPEG-DASH MPD schema.

Schema validity and IOP conformance are different questions, and this test keeps them
apart:

* schema validity: is the MPD valid against the MPD schema of ISO/IEC 23009-1, at the
  pinned commits of https://github.com/MPEGGroup/DASHSchema? (this test). The primary
  baseline is the 5th edition (2022, tag 5th-Ed), which the IOP v5 parts cite; the 6th
  edition (2026, tag 6th_Edition) is run as an additional compatibility check while the
  choice of normative reference (decision D-P2-12) is open. Both must give the expected
  result.
* IOP conformance: does the MPD meet the IOP v5 requirements? (tests/run_mpd_tests.py,
  with the expectations in tests/mpd-expectations.yaml)

An example that intentionally violates an IOP requirement should normally still be
schema-valid, so that it tests the IOP rule and nothing else.

tests/mpd-schema-expectations.yaml records the expected schema result for every .mpd
file under specs/: `valid`, or `invalid` with a class (`intentional`: the example breaks
the schema on purpose; `defect`: the example should be fixed), a reason, and the exact
set of schema errors (error type, element, attribute) under the primary edition. Where an
edition gives a different result, the entry records it under `editions: {<edition>: ...}`
(same form: `valid`, or `schema`/`errors`); otherwise the primary result applies to every
edition. The run fails if a result or the set of errors differs under any edition run,
if a file has no entry (or an entry has no file), or if an example that the IOP tests
accept is schema-invalid without being recorded as a defect.

The schema files are not part of this repository. Their licence (use "subject to the
ISO/IEC Directives") grants no redistribution, so the test downloads them unmodified
from the pinned commit and checks their SHA-256 before use. xlink.xsd is not part of
that schema repository; tests/schema/xlink-minimal.xsd is a stand-in written here.

Usage:
    python tests/test_mpd_schema.py [-v] [--edition 5th|6th|all] [--schema-dir EDITION=DIR]

With --schema-dir, the schema files of that edition are read from DIR instead of being
downloaded (their SHA-256 is still checked). --edition selects the editions to run
(default: all).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

import yaml
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
EXPECTATIONS = ROOT / "tests" / "mpd-schema-expectations.yaml"
IOP_EXPECTATIONS = ROOT / "tests" / "mpd-expectations.yaml"
XLINK = ROOT / "tests" / "schema" / "xlink-minimal.xsd"

SCHEMA_REPOSITORY = "MPEGGroup/DASHSchema"
PRIMARY = "5th"
EDITIONS = {
    "5th": {  # ISO/IEC 23009-1:2022, primary compatibility baseline
        "commit": "169fbd39c703b647bb107f4dc9e7c4b16aeb3531",  # tag 5th-Ed, branch 5th-Ed
        "files": {
            "DASH-MPD.xsd": "36c6ef7970507f2e46bc8a5d8ba095d102bca40ed4bd159b06b809b2ba072585",
            "DASH-MPD-UP.xsd": "fd3757c68cf29b44270fab0071e8ad267e45b534a6a943637411aaf4da013cb3",
        },
    },
    "6th": {  # ISO/IEC 23009-1:2026, additional compatibility check
        "commit": "cc941bd4e2e4fb3ea6c7b1c37d3d5edf2ef3fbfe",  # tag 6th_Edition, branch 6th-Ed
        "files": {
            "DASH-MPD.xsd": "d2cb1b300c6f45e902d129bdaf13496dca21aca879ae2b996d4886e9a2513466",
            "DASH-MPD-UP.xsd": "7a3c7820b6ead75abfe338d5cdf151a1e4cc1fa8ee4a6d43ad7d71e6605477ea",
        },
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch_schema(edition: str, source: Path | None = None) -> Path:
    """Put the pinned schema files of an edition and the XLink stand-in into one directory."""
    commit = EDITIONS[edition]["commit"]
    base = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())
    target = base / f"dash-schema-{commit[:12]}"
    target.mkdir(parents=True, exist_ok=True)
    for name, digest in EDITIONS[edition]["files"].items():
        path = target / name
        if source is not None:
            if (source / name).resolve() != path.resolve():
                shutil.copyfile(source / name, path)
        elif not path.exists() or sha256(path) != digest:
            url = f"https://raw.githubusercontent.com/{SCHEMA_REPOSITORY}/{commit}/{name}"
            with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (fixed https URL)
                path.write_bytes(response.read())
        if sha256(path) != digest:
            raise SystemExit(f"FAIL {edition} edition {name}: SHA-256 {sha256(path)} differs from the pinned {digest}")
    shutil.copyfile(XLINK, target / "xlink.xsd")
    return target


def load_schema(directory: Path) -> etree.XMLSchema:
    class LocalOnly(etree.Resolver):
        """Resolve schema imports from the schema directory only; refuse anything else."""

        def resolve(self, url, public_id, context):
            name = (url or "").replace("\\", "/").rsplit("/", 1)[-1]
            if name == "xlink.xsd":  # DASH-MPD-UP.xsd imports it from www.w3.org
                return self.resolve_filename(str(directory / "xlink.xsd"), context)
            local = directory / name
            if name and local.is_file() and not re.match(r"^[a-z][a-z0-9+.-]*://", url or "", re.I):
                return self.resolve_filename(str(local), context)
            if name and local.is_file() and (url or "").lower().startswith("file:"):
                return self.resolve_filename(str(local), context)
            raise OSError(f"schema import outside the pinned schema directory refused: {url}")

    parser = etree.XMLParser(no_network=True)
    parser.resolvers.add(LocalOnly())
    return etree.XMLSchema(etree.parse(str(directory / "DASH-MPD.xsd"), parser))


ERROR_SUBJECT = re.compile(r"^Element '(?:\{[^}]*\})?([\w.-]+)'(?:, attribute '(?:\{[^}]*\})?([\w.:-]+)')?")


def signatures(log) -> list[str]:
    """Schema errors as stable signatures: error type, element and attribute (no values or lines)."""
    found = set()
    for error in log:
        m = ERROR_SUBJECT.match(error.message)
        missing = re.search(r"The attribute '(?:\{[^}]*\})?([\w.:-]+)' is required", error.message)
        attribute = m.group(2) if m and m.group(2) else (missing.group(1) if missing else None)
        subject = (m.group(1) + (f"@{attribute}" if attribute else "")) if m else "?"
        found.add(f"{error.type_name} {subject}")
    return sorted(found)


def iop_rejected() -> dict[str, bool]:
    """Per file: True if the IOP tests expect at least one ERROR."""
    result: dict[str, bool] = {}
    for files in yaml.safe_load(IOP_EXPECTATIONS.read_text(encoding="utf-8")).values():
        for mpd, expected in files.items():
            result[mpd] = result.get(mpd, False) or bool((expected or {}).get("errors"))
    return result


def expected_for(entry, edition: str) -> dict:
    """The expected result of one file under an edition: the primary entry or its override."""
    entry = {"schema": entry} if isinstance(entry, str) else dict(entry)
    override = (entry.pop("editions", None) or {}).get(edition) if edition != PRIMARY else None
    if override is None:
        return entry
    override = {"schema": override} if isinstance(override, str) else override
    merged = {k: v for k, v in entry.items() if k not in ("schema", "errors")}
    merged.update(override)
    return merged


def check_edition(edition: str, schema, expected, rejected, on_disk, verbose: bool):
    failures = []
    counts = {"valid, IOP accepted": 0, "valid, IOP rejected (intentional IOP violation)": 0,
              "invalid on purpose, IOP rejected": 0, "invalid (defect to fix)": 0}
    for mpd in sorted(on_disk & expected.keys()):
        raw = expected[mpd]
        if isinstance(raw, dict) and set((raw.get("editions") or {})) - EDITIONS.keys():
            failures.append(f"{mpd}: unknown edition in {sorted(raw['editions'])}")
            continue
        entry = expected_for(raw, edition)
        try:
            document = etree.parse(str(ROOT / mpd), etree.XMLParser(no_network=True, resolve_entities=False))
        except etree.XMLSyntaxError as error:
            failures.append(f"{mpd}: not well-formed XML ({error})")
            continue
        valid = schema.validate(document)
        first = "" if valid else str(schema.error_log.last_error).split(":ERROR:", 1)[-1][:200]
        got = signatures(schema.error_log) if not valid else []
        problems = []
        if entry.get("schema") not in ("valid", "invalid"):
            problems.append(f"entry needs schema: valid or invalid, got {entry!r}")
        elif valid != (entry["schema"] == "valid"):
            problems.append(f"schema-{'valid' if valid else 'invalid'}, expected {entry['schema']}"
                            + ("" if valid else f" ({first})"))
        elif not valid and got != sorted(entry.get("errors", [])):
            problems.append(f"schema errors {got}, expected {sorted(entry.get('errors', []))}")
        if entry.get("schema") == "invalid" and entry.get("class") not in ("intentional", "defect"):
            problems.append("an invalid entry needs class: intentional or defect, and a reason")
        if entry.get("schema") == "invalid" and not entry.get("reason"):
            problems.append("an invalid entry needs a reason")
        if not valid and not rejected.get(mpd) and entry.get("class") != "defect":
            problems.append("accepted by the IOP tests but schema-invalid: record it as class: defect or fix it")
        if problems:
            failures.append(f"{mpd}: " + "; ".join(problems))
            continue
        if valid:
            counts["valid, IOP rejected (intentional IOP violation)" if rejected.get(mpd) else "valid, IOP accepted"] += 1
        else:
            counts["invalid (defect to fix)" if entry["class"] == "defect" else "invalid on purpose, IOP rejected"] += 1
        if verbose:
            print(f"ok  {edition}  {'valid  ' if valid else 'invalid'}  {mpd}  {first}")
    return failures, counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-v", "--verbose", action="store_true", help="list every file and the first schema error")
    parser.add_argument("--edition", choices=[*EDITIONS, "all"], default="all", help="schema edition(s) to run")
    parser.add_argument("--schema-dir", action="append", default=[], metavar="EDITION=DIR",
                        help="read the pinned schema files of EDITION from DIR")
    args = parser.parse_args()
    sources = {}
    for item in args.schema_dir:
        edition, sep, directory = item.partition("=")
        if not sep or edition not in EDITIONS:
            parser.error(f"--schema-dir needs EDITION=DIR with EDITION one of {sorted(EDITIONS)}")
        sources[edition] = Path(directory)

    expected = yaml.safe_load(EXPECTATIONS.read_text(encoding="utf-8"))["files"]
    rejected = iop_rejected()
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "specs").rglob("*.mpd")}
    common = [f"no schema expectation recorded: {m}" for m in sorted(on_disk - expected.keys())]
    common += [f"file missing: {m}" for m in sorted(expected.keys() - on_disk)]
    for failure in common:
        print("FAIL", failure)

    total = len(common)
    for edition in (EDITIONS if args.edition == "all" else [args.edition]):
        schema = load_schema(fetch_schema(edition, sources.get(edition)))
        failures, counts = check_edition(edition, schema, expected, rejected, on_disk, args.verbose)
        for failure in failures:
            print(f"FAIL [{edition}]", failure)
        role = "primary" if edition == PRIMARY else "additional check"
        print(f"Schema tests, {edition} edition ({role}; {SCHEMA_REPOSITORY}@{EDITIONS[edition]['commit'][:7]}): "
              f"{sum(counts.values())} of {len(on_disk)} as expected, {len(failures)} failure(s)")
        for label, number in counts.items():
            print(f"  {number:3d}  {label}")
        total += len(failures)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
