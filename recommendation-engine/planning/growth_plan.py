"""A four-week growth plan from channel stats, content gaps and today's ideas."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def growth_plan(
    channel: dict[str, Any],
    *,
    ideas: Sequence[dict[str, Any]] = (),
    gaps: Sequence[dict[str, Any]] = (),
    benchmark: dict[str, Any] | None = None,
    weeks: int = 4,
) -> dict[str, Any]:
    uploads = float(channel.get("uploads_per_week") or channel.get("uploads_30d", 0) / 4.3 or 0)
    target = max(1, min(3, round(uploads + 0.5))) if uploads < 3 else round(uploads)
    focus: list[str] = []
    bench = benchmark or {}
    if bench.get("uploads_per_week", {}).get("label") == "behind":
        focus.append("Consistency: peers upload more often; lock in a fixed schedule.")
    if bench.get("median_views", {}).get("label") == "behind":
        focus.append("Packaging: test two titles per video and track which angle wins.")
    if gaps:
        focus.append(f"Fill the gap: {gaps[0].get('topic')} ({gaps[0].get('reason')}).")
    if not focus:
        focus.append("Double down on the formats that already beat your median.")
    pool = [i.get("title") or i.get("topic") for i in ideas] + [g.get("topic") for g in gaps]
    pool = [p for p in pool if p]
    plan = []
    for w in range(weeks):
        picks = pool[w * target : (w + 1) * target]
        plan.append(
            {
                "week": w + 1,
                "long_videos": target,
                "shorts": target * 2,
                "topics": picks,
                "experiment": "Title A/B test on the first upload"
                if w % 2 == 0
                else "Thumbnail A/B test",
            }
        )
    return {
        "uploads_per_week_now": round(uploads, 1),
        "uploads_per_week_target": target,
        "focus": focus,
        "weeks": plan,
        "review": "Compare week-4 median views with your 90-day baseline.",
    }
