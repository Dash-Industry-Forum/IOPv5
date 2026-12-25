"""Rehearse a release on the local disk, as release-site.yml would make it. Nothing is published.

    python publication/tools/release_dry_run.py OUT (--approve part07-video [--approve FOLDER ...] | --pdf-only)
                                                [--pdfs FOLDER] [--no-pdf] [--previous SITE | --releases DIR]
                                                [--deployed SITE] [--name site-YYYY-MM-DD]

The named documents are treated as approved with their present content, together with the
shared items (specs/_boilerplate, publication/parts.yaml); publication/approvals.yaml is not
read or changed. --pdf-only rehearses a release without any web edition: the published PDFs
only (editor decision D3). Then, in OUT:

1. released.txt from the same decision as check_approvals.py;
2. dist/: the released documents built with the template, their anchors checked against the
   published versions (check_anchors.py), and their PDFs (unless --no-pdf);
3. site/: the assembled site, with the published PDFs from FOLDER (each checked against its
   SHA-256 in parts.yaml) or, without --pdfs, with links to their present addresses. With
   --previous SITE (the site as deployed now, for example the site/ of an earlier rehearsal or
   the unpacked rollback point of the last release) every version folder of SITE is kept
   unchanged, and the rehearsal stops if the release would change one (assemble_site.py).
   --releases DIR does what release-site.yml does instead: it takes the latest rollback point
   of an approved release (restore_site.py --latest) from DIR/<name>/<name>.tar.gz, which
   stands in for the GitHub release of that name, unpacks it into OUT/previous/ only if every
   file matches its list, and uses that as SITE. Without a rollback point (the first release)
   there is no SITE. --deployed SITE (with --releases) stands in for the site deployed now, for
   example the site/ of the previous rehearsal: as release-site.yml does, the rehearsal first runs
   check_deployed.py against it, and stops if the latest rollback point is not that site (missing or
   stale rollback point, rolled-back site, a changed or missing file, an unknown version folder);
4. SHA256SUMS: the checksum list, as the run attaches it for the reviewer;
5. a rollback point made from SHA256SUMS and the site, packed and unpacked again with
   restore_site.py, as docs/publication/rollback.md describes after a release. With --name
   it is called NAME and kept as OUT/NAME.tar.gz and OUT/NAME.sha256, the two files that
   rollback.md adds after a release (list in publication/rollback/, archive in a GitHub release).
   SHA256SUMS is also written into the site as site-manifest.sha256, as the release job deploys it.

Each PDF is checked against the page it was made from (check_pdf.py, inside make_pdf.py).
The rehearsal fails if a document other than the approved ones is shown as a web edition,
if the home page shows data of an unreleased draft, if a link is broken, if a page shows a
path of the authoring workspace, or if the rollback point does not give back the same site.
It needs a clean working tree for specs/ and publication/, as a release does.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import check_approvals
import check_deployed
import restore_site
import template
from assemble_site import versions

TOOLS = Path(__file__).resolve().parent


def run(*args: str) -> None:
    print("$", " ".join(args), flush=True)
    res = subprocess.run([sys.executable, *args], cwd=template.ROOT, stdin=subprocess.DEVNULL)
    if res.returncode:
        raise SystemExit(f"Step failed ({res.returncode}): {' '.join(args)}")


def checksums(site: Path) -> str:
    """The list in the format of the run's checksums artifact: digest, two spaces, ./path, sorted."""
    files = sorted(p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file())
    files = [f for f in files if f != restore_site.MANIFEST]       # the manifest is this list itself
    return "".join(f"{hashlib.sha256((site / f).read_bytes()).hexdigest()}  ./{f}\n" for f in files)


def home_row(home: str, doc: dict) -> str | None:
    """The row of doc in the home page table (from <tr id=ANCHOR> to the next row or the end of the table)."""
    m = re.search(rf"<tr id=\"?{re.escape(template.anchor(doc))}\"?[ >].*?(?=<tr[ >]|</table>)", home, re.S)
    return m.group(0) if m else None


