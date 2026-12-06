"""Smoke test a running CreatorPilot API over HTTP.

    python tests/end_to_end/smoke.py --base http://localhost:8000

Exits non-zero on the first failing check. Uses the demo account, so run it
against development or staging, never production.
"""

from __future__ import annotations

import argparse
import sys

import httpx

SCRIPT = (
    "Did you know most people overspend in Goa by day two? Here is how to avoid it. "
    "First, book the train early. Second, stay in the north. Finally, eat local."
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://localhost:8000")
    args = parser.parse_args()
    v1 = f"{args.base.rstrip('/')}/api/v1"
    checks = [
        ("health", "GET", f"{args.base.rstrip('/')}/health", None),
        ("modules", "GET", f"{v1}/health/modules", None),
        ("script check", "POST", f"{v1}/analysis/script-check", {"script": SCRIPT}),
        ("titles", "POST", f"{v1}/packaging/titles", {"topic": "Goa on a budget", "k": 10}),
        ("growth plan", "GET", f"{v1}/growth-plan", None),
        ("assistant", "POST", f"{v1}/assistant/ask", {"question": "What should I post this week?"}),
    ]
    with httpx.Client(timeout=60) as client:
        for name, method, url, body in checks:
            res = client.request(method, url, json=body)
            ok = res.status_code < 400
            print(f"{'ok ' if ok else 'FAIL'} {name:<14} {res.status_code}")
            if not ok:
                print(res.text[:500])
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
