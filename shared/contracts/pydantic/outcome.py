from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class Outcome(Contract):
    """What actually happened after publishing (YouTube Analytics or public stats)."""

    video_id: str
    observed_at: datetime
    hours_since_publish: int | None = Field(default=None, ge=0)
    views: int | None = Field(default=None, ge=0)
    ctr: float | None = Field(default=None, ge=0, le=1)
    avg_view_percentage: float | None = Field(default=None, ge=0, le=100)
    avg_view_duration_s: float | None = Field(default=None, ge=0)
    likes: int | None = Field(default=None, ge=0)
    comments: int | None = Field(default=None, ge=0)
    retention_curve: list[tuple[float, float]] = Field(default_factory=list)
    source: str = "youtube_analytics"
