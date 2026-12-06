from __future__ import annotations

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class CompetitorChannel(Contract):
    channel_id: str
    name: str
    subscribers: int | None = Field(default=None, ge=0)
    median_views: float | None = Field(default=None, ge=0)
    uploads_per_week: float | None = Field(default=None, ge=0)
    top_formats: list[str] = Field(default_factory=list)
    best_posting_hours: list[int] = Field(default_factory=list)


class ContentGap(Contract):
    topic: str
    demand: float = Field(ge=0, le=1)
    supply: int = Field(ge=0)
    newest_age_days: int | None = Field(default=None, ge=0)
    reason: str
