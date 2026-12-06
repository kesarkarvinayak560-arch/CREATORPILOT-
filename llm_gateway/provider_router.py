"""Providers and the router that picks one.

``AnthropicProvider`` calls Claude through the official ``anthropic`` SDK with
structured JSON output. ``OfflineProvider`` never calls a network: it signals
"no model available" so callers use their deterministic fallback. The router
tries providers in order and moves on when one fails.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from typing import Any, Protocol

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-opus-5-5"


class ProviderError(RuntimeError):
    """The provider could not produce an answer (network, auth, refusal, limits)."""


@dataclass(frozen=True)
class LLMRequest:
    system: str
    prompt: str
    json_schema: dict[str, Any] | None = None
    max_tokens: int = 16000
    effort: str = "medium"
    tags: tuple[str, ...] = ()


@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    raw: dict[str, Any] = field(default_factory=dict)


class Provider(Protocol):
    name: str

    def available(self) -> bool: ...

    def complete(self, request: LLMRequest) -> LLMResponse: ...


class OfflineProvider:
    """Always unavailable: callers fall back to their rule-based output."""

    name = "offline"

    def available(self) -> bool:
        return True

    def complete(self, request: LLMRequest) -> LLMResponse:
        raise ProviderError("offline mode: no language model configured")


class AnthropicProvider:
    """Claude via the Anthropic Python SDK (``pip install anthropic``)."""

    name = "anthropic"

    def __init__(self, model: str | None = None, client: Any | None = None) -> None:
        self.model = model or os.getenv("LLM_MODEL", DEFAULT_MODEL)
        self._client = client

    def available(self) -> bool:
        if self._client is not None:
            return True
        if not (
            os.getenv("ANTHROPIC_API_KEY")
            or os.getenv("ANTHROPIC_AUTH_TOKEN")
            or os.getenv("LLM_PROVIDER") == "anthropic"
        ):
            return False
        try:
            import anthropic  # noqa: F401
        except ImportError:
            logger.warning("LLM_PROVIDER needs the anthropic package: pip install anthropic")
            return False
        return True

    def _get_client(self) -> Any:
        if self._client is None:
            import anthropic

            # Resolves ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN or an `ant auth login` profile.
            self._client = anthropic.Anthropic()
        return self._client

    def complete(self, request: LLMRequest) -> LLMResponse:
        import anthropic

        output_config: dict[str, Any] = {"effort": request.effort}
        if request.json_schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": request.json_schema}
        try:
            response = self._get_client().beta.messages.create(
                model=self.model,
                max_tokens=request.max_tokens,
                system=request.system,
                messages=[{"role": "user", "content": request.prompt}],
                output_config=output_config,
                # Server-side fallback: a policy decline is retried on a fallback model.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except anthropic.RateLimitError as exc:
            raise ProviderError("Claude rate limit reached") from exc
        except anthropic.AuthenticationError as exc:
            raise ProviderError("Claude credentials were rejected") from exc
        except anthropic.APIStatusError as exc:
            raise ProviderError(f"Claude API error {exc.status_code}") from exc
        except anthropic.APIConnectionError as exc:
            raise ProviderError("Claude API could not be reached") from exc
        if response.stop_reason == "refusal":
            raise ProviderError("Claude declined this request")
        if response.stop_reason == "max_tokens":
            raise ProviderError("Claude response was cut off at max_tokens")
        text = "".join(b.text for b in response.content if b.type == "text")
        return LLMResponse(
            text=text,
            provider=self.name,
            model=response.model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )


class ProviderRouter:
    def __init__(self, providers: list[Provider]) -> None:
        self.providers = providers

    @classmethod
    def from_env(cls) -> ProviderRouter:
        """``LLM_PROVIDER=offline`` forces offline; otherwise Claude when credentials exist."""
        if os.getenv("LLM_PROVIDER", "").lower() == "offline":
            return cls([OfflineProvider()])
        return cls([AnthropicProvider(), OfflineProvider()])

    def complete(self, request: LLMRequest) -> LLMResponse:
        errors: list[str] = []
        for provider in self.providers:
            if not provider.available():
                continue
            try:
                return provider.complete(request)
            except ProviderError as exc:
                errors.append(f"{provider.name}: {exc}")
                logger.info("provider %s failed: %s", provider.name, exc)
        raise ProviderError("; ".join(errors) or "no provider available")
