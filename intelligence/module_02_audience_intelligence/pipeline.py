"""Module 02 pipeline: comments + stats (+ retention) -> audience insights."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_02_audience_intelligence.audience_segments import segment
from intelligence.module_02_audience_intelligence.comment_interpretation import interpret_all
from intelligence.module_02_audience_intelligence.disengagement_segments import disengagement
from intelligence.module_02_audience_intelligence.engagement_analysis import analyse_engagement
from intelligence.module_02_audience_intelligence.format_preferences import format_preferences
from intelligence.module_02_audience_intelligence.interest_extraction import extract_interests

MODULE_ID = "module_02_audience_intelligence"


def analyse_audience(
    comments: Sequence[Any],
    *,
    stats: dict[str, Any] | None = None,
    baseline: dict[str, float] | None = None,
    retention_curve: Sequence[Sequence[float]] | None = None,
    duration_s: float = 0.0,
    videos: Sequence[dict[str, Any]] = (),
    niche: str = "",
) -> dict[str, Any]:
    parsed = interpret_all(comments)
    n = len(parsed)
    avg_sent = sum(c.sentiment for c in parsed) / n if n else 0.0
    by_likes = sorted(parsed, key=lambda c: -c.likes)
    interests = extract_interests(parsed, exclude=niche.split())
    return {
        "module": MODULE_ID,
        "comment_count": n,
        "sentiment": round(avg_sent, 3),
        "segments": segment(parsed),
        "interests": [str(i["term"]) for i in interests],
        "questions": [c.text[:200] for c in by_likes if c.kind == "question"][:8],
        "requests": [c.text[:200] for c in by_likes if c.kind == "request"][:8],
        "format_preferences": format_preferences(parsed, videos),
        "engagement": analyse_engagement(stats, baseline) if stats else None,
        "disengagement": disengagement(retention_curve, duration_s, parsed),
    }
