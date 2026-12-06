"""Opening lines (first 5-15 seconds) in several styles."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from generation._llm import generate

STYLES = ("question", "bold_claim", "stakes", "story", "result_first")


class Hook(BaseModel):
    text: str = Field(min_length=5, max_length=300)
    style: str


class HookSet(BaseModel):
    hooks: list[Hook] = Field(min_length=1, max_length=10)


def _rules(topic: str) -> HookSet:
    t = topic.rstrip("?.!")
    return HookSet(
        hooks=[
            Hook(text=f"Why does almost everyone get {t} wrong?", style="question"),
            Hook(text=f"{t} is not what you were told, and I can prove it.", style="bold_claim"),
            Hook(
                text=f"Get {t} wrong and you lose months. Here is how to avoid it.", style="stakes"
            ),
            Hook(text=f"Last month I tried {t} and something surprising happened.", style="story"),
            Hook(
                text=f"This is the result. Now let me show you how {t} got me here.",
                style="result_first",
            ),
        ]
    )


def generate_hooks(topic: str, *, niche: str = "", client: Any | None = None) -> dict[str, Any]:
    out, source = generate(
        client,
        "hook_lines",
        {"topic": topic, "niche": niche or "general", "styles": list(STYLES)},
        HookSet,
        lambda: _rules(topic),
    )
    return {"source": source, "hooks": [h.model_dump() for h in out.hooks]}
