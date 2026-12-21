#!/usr/bin/env python3
"""Build all Bikeshed specs into an output directory (cross-platform).

Stages shared boilerplate into each spec dir (Bikeshed chroots includes to the .bs
directory), builds every specs/<part>/*.bs, copies the HTML into --out preserving a
flat <part>.html layout, and writes an index.html overview page (the
dashif.org/IOP landing summary).

Usage:
    python tools/publication/build_all.py --out ../dist [--die-on warning]
    python tools/publication/build_all.py --part part04-live-low-latency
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

ROOT = Path(__file__).resolve().parents[2]        # rag-authoring-starter/
SPECS = ROOT / "specs"
SHARED = SPECS / "_boilerplate"

# Per-part one-line summaries for the overview page (aligned with, and simplified
# from, https://dashif.org/guidelines/iop-v5/).
PART_SUMMARY = {
    "part01-overview": "Overview, architecture and interfaces: reference architecture, interfaces and functional blocks.",
    "part02-core-cmaf": "Core principles and CMAF mapping: DASH data and timing model and the mapping of CMAF to DASH.",
    "part03-on-demand": "On-demand services: requirements and recommendations for DASH on-demand.",
    "part04-live-low-latency": "Live and low-latency live services: live service offerings including low-latency.",
    "part05-ad-insertion": "Ad insertion: SSAI and SGAI in a CMAF/DASH workflow.",
    "part06-content-protection": "Content protection and security: CENC, key rotation, ECCP and the content-protection schema.",
    "part07-video": "Video: CMAF media profiles and DASH signalling for video tracks.",
    "part08-audio": "Audio: audio interoperability points, coding profiles, packaging and MPD parameters.",
    "part09-text": "Text: subtitle and caption interoperability points and signalling.",
    "part10-events": "Events: MPD and inband events and timed metadata tracks.",
    "part11-additional-technologies": "Additional functionalities: thumbnails, query/token mechanisms, metadata tracks.",
    "part12-conformance-reference-tools": "Conformance and reference tools: validator, dash.js, livesim2 and test assets.",
    "part13-feature-inventory": "Feature inventory: DASH feature taxonomy and references to IOPv5 parts, DASH-IF-IOP extensions, tools and examples.",
}


def stage_shared(spec_dir: Path) -> list[Path]:
    staged: list[Path] = []
    if SHARED.is_dir():
        for inc in sorted(SHARED.glob("*.inc.md")):
            dest = spec_dir / f"_shared-{inc.name}"
            shutil.copyfile(inc, dest)
            staged.append(dest)
    return staged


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
                if img_file.is_file():
                    shutil.copy2(img_file, dst / img_file.name)
    # Copy root-level image files (e.g. Part 4 MpdUpdate-*.png)
    for img_file in spec_dir.iterdir():
        if img_file.is_file() and img_file.suffix.lower() in (
                ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"):
            shutil.copy2(img_file, out_dir / img_file.name)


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
        cmd += ["--md-Local-Boilerplate=header yes", "--md-Boilerplate=copyright off, conformance off"]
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


def write_index(out_dir: Path, built: list[str]) -> None:
    rows = []
    for name in sorted(PART_SUMMARY):
        summary = PART_SUMMARY[name]
        if name in built:
            link = f'<a href="{name}.html">{name}</a>'
        else:
            link = f'{name} <em>(under development)</em>'
        rows.append(f"    <tr><td>{link}</td><td>{summary}</td></tr>")
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DASH-IF IOP v5 — Overview</title>
<style>
 body {{ font-family: system-ui, sans-serif; max-width: 60rem; margin: 2rem auto; padding: 0 1rem; }}
 table {{ border-collapse: collapse; width: 100%; }}
 td, th {{ border: 1px solid #ccc; padding: .5rem .75rem; text-align: left; vertical-align: top; }}
 th {{ background: #f2f2f2; }}
 em {{ color: #888; }}
</style>
</head>
<body>
<h1>DASH-IF Interoperability Guidelines, Version 5 (IOP V5)</h1>
<p>IOP V5 is a multi-part set of documents. Version 5 is defined for use with
MPEG-DASH (ISO/IEC 23009-1) and constrained to deliver media formatted according
to MPEG CMAF (ISO/IEC 23000-19). This page is generated from the specification
sources; parts marked <em>under development</em> are not yet built here.</p>
<table>
  <thead><tr><th>Part</th><th>Summary</th></tr></thead>
  <tbody>
{chr(10).join(rows)}
  </tbody>
</table>
<p>Source repository:
<a href="https://github.com/Dash-Industry-Forum/IOPv5">Dash-Industry-Forum/IOPv5</a>.</p>
</body>
</html>
"""
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    print(f"[index] wrote {out_dir / 'index.html'}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist", help="output directory")
    ap.add_argument("--die-on", choices=["nothing", "fatal", "link-error", "warning"],
                    default=None, help="Bikeshed error level that aborts the build")
    ap.add_argument("--part", help="build only this specs/ folder; the index page is not written")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1),
                    help="parts to build in parallel (default: up to 4)")
    ap.add_argument("--template", action="store_true",
                    help="use the new publication template for the parts that enable it (prototype)")
    args = ap.parse_args()

    out_dir = (ROOT / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    spec_dirs = [p for p in sorted(SPECS.iterdir())
                 if p.is_dir() and p.name != "_boilerplate" and any(p.glob("*.bs"))]
    if args.part:
        spec_dirs = [p for p in spec_dirs if p.name == args.part]
        if not spec_dirs:
            print(f"Unknown part: {args.part}", file=sys.stderr)
            return 2

    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        results = list(pool.map(lambda d: build_one(d, out_dir, args.die_on, args.template), spec_dirs))
    built = [d.name for d, ok in zip(spec_dirs, results) if ok]
    failed = [d.name for d, ok in zip(spec_dirs, results) if not ok]

    if not args.part:
        if args.template:
            (out_dir / "index.html").write_text(template.landing(built), encoding="utf-8")
        else:
            write_index(out_dir, built)

    print(f"\nBuilt {len(built)} spec(s); {len(failed)} failed.")
    if failed:
        print("Failed:", ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
