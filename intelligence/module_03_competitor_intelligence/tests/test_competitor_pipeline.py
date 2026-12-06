from __future__ import annotations

from intelligence.module_03_competitor_intelligence.content_gap_detection import detect_gaps
from intelligence.module_03_competitor_intelligence.pipeline import analyse_competitors


def _videos(prefix: str, views: list[int]) -> list[dict]:
    return [
        {
            "title": f"{prefix} {i} telescope tips?" if i % 2 else f"How to {prefix} {i}",
            "views": v,
            "published_at": f"2026-11-{10 + i:02d}T15:00:00Z",
            "duration_seconds": 600,
            "channel_subscribers": 8000,
        }
        for i, v in enumerate(views)
    ]


def test_pipeline_shapes() -> None:
    peer = {"channel": {"name": "Peer", "subscribers": 20000}}
    peer["videos"] = _videos("peer", [9000, 40000, 3000, 5000])
    out = analyse_competitors(
        {"name": "Me", "subscribers": 5000},
        _videos("me", [500, 800, 300]),
        [peer],
        demand_topics=[{"topic": "budget telescope guide", "demand": 0.9}],
    )
    assert out["benchmark"]["median_views"]["label"] == "behind"
    assert out["breakouts"] and out["breakouts"][0]["ratio"] >= 3
    assert out["publishing"]["by_day"]


def test_gap_prefers_uncovered_topics() -> None:
    gaps = detect_gaps(
        [{"topic": "mars rover news", "demand": 0.8}, {"topic": "telescope tips", "demand": 0.8}],
        [{"title": "telescope tips for beginners", "published_at": "2026-12-01T00:00:00Z"}],
    )
    assert gaps[0]["topic"] == "mars rover news" and gaps[0]["supply"] == 0
