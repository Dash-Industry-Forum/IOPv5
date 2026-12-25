"""Build documents and record every file the build opens: nothing may come from outside the publication.

    python publication/tools/check_independence.py OUT [--part FOLDER ...]

The publication is made from specs/ and publication/ only. It must not read the RAG knowledge
base (rag/), research or validation material of the repository (archive/, dist-validation/,
rag-authoring-starter/, docs/, tools/, mcp-server/, authoring/), the licensed corpus
(IOP_CORPUS_DIR) or the shared asset folders kept outside the repository (_assets).

The check runs build_all.py --template for the named documents (default: Parts 2 and 7, which
between them use every feature of the template) with a Python audit hook in every Python
process of the build, Bikeshed included. The hook writes each opened path to a log, and the
check fails if one of them is in a forbidden place. It complements the static check of PR #130
(tests/test_build_independence.py: no tool names a rag/ path) and the output check of
assemble_site.py (no released page shows a rag/ path).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import template

ROOT = template.ROOT
ALLOWED = ("specs", "publication", ".git", ".venv")       # inside the repository (.venv: the toolchain)
FORBIDDEN_NAMES = ("_assets",)                              # anywhere outside the repository
HOOK = r'''
import os, sys
_log = os.environ.get("IOP_OPEN_LOG")
if _log:
    _out = open(_log, "a", encoding="utf-8", buffering=1)     # opened once, before the hook exists
    _busy = [False]
    def _hook(event, args):
        if event != "open" or _busy[0] or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        _busy[0] = True                                       # writing must not raise events of its own
        try:
            _out.write(os.path.abspath(os.fsdecode(args[0])) + "\n")
        except Exception:
            pass
        finally:
            _busy[0] = False
    sys.addaudithook(_hook)
'''


def forbidden(path: str, out: Path) -> bool:
    p = Path(path)
    try:
        inside = p.resolve().relative_to(ROOT.resolve())
    except ValueError:
        inside = None
    except OSError:
        return False
    if inside is not None:
        if out.resolve() in p.resolve().parents or not inside.parts:
            return False
        return inside.parts[0] not in ALLOWED
    corpus = os.environ.get("IOP_CORPUS_DIR")
    if corpus and Path(corpus).resolve() in p.resolve().parents:
        return True
    return any(part in FORBIDDEN_NAMES for part in p.parts)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="output folder of the build")
    ap.add_argument("--part", action="append", help="specs/ folder to build (repeatable)")
    args = ap.parse_args()
    parts = args.part or ["part02-core-cmaf", "part07-video"]
    out = args.out.resolve()
    with tempfile.TemporaryDirectory() as hook_dir:
        (Path(hook_dir) / "sitecustomize.py").write_text(HOOK, encoding="utf-8")
        log = Path(hook_dir) / "opened.txt"
        env = {**os.environ, "IOP_OPEN_LOG": str(log),
               "PYTHONPATH": os.pathsep.join(filter(None, [hook_dir, os.environ.get("PYTHONPATH")]))}
        for part in parts:
            res = subprocess.run([sys.executable, str(ROOT / "publication/tools/build_all.py"), "--template", "--part", part,
                                  "--out", str(out), "--die-on", "warning"], cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
            if res.returncode:
                print(res.stdout[-3000:])
                print(f"The build of {part} failed.", file=sys.stderr)
                return 1
        opened = sorted(set(log.read_text(encoding="utf-8").splitlines())) if log.is_file() else []
    if not opened:
        print("The audit hook recorded nothing; the check did not run.", file=sys.stderr)
        return 1
    # Bikeshed, a separate process, reads the .inc.md files: if none is in the log, the hook missed it.
    includes = [p for p in opened if p.endswith(".inc.md") and str((ROOT / "specs").resolve()) in str(Path(p).resolve())]
    if not includes:
        print("The audit hook did not see Bikeshed read the sources; the check did not run.", file=sys.stderr)
        return 1
    bad = [p for p in opened if forbidden(p, out)]
    in_repo = sum(1 for p in opened if str(ROOT.resolve()) in str(Path(p).resolve()))
    print("\n".join(f"read outside the publication: {p}" for p in bad))
    print(f"{len(parts)} document(s) built; {len(opened)} files opened, {in_repo} of them in the repository; "
          f"{len(bad)} outside specs/ and publication/")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
