"""Where viewers disengage: steep retention drops plus timestamps called out in comments."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_02_audience_intelligence.comment_interpretation import (
    InterpretedComment,
)
from intelligence.text_utils import fmt_ts


def curve_drops(
    curve: Sequence[Sequence[float]], duration_s: float, *, min_drop: float = 0.05
) -> list[dict[str, Any]]:
    """``curve``: ``[(fraction_of_video 0..1, audience_retention 0..1+)]``."""
    pts = sorted((float(x), float(y)) for x, y in curve)
    drops = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
        fall = y0 - y1
        if fall >= min_drop and x0 > 0.02:
            start, end = x0 * duration_s, x1 * duration_s
            drops.append(
                {
                    "start_s": round(start, 1),
                    "end_s": round(end, 1),
                    "drop": round(fall, 3),
                    "reason": f"{fall:.0%} of viewers leave between "
                    f"{fmt_ts(start)} and {fmt_ts(end)}",
                    "source": "retention",
                }
            )
    return sorted(drops, key=lambda d: -d["drop"])[:5]


def comment_callouts(comments: Sequence[InterpretedComment]) -> list[dict[str, Any]]:
    out = []
    for c in comments:
        if c.sentiment < 0 and c.timestamps_s:
            for t in c.timestamps_s:
                out.append(
                    {
                        "start_s": t,
                        "end_s": t + 10,
                        "reason": f"Viewer flagged {fmt_ts(t)}: {c.text[:80]}",
                        "source": "comments",
                    }
                )
    return out[:5]


def disengagement(
    curve: Sequence[Sequence[float]] | None,
    duration_s: float,
    comments: Sequence[InterpretedComment] = (),
) -> list[dict[str, Any]]:
    items = (curve_drops(curve, duration_s) if curve else []) + comment_callouts(comments)
    return sorted(items, key=lambda d: d["start_s"])
