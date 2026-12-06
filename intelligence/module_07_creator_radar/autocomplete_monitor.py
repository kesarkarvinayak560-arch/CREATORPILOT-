"""YouTube search suggestions (autocomplete): what people are typing right now.

There is no official search-volume API, so suggestions are a demand proxy
(directional, not exact). Fetching is injectable so tests and offline runs
never touch the network.
"""

from __future__ import annotations

import json
import string
from collections.abc import Callable, Sequence
from typing import Any

SUGGEST_URL = "https://suggestqueries.google.com/complete/search"
Fetcher = Callable[[str, str], list[str]]


def http_fetcher(query: str, language: str = "en") -> list[str]:  # pragma: no cover - network
    import httpx

    resp = httpx.get(
        SUGGEST_URL,
        params={"client": "firefox", "ds": "yt", "q": query, "hl": language},
        timeout=5,
    )
    resp.raise_for_status()
    data = json.loads(resp.text)
    return [str(s) for s in data[1]] if len(data) > 1 else []


def expand_queries(seed: str, *, alphabet: bool = True, questions: bool = True) -> list[str]:
    queries = [seed]
    if questions:
        queries += [f"{w} {seed}" for w in ("how to", "why", "what is", "best")]
    if alphabet:
        queries += [f"{seed} {ch}" for ch in string.ascii_lowercase[:12]]
    return queries


def collect_suggestions(
    seed: str, fetch: Fetcher, *, language: str = "en", limit: int = 17
) -> list[str]:
    seen: dict[str, None] = {}
    for q in expand_queries(seed)[:limit]:
        try:
            for s in fetch(q, language):
                seen.setdefault(s.strip().lower(), None)
        except Exception:  # one failed query should not lose the rest
            continue
    return list(seen)


def new_suggestions(today: Sequence[str], previous: Sequence[str]) -> list[str]:
    before = {p.lower() for p in previous}
    return [s for s in today if s.lower() not in before]


def monitor(seed: str, fetch: Fetcher, previous: Sequence[str] = ()) -> dict[str, Any]:
    current = collect_suggestions(seed, fetch)
    return {"seed": seed, "suggestions": current, "new": new_suggestions(current, previous)}
