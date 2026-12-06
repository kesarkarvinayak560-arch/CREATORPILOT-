"""Report which optional services and keys are configured. Never prints secret values.

python scripts/check_env.py
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


def mark(ok: bool) -> str:
    return "ok  " if ok else "--  "


def main() -> int:
    from app.core.config import get_settings

    s = get_settings()
    rows = [
        ("Python >= 3.11", sys.version_info >= (3, 11), "required"),
        ("ffmpeg on PATH", shutil.which("ffmpeg") is not None, "video review, clips"),
        ("SECRET_KEY changed", "dev-only" not in s.secret_key, "required in production"),
        ("YOUTUBE_API_KEY", bool(s.youtube_api_key), "live channel data (else public feeds)"),
        ("NEWS_API_KEY", bool(s.news_api_key), "news feed (else RSS only)"),
        (
            "Google OAuth",
            bool(s.google_client_id and s.google_client_secret),
            "Google sign-in, YouTube connect",
        ),
        ("Meta app", bool(s.meta_app_id and s.meta_app_secret), "Instagram publishing"),
        ("Celery broker", bool(s.celery_broker_url), "background workers (else inline)"),
        (
            "anthropic package",
            importlib.util.find_spec("anthropic") is not None,
            "LLM generation (else rules)",
        ),
        (
            "cryptography package",
            importlib.util.find_spec("cryptography") is not None,
            "encrypted OAuth tokens",
        ),
    ]
    width = max(len(r[0]) for r in rows)
    for name, ok, why in rows:
        print(f"{mark(ok)}{name:<{width}}  {why}")
    print("\nLLM credentials: run `ant auth login`, or set ANTHROPIC_API_KEY.")
    return 0 if rows[0][1] else 1


if __name__ == "__main__":
    sys.exit(main())
