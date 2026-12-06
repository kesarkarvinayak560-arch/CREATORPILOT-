"""Per-platform fit of a title and caption package."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

LIMITS = {
    "youtube": {"title": 100, "visible": 60, "description": 5000, "hashtags": 15},
    "youtube_shorts": {"title": 100, "visible": 40, "description": 5000, "hashtags": 3},
    "instagram": {"title": 0, "visible": 125, "description": 2200, "hashtags": 30},
    "tiktok": {"title": 0, "visible": 100, "description": 2200, "hashtags": 5},
}


def platform_fit(
    title: str, description: str = "", hashtags: Sequence[str] = ()
) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for platform, lim in LIMITS.items():
        notes = []
        score = 100
        head = title if lim["title"] else (description or title)
        if lim["title"] and len(title) > lim["title"]:
            score -= 40
            notes.append(f"Title over {lim['title']} characters")
        if len(head) > lim["visible"]:
            score -= 15
            notes.append(f"Only the first {lim['visible']} characters show")
        if len(description) > lim["description"]:
            score -= 30
            notes.append("Description too long")
        if len(hashtags) > lim["hashtags"]:
            score -= 10
            notes.append(f"Use at most {lim['hashtags']} hashtags")
        if platform == "youtube_shorts" and "#shorts" not in " ".join(hashtags).lower():
            score -= 5
            notes.append("Add #Shorts")
        out[platform] = {"score": max(0, score), "notes": notes}
    return out
