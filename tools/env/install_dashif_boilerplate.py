#!/usr/bin/env python3
"""Install the DASH-IF `dashif` Bikeshed group into the local Bikeshed package.

Reuses the DASH-IF-IOP boilerplate so `Group: dashif` builds without Docker. The
files are fetched from a pinned commit of the public DASH-IF-IOP repository and
verified by SHA-256, so every machine builds with the same boilerplate.

The script first resets Bikeshed's data files to the snapshot shipped with the
installed version. Builds therefore give the same result whether or not
`bikeshed update` was ever run; that command downloads newer data and removes the
DASH-IF registration, so run this script again after it.

Usage:
    python tools/env/install_dashif_boilerplate.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

COMMIT = "f5b3b227f4392c124c6d2ae439819259b1fb19b0"
RAW = f"https://raw.githubusercontent.com/Dash-Industry-Forum/DASH-IF-IOP/{COMMIT}/data/boilerplate/dashif"
FILES = {
    "defaults.include": "d3085ab75bb0c5a609756a2301bb0c130383998aa5c0bd6de8ed7a0a8930917b",
    "header.include": "3efb02390b783fd85c71566247587dce13d77c57966c405daba19abbd98275e0",
    "logo.include": "df5ad5c0f3cd97d08e6c19504a2d0966a89cd92ba1dacfdbed083675f1914573",
}

# Keys removed from the upstream defaults:
# - Issue Tracking, Repository, Editor point to DASH-IF-IOP; each .bs file sets its own.
# - Default Highlight "text" applies no highlighting, but makes Bikeshed 8 warn on
#   every document that contains inline code.
REMOVED_DEFAULTS = ("Issue Tracking", "Repository", "Editor", "Default Highlight")

DOCTYPE = """
org "dashif" {
    group "dashif"
    status "LD" "Living Document"
    status "CR" "Community Review"
    status "TS" "Technical Specification"
}
"""


def main() -> int:
    import bikeshed
    import requests

    spec_data = Path(bikeshed.__file__).parent / "spec-data"
    shipped = spec_data / "readonly"
    boilerplate = spec_data / "boilerplate"
    doctypes = boilerplate / "doctypes.kdl"
    if not (shipped / "boilerplate" / "doctypes.kdl").is_file():
        print(f"[error] no doctypes.kdl in {shipped}; is the pinned Bikeshed version installed?", file=sys.stderr)
        return 1

    # Fetch and verify everything before writing anything.
    content: dict[str, bytes] = {}
    for name, expected in FILES.items():
        try:
            response = requests.get(f"{RAW}/{name}", timeout=30)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"[error] {name}: {exc}", file=sys.stderr)
            return 1
        actual = hashlib.sha256(response.content).hexdigest()
        if actual != expected:
            print(f"[error] {name}: SHA-256 mismatch ({actual})", file=sys.stderr)
            return 1
        content[name] = response.content

    defaults = json.loads(content["defaults.include"])
    for key in REMOVED_DEFAULTS:
        defaults.pop(key, None)
    content["defaults.include"] = (json.dumps(defaults, indent=2) + "\n").encode("utf-8")

    for entry in spec_data.iterdir():
        if entry != shipped:
            shutil.rmtree(entry) if entry.is_dir() else entry.unlink()
    shutil.copytree(shipped, spec_data, dirs_exist_ok=True)

    dest = boilerplate / "org-dashif"
    dest.mkdir(parents=True, exist_ok=True)
    for name, data in content.items():
        (dest / name).write_bytes(data)

    doctypes.write_text(doctypes.read_text(encoding="utf-8") + DOCTYPE, encoding="utf-8")
    print(f"[ok] installed {len(content)} DASH-IF boilerplate files (commit {COMMIT[:7]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
