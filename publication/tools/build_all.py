#!/usr/bin/env python3
"""Build all Bikeshed specs into an output directory (cross-platform).

Stages shared boilerplate into each spec dir (Bikeshed chroots includes to the .bs
directory), builds every specs/<part>/*.bs, copies the HTML into --out preserving a
flat <part>.html layout, and writes an index.html overview page (the
dashif.org/IOP landing summary).

Usage:
    python publication/tools/build_all.py --out dist [--die-on warning]
    python publication/tools/build_all.py --part part04-live-low-latency
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import template

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "specs"
SHARED = SPECS / "_boilerplate"


def stage_shared(spec_dir: Path) -> list[Path]:
    staged: list[Path] = []
    if SHARED.is_dir():
        for inc in sorted(SHARED.glob("*.inc.md")):
            dest = spec_dir / f"_shared-{inc.name}"
            shutil.copyfile(inc, dest)
            staged.append(dest)
    return staged


def copy_image(source: Path, target: Path) -> None:
    """All parts share the output folder, so two different images must not have the same name."""
    inside = source.relative_to(SPECS).parts[1:]
    for other in SPECS.glob("*/" + "/".join(inside)):
        if other != source and other.read_bytes() != source.read_bytes():
            raise SystemExit(f"Two different images have the same name: {source} and {other}")
    shutil.copy2(source, target)


def copy_images(spec_dir: Path, out_dir: Path) -> None:
    """Copy images/diagrams directories and root-level image files from a spec
    to the output directory."""
    # Copy named image subdirectories
    for img_dir_name in ("images", "Images", "figures", "Figures",
                         "Diagrams", "diagrams"):
        src = spec_dir / img_dir_name
        if src.is_dir():
            dst = out_dir / img_dir_name
            dst.mkdir(parents=True, exist_ok=True)
            for img_file in src.iterdir():
                if img_file.is_file() and img_file.suffix != ".md":
                    copy_image(img_file, dst / img_file.name)
    # Copy root-level image files (e.g. Part 4 MpdUpdate-*.png)
    for img_file in spec_dir.iterdir():
        if img_file.is_file() and img_file.suffix.lower() in (
                ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"):
            copy_image(img_file, out_dir / img_file.name)


def relative_links(page: Path) -> None:
    """Links between the parts are written with an address that does not exist (template.OLD_ADDRESS).

    In the built files they point to the file next to it, as the folder of a build has all parts.
    assemble_site.py turns them into the addresses of the site, make_pdf.py into permanent addresses.
    """
    text = page.read_text(encoding="utf-8")
    data = template.catalogue()
    for doc in data["parts"] + data["companions"]:
        text = text.replace(f'href="{template.OLD_ADDRESS}{doc["folder"]}.html', f'href="{doc["folder"]}.html')
        # Reference lists also show the address as text: show the permanent one.
        text = text.replace(f'>{template.OLD_ADDRESS}{doc["folder"]}.html<', f'>{template.permanent(data, doc)}<')
    # Bikeshed titles the generated list "Non-Normative References"; the published parts say "Informative
    # references" (publication-review PR-12). The anchor (#informative) stays.
    text = text.replace('id="informative"><span class="content">Non-Normative References</span>',
                        'id="informative"><span class="content">Informative References</span>')
    page.write_text(text, encoding="utf-8")


def build_one(spec_dir: Path, out_dir: Path, die_on: str | None, new_template: bool = False) -> bool:
    bs = next(iter(sorted(spec_dir.glob("*.bs"))), None)
    if not bs:
        return True  # nothing to build here
    staged = stage_shared(spec_dir)
    templated = new_template and template.uses_template(spec_dir.name)
    out_html = out_dir / f"{spec_dir.name}.html"
    # --no-update: an automatic data update would replace Bikeshed's data files and
    # drop the DASH-IF group registration in the middle of a build.
    cmd = [sys.executable, "-m", "bikeshed", "--no-update"]
    if die_on:
        cmd += ["--die-on", die_on]
    cmd += ["spec", str(bs), str(out_html)]
    if templated:
        cmd += ["--md-Local-Boilerplate=header yes", "--md-Boilerplate=copyright off, conformance off",
                "--md-Dark-Mode=no",
                # The address the page will have on the site (/IOPv5/part-N/draft/, or /IOPv5/part-N/<version>/
                # for a release), in place of the URL line of the .bs file, which names an address that does not exist.
                f"--md-ED={template.canonical(template.catalogue(), template.document(spec_dir.name))}"]
    try:
        if templated:
            staged += template.stage(spec_dir)
        out_html.unlink(missing_ok=True)
        res = subprocess.run(
            cmd, cwd=spec_dir, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        ok = res.returncode == 0 and out_html.exists()
        if ok and templated:
            relative_links(out_html)
            if template.has_diagrams(out_html.read_text(encoding="utf-8")):
                shutil.copy2(template.VENDOR / template.MERMAID, out_dir / template.MERMAID)
        if ok:
            copy_images(spec_dir, out_dir)
            summary = f"   -> {out_html} ({out_html.stat().st_size} bytes)"
        else:
            summary = f"   !! build failed for {spec_dir.name}"
        print(f"[build] {spec_dir.name}\n{res.stdout.rstrip()}\n{summary}", flush=True)
        return ok
    finally:
        for f in staged:
            f.unlink(missing_ok=True)


def main() -> int:
    sys.stdout.reconfigure(errors="replace")              # Bikeshed messages have signs that a Windows console lacks
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist", help="output directory")
    ap.add_argument("--die-on", choices=["nothing", "fatal", "link-error", "warning"],
                    default=None, help="Bikeshed error level that aborts the build")
    ap.add_argument("--part", help="build only this specs/ folder; the index page is not written")
    ap.add_argument("--only", type=Path, help="file with the specs/ folders to build, one per line, as written by "
                    "check_approvals.py --released; the index page lists the others as not released")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1),
                    help="parts to build in parallel (default: up to 4)")
    ap.add_argument("--template", action="store_true",
                    help="use the new publication template for the parts that enable it (prototype)")
    args = ap.parse_args()

    out_dir = (ROOT / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(template.TEMPLATE / template.LOGO, out_dir / template.LOGO)

    spec_dirs = [p for p in sorted(SPECS.iterdir())
                 if p.is_dir() and p.name != "_boilerplate" and any(p.glob("*.bs"))]
    if args.part:
        spec_dirs = [p for p in spec_dirs if p.name == args.part]
        if not spec_dirs:
            print(f"Unknown part: {args.part}", file=sys.stderr)
            return 2
    if args.only:
        wanted = args.only.read_text(encoding="utf-8").split()
        unknown = set(wanted) - {p.name for p in spec_dirs}
        if unknown:
            print(f"--only: unknown folders: {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        if not wanted:
            print("--only: no folder, so no web edition: a PDF-only release (only the home page is built)")
        spec_dirs = [p for p in spec_dirs if p.name in wanted]

    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        results = list(pool.map(lambda d: build_one(d, out_dir, args.die_on, args.template), spec_dirs))
    built = [d.name for d, ok in zip(spec_dirs, results) if ok]
    failed = [d.name for d, ok in zip(spec_dirs, results) if not ok]

    if not args.part:
        note = "Not released yet" if args.only else "Not in this build"
        (out_dir / "index.html").write_text(template.landing(built, note, release=bool(args.only)), encoding="utf-8")

    print(f"\nBuilt {len(built)} spec(s); {len(failed)} failed.")
    if failed:
        print("Failed:", ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
