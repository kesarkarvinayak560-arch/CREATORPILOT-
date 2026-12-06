"""Module 07 pipeline: niche signals -> daily radar (ideas, news, RPM range)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_07_creator_radar.rpm_estimator import estimate_rpm
from intelligence.module_07_creator_radar.topic_discovery import discover_topics
from intelligence.module_07_creator_radar.trend_collection import collect

MODULE_ID = "module_07_creator_radar"


def build_radar(
    niche: str,
    *,
    region: str = "US",
    trend_rows: Sequence[dict[str, Any]] = (),
    suggestions: Sequence[str] = (),
    new_suggestions: Sequence[str] = (),
    comment_questions: Sequence[str] = (),
    news_items: Sequence[dict[str, Any]] = (),
    observed_rpms: Sequence[float] = (),
    k: int = 5,
) -> dict[str, Any]:
    trends = collect(trend_rows)
    topics = discover_topics(
        suggestions=suggestions,
        new_suggestions=new_suggestions,
        trends=trends,
        comment_questions=comment_questions,
    )
    news: list[dict[str, Any]] = []
    if news_items:
        try:
            from intelligence.module_07_creator_radar.niche_news import rank_news

            news = rank_news(news_items, niche=niche, k=10)
        except ImportError:
            news = list(news_items)[:10]
    rpm = estimate_rpm(niche, region=region, observed_rpms=observed_rpms)
    return {
        "module": MODULE_ID,
        "niche": niche,
        "rising": [t for t in trends if t["direction"] == "rising"][:10],
        "ideas": topics[:k],
        "news": news,
        "rpm": rpm.to_dict(),
        "label": "demand is estimated from proxies; treat scores as directional",
    }
