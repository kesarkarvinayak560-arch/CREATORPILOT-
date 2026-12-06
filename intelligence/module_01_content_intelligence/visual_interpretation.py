"""Visuals: how often the picture changes, and flat stretches with no change."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.text_utils import fmt_ts

STATIC_LIMIT_S = 8.0


def interpret_visuals(
    motion_windows: Sequence[float],
    *,
    window_s: float,
    static_stretches: Sequence[Sequence[float]] = (),
    change_threshold: float = 0.08,
) -> dict[str, Any]:
    values = [float(v) for v in motion_windows]
    if not values:
        return {"available": False, "notes": [], "change_rate_per_min": None}
    changes = sum(1 for v in values if v >= change_threshold)
    minutes = max(1e-6, len(values) * window_s / 60)
    notes = []
    for start, end in static_stretches:
        if end - start >= STATIC_LIMIT_S:
            notes.append(
                {
                    "at_s": float(start),
                    "kind": "fix",
                    "text": f"No visual change for {end - start:.0f}s at {fmt_ts(start)}: "
                    "add B-roll, a zoom or on-screen text.",
                }
            )
    rate = changes / minutes
    if rate >= 6:
        notes.append(
            {"at_s": 0, "kind": "strength", "text": "Frequent visual changes keep it moving."}
        )
    return {
        "available": True,
        "change_rate_per_min": round(rate, 2),
        "mean_motion": round(sum(values) / len(values), 4),
        "notes": notes[:5],
    }
