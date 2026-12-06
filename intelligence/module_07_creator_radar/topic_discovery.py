"""Merge demand signals into one de-duplicated list of candidate topics."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.text_utils import content_words, jaccard


def discover_topics(
    *,
    suggestions: Sequence[str] = (),
    new_suggestions: Sequence[str] = (),
    trends: Sequence[dict[str, Any]] = (),
    comment_questions: Sequence[str] = (),
    k: int = 15,
) -> list[dict[str, Any]]:
    pool: list[dict[str, Any]] = []

    def add(topic: str, demand: float, reason: str, source: str) -> None:
        words = content_words(topic)
        if not words:
            return
        for p in pool:
            if jaccard(words, content_words(p["topic"])) >= 0.6:
                p["demand"] = round(min(1.0, max(p["demand"], demand) + 0.1), 3)
                if reason not in p["reasons"]:
                    p["reasons"].append(reason)
                p["sources"] = sorted({*p["sources"], source})
                return
        pool.append(
            {
                "topic": topic.strip(),
                "demand": round(demand, 3),
                "reasons": [reason],
                "sources": [source],
            }
        )

    for t in trends:
        if t.get("direction") == "rising":
            add(
                str(t["term"]),
                float(t.get("demand", 0.6)),
                "Searches rising on Google Trends",
                "trends",
            )
        for rel in t.get("related", [])[:5]:
            add(str(rel), 0.5, "Related rising search", "trends")
    for s in new_suggestions:
        add(s, 0.65, "New in YouTube search suggestions", "autocomplete")
    for s in list(suggestions)[:20]:
        add(s, 0.45, "People type this into YouTube search", "autocomplete")
    for q in comment_questions:
        add(q.rstrip("?"), 0.55, "Viewers ask this in comments", "comments")
    return sorted(pool, key=lambda p: (-p["demand"], -len(p["reasons"])))[:k]
