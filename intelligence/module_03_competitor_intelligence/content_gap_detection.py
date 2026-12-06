"""Content gaps: topics with demand that peers cover poorly, rarely or long ago."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from intelligence.module_03_competitor_intelligence.public_channel_analysis import parse_ts
from intelligence.text_utils import content_words


def _covers(topic_words: set[str], title: str) -> bool:
    need = max(1, (len(topic_words) + 1) // 2)
    return len(topic_words & content_words(title)) >= need


def detect_gaps(
    demand_topics: Sequence[dict[str, Any]],
    peer_videos: Sequence[dict[str, Any]],
    creator_videos: Sequence[dict[str, Any]] = (),
    *,
    now: datetime | None = None,
    k: int = 8,
) -> list[dict[str, Any]]:
    """``demand_topics``: ``[{topic, demand 0..1}]`` from trends, autocomplete or comments."""
    now = now or datetime.now(UTC)
    gaps = []
    for t in demand_topics:
        words = content_words(str(t.get("topic", "")))
        if not words:
            continue
        if any(_covers(words, str(v.get("title", ""))) for v in creator_videos):
            continue  # the creator already made it
        matches = [v for v in peer_videos if _covers(words, str(v.get("title", "")))]
        supply = len(matches)
        dates = [d for d in (parse_ts(v.get("published_at")) for v in matches) if d]
        newest = min(((now - d).days for d in dates), default=None)
        demand = float(t.get("demand") or 0)
        staleness = 1.0 if newest is None else min(1.0, newest / 365)
        score = demand * (1 / (1 + supply / 3)) * (0.6 + 0.4 * staleness)
        if supply == 0:
            reason = "no peer has covered it"
        elif newest is not None and newest > 180:
            reason = f"only {supply} peer videos, newest {newest} days old"
        else:
            reason = f"{supply} peer videos"
        gaps.append(
            {
                "topic": t.get("topic"),
                "demand": round(demand, 3),
                "supply": supply,
                "newest_age_days": newest,
                "score": round(score, 3),
                "reason": reason,
            }
        )
    return sorted(gaps, key=lambda g: -g["score"])[:k]
