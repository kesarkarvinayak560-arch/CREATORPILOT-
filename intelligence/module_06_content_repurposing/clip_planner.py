"""Pick the best non-overlapping clips and package each one."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_06_content_repurposing.clip_scorer import ClipScore
from intelligence.text_utils import content_words, split_sentences


def _overlaps(a: ClipScore, b: ClipScore, gap_s: float) -> bool:
    return not (a.end_s + gap_s <= b.start_s or a.start_s >= b.end_s + gap_s)


def select_clips(scored: Sequence[ClipScore], *, k: int = 5, gap_s: float = 2.0) -> list[ClipScore]:
    chosen: list[ClipScore] = []
    for clip in sorted(scored, key=lambda c: (-c.score, c.start_s)):
        if not any(_overlaps(clip, c, gap_s) for c in chosen):
            chosen.append(clip)
        if len(chosen) >= k:
            break
    return sorted(chosen, key=lambda c: c.start_s)


def package_clip(clip: ClipScore, *, niche: str = "", index: int = 0) -> dict[str, Any]:
    first = (split_sentences(clip.text) or [clip.text])[0].strip()
    title = first if len(first) <= 70 else first[:67].rsplit(" ", 1)[0] + "..."
    terms = sorted(content_words(clip.text), key=len, reverse=True)[:3]
    niche_tag = "".join(w.capitalize() for w in niche.split()[:2])
    tags = ["#Shorts", *(f"#{t}" for t in terms), *([f"#{niche_tag}"] if niche_tag else [])]
    tags = list(dict.fromkeys(tags))
    return {
        "id": f"clip_{index + 1}",
        "start_s": clip.start_s,
        "end_s": clip.end_s,
        "title": title,
        "hook": first[:90],
        "description": f"{title} {' '.join(tags[:4])}",
        "hashtags": tags[:5],
        "score": clip.score,
        "reasons": clip.reasons,
    }
