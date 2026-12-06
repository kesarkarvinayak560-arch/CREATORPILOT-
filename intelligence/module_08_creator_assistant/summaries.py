"""Daily / weekly / monthly niche summaries from collected metrics."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def _trend(values: Sequence[float]) -> str:
    if len(values) < 2 or not values[0]:
        return "steady"
    change = (values[-1] - values[0]) / abs(values[0])
    return "up" if change > 0.1 else "down" if change < -0.1 else "steady"


def daily_summary(
    ideas: Sequence[dict[str, Any]],
    news: Sequence[dict[str, Any]],
    rising: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    headline = f"{len(ideas)} ideas to make today"
    if news:
        headline += f", {len(news)} news items in your niche"
    return {
        "kind": "daily",
        "headline": headline,
        "breaking": [n for n in news if n.get("breaking")][:3],
        "rising_searches": [r.get("term") for r in rising][:5],
        "ideas": list(ideas)[:5],
    }


def weekly_summary(
    videos: Sequence[dict[str, Any]],
    trend_series: Sequence[float],
    calendar: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    top = sorted(videos, key=lambda v: -int(v.get("views") or 0))[:3]
    return {
        "kind": "weekly",
        "trend": _trend(trend_series),
        "top_videos": top,
        "calendar": list(calendar),
    }


def monthly_summary(
    rpm_history: Sequence[dict[str, float]],
    subscriber_series: Sequence[float],
    formats: dict[str, Any],
) -> dict[str, Any]:
    last = rpm_history[-1] if rpm_history else None
    first = rpm_history[0] if rpm_history else None
    moved = None
    if last and first and first.get("mid"):
        moved = round((last["mid"] - first["mid"]) / first["mid"], 3)
    return {
        "kind": "monthly",
        "rpm": last,
        "rpm_change": moved,
        "niche_growth": _trend(subscriber_series),
        "working_formats": formats,
    }
