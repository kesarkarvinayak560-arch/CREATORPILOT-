"""RSS and news-API feeds matched to a creator niche and region.

``app.integrations.news`` fetches articles; this package adds feed discovery
(default feeds per niche and region) and relevance matching used by the idea
feed and module 07 niche news.
"""

from __future__ import annotations

from app.integrations.news import NewsArticleData, NewsIntegration
from app.integrations.rss.feeds import default_feeds, google_news_feed, match_score

__all__ = [
    "NewsArticleData",
    "NewsIntegration",
    "default_feeds",
    "google_news_feed",
    "match_score",
]
