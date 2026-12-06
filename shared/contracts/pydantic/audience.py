from __future__ import annotations

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class AudienceSegment(Contract):
    name: str
    share: float = Field(ge=0, le=1)
    description: str
    sample_comments: list[str] = Field(default_factory=list)


class AudienceInsights(Contract):
    """Interpreted comment and engagement signals for a video or channel."""

    comment_count: int = Field(ge=0)
    sentiment: float = Field(ge=-1, le=1)
    segments: list[AudienceSegment] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)
    requests: list[str] = Field(default_factory=list)
    format_preferences: dict[str, float] = Field(default_factory=dict)
    engagement_rate: float | None = Field(default=None, ge=0)
