"""Shared helper: call the LLM gateway when a client is given, else use the fallback."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def generate(
    client: Any | None,
    prompt: str,
    variables: dict[str, object],
    schema: type[T],
    fallback: Callable[[], T],
) -> tuple[T, str]:
    if client is None:
        return fallback(), "rules"
    result = client.generate_json(prompt, variables, schema=schema, fallback=fallback)
    return result.value, result.source
