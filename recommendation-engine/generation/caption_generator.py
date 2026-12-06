"""Descriptions and captions per platform, within each platform's limits."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel, Field

from generation._llm import generate

LIMITS = {"youtube": 5000, "youtube_shorts": 5000, "instagram": 2200, "tiktok": 2200}


class Caption(BaseModel):
    description: str = Field(min_length=10)
    first_line: str = Field(min_length=3, max_length=150)


def _trim(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def generate_caption(
    title: str,
    *,
    platform: str = "youtube",
    summary: str = "",
    chapters: Sequence[tuple[float, str]] = (),
    hashtags: Sequence[str] = (),
    client: Any | None = None,
) -> dict[str, Any]:
    def fallback() -> Caption:
        first = summary.split(".")[0].strip() if summary else title
        return Caption(description=f"{first}.\n\n{summary}".strip(), first_line=first[:150])

    out, source = generate(
        client,
        "caption",
        {"title": title, "platform": platform, "summary": summary or "(none)"},
        Caption,
        fallback,
    )
    parts = [out.description]
    if chapters and platform == "youtube":
        lines = [f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chapters]
        if lines[0].split(" ")[0] != "0:00":
            lines.insert(0, "0:00 Intro")
        parts.append("Chapters\n" + "\n".join(lines))
    if hashtags:
        parts.append(" ".join(hashtags))
    text = _trim("\n\n".join(parts), LIMITS.get(platform, 2200))
    return {
        "source": source,
        "platform": platform,
        "first_line": out.first_line,
        "description": text,
    }
