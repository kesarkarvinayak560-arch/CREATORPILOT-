"""Do the title and thumbnail work together (complement, not repeat, not contradict)?"""

from __future__ import annotations

from typing import Any

from intelligence.text_utils import content_words, jaccard


def alignment(title: str, thumbnail_text: str = "", video_topic: str = "") -> dict[str, Any]:
    t, th, topic = content_words(title), content_words(thumbnail_text), content_words(video_topic)
    repeat = jaccard(t, th) if th else 0.0
    topical = jaccard(t, topic) if topic else None
    notes = []
    if th and repeat >= 0.6:
        notes.append("Thumbnail text repeats the title; use it to add a second hook instead.")
    if topical is not None and topical < 0.1:
        notes.append("Title barely matches the video's topic; viewers may feel misled.")
    score = 1.0
    if th:
        score -= max(0.0, repeat - 0.3)
    if topical is not None:
        score = 0.5 * score + 0.5 * min(1.0, topical * 3)
    return {
        "score": round(max(0.0, min(1.0, score)), 3),
        "text_overlap": round(repeat, 3),
        "topic_match": None if topical is None else round(topical, 3),
        "notes": notes,
    }
