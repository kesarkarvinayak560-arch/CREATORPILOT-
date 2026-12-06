"""Which formats the audience asks for or responds to."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_02_audience_intelligence.comment_interpretation import (
    InterpretedComment,
)
from intelligence.text_utils import tokens

FORMATS = {
    "shorts": {"short", "shorts", "reel", "reels", "quick"},
    "long_form": {"longer", "deep", "dive", "detailed", "hour", "full"},
    "tutorial": {"tutorial", "step", "guide", "walkthrough"},
    "series": {"series", "part", "episode"},
    "live": {"live", "stream", "qa"},
    "podcast": {"podcast", "interview", "guest", "conversation"},
}


def _length_bucket(duration_s: float) -> str:
    if duration_s < 60:
        return "under_1m"
    if duration_s < 480:
        return "1_8m"
    return "8_20m" if duration_s < 1200 else "over_20m"


def format_preferences(
    comments: Sequence[InterpretedComment], videos: Sequence[dict[str, Any]] = ()
) -> dict[str, Any]:
    mentions = dict.fromkeys(FORMATS, 0)
    for c in comments:
        words = set(tokens(c.text))
        for fmt, keys in FORMATS.items():
            if words & keys:
                mentions[fmt] += 1 + (1 if c.kind == "request" else 0)
    total = sum(mentions.values()) or 1
    shares = {k: round(v / total, 3) for k, v in mentions.items() if v}
    # Length performance from the creator's own videos: median views by bucket.
    buckets: dict[str, list[int]] = {}
    for v in videos:
        key = _length_bucket(float(v.get("duration_seconds") or 0))
        buckets.setdefault(key, []).append(int(v.get("views") or 0))
    by_length = {k: sorted(vals)[len(vals) // 2] for k, vals in buckets.items()}
    return {"mentions": shares, "median_views_by_length": by_length}
