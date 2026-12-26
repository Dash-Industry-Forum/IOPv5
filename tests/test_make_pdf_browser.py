"""Tests of the browser isolation of publication/tools/make_pdf.py. Starts no browser.

    python tests/test_make_pdf_browser.py

- an installed Chrome or Edge is recognised and refused (CHROME), Playwright's Chromium is accepted;
- every print uses a new temporary profile, deleted after success, after a browser failure, after a
  timeout and when the browser process cannot be ended (a fake browser stands in for Chromium);
- every workflow that runs make_pdf.py first installs Playwright's Chromium of exactly PLAYWRIGHT_VERSION,
  so CI and local PDFs come from the same Chromium build.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publication" / "tools"))
import make_pdf  # noqa: E402

FAKE = r'''
import sys, time
from pathlib import Path
args = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
profile = Path(args["user-data-dir"]); (profile / "Default").mkdir(parents=True, exist_ok=True)
(profile / "Default" / "Preferences").write_text("{}"); (Path(sys.argv[0]).parent / "profiles.txt").open("a").write(str(profile) + "\n")
mode = (Path(sys.argv[0]).parent / "mode.txt").read_text().strip()
if mode == "ok": Path(args["print-to-pdf"]).write_bytes(b"%PDF-1.4\n%%EOF\n")
if mode == "hang": time.sleep(60)
'''


def run(mode: str, work: Path):
    (work / "mode.txt").write_text(mode)
    (work / "profiles.txt").write_text("")
    real = subprocess.Popen
    started = []

    def fake_popen(cmd, **kw):
        if not (isinstance(cmd, list) and cmd and cmd[0] == "fake-chromium"):
            return real(cmd, **kw)                        # taskkill and anything else run for real
        p = real([getattr(sys, "_base_executable", sys.executable), str(work / "fake.py"), *cmd[1:]], **kw)
        started.append(p)
        return p
    make_pdf.subprocess.Popen = fake_popen
    pdf = work / "out.pdf"
    outcome = "ok"
    try:
        make_pdf.print_page("fake-chromium", work / "page.html", pdf)
    except SystemExit:
        outcome = "exit"
    except subprocess.TimeoutExpired:
        outcome = "timeout"
    except RuntimeError:
        outcome = "runtime"
    finally:
        make_pdf.subprocess.Popen = real
    profiles = [Path(x) for x in (work / "profiles.txt").read_text().split()]
    return outcome, pdf.is_file(), profiles, started


def main() -> int:
    cases = {
        r"C:\Program Files\Google\Chrome\Application\chrome.exe": True,
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe": True,
        "/usr/bin/google-chrome": True, "/opt/google/chrome/chrome": True,
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome": True,
        r"C:\Users\u\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe": False,
        "/home/runner/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome": False,
    }
    wrong = [p for p, installed in cases.items() if bool(make_pdf.INSTALLED.search(p)) != installed]
    assert not wrong, f"installed-browser detection wrong for {wrong}"
    assert all(f in make_pdf.FLAGS for f in ("--disable-sync", "--disable-extensions", "--no-first-run")), "isolation flags missing"

    for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        if "make_pdf.py" not in text:
            continue
        install = f"npx --yes playwright@{make_pdf.PLAYWRIGHT_VERSION} install --with-deps chromium"
        assert install in text, f"{wf.name}: runs make_pdf.py without installing {install}"
        assert text.index(install) < text.index("python publication/tools/make_pdf.py"), f"{wf.name}: Chromium installed after make_pdf.py"
        others = set(re.findall(r"playwright@([0-9.]+)", text)) - {make_pdf.PLAYWRIGHT_VERSION}
        assert not others, f"{wf.name}: other Playwright versions {others}"

    make_pdf.TIMEOUT = 6                                 # the fake starts in about 1.5 s
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "fake.py").write_text(FAKE)
        (work / "page.html").write_text("<p>x")
        for mode, expected in (("ok", "ok"), ("fail", "exit"), ("hang", "timeout")):
            outcome, made, profiles, started = run(mode, work)
            assert outcome == expected, (mode, outcome)
            assert made == (mode == "ok"), (mode, made)
            assert profiles and all(p.name.startswith("make-pdf-") for p in profiles), (mode, profiles)
            assert not any(p.exists() for p in profiles), f"{mode}: profile left: {profiles}"
            assert all(p.poll() is not None for p in started), f"{mode}: browser process still running"
            print(f"ok  {mode:5s} -> {outcome:7s} {len(profiles)} profile(s) created and deleted")

        # The process cannot be ended (as seen on Windows): the profile must still be deleted, and the run fails.
        real_kill = make_pdf._kill

        def failing_kill(proc):
            real_kill(proc)                               # end the fake, then report a failure as on Windows
            raise RuntimeError("Chromium did not end")
        make_pdf._kill = failing_kill
        try:
            outcome, made, profiles, started = run("hang", work)
        finally:
            make_pdf._kill = real_kill
        assert outcome == "runtime", outcome
        assert profiles and not any(p.exists() for p in profiles), f"kill failure: profile left: {profiles}"
        print(f"ok  kill failure -> {outcome}, {len(profiles)} profile(s) deleted")
    print("OK: installed Chrome/Edge refused; temporary profiles deleted after success, failure and timeout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
