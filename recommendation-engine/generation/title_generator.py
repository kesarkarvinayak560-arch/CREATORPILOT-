"""10-20 title variants with different angles, scored and ranked (M2 heuristics)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_04_packaging_intelligence.variant_generation import generate_variants
from intelligence.module_04_packaging_intelligence.variant_heuristic_scoring import rank_variants
from pydantic import BaseModel, Field

from generation._llm import generate


class TitleOption(BaseModel):
    text: str = Field(min_length=3, max_length=100)
    angle: str


class TitleSet(BaseModel):
    titles: list[TitleOption] = Field(min_length=1, max_length=20)


def generate_titles(
    topic: str,
    *,
    niche: str = "",
    keywords: Sequence[str] = (),
    script_excerpt: str = "",
    language: str = "English",
    k: int = 10,
    client: Any | None = None,
) -> dict[str, Any]:
    def fallback() -> TitleSet:
        return TitleSet(titles=[TitleOption(**v) for v in generate_variants(topic)])

    raw, source = generate(
        client,
        "title_variants",
        {
            "topic": topic,
            "niche": niche or "general",
            "keywords": list(keywords),
            "script_excerpt": script_excerpt[:1500] or "(none)",
            "language": language,
        },
        TitleSet,
        fallback,
    )
    angles = {t.text: t.angle for t in raw.titles}
    ranked = rank_variants([t.text for t in raw.titles], topic=topic, keywords=keywords, k=k)
    return {
        "source": source,
        "titles": [
            {
                "text": r.title,
                "angle": angles.get(r.title, r.angle),
                "score": r.score,
                "checks": [
                    {"key": c.key, "status": c.status, "detail": c.detail} for c in r.checks
                ],
            }
            for r in ranked
        ],
        "label": "quality check, not a CTR prediction",
    }
