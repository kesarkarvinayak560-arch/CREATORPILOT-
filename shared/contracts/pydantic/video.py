from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.pydantic._base import Contract


class Video(Contract):
    id: str
    creator_id: str
    title: str = Field(default="", max_length=300)
    description: str | None = None
    niche: str | None = None
    language: str | None = None
    duration_seconds: float | None = Field(default=None, ge=0)
    external_video_id: str | None = None
    published_at: datetime | None = None
    status: str = "draft"
    thumbnail_url: str | None = None
