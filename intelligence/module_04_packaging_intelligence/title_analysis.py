"""Title analysis: heuristic score plus what a phone actually shows."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from intelligence.module_04_packaging_intelligence.variant_heuristic_scoring import (
    MOBILE_VISIBLE_CHARS,
    score_title,
)


def mobile_preview(title: str, limit: int = MOBILE_VISIBLE_CHARS) -> str:
    clean = " ".join(title.split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rsplit(" ", 1)[0] + "…"


def analyse_title(
    title: str, *, topic: str | None = None, keywords: Iterable[str] = ()
) -> dict[str, Any]:
    scored = score_title(title, topic=topic, keywords=list(keywords))
    chars = len(" ".join(title.split()))
    return {
        "title": scored.title,
        "score": scored.score,
        "angle": scored.angle,
        "chars": chars,
        "mobile_preview": mobile_preview(title),
        "truncated_on_mobile": chars > MOBILE_VISIBLE_CHARS,
        "checks": [
            {"key": c.key, "label": c.label, "status": c.status, "detail": c.detail}
            for c in scored.checks
        ],
        "label": "quality check, not a CTR prediction",
    }