def home_problems(home: str, docs: list[dict], folders: list[str]) -> list[str]:
    """The home page must not show the version or the source of a draft that is not released.

    Each document is checked in its own row: two documents may have the same status and
    version string (for example Part 3 and Part 13, both "Working Draft 0.4"), and the row of
    a released one must not count against the other."""
    problems = []
    for doc in docs:
        if doc["folder"] in folders or "published" in doc:
            continue
        row = home_row(home, doc)
        if row is None:
            problems.append(f"the home page has no row for the unreleased {doc['folder']}")
            continue
        shown = f"{doc['status']} {template.version(doc)}"
        if shown in row:
            problems.append(f"the home page shows {shown!r} of the unreleased {doc['folder']}")
        if f'href="{doc["folder"]}.html' in row or f'{template.address(doc)}/draft/' in row:
            problems.append(f"the home page links to the unreleased {doc['folder']}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="new, empty folder")
    ap.add_argument("--approve", action="append", default=[], metavar="FOLDER", help="specs/ folder to treat as approved")
    ap.add_argument("--pdf-only", action="store_true", help="no web edition at all: a release of the published PDFs only")
    ap.add_argument("--pdfs", type=Path, help="folder with the published PDFs under their original names")
    ap.add_argument("--no-pdf", action="store_true", help="do not make PDFs of the released documents")
    ap.add_argument("--previous", type=Path, help="the site as deployed now; its version folders must not change")
    ap.add_argument("--releases", type=Path, help="stands in for the GitHub releases: take the site as deployed now from "
                                                  "DIR/<name>/<name>.tar.gz, as release-site.yml does")
    ap.add_argument("--deployed", help="stands in for the site deployed now (a folder, or an address): the latest "
                                       "rollback point must be that site (check_deployed.py)")
    ap.add_argument("--name", default="site-2099-12-31", help="name of the rollback point made at the end")
    args = ap.parse_args()
    if args.previous and args.releases:
        ap.error("--previous and --releases exclude each other")
    if args.deployed and not args.releases:
        ap.error("--deployed needs --releases")
    if bool(args.approve) == args.pdf_only:
        ap.error("give either --approve FOLDER (one or more) or --pdf-only")
    if not restore_site.NAME.fullmatch(args.name):
        ap.error(f"--name: not the name of a rollback point: {args.name}")
    out = args.out.resolve()
    if out.exists() and any(out.iterdir()):
        print(f"{out} is not empty. Choose a new folder.", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)

    # 1. The decision, with simulated approvals for exactly the present content.
    if template.git("status", "--porcelain", "--", "specs", "publication"):
        print("Uncommitted changes in specs/ or publication/: a release is made from a commit.", file=sys.stderr)
        return 1
    present = check_approvals.items()
    wanted = [f"specs/{f}" for f in args.approve]
    unknown = [w for w in wanted if w not in present]
    if unknown:
        print(f"Not a document of the site: {', '.join(unknown)}", file=sys.stderr)
        return 2
    approvals = [{"item": i, "id": present[i], "by": "dry run", "date": "dry run", "reference": "dry run"}
                 for i in [*wanted, *check_approvals.SHARED]]
    released, found = check_approvals.decide(present, approvals)
    if found or sorted(released) != sorted(wanted):
        print("The decision differs from the approvals:\n" + "\n".join(found), file=sys.stderr)
        return 1
    released_file = out / "released.txt"
    released_file.write_text("".join(r.removeprefix("specs/") + "\n" for r in released), encoding="utf-8", newline="\n")
    folders = released_file.read_text(encoding="utf-8").split()
    print("Released:", ", ".join(folders) or "no web edition (PDF-only release)")

    # 2. The site as deployed now, as the release job takes it.
    previous = args.previous.resolve() if args.previous else None
    if args.releases:
        if args.deployed:
            try:
                deployed, found = check_deployed.check(args.deployed)
            except check_deployed.Unreadable as err:
                deployed, found = None, [f"the deployed site cannot be read: {err}"]
            if found or deployed != restore_site.latest():
                print("The release cannot build on the site as deployed now:\n" + "\n".join(f"  {p}" for p in found),
                      file=sys.stderr)
                return 1
            print(f"Site as deployed now: {deployed or 'the site before the first release'}, every file checked")
        point = restore_site.latest()
        if point is None:
            print("No rollback point of an approved release: this is the first release, no version folders to keep.")
        else:
            run(str(TOOLS / "restore_site.py"), str((args.releases / point / f"{point}.tar.gz").resolve()), point, str(out / "previous"))
            previous = out / "previous"
            print(f"Site as deployed now: {point}")

    # 4. Build, as the release job does.
    dist, site = out / "dist", out / "site"
    run(str(TOOLS / "build_all.py"), "--template", "--only", str(released_file), "--out", str(dist), "--die-on", "warning", "--jobs", "1")
    run(str(TOOLS / "check_anchors.py"), str(dist))
    if not args.no_pdf:
        for folder in folders:
            if template.uses_template(folder):
                run(str(TOOLS / "make_pdf.py"), str(dist / f"{folder}.html"))

    # 5. The published PDFs must be the published files.
    data = template.catalogue()
    docs = data["parts"] + data["companions"]
    if args.pdfs:
        bad = []
        for item in [v for d in docs for v in versions(d)]:
            path = args.pdfs / item["url"].rsplit("/", 1)[1]
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                bad.append(path.name)
        if bad:
            print("Published PDFs missing or changed: " + ", ".join(bad), file=sys.stderr)
            return 1
    run(str(TOOLS / "assemble_site.py"), str(dist), str(site), "--only", str(released_file),
        *(["--pdfs", str(args.pdfs.resolve())] if args.pdfs else []),
        *(["--previous", str(previous)] if previous else []))

    # 6. Nothing unreleased on the site.
    problems = []
    # A web edition is a page made from the template (it has the meta iop-identity), at draft/ or,
    # for a release, at its version folder. Version folders kept from --previous are not new.
    kept = {p.relative_to(previous).as_posix() for p in previous.glob("*/*")} if previous else set()
    shown = sorted(p.parent.relative_to(site).as_posix() for p in site.glob("*/*/index.html")
                   if 'name="iop-identity"' in p.read_text(encoding="utf-8") and p.parent.relative_to(site).as_posix() not in kept)
    expected = sorted(f"{template.address(template.document(f))}/{template.folder_name(template.document(f))}"
                      for f in folders)
    expected = [e for e in expected if e not in kept]
    if shown != expected:
        problems.append(f"web editions on the site: {shown}; approved: {expected}")
    problems += home_problems((site / "index.html").read_text(encoding="utf-8"), docs, folders)
    if problems:
        print("The rehearsal failed:\n" + "\n".join(f"  {p}" for p in problems), file=sys.stderr)
        return 1

    # 7. Checksums and a rollback point that gives back the same site.
    sums = checksums(site)
    (out / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
    (site / restore_site.MANIFEST).write_text(sums, encoding="utf-8", newline="\n")   # as the release job deploys it
    name = args.name                                      # by default a name of the right form that no real rollback point has
    with tempfile.TemporaryDirectory() as lists:
        (Path(lists) / f"{name}.sha256").write_text(sums, encoding="utf-8", newline="\n")
        restore_site.LISTS = Path(lists)
        archive = out / f"{name}.tar.gz"
        if restore_site.pack(site, name, archive):
            return 1
        back = out / "restored"
        got = restore_site.members(archive)
        found = restore_site.problems(restore_site.expected(name), got)
        if found:
            print("The rollback point does not give back the site:\n" + "\n".join(found), file=sys.stderr)
            return 1
        for path, body in got.items():
            (back / path).parent.mkdir(parents=True, exist_ok=True)
            (back / path).write_bytes(body)
    if checksums(back) != sums:
        print("The unpacked rollback point differs from the site.", file=sys.stderr)
        return 1
    (out / f"{name}.sha256").write_text(sums, encoding="utf-8", newline="\n")
    print(f"Dry run passed: {len(folders)} document(s) released, {sums.count(chr(10))} files, "
          f"rollback point {archive.name} restores the same files. Nothing was published.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
