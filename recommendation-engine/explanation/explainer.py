"""Turn evidence into short, checkable reasons.

The research doc asks for reasons like "searches rising, only 3 videos in
the past year, similar channels got 5x their average views". Each phrase
here is built from a number the creator could verify.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def _pct(x: float) -> str:
    return f"{x:+.0%}"


def explain_idea(signals: Mapping[str, Any]) -> list[str]:
    reasons: list[str] = []
    trend = signals.get("trend_change")
    if trend is not None and trend > 0.15:
        reasons.append(f"Searches rising ({_pct(float(trend))} vs the previous period)")
    supply = signals.get("videos_past_year")
    if supply is not None:
        reasons.append(
            f"Only {supply} videos in the past year"
            if supply <= 10
            else f"{supply} videos in the past year"
        )
    lift = signals.get("small_channel_lift")
    if lift and lift >= 2:
        reasons.append(f"Similar small channels got {lift:.0f}x their average views")
    questions = signals.get("comment_questions")
    if questions:
        reasons.append(f"{questions} viewers asked about this in comments")
    if signals.get("new_suggestion"):
        reasons.append("Newly appearing in YouTube search suggestions")
    return reasons or ["Matches your niche and recent demand signals"]


def explain_recommendation(rec: Mapping[str, Any]) -> str:
    """``rec``: ``{action, reason, at_s?, evidence?}`` -> one sentence."""
    at = rec.get("at_s")
    when = ""
    if at is not None:
        when = f"At {int(at // 60)}:{int(at % 60):02d}, "
    reason = str(rec.get("reason", "")).rstrip(".")
    action = str(rec.get("action", "")).rstrip(".")
    return f"{when}{action[:1].upper()}{action[1:]} because {reason[:1].lower()}{reason[1:]}."


def explain_score(breakdown: list[Mapping[str, Any]]) -> str:
    if not breakdown:
        return ""
    best = max(breakdown, key=lambda b: b.get("score", 0))
    worst = min(breakdown, key=lambda b: b.get("score", 0))
    return (
        f"Strongest: {best.get('label')} ({best.get('score')}). "
        f"Biggest opportunity: {worst.get('label')} ({worst.get('score')}). "
        "This is potential based on patterns, not a prediction of views."
    )
