"""Parse model output as JSON and validate it against a Pydantic model or schema."""

from __future__ import annotations

import json
import re
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)
_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.S)


class ResponseValidationError(ValueError):
    """The model answered, but not in the required shape."""


def parse_json(text: str) -> Any:
    """Parse JSON, tolerating a surrounding code fence or leading prose."""
    raw = text.strip()
    fenced = _FENCE.match(raw)
    if fenced:
        raw = fenced.group(1)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start = min((i for i in (raw.find("{"), raw.find("[")) if i >= 0), default=-1)
        if start < 0:
            raise ResponseValidationError("response contains no JSON") from None
        try:
            return json.loads(raw[start : max(raw.rfind("}"), raw.rfind("]")) + 1])
        except json.JSONDecodeError as exc:
            raise ResponseValidationError(f"invalid JSON: {exc.msg}") from exc


def validate(data: Any, schema: type[T]) -> T:
    try:
        return schema.model_validate(data)
    except ValidationError as exc:
        raise ResponseValidationError(str(exc)) from exc


def json_schema_for(schema: type[BaseModel]) -> dict[str, Any]:
    """JSON Schema suitable for structured outputs: closed objects, all fields required."""
    out = schema.model_json_schema()

    def close(node: Any) -> None:
        if isinstance(node, dict):
            if node.get("type") == "object" and "properties" in node:
                node["additionalProperties"] = False
                node["required"] = sorted(node["properties"])
            for value in node.values():
                close(value)
        elif isinstance(node, list):
            for value in node:
                close(value)

    close(out)
    return out
