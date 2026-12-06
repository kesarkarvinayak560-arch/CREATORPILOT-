"""High-level LLM client: prompt -> provider -> validated object, with fallbacks."""

from __future__ import annotations

import hashlib
import json
import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel

from llm_gateway.prompt_manager import PromptManager
from llm_gateway.provider_router import LLMRequest, ProviderError, ProviderRouter
from llm_gateway.response_validator import (
    ResponseValidationError,
    json_schema_for,
    parse_json,
    validate,
)

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


@dataclass
class LLMResult(Generic[T]):
    value: T
    source: str  # provider name, "cache" or "fallback"
    prompt_key: str


@dataclass
class Usage:
    calls: int = 0
    fallbacks: int = 0
    input_tokens: int = 0
    output_tokens: int = 0


class LLMClient:
    def __init__(
        self,
        router: ProviderRouter,
        prompts: PromptManager | None = None,
        *,
        cache_size: int = 256,
    ) -> None:
        self.router = router
        self.prompts = prompts or PromptManager()
        self.usage = Usage()
        self._cache: dict[str, BaseModel] = {}
        self._cache_size = cache_size

    @classmethod
    def from_env(cls) -> LLMClient:
        return cls(ProviderRouter.from_env())

    def generate_json(
        self,
        prompt_name: str,
        variables: dict[str, object],
        *,
        schema: type[T],
        fallback: Callable[[], T] | None = None,
        effort: str = "medium",
    ) -> LLMResult[T]:
        """Render ``prompt_name``, call a provider, validate against ``schema``.

        On provider failure or invalid output, ``fallback()`` is used when given;
        otherwise the error is raised. Results are cached by prompt and inputs.
        """
        template = self.prompts.get(prompt_name)
        prompt = template.render(variables)
        key = hashlib.sha256(
            json.dumps([template.key, prompt, schema.__name__], sort_keys=True).encode()
        ).hexdigest()
        if key in self._cache:
            return LLMResult(
                schema.model_validate(self._cache[key].model_dump()), "cache", template.key
            )
        request = LLMRequest(
            system=template.system,
            prompt=prompt,
            json_schema=json_schema_for(schema),
            effort=effort,
            tags=(prompt_name,),
        )
        self.usage.calls += 1
        try:
            response = self.router.complete(request)
            self.usage.input_tokens += response.input_tokens
            self.usage.output_tokens += response.output_tokens
            value = validate(parse_json(response.text), schema)
            source = response.provider
        except (ProviderError, ResponseValidationError) as exc:
            if fallback is None:
                raise
            logger.info("LLM %s fell back to rules: %s", prompt_name, exc)
            self.usage.fallbacks += 1
            value, source = fallback(), "fallback"
        if source != "fallback":
            if len(self._cache) >= self._cache_size:
                self._cache.pop(next(iter(self._cache)))
            self._cache[key] = value
        return LLMResult(value, source, template.key)
