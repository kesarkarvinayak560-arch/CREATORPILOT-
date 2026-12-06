"""One click on an idea -> titles, thumbnails, description, hashtags, hook, outline, time."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_04_packaging_intelligence.variant_generation import generate_variants
from intelligence.module_04_packaging_intelligence.variant_heuristic_scoring import rank_variants
from intelligence.text_utils import content_words


def build_kit(
    idea_title: str,
    *,
    why: str = "",
    niche: str = "",
    best_time: str = "",
    titles: Sequence[str] = (),
) -> dict[str, Any]:
    candidates = list(titles) or [v["text"] for v in generate_variants(idea_title)] + [idea_title]
    ranked = rank_variants(candidates, topic=idea_title, k=5)
    terms = sorted(content_words(f"{idea_title} {niche}"), key=len, reverse=True)
    tags = list(dict.fromkeys([*terms[:6], *niche.lower().split()]))[:10]
    subject = idea_title.rstrip("?.!").lower()
    return {
        "titles": [{"text": r.title, "score": r.score, "angle": r.angle} for r in ranked],
        "hook": f"Here is what most people get wrong about {subject}.",
        "outline": [
            "Hook: state the question in the first 5 seconds",
            f"Context: why this matters now ({why})" if why else "Context: why this matters now",
            "Point 1 with a concrete example",
            "Point 2 with a visual or demo",
            "Point 3: the surprising part",
            "Payoff: answer the opening question",
            "Call to action tied to the next video",
        ],
        "description": f"{idea_title}. {why}".strip()[:4000],
        "hashtags": [f"#{t.replace(' ', '')}" for t in tags[:4]],
        "tags": tags,
        "thumbnail_concepts": [
            f"Close-up face reacting, 3-word text: {' '.join(idea_title.split()[:3]).upper()}",
            "Before / after split with one bold arrow",
            "Single object on a high-contrast background, no text",
        ],
        "best_time": best_time,
    }
