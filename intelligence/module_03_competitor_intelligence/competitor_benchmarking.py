"""Where the creator stands against a peer set."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def percentile(value: float, population: Sequence[float]) -> float:
    if not population:
        return 0.5
    below = sum(1 for p in population if p < value)
    equal = sum(1 for p in population if p == value)
    return round((below + 0.5 * equal) / len(population), 3)


def benchmark(creator: dict[str, Any], peers: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """``creator``/``peers``: outputs of ``analyse_channel``."""
    out: dict[str, Any] = {}
    for m in ("median_views", "uploads_per_week", "views_per_subscriber"):
        pop = [float(p[m]) for p in peers if p.get(m) is not None]
        mine = creator.get(m)
        if mine is None or not pop:
            continue
        pct = percentile(float(mine), pop)
        out[m] = {
            "value": mine,
            "peer_median": sorted(pop)[len(pop) // 2],
            "percentile": pct,
            "label": "leading" if pct >= 0.75 else "behind" if pct <= 0.25 else "in line",
        }
    return out
