"""Spread ideas over the next weeks at the creator's cadence on their best days."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, timedelta
from typing import Any

DAY_INDEX = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}


def build_calendar(
    ideas: Sequence[dict[str, Any]],
    *,
    start: date,
    weeks: int = 2,
    per_week: int = 2,
    best_days: Sequence[str] = ("Tue", "Fri"),
    shorts_per_long: int = 2,
) -> list[dict[str, Any]]:
    days = sorted(DAY_INDEX[d] for d in best_days if d in DAY_INDEX) or [1, 4]
    slots: list[date] = []
    for w in range(weeks):
        monday = start - timedelta(days=start.weekday()) + timedelta(weeks=w)
        for d in days[:per_week]:
            day = monday + timedelta(days=d)
            if day >= start:
                slots.append(day)
    plan = []
    for slot, idea in zip(slots, ideas, strict=False):
        plan.append(
            {
                "date": slot.isoformat(),
                "format": "long",
                "title": idea.get("title"),
                "idea_id": idea.get("id"),
            }
        )
        for s in range(shorts_per_long):
            plan.append(
                {
                    "date": (slot + timedelta(days=s + 1)).isoformat(),
                    "format": "short",
                    "title": f"Clip {s + 1} from: {idea.get('title')}",
                    "idea_id": idea.get("id"),
                }
            )
    return sorted(plan, key=lambda p: p["date"])
