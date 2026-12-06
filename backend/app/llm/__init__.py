"""Provider-agnostic LLM access: prompts, structured output, guardrails.

Owner: Member 4. The only package allowed to talk to a model provider. Callers
pass a provider-neutral request and receive a structured response; no key ever
leaves the server and no other package imports a provider SDK.

``get_content_kit_generator()`` is the hook ``app.services.adapters`` looks
up. It returns a generator that asks Claude through ``llm_gateway`` and
falls back to the local rule-based generator when no model is configured
(``LLM_PROVIDER=offline`` or no Anthropic credentials) or the answer fails
validation.
"""

from __future__ import annotations

import logging
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.integrations.platform import ensure_repo_packages
from app.services.engines.kit_generator import LocalContentKitGenerator
from app.services.ports import ContentKitDraft

logger = logging.getLogger(__name__)


class _Title(BaseModel):
    text: str = Field(min_length=3, max_length=100)
    angle: Literal["curiosity", "benefit", "number", "question", "contrarian"]


class _Kit(BaseModel):
    titles: list[_Title] = Field(min_length=3, max_length=8)
    hook: str
    outline: list[str] = Field(min_length=3, max_length=10)
    description: str
    hashtags: list[str] = Field(max_length=8)
    tags: list[str] = Field(max_length=15)
    thumbnail_concepts: list[str] = Field(min_length=1, max_length=5)


class LLMContentKitGenerator:
    def __init__(self, client: Any, fallback: LocalContentKitGenerator) -> None:
        self._client = client
        self._fallback = fallback

    def generate_content_kit(
        self,
        *,
        idea_title: str,
        idea_why: str,
        niche: str,
        language: str,
        goal: str,
        best_time: str,
    ) -> ContentKitDraft:
        from llm_gateway import ProviderError, ResponseValidationError

        local = self._fallback.generate_content_kit(
            idea_title=idea_title,
            idea_why=idea_why,
            niche=niche,
            language=language,
            goal=goal,
            best_time=best_time,
        )
        try:
            result = self._client.generate_json(
                "content_kit",
                {
                    "idea_title": idea_title,
                    "idea_why": idea_why,
                    "niche": niche,
                    "language": language,
                    "goal": goal,
                    "best_time": best_time,
                },
                schema=_Kit,
            )
        except (ProviderError, ResponseValidationError) as exc:
            logger.info("content kit uses local rules: %s", exc)
            return local
        kit = result.value
        from intelligence.module_04_packaging_intelligence.variant_heuristic_scoring import (
            score_title,
        )

        titles = sorted(
            (
                {
                    "text": t.text,
                    "angle": t.angle,
                    "score": score_title(t.text, topic=idea_title).score,
                }
                for t in kit.titles
            ),
            key=lambda t: -t["score"],
        )
        return ContentKitDraft(
            titles=titles,
            hook=kit.hook,
            outline=kit.outline,
            description=kit.description,
            hashtags=kit.hashtags,
            tags=kit.tags,
            thumbnail_concepts=kit.thumbnail_concepts,
            best_time=best_time,
        )


def get_llm_client() -> Any:
    ensure_repo_packages()
    from llm_gateway import LLMClient

    return LLMClient.from_env()


def get_content_kit_generator() -> LLMContentKitGenerator:
    return LLMContentKitGenerator(get_llm_client(), LocalContentKitGenerator())
