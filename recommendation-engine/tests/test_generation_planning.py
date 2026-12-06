from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from explanation.explainer import explain_idea, explain_recommendation
from generation.caption_generator import generate_caption
from generation.hashtag_generator import generate_hashtags
from generation.hook_generator import generate_hooks
from generation.script_suggestions import outline, rewrite_suggestions
from generation.title_generator import generate_titles
from planning.checklist import build_checklist
from planning.growth_plan import growth_plan
from planning.posting_time import best_posting_time

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"


def test_titles_offline_ranked() -> None:
    out = generate_titles("budget telescopes", keywords=["telescope"], k=5)
    assert out["source"] == "rules" and len(out["titles"]) == 5
    scores = [t["score"] for t in out["titles"]]
    assert scores == sorted(scores, reverse=True) or len(set(t["angle"] for t in out["titles"])) > 1


def test_titles_use_llm_client_when_given() -> None:
    class FakeResult:
        def __init__(self, value):
            self.value, self.source = value, "anthropic"

    class FakeClient:
        def generate_json(self, prompt, variables, *, schema, fallback):
            assert prompt == "title_variants"
            return FakeResult(
                schema.model_validate(
                    {"titles": [{"text": "Telescopes under 100 dollars", "angle": "number"}]}
                )
            )

    out = generate_titles("telescopes", client=FakeClient())
    assert out["source"] == "anthropic" and out["titles"][0]["text"].startswith("Telescopes")


def test_hooks_hashtags_caption() -> None:
    assert len(generate_hooks("dark skies")["hooks"]) == 5
    tags = generate_hashtags("comet viewing guide", niche="astronomy", platform="youtube_shorts")
    assert tags["hashtags"][0] == "#Shorts" and len(tags["hashtags"]) <= 3
    cap = generate_caption(
        "Comets", summary="How to see the comet. Bring binoculars.", chapters=[(60, "Gear")]
    )
    assert "0:00 Intro" in cap["description"] and "1:00 Gear" in cap["description"]


def test_outline_and_rewrites() -> None:
    o = outline("comets", minutes=8)
    assert o["beats"][0]["seconds"] == 0 and len(o["beats"]) == 7
    edits = rewrite_suggestions([{"text": "Cut the greeting", "at_s": 0, "priority": 1}])
    assert edits[0]["edit"].startswith("Delete the greeting")


def test_posting_time_history_and_default() -> None:
    base = datetime(2026, 11, 6, 18, tzinfo=UTC)
    videos = [
        {"published_at": (base + timedelta(weeks=i)).isoformat(), "views": 1000 + i}
        for i in range(8)
    ]
    assert best_posting_time(videos)["basis"] == "your past uploads"
    assert best_posting_time([], region="IN")["day"] == "Fri"


def test_checklist_and_growth_plan() -> None:
    items = build_checklist(analysis={"breakdown": [{"key": "hook", "score": 80}], "dropoff": []})
    assert {i["key"] for i in items} >= {"hook", "dropoff", "captions"}
    plan = growth_plan({"uploads_per_week": 1}, ideas=[{"title": "A"}, {"title": "B"}])
    assert len(plan["weeks"]) == 4 and plan["uploads_per_week_target"] >= 1


def test_explainer() -> None:
    reasons = explain_idea({"trend_change": 0.4, "videos_past_year": 3, "small_channel_lift": 5})
    assert reasons == [
        "Searches rising (+40% vs the previous period)",
        "Only 3 videos in the past year",
        "Similar small channels got 5x their average views",
    ]
    s = explain_recommendation(
        {"action": "cut the intro", "reason": "Viewers leave early", "at_s": 40}
    )
    assert s == "At 0:40, Cut the intro because viewers leave early."


def test_prompt_templates_parse() -> None:
    from llm_gateway.prompt_manager import PromptManager

    pm = PromptManager(PROMPTS)
    assert {"title_variants", "assistant_answer", "content_kit"} <= set(pm.names())
    for name in pm.names():
        assert pm.get(name).system
    json.dumps(sorted(pm.get("title_variants").variables))
