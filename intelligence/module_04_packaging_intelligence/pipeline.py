"""Module 04 pipeline: titles (+ thumbnail) -> packaging report.

A quality check and better options, not a CTR forecast (see the research doc).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from intelligence.module_04_packaging_intelligence.mobile_readability import mobile_readability
from intelligence.module_04_packaging_intelligence.platform_fit import platform_fit
from intelligence.module_04_packaging_intelligence.title_thumbnail_alignment import alignment
from intelligence.module_04_packaging_intelligence.variant_generation import generate_variants
from intelligence.module_04_packaging_intelligence.variant_heuristic_scoring import rank_variants

MODULE_ID = "module_04_packaging_intelligence"


def analyse_packaging(
    topic: str,
    *,
    titles: Sequence[str] = (),
    keywords: Sequence[str] = (),
    thumbnail_features: Any = None,
    thumbnail_text: str = "",
    description: str = "",
    hashtags: Sequence[str] = (),
    k: int = 10,
) -> dict[str, Any]:
    candidates = list(titles) or [v["text"] for v in generate_variants(topic)]
    ranked = rank_variants(candidates, topic=topic, keywords=keywords, k=k)
    best = ranked[0].title if ranked else topic
    fit = platform_fit(best, description, hashtags)
    report: dict[str, Any] = {
        "module": MODULE_ID,
        "titles": [
            {
                "text": r.title,
                "angle": r.angle,
                "score": r.score,
                "notes": [c.detail for c in r.checks if c.status != "pass"][:3],
            }
            for r in ranked
        ],
        "alignment": alignment(best, thumbnail_text, topic),
        "platform_fit": {p: v["score"] for p, v in fit.items()},
        "label": "quality check, not a CTR prediction",
    }
    if thumbnail_features is not None:
        from intelligence.module_04_packaging_intelligence.thumbnail_scoring import score_thumbnail

        thumb = score_thumbnail(thumbnail_features)
        report["thumbnail_score"] = thumb.overall
        report["thumbnail_checks"] = thumb.check_dicts()
        report["mobile"] = mobile_readability(thumbnail_features)
    return report
