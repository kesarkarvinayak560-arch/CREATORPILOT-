"""Normalise Google Trends style series and describe their direction."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def direction(series: Sequence[float]) -> dict[str, Any]:
    """Compare the last quarter of the series with the quarter before it."""
    vals = [float(v) for v in series]
    if len(vals) < 4:
        return {"direction": "unknown", "change": 0.0, "latest": vals[-1] if vals else None}
    q = max(1, len(vals) // 4)
    recent = sum(vals[-q:]) / q
    before = sum(vals[-2 * q : -q]) / q or 1e-6
    change = (recent - before) / before
    label = "rising" if change > 0.15 else "falling" if change < -0.15 else "steady"
    return {"direction": label, "change": round(change, 3), "latest": vals[-1]}


def collect(trend_rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """``trend_rows``: ``[{term, series:[0..100], related:[...]}]`` -> scored terms."""
    out = []
    for row in trend_rows:
        series = list(row.get("series") or [])
        d = direction(series)
        demand = min(1.0, float(series[-1]) / 100) if series else 0.0
        if d["direction"] == "rising":
            demand = max(demand, min(1.0, 0.5 + d["change"] / 2))
        out.append(
            {
                "term": row.get("term"),
                **d,
                "demand": round(demand, 3),
                "related": list(row.get("related") or [])[:10],
            }
        )
    return sorted(out, key=lambda r: -r["demand"])
