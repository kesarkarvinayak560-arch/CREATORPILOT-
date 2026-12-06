"""Video and script review: module 01 (content) + module 05 (retention) + M2 score."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any

from app.orchestration.module_registry import load
from app.orchestration.result_aggregator import aggregate

logger = logging.getLogger(__name__)


def _score_module() -> Any:
    from intelligence.module_01_content_intelligence import quality_scoring

    return quality_scoring


def analyse_video(
    summary: Any,
    *,
    niche: str | None = None,
    topic_demand: float | None = None,
    actual_curve: Sequence[Sequence[float]] | None = None,
) -> dict[str, Any]:
    content = load("content")(summary)
    title = summary.get("title") if isinstance(summary, dict) else getattr(summary, "title", None)
    retention_report = None
    score = None
    try:
        retention_report = load("retention")(summary, title=title, actual_curve=actual_curve)
        qs = _score_module()
        score = qs.as_dict(
            qs.score_video(
                summary, retention_report, title=title, niche=niche, topic_demand=topic_demand
            )
        )
    except Exception as exc:  # M2 engines optional: still return the interpretable review
        logger.warning("retention/score unavailable: %s", exc)
    return aggregate(
        content=content,
        retention=retention_report.to_dict() if retention_report else None,
        score=score,
    )


def analyse_script(
    script: str, *, title: str | None = None, niche: str | None = None
) -> dict[str, Any]:
    content = load("script")(script, title=title)
    retention_report = None
    score = None
    try:
        retention_report = load("retention")(script=script, title=title)
        qs = _score_module()
        score = qs.as_dict(qs.score_script(script, retention_report, title=title, niche=niche))
    except Exception as exc:
        logger.warning("retention/score unavailable: %s", exc)
    result = aggregate(
        content=content,
        retention=retention_report.to_dict() if retention_report else None,
        score=score,
    )
    result["input"] = "script"
    result["word_count"] = content.get("script", {}).get("word_count")
    return result
