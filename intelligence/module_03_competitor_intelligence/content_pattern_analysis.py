"""Title and format patterns that over-perform in a set of channels."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from intelligence.module_03_competitor_intelligence.public_channel_analysis import median

PATTERNS = {
    "number": re.compile(r"\b\d+\b"),
    "question": re.compile(r"\?"),
    "how_to": re.compile(r"\bhow to\b", re.I),
    "first_person": re.compile(r"\b(i|my|we)\b", re.I),
    "versus": re.compile(r"\b(vs|versus)\b", re.I),
    "year": re.compile(r"\b20\d\d\b"),
    "negative": re.compile(r"\b(stop|never|worst|mistake|wrong)\b", re.I),
}


def pattern_lift(videos: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Median views of videos with a pattern divided by the overall median."""
    overall = median([float(v.get("views") or 0) for v in videos]) or 1.0
    out = []
    for name, rx in PATTERNS.items():
        hits = [float(v.get("views") or 0) for v in videos if rx.search(str(v.get("title", "")))]
        if len(hits) >= 2:
            out.append(
                {"pattern": name, "count": len(hits), "lift": round(median(hits) / overall, 2)}
            )
    return sorted(out, key=lambda p: -p["lift"])
