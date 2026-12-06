"""Every cache key in one place, versioned, with its TTL.

Changing what a cached value contains? Bump ``VERSION`` so old entries are
ignored instead of being parsed into the new shape.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

VERSION = "v1"
PREFIX = "cp"


@dataclass(frozen=True)
class Key:
    value: str
    ttl_seconds: int

    def __str__(self) -> str:
        return self.value


def _k(*parts: object) -> str:
    return ":".join([PREFIX, VERSION, *(str(p).strip().lower() for p in parts)])


def _h(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def youtube_channel(channel_ref: str) -> Key:
    return Key(_k("yt", "channel", channel_ref), 6 * 3600)


def youtube_search(query: str, region: str) -> Key:
    # Search costs 100 quota units: cache it for a day.
    return Key(_k("yt", "search", region, _h(query)), 24 * 3600)


def trends(niche: str, region: str) -> Key:
    return Key(_k("trends", region, _h(niche)), 3 * 3600)


def news(niche: str, region: str) -> Key:
    return Key(_k("news", region, _h(niche)), 1800)


def daily_brief(user_id: str, day: str) -> Key:
    return Key(_k("brief", user_id, day), 20 * 3600)


def job_progress(job_id: str) -> Key:
    return Key(_k("job", job_id, "progress"), 24 * 3600)


def llm_response(prompt_key: str, payload: str) -> Key:
    return Key(_k("llm", prompt_key, _h(payload)), 7 * 24 * 3600)


def rate_limit(group: str, subject: str) -> Key:
    return Key(_k("rl", group, subject), 3600)
