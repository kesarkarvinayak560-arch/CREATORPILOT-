from __future__ import annotations

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class ClipCandidate(Contract):
    id: str
    start_s: float = Field(ge=0)
    end_s: float = Field(gt=0)
    title: str
    hook: str
    hashtags: list[str] = Field(default_factory=list)
    score: int = Field(ge=0, le=100)
    reasons: list[str] = Field(default_factory=list)


class ClipProject(Contract):
    id: str
    video_id: str | None = None
    aspect_ratio: str = Field(default="9:16", pattern=r"^\d+:\d+$")
    caption_style: str = "bold"
    clips: list[ClipCandidate] = Field(default_factory=list)
    status: str = "draft"
