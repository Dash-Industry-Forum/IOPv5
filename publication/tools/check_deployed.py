"""Before a release: is the site deployed now the rollback point that the release builds on?

    python publication/tools/check_deployed.py [SITE]

SITE is the deployed site: by default the address "site" of publication/parts.yaml
(https://dashif.org/IOPv5/), or the environment variable DEPLOYED_SITE; a local folder stands in
for it in tests and rehearsals. Only GET requests are sent; nothing is changed or published.

A release keeps every published version folder of the site as deployed now unchanged
(assemble_site.py --previous). It takes that site from a rollback point: a list in
publication/rollback/ and its archive. If the rollback point of the last release was never made,
or the site was rolled back since, the newest list is not the deployed site, and the release would
build on a stale point while it claims to protect every published version. This check stops that:

- Every release deploys site-manifest.sha256, the checksum list of all other files of the site.
  The rollback point of the release is that same list (docs/publication/rollback.md).
- The manifest of the deployed site must be the newest list of an approved release, and every
  file it names must be on the deployed site with that checksum.
- No version folder of the catalogue may be on the deployed site unless the manifest names it.
- A deployed site without a manifest is accepted only before the first release: no list of an
  approved release exists, and the home page is the one of the recovery archive (the preview of
  August 2026).

Prints the name of the rollback point to build on (nothing for the first release), and fails with
the reasons otherwise. release-site.yml runs it before it takes the rollback point.
"""
from __future__ import annotations

import hashlib
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import restore_site
import template

MANIFEST = restore_site.MANIFEST


class Unreadable(Exception):
    """The deployed site could not be read (not a plain "not found")."""


def reader(site: str):
    """A function path -> bytes, or None if the deployed site has no such file."""
    if not urllib.parse.urlparse(site).scheme.startswith("http"):
        root = Path(site)
        if not root.is_dir():
            raise Unreadable(f"{site} is not a folder")

        def local(path: str) -> bytes | None:
            file = root / path
            return file.read_bytes() if file.is_file() else None
        return local
    base = site if site.endswith("/") else site + "/"
    stamp = str(int(time.time()))                       # past the cache of the content delivery network

    def remote(path: str) -> bytes | None:
        url = base + urllib.parse.quote(path) + f"?check={stamp}"
        req = urllib.request.Request(url, headers={"User-Agent": "iopv5-release-check", "Cache-Control": "no-cache"})
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                return res.read()
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return None
            raise Unreadable(f"{url}: HTTP {err.code}") from err
        except OSError as err:
            raise Unreadable(f"{url}: {err}") from err
    return remote


def parse(text: str) -> dict[str, str]:
    pairs = (line.split(None, 1) for line in text.splitlines() if line.strip())
    return {path.strip().lstrip("*").removeprefix("./"): digest for digest, path in pairs}


def version_folders() -> list[str]:
    """Every version folder that the catalogue knows, for example part-7/5.1.0."""
    data = template.catalogue()
    docs = data["parts"] + data["companions"]
    # With the supplementary HTML representations that the catalogue lists (D4): part-1/5.0.0-html.1.
    return ([f"{template.address(d)}/{v['version']}" for d in docs for v in template.versions(d)]
            + [f"{template.address(d)}/{s}" for d in docs for s in template.supplement_folders(d)])


def check(site: str) -> tuple[str | None, list[str]]:
    """The rollback point that the deployed site is, and the reasons to stop (empty: go on)."""
    get = reader(site)
    lists = {p.stem: restore_site.expected(p.stem) for p in sorted(restore_site.LISTS.glob("site-*.sha256"))
             if restore_site.NAME.fullmatch(p.stem)}
    newest = restore_site.latest()
    problems: list[str] = []
    body = get(MANIFEST)
    if body is None:
        if newest:
            return None, [f"The deployed site has no {MANIFEST}, but the approved release {newest} deployed one. "
                          "The deployed site is not the site of the last release; nothing can be protected."]
        recovery = lists.get(restore_site.RECOVERY, {})
        home = get("index.html")
        if home is None or hashlib.sha256(home).hexdigest() != recovery.get("index.html"):
            problems.append("No release was made yet, but the home page of the deployed site is not the one of the "
                            f"recovery archive {restore_site.RECOVERY}: the deployed site is unknown.")
        name, listed = None, {}
    else:
        listed = parse(body.decode("utf-8"))
        same = [n for n, files in lists.items() if files == listed]
        if not same:
            return None, [f"The {MANIFEST} of the deployed site is not any list in publication/rollback/ "
                          f"(newest: {newest or 'none'}). The rollback point of the last release is missing or stale: "
                          "add it (docs/publication/rollback.md) before the next release."]
        name = same[-1]
        if name == restore_site.RECOVERY:
            if newest:
                return None, [f"The deployed site is the recovery archive {name}, but the approved release {newest} exists. "
                              "The versions it published are not on the site. Put back the rollback point of the last "
                              "approved release first, or retire it by a reviewed pull request (docs/publication/rollback.md)."]
            name = None
        elif name != newest:
            return None, [f"The deployed site is the rollback point {name}, but the newest one is {newest}: the site was "
                          f"rolled back. Put back {newest} first, or retire it by a reviewed pull request "
                          "(docs/publication/rollback.md)."]
        for path, digest in sorted(listed.items()):
            got = get(path)
            if got is None:
                problems.append(f"missing on the deployed site: {path}")
            elif hashlib.sha256(got).hexdigest() != digest:
                problems.append(f"differs on the deployed site: {path}")
    for folder in version_folders():
        if not any(p.startswith(folder + "/") for p in listed) and get(f"{folder}/index.html") is not None:
            problems.append(f"version folder {folder}/ is on the deployed site, but the rollback point does not hold it")
    return name, problems


def main() -> int:
    args = sys.argv[1:]
    if len(args) > 1 or args[:1] in (["-h"], ["--help"]):
        print(__doc__, file=sys.stderr)
        return 2
    site = args[0] if args else os.environ.get("DEPLOYED_SITE") or template.catalogue()["site"]
    try:
        name, problems = check(site)
    except Unreadable as err:
        print(f"The deployed site cannot be read, so its version folders cannot be protected: {err}", file=sys.stderr)
        return 1
    if problems:
        print("The release cannot build on the site as deployed now:\n" + "\n".join(f"  {p}" for p in problems), file=sys.stderr)
        return 1
    print(name or "")
    print(f"The deployed site is {'the rollback point ' + name if name else 'the site before the first release'}; "
          "every file checked.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
