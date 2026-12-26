"""Tests of the retry in tools/env/install_dashif_boilerplate.py. No network, no install.

    python tests/test_install_boilerplate.py

- a transient failure (HTTP 503, 429, connection error) is retried and then succeeds;
- a 4xx answer such as 404 fails at once, without a retry;
- after the last attempt the error is raised, so setup still fails;
- the SHA-256 check of main() is unchanged (checked in the source).
"""
from __future__ import annotations

import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "env"))
import install_dashif_boilerplate as ib  # noqa: E402


class Answer:
    def __init__(self, status: int, body: bytes = b"ok"):
        self.status_code, self.content = status, body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code}", response=self)


def script(*steps):
    calls = []

    def get(url, timeout):
        step = steps[len(calls)]
        calls.append(url)
        if isinstance(step, Exception):
            raise step
        return step
    return get, calls


def main() -> int:
    waits: list[int] = []
    sleep = waits.append

    get, calls = script(Answer(503), requests.ConnectionError("reset"), Answer(429), Answer(200, b"data"))
    assert ib.fetch("u", get, sleep) == b"data" and len(calls) == 4 and waits == [5, 15, 30], (calls, waits)

    waits.clear()
    get, calls = script(Answer(404))
    try:
        ib.fetch("u", get, sleep)
        raise AssertionError("404 accepted")
    except requests.HTTPError:
        pass
    assert len(calls) == 1 and waits == [], "404 must not be retried"

    waits.clear()
    get, calls = script(*[Answer(503)] * ib.ATTEMPTS)
    try:
        ib.fetch("u", get, sleep)
        raise AssertionError("503 accepted after the last attempt")
    except requests.HTTPError:
        pass
    assert len(calls) == ib.ATTEMPTS, calls

    source = (ROOT / "tools" / "env" / "install_dashif_boilerplate.py").read_text(encoding="utf-8")
    assert "SHA-256 mismatch" in source and "hashlib.sha256(body)" in source, "SHA-256 check missing"
    print("OK: boilerplate fetch retries transient failures only; SHA-256 check kept")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
