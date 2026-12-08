from __future__ import annotations

from datetime import date

from intelligence.module_08_creator_assistant.assistant_service import AssistantService
from intelligence.module_08_creator_assistant.content_calendar import build_calendar
from intelligence.module_08_creator_assistant.content_kit import build_kit
from intelligence.module_08_creator_assistant.context_builder import documents_from
from intelligence.module_08_creator_assistant.retrieval import Document, Index


def test_bm25_ranks_relevant_doc_first() -> None:
    idx = Index([Document("a", "comet sighting tonight"), Document("b", "telescope buying guide")])
    assert idx.search("which telescope to buy")[0][0].id == "b"


def test_assistant_fallback_cites_sources() -> None:
    docs = documents_from(
        profile={"name": "Orbit", "niche": "astronomy"},
        ideas=[{"id": "i1", "title": "Comet 2026 viewing guide", "why": "Searches rising"}],
    )
    out = AssistantService().answer("what about the comet?", docs)
    assert out["source"] == "fallback"
    assert out["citations"] and "Comet" in out["answer"]


def test_broad_question_uses_latest_data_instead_of_no_data() -> None:
    docs = documents_from(
        profile={"name": "Orbit", "niche": "astronomy"},
        ideas=[{"id": "i1", "title": "Comet 2026 viewing guide", "why": "Searches rising"}],
    )
    out = AssistantService().answer("What should I make today?", docs)
    assert "Comet 2026" in out["answer"]
    assert "Connect your channel" not in out["answer"]
    assert out["citations"][0]["id"] == "idea:i1"


def test_no_data_still_asks_to_connect() -> None:
    out = AssistantService().answer("What should I make today?", [])
    assert "Connect your channel" in out["answer"]


def test_calendar_and_kit() -> None:
    ideas = [{"id": "1", "title": "A"}, {"id": "2", "title": "B"}]
    plan = build_calendar(ideas, start=date(2026, 12, 7))
    assert plan[0]["format"] == "long" and len(plan) == 6
    kit = build_kit("budget telescopes", why="High demand", niche="astronomy")
    assert kit["titles"] and kit["hashtags"] and len(kit["outline"]) >= 5
