"""Seed a development database with a demo creator, ideas and sample results.

    python scripts/seed_dev.py

Uses the API in-process (same code paths as real requests), with the offline
LLM provider, so it needs no network or keys. Refuses to run in production.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "backend", ROOT, ROOT / "recommendation-engine", ROOT / "ml-engine" / "src"):
    sys.path.insert(0, str(p))
os.environ.setdefault("LLM_PROVIDER", "offline")

FIX = ROOT / "tests" / "fixtures"


def main() -> int:
    from fastapi.testclient import TestClient

    from app.core.config import get_settings
    from app.main import create_app

    settings = get_settings()
    if settings.app_env == "production":
        print("Refusing to seed a production database.")
        return 1

    v1 = settings.api_v1_prefix
    with TestClient(create_app(settings)) as c:
        c.patch(f"{v1}/creators/me", json={"niche": "Budget travel", "language": "English"})
        video = c.post(
            f"{v1}/videos", json={"title": "Goa on Rs 5,000", "niche": "Budget travel"}
        ).json()
        script = (FIX / "sample_script.txt").read_text(encoding="utf-8")
        c.post(f"{v1}/analysis/script-check", json={"script": script, "title": video["title"]})
        c.post(
            f"{v1}/audience/analyze",
            json={
                "comments": json.loads((FIX / "sample_comments.json").read_text(encoding="utf-8"))
            },
        )
        c.post(
            f"{v1}/experiments",
            json={
                "name": "Goa title test",
                "variants": ["Goa on Rs 5,000", "7 Goa money mistakes"],
                "video_id": video["id"],
            },
        )
        c.post(
            f"{v1}/niche/sources",
            json={
                "kind": "rss",
                "url": "https://www.thehindu.com/life-and-style/travel/feeder/default.rss",
                "label": "The Hindu travel",
            },
        )
        print(f"Seeded demo creator with video {video['id']} into {settings.database_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
