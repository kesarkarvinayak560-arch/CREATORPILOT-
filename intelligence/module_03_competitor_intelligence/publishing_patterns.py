"""When peers publish and which slots get more views."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from intelligence.module_03_competitor_intelligence.public_channel_analysis import median, parse_ts

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def publishing_patterns(
    videos: Sequence[dict[str, Any]], *, utc_offset_h: float = 0
) -> dict[str, Any]:
    by_day: dict[int, list[float]] = defaultdict(list)
    by_hour: dict[int, list[float]] = defaultdict(list)
    for v in videos:
        ts = parse_ts(v.get("published_at"))
        if ts is None:
            continue
        views = float(v.get("views") or 0)
        by_day[ts.weekday()].append(views)
        by_hour[int((ts.hour + utc_offset_h) % 24)].append(views)
    overall = median([float(v.get("views") or 0) for v in videos]) or 1.0
    days = [
        {"day": DAYS[d], "count": len(vals), "lift": round(median(vals) / overall, 2)}
        for d, vals in by_day.items()
    ]
    hours = [
        {"hour": h, "count": len(vals), "lift": round(median(vals) / overall, 2)}
        for h, vals in by_hour.items()
        if len(vals) >= 2
    ]
    days.sort(key=lambda x: -x["lift"])
    hours.sort(key=lambda x: -x["lift"])
    return {"by_day": days, "best_hours": [h["hour"] for h in hours[:3]], "by_hour": hours}
