"""Script outline for a new video, and rewrite suggestions from a review."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel, Field

from generation._llm import generate


class Beat(BaseModel):
    label: str
    seconds: int = Field(ge=0)
    guidance: str


class Outline(BaseModel):
    hook: str
    beats: list[Beat] = Field(min_length=3)


def _rules(topic: str, minutes: float) -> Outline:
    total = int(minutes * 60)
    plan = [
        ("Hook", 0.04, f"Open with the core question about {topic}; no greeting."),
        ("Context", 0.12, "Why this matters now, in one or two sentences."),
        ("Point 1", 0.22, "First idea with a concrete example."),
        ("Point 2", 0.22, "Second idea with a visual or demo."),
        ("Point 3", 0.2, "The surprising part; re-hook here."),
        ("Payoff", 0.14, "Answer the opening question clearly."),
        ("Next step", 0.06, "Point to the next video instead of a generic subscribe ask."),
    ]
    beats = []
    t = 0
    for label, share, guidance in plan:
        beats.append(Beat(label=label, seconds=t, guidance=guidance))
        t += int(total * share)
    return Outline(hook=f"What if everything you know about {topic} is backwards?", beats=beats)


def outline(topic: str, *, minutes: float = 8, client: Any | None = None) -> dict[str, Any]:
    out, source = generate(
        client,
        "script_outline",
        {"topic": topic, "minutes": minutes},
        Outline,
        lambda: _rules(topic, minutes),
    )
    return {"source": source, **out.model_dump()}


def rewrite_suggestions(fixes: Sequence[dict[str, Any]], script: str = "") -> list[dict[str, Any]]:
    """Turn review fixes into concrete script edits, earliest first."""
    out = []
    for fix in sorted(fixes, key=lambda f: f.get("priority", 99))[:5]:
        text = str(fix.get("text", ""))
        low = text.lower()
        if "greeting" in low:
            action = "Delete the greeting; start on the question."
        elif "slow" in low or "silence" in low:
            action = "Cut this stretch by about a third or add B-roll over it."
        elif "repeat" in low:
            action = "Keep the clearest version of the repeated explanation and cut the rest."
        elif "payoff" in low:
            action = "Add one sentence that states the answer plainly."
        else:
            action = text
        out.append({"at_s": fix.get("at_s", 0), "issue": text, "edit": action})
    return out
