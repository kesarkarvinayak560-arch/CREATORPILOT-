"""Breakouts from small channels: proof that a topic is open to newcomers."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

SMALL_CHANNEL_SUBS = 50_000
BREAKOUT_RATIO = 3.0


def breakouts(videos: Sequence[dict[str, Any]], *, k: int = 10) -> list[dict[str, Any]]:
    """Videos whose views are at least 3x their channel's subscribers (or median views)."""
    out = []
    for v in videos:
        subs = int(v.get("channel_subscribers") or 0)
        base = float(v.get("channel_median_views") or 0) or float(subs)
        views = float(v.get("views") or 0)
        if not base or subs > SMALL_CHANNEL_SUBS:
            continue
        ratio = views / base
        if ratio >= BREAKOUT_RATIO:
            out.append(
                {
                    "title": v.get("title"),
                    "channel": v.get("channel_title") or v.get("channel"),
                    "views": int(views),
                    "subscribers": subs,
                    "ratio": round(ratio, 1),
                    "reason": f"{ratio:.0f}x the channel's usual reach with {subs:,} subscribers",
                }
            )
    return sorted(out, key=lambda b: -b["ratio"])[:k]
