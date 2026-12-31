"""Download the published PDFs listed in publication/parts.yaml and check their SHA-256.

    python publication/tools/fetch_published.py FOLDER

Files that are already there and correct are not downloaded again.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

import template
from assemble_site import versions


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    bad = 0
    data = template.catalogue()
    for item in [v for doc in data["parts"] + data["companions"] for v in versions(doc)]:
        target = folder / item["url"].rsplit("/", 1)[1]
        body = target.read_bytes() if target.is_file() else b""
        if hashlib.sha256(body).hexdigest() != item["sha256"]:
            with urllib.request.urlopen(item["url"], timeout=60) as answer:
                body = answer.read()
        ok = hashlib.sha256(body).hexdigest() == item["sha256"]
        if ok:
            target.write_bytes(body)
        bad += not ok
        print(f"{'OK     ' if ok else 'CHANGED'} {target.name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
