"""Check an archive of an earlier public site before it is put back.

    python publication/tools/restore_site.py ARCHIVE NAME SITE
    python publication/tools/restore_site.py --pack FOLDER NAME ARCHIVE
    python publication/tools/restore_site.py --latest

ARCHIVE is a .tar.gz or .zip of the site. NAME is a list in publication/rollback/, for
example site-2026-08-13. The files are unpacked into SITE only if the archive holds exactly
the files of the list, each with its checksum. Nothing is published here.

--pack makes ARCHIVE from a saved copy in FOLDER, with exactly the names of the list. The
site has folders that differ only in case (Images/, images/), which a Windows copy merges;
packing by the list keeps them apart.

--latest prints the name of the latest rollback point of an approved release, that is the
newest list in publication/rollback/ other than the recovery archive, or nothing if there is
none (before the first release). release-site.yml takes that site as the site deployed now:
its version folders are carried over unchanged (assemble_site.py --previous). Before that,
check_deployed.py makes sure that this rollback point is the site deployed now: its list must be
the site-manifest.sha256 that the deployed site carries. A list moved to publication/rollback/retired/
by a reviewed pull request is no longer a rollback point (docs/publication/rollback.md).
"""
from __future__ import annotations

import hashlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

LISTS = Path(__file__).resolve().parents[1] / "rollback"
NAME = re.compile(r"site-\d{4}-\d{2}-\d{2}")
# The copy of the August 2026 preview (docs/publication/rollback.md, "Two kinds of rollback point").
# It was not made by an approved release, has none of the version folders of the present site,
# and is only a last resort; it is never the site that a release builds on.
RECOVERY = "site-2026-08-13"
# Every deployed site carries its own checksum list under this name: the list of all its other files,
# which is also its rollback point. It is not in the list itself, nor in the archive.
MANIFEST = "site-manifest.sha256"


def expected(name: str) -> dict[str, str]:
    if not NAME.fullmatch(name) or not (LISTS / f"{name}.sha256").is_file():
        raise SystemExit(f"No list named {name!r} in {LISTS}")
    pairs = (line.split(None, 1) for line in (LISTS / f"{name}.sha256").read_text(encoding="utf-8").splitlines() if line.strip())
    listed = {path.strip().lstrip("*").removeprefix("./"): digest for digest, path in pairs}
    if MANIFEST in listed:
        raise SystemExit(f"The list {name} names {MANIFEST}, which is never part of a list")
    return listed


def latest() -> str | None:
    """The latest rollback point of an approved release: the newest list by its date, or None."""
    names = sorted(p.stem for p in LISTS.glob("site-*.sha256") if NAME.fullmatch(p.stem) and p.stem != RECOVERY)
    return names[-1] if names else None


def members(archive: Path) -> dict[str, bytes]:
    """File name and content; folders are skipped, links and unsafe names refused."""
    found: dict[str, bytes] = {}
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            items = [(i.filename, i.is_dir(), lambda i=i: z.read(i)) for i in z.infolist()]
            found = check_names(items)
    else:
        with tarfile.open(archive, "r:*") as t:
            for m in t.getmembers():
                if not (m.isfile() or m.isdir()):
                    raise SystemExit(f"Refused: {m.name} is not a plain file")
            found = check_names([(m.name, m.isdir(), lambda m=m: t.extractfile(m).read()) for m in t.getmembers()])
    return found


def check_names(items) -> dict[str, bytes]:
    found = {}
    for name, is_dir, read in items:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name:
            raise SystemExit(f"Refused: unsafe name {name}")
        if not is_dir:
            found[str(PurePosixPath(*[p for p in path.parts if p != "."]))] = read()
    return found


def problems(want: dict[str, str], got: dict[str, bytes]) -> list[str]:
    found = [f"missing: {p}" for p in sorted(set(want) - set(got))]
    found += [f"not in the list: {p}" for p in sorted(set(got) - set(want))]
    found += [f"changed: {p}" for p in sorted(set(want) & set(got)) if hashlib.sha256(got[p]).hexdigest() != want[p]]
    return found


def pack(folder: Path, name: str, archive: Path) -> int:
    want = expected(name)
    got = {p: (folder / p).read_bytes() for p in want if (folder / p).is_file()}
    found = problems(want, got)
    if found:
        print("The saved copy is not the listed site.\n" + "\n".join(f"  {p}" for p in found))
        return 1
    import io
    with tarfile.open(archive, "w:gz") as t:
        for path in sorted(want):
            info = tarfile.TarInfo(path)
            info.size, info.mtime, info.mode = len(got[path]), 0, 0o644
            t.addfile(info, io.BytesIO(got[path]))
    print(f"OK: {archive} with {len(want)} files of {name}")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--latest"]:
        print(latest() or "")
        return 0
    if len(sys.argv) == 5 and sys.argv[1] == "--pack":
        return pack(Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]))
    if len(sys.argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    archive, name, site = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    want = expected(name)
    if not archive.is_file():
        print(f"No archive {archive} of the rollback point {name}. Nothing was unpacked.")
        return 1
    got = members(archive)
    found = problems(want, got)
    if found:
        print("The archive is not the listed site. Nothing was unpacked.\n" + "\n".join(f"  {p}" for p in found))
        return 1
    if site.exists() and any(site.iterdir()):
        print(f"{site} is not empty.")
        return 2
    for path, data in got.items():
        (site / path).parent.mkdir(parents=True, exist_ok=True)
        (site / path).write_bytes(data)
    print(f"OK: {len(got)} files of {name}, every checksum matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
