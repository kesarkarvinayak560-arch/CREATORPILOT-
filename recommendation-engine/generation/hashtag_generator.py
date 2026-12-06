"""Hashtags and tags: relevant, de-duplicated, within platform limits."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from intelligence.text_utils import content_words

MAX_TAGS = {"youtube": 15, "youtube_shorts": 3, "instagram": 30, "tiktok": 5}
RECOMMENDED = {"youtube": 3, "youtube_shorts": 3, "instagram": 8, "tiktok": 4}
BANNED = {"follow4follow", "like4like", "sub4sub", "f4f", "l4l"}


def to_hashtag(text: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", text)
    return "#" + "".join(w[:1].upper() + w[1:] for w in words) if words else ""


def generate_hashtags(
    topic: str,
    *,
    niche: str = "",
    keywords: Sequence[str] = (),
    platform: str = "youtube",
    trending: Sequence[str] = (),
) -> dict[str, Any]:
    candidates = [*trending, *keywords, niche, *sorted(content_words(topic), key=len, reverse=True)]
    tags: list[str] = []
    for c in candidates:
        h = to_hashtag(c)
        if (
            len(h) > 2
            and h.lower().lstrip("#") not in BANNED
            and h.lower() not in {t.lower() for t in tags}
        ):
            tags.append(h)
    if platform == "youtube_shorts":
        tags = ["#Shorts", *[t for t in tags if t.lower() != "#shorts"]]
    n = min(RECOMMENDED.get(platform, 5), MAX_TAGS.get(platform, 5))
    plain_tags = list(dict.fromkeys([topic.lower(), *(k.lower() for k in keywords), niche.lower()]))
    return {"platform": platform, "hashtags": tags[:n], "tags": [t for t in plain_tags if t][:15]}
