from __future__ import annotations

from datetime import UTC, datetime

from intelligence.module_07_creator_radar.autocomplete_monitor import monitor
from intelligence.module_07_creator_radar.digest_scheduler import next_send
from intelligence.module_07_creator_radar.pipeline import build_radar
from intelligence.module_07_creator_radar.trend_collection import direction


def test_direction() -> None:
    assert direction([10, 10, 10, 10, 10, 10, 30, 30])["direction"] == "rising"
    assert direction([1, 2])["direction"] == "unknown"


def test_autocomplete_monitor_with_fake_fetch() -> None:
    out = monitor("telescope", lambda q, lang: [f"{q} for kids"], previous=["telescope for kids"])
    assert "telescope for kids" in out["suggestions"]
    assert "telescope for kids" not in out["new"]


def test_next_send_daily_weekly_monthly() -> None:
    now = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)  # Saturday
    assert next_send("daily", now=now) == datetime(2026, 12, 6, 7, 0, tzinfo=UTC)
    assert next_send("weekly", now=now).weekday() == 0
    assert next_send("monthly", now=now).day == 1


def test_build_radar() -> None:
    row = {
        "term": "comet 2026",
        "series": [10, 10, 10, 10, 40, 60, 80, 90],
        "related": ["comet tonight"],
    }
    out = build_radar(
        "astronomy",
        region="IN",
        trend_rows=[row],
        new_suggestions=["telescope under 10000"],
        comment_questions=["How do I photograph the moon?"],
    )
    assert out["ideas"] and out["rpm"]["label"] == "estimate"
    assert out["rising"][0]["term"] == "comet 2026"
