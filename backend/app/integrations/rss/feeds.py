"""Default feeds per niche/region and a simple relevance score for articles."""

from __future__ import annotations

import re
from urllib.parse import quote_plus

_WORD = re.compile(r"[a-z0-9]+")
_STOP = {"the", "and", "for", "with", "how", "why", "what", "a", "an", "of", "to", "in", "on"}

LANG_REGION = {"IN": ("en-IN", "IN:en"), "US": ("en-US", "US:en"), "GB": ("en-GB", "GB:en")}


def google_news_feed(query: str, region: str = "US") -> str:
    """Google News RSS search feed for ``query`` in ``region``."""
    hl, ceid = LANG_REGION.get(region.upper(), ("en-US", "US:en"))
    gl = region.upper() or "US"
    return f"https://news.google.com/rss/search?q={quote_plus(query)}&hl={hl}&gl={gl}&ceid={ceid}"


def default_feeds(niche: str, region: str = "US", extra: list[str] | None = None) -> list[str]:
    """Feeds to poll for a niche: a Google News search plus any creator-added feeds."""
    feeds = [google_news_feed(niche, region)]
    for url in extra or []:
        if url and url not in feeds:
            feeds.append(url)
    return feeds


def _words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if w not in _STOP and len(w) > 2}


def match_score(niche: str, title: str, summary: str = "") -> float:
    """Share of niche words found in the article title and summary (0..1)."""
    target = _words(niche)
    if not target:
        return 0.0
    found = _words(f"{title} {summary}")
    return round(len(target & found) / len(target), 3)
