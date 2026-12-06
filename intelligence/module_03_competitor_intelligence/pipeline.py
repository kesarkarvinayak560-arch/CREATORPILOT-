"""Module 03 pipeline: public competitor data -> benchmarks, patterns and gaps."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_03_competitor_intelligence.competitor_benchmarking import benchmark
from intelligence.module_03_competitor_intelligence.content_gap_detection import detect_gaps
from intelligence.module_03_competitor_intelligence.content_pattern_analysis import pattern_lift
from intelligence.module_03_competitor_intelligence.public_channel_analysis import analyse_channel
from intelligence.module_03_competitor_intelligence.publishing_patterns import publishing_patterns
from intelligence.module_03_competitor_intelligence.small_creator_traction import breakouts

MODULE_ID = "module_03_competitor_intelligence"


def analyse_competitors(
    creator: dict[str, Any],
    creator_videos: Sequence[dict[str, Any]],
    competitors: Sequence[dict[str, Any]],
    *,
    demand_topics: Sequence[dict[str, Any]] = (),
    search_results: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    """``competitors``: ``[{channel: {...}, videos: [...]}]`` (public data only)."""
    me = analyse_channel(creator, creator_videos)
    peers = [analyse_channel(c.get("channel", {}), c.get("videos", [])) for c in competitors]
    peer_videos = [v for c in competitors for v in c.get("videos", [])]
    return {
        "module": MODULE_ID,
        "creator": me,
        "competitors": peers,
        "benchmark": benchmark(me, peers),
        "patterns": pattern_lift(peer_videos),
        "publishing": publishing_patterns(peer_videos),
        "gaps": detect_gaps(demand_topics, peer_videos, creator_videos),
        "breakouts": breakouts(search_results or peer_videos),
    }
