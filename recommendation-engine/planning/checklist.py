"""Pre-publish checklist built from the analysis and packaging results."""

from __future__ import annotations

from typing import Any


def build_checklist(
    *,
    analysis: dict[str, Any] | None = None,
    packaging: dict[str, Any] | None = None,
    has_captions: bool = False,
    has_chapters: bool = False,
    has_end_screen: bool = False,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []

    def add(key: str, label: str, done: bool, why: str) -> None:
        items.append({"key": key, "label": label, "done": done, "why": why})

    if analysis:
        hook = next((b for b in analysis.get("breakdown", []) if b.get("key") == "hook"), None)
        add(
            "hook",
            "Hook lands in the first 5 seconds",
            bool(hook and hook.get("score", 0) >= 70),
            "Most drop-off happens in the first 15 seconds.",
        )
        high = [d for d in analysis.get("dropoff", []) if d.get("risk") == "high"]
        add(
            "dropoff",
            "No high-risk drop-off segments left",
            not high,
            f"{len(high)} high-risk segment(s) in the predicted map." if high else "Clean map.",
        )
    if packaging:
        titles = packaging.get("titles") or []
        add(
            "title",
            "Title scores 70+ and fits on a phone",
            bool(titles and titles[0].get("score", 0) >= 70),
            "Long or vague titles get truncated in the feed.",
        )
        if packaging.get("thumbnail_score") is not None:
            add(
                "thumbnail",
                "Thumbnail passes the small-size check",
                packaging["thumbnail_score"] >= 70,
                "Most views happen on phones.",
            )
    add("captions", "Captions uploaded", has_captions, "Helps accessibility and search.")
    add("chapters", "Chapters in the description", has_chapters, "Viewers jump to what they want.")
    add(
        "end_screen",
        "End screen points to the next video",
        has_end_screen,
        "Keeps viewers on your channel.",
    )
    return items
