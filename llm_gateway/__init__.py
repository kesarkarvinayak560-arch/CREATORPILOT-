"""LLM gateway (owner: M4): one entry point for every language-model call.

    from llm_gateway import LLMClient
    data = LLMClient.from_env().generate_json("title_variants", {...}, schema=TitleSet)

* ``prompt_manager``   versioned prompt templates (``recommendation-engine/prompts``)
* ``provider_router``  picks a provider (Claude via the Anthropic SDK, or offline)
* ``response_validator`` parses and validates JSON output against a schema
* ``client``           caching, fallbacks and usage accounting on top

Nothing outside this package imports a provider SDK, so swapping providers or
running fully offline (tests, no credentials) never touches callers.
"""

from __future__ import annotations

from llm_gateway.client import LLMClient, LLMResult
from llm_gateway.prompt_manager import PromptManager, PromptTemplate
from llm_gateway.provider_router import (
    AnthropicProvider,
    LLMRequest,
    LLMResponse,
    OfflineProvider,
    ProviderError,
    ProviderRouter,
)
from llm_gateway.response_validator import ResponseValidationError, parse_json, validate

__all__ = [
    "AnthropicProvider",
    "LLMClient",
    "LLMRequest",
    "LLMResponse",
    "LLMResult",
    "OfflineProvider",
    "PromptManager",
    "PromptTemplate",
    "ProviderError",
    "ProviderRouter",
    "ResponseValidationError",
    "parse_json",
    "validate",
]
