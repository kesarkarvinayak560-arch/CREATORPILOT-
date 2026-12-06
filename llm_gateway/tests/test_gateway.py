"""Gateway tests use fake providers: no network, no credentials."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import BaseModel

from llm_gateway import (
    LLMClient,
    LLMResponse,
    OfflineProvider,
    PromptManager,
    ProviderError,
    ProviderRouter,
    ResponseValidationError,
    parse_json,
)
from llm_gateway.prompt_manager import parse_template
from llm_gateway.response_validator import json_schema_for


class Titles(BaseModel):
    titles: list[str]


class FakeProvider:
    name = "fake"

    def __init__(self, text: str) -> None:
        self.text = text
        self.calls = 0

    def available(self) -> bool:
        return True

    def complete(self, request):
        self.calls += 1
        assert request.json_schema["additionalProperties"] is False
        return LLMResponse(text=self.text, provider=self.name, model="fake", input_tokens=5)


@pytest.fixture
def prompts(tmp_path: Path) -> PromptManager:
    (tmp_path / "t.md").write_text(
        "---\nname: t\nversion: 3\nsystem: Be brief.\n---\nTopic: $topic\nIdeas:\n$ideas\n",
        encoding="utf-8",
    )
    return PromptManager(tmp_path)


def test_template_render_and_missing(prompts: PromptManager) -> None:
    tpl = prompts.get("t")
    assert tpl.key == "t@v3" and tpl.variables == {"topic", "ideas"}
    assert "- a\n- b" in tpl.render({"topic": "x", "ideas": ["a", "b"]})
    with pytest.raises(KeyError):
        tpl.render({"topic": "x"})
    with pytest.raises(ValueError):
        parse_template("no front matter")


def test_parse_json_variants() -> None:
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json('Sure: {"a": [1]} done') == {"a": [1]}
    with pytest.raises(ResponseValidationError):
        parse_json("nothing here")


def test_generate_validates_and_caches(prompts: PromptManager) -> None:
    fake = FakeProvider(json.dumps({"titles": ["One", "Two"]}))
    client = LLMClient(ProviderRouter([fake]), prompts)
    first = client.generate_json("t", {"topic": "x", "ideas": []}, schema=Titles)
    second = client.generate_json("t", {"topic": "x", "ideas": []}, schema=Titles)
    assert first.value.titles == ["One", "Two"] and first.source == "fake"
    assert second.source == "cache" and fake.calls == 1


def test_offline_uses_fallback(prompts: PromptManager) -> None:
    client = LLMClient(ProviderRouter([OfflineProvider()]), prompts)
    out = client.generate_json(
        "t", {"topic": "x", "ideas": []}, schema=Titles, fallback=lambda: Titles(titles=["rule"])
    )
    assert out.source == "fallback" and out.value.titles == ["rule"]
    with pytest.raises(ProviderError):
        client.generate_json("t", {"topic": "y", "ideas": []}, schema=Titles)


def test_invalid_output_falls_back(prompts: PromptManager) -> None:
    client = LLMClient(ProviderRouter([FakeProvider('{"wrong": 1}')]), prompts)
    out = client.generate_json(
        "t", {"topic": "x", "ideas": []}, schema=Titles, fallback=lambda: Titles(titles=["ok"])
    )
    assert out.source == "fallback"


def test_json_schema_is_closed() -> None:
    schema = json_schema_for(Titles)
    assert schema["additionalProperties"] is False and schema["required"] == ["titles"]
