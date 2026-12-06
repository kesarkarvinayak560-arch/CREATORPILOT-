"""Group commenters into a few interpretable segments by what they talk about."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_02_audience_intelligence.comment_interpretation import (
    InterpretedComment,
)
from intelligence.text_utils import content_words

SEGMENT_RULES = {
    "Beginners": {"beginner", "start", "starting", "new", "first", "basics", "simple", "explain"},
    "Practitioners": {"tried", "using", "setup", "workflow", "tool", "tools", "project", "built"},
    "Enthusiasts": {"love", "favorite", "favourite", "every", "always", "binge", "fan"},
    "Skeptics": {"wrong", "actually", "disagree", "source", "proof", "misleading", "clickbait"},
}


def segment(comments: Sequence[InterpretedComment]) -> list[dict[str, Any]]:
    buckets: dict[str, list[InterpretedComment]] = {name: [] for name in SEGMENT_RULES}
    for c in comments:
        words = content_words(c.text)
        best = max(SEGMENT_RULES, key=lambda n: len(words & SEGMENT_RULES[n]))
        if words & SEGMENT_RULES[best]:
            buckets[best].append(c)
    total = max(1, len(comments))
    out = []
    for name, items in buckets.items():
        if not items:
            continue
        top = sorted(items, key=lambda c: -c.likes)[:3]
        out.append(
            {
                "name": name,
                "share": round(len(items) / total, 3),
                "description": f"{len(items)} comments use {name.lower()} language",
                "sample_comments": [c.text[:160] for c in top],
            }
        )
    return sorted(out, key=lambda s: -s["share"])
