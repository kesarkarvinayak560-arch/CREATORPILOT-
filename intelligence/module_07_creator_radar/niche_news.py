"""Niche news from RSS feeds, matched to the creator's niche and region."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote_plus


def google_news_rss(query: str, *, region: str = "US", language: str = "en") -> str:
    return (
        f"https://news.google.com/rss/search?q={quote_plus(query)}"
        f"&hl={language}-{region}&gl={region}&ceid={region}:{language}"
    )


def parse_feed(raw: Any, source: str = "") -> list[dict[str, Any]]:
    """Parse an RSS feed (bytes, str or URL) into ``[{title, url, summary, published_at}]``."""
    import feedparser

    feed = feedparser.parse(raw)
    items = []
    for e in feed.entries:
        published = None
        if getattr(e, "published_parsed", None):
            published = datetime(*e.published_parsed[:6], tzinfo=UTC).isoformat()
        items.append(
            {
                "title": getattr(e, "title", ""),
                "url": getattr(e, "link", ""),
                "summary": getattr(e, "summary", "")[:500],
                "published_at": published,
                "source": source or getattr(feed.feed, "title", "RSS"),
            }
        )
    return items


def rank_news(
    items: Sequence[dict[str, Any]], *, niche: str, region_terms: Sequence[str] = (), k: int = 10
) -> list[dict[str, Any]]:
    """Relevance x urgency ranking with a suggested angle (M2 ranker)."""
    from ranking.opportunity_ranker import rank_feed_items

    ranked = rank_feed_items(items, niche=niche, region_terms=region_terms, k=k)
    return [f.to_dict() for f in ranked]
