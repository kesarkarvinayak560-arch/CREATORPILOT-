"""Engagement rates and how they compare with the creator's baseline."""

from __future__ import annotations

from typing import Any


def rates(views: int, likes: int = 0, comments: int = 0, shares: int = 0) -> dict[str, float]:
    v = max(1, int(views))
    return {
        "like_rate": round(likes / v, 5),
        "comment_rate": round(comments / v, 5),
        "share_rate": round(shares / v, 5),
        "engagement_rate": round((likes + comments + shares) / v, 5),
    }


def compare_to_baseline(current: dict[str, float], baseline: dict[str, float]) -> dict[str, Any]:
    """Ratio to baseline per metric with a plain label (above / typical / below)."""
    out: dict[str, Any] = {}
    for key, value in current.items():
        base = baseline.get(key)
        if not base:
            continue
        ratio = value / base
        label = "above" if ratio >= 1.25 else "below" if ratio <= 0.8 else "typical"
        out[key] = {"value": value, "baseline": base, "ratio": round(ratio, 2), "label": label}
    return out


def analyse_engagement(
    stats: dict[str, Any], baseline: dict[str, float] | None = None
) -> dict[str, Any]:
    current = rates(
        int(stats.get("views") or 0),
        int(stats.get("likes") or 0),
        int(stats.get("comments") or 0),
        int(stats.get("shares") or 0),
    )
    return {"rates": current, "vs_baseline": compare_to_baseline(current, baseline or {})}
