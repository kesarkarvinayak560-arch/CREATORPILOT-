"""Request bodies and small response models for the CIOS ``/api/v1`` endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

__all__ = [
    "AudienceRequest",
    "AssistantAskRequest",
    "ClipUpdateRequest",
    "CompetitorRequest",
    "ExperimentCreateRequest",
    "ExperimentEventRequest",
    "ExportRequest",
    "HooksRequest",
    "NicheSourceRequest",
    "NotificationPrefsSchema",
    "OutcomeRequest",
    "PackagingRequest",
    "ProfileUpdateRequest",
    "PublishRequest",
    "RecommendationUpdateRequest",
    "ScriptCheckRequest",
    "TitlesRequest",
    "VideoCreateRequest",
    "VideoUpdateRequest",
]


class VideoCreateRequest(BaseModel):
    title: str = Field(default="", max_length=300)
    description: str | None = None
    niche: str | None = Field(default=None, max_length=160)
    language: str | None = Field(default=None, max_length=32)


class VideoUpdateRequest(VideoCreateRequest):
    title: str | None = Field(default=None, max_length=300)  # type: ignore[assignment]
    external_video_id: str | None = Field(default=None, max_length=64)
    status: Literal["draft", "uploaded", "published", "archived"] | None = None


class ProfileUpdateRequest(BaseModel):
    niche: str | None = Field(default=None, min_length=2, max_length=160)
    language: str | None = Field(default=None, max_length=32)
    goal: Literal["grow", "earn"] | None = None
    brief_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    email_brief: bool | None = None


class NotificationPrefsSchema(BaseModel):
    channel: Literal["email", "push", "none"] = "email"
    digest: Literal["daily", "weekly", "monthly", "off"] = "daily"
    send_at: str = Field(default="07:00", pattern=r"^\d{2}:\d{2}$")
    weekly_insights: bool = True
    enabled: bool = True


class NicheSourceRequest(BaseModel):
    kind: Literal["rss", "news_query", "channel"] = "rss"
    url: str = Field(min_length=3, max_length=1024)
    label: str | None = Field(default=None, max_length=160)
    region: str | None = Field(default=None, max_length=8)


class ScriptCheckRequest(BaseModel):
    script: str = Field(min_length=20, max_length=60_000)
    title: str | None = Field(default=None, max_length=300)
    niche: str | None = Field(default=None, max_length=160)


class TitlesRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    niche: str = ""
    keywords: list[str] = Field(default_factory=list, max_length=20)
    script_excerpt: str = Field(default="", max_length=5000)
    k: int = Field(default=10, ge=1, le=20)


class HooksRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    niche: str = ""


class PackagingRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    titles: list[str] = Field(default_factory=list, max_length=20)
    keywords: list[str] = Field(default_factory=list, max_length=20)
    thumbnail_text: str = Field(default="", max_length=200)
    description: str = Field(default="", max_length=5000)
    hashtags: list[str] = Field(default_factory=list, max_length=30)


class OutcomeRequest(BaseModel):
    video_id: str
    observed_at: datetime | None = None
    hours_since_publish: int | None = Field(default=None, ge=0)
    views: int | None = Field(default=None, ge=0)
    ctr: float | None = Field(default=None, ge=0, le=1)
    avg_view_percentage: float | None = Field(default=None, ge=0, le=100)
    avg_view_duration_s: float | None = Field(default=None, ge=0)
    likes: int | None = Field(default=None, ge=0)
    comments: int | None = Field(default=None, ge=0)
    retention_curve: list[list[float]] = Field(default_factory=list)


class RecommendationUpdateRequest(BaseModel):
    status: Literal["open", "done", "dismissed"]


class AudienceRequest(BaseModel):
    comments: list[Any] = Field(default_factory=list, max_length=5000)
    stats: dict[str, Any] | None = None
    retention_curve: list[list[float]] | None = None
    duration_s: float = Field(default=0.0, ge=0)
    video_id: str | None = None


class CompetitorRequest(BaseModel):
    channel_refs: list[str] = Field(default_factory=list, max_length=10)
    competitors: list[dict[str, Any]] = Field(default_factory=list, max_length=10)
    demand_topics: list[dict[str, Any]] = Field(default_factory=list, max_length=50)


class ExperimentCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    kind: Literal["title", "thumbnail", "hook"] = "title"
    metric: Literal["ctr", "avg_view_percentage"] = "ctr"
    variants: list[str] = Field(min_length=2, max_length=4)
    video_id: str | None = None


class ExperimentEventRequest(BaseModel):
    variant: str
    impressions: int = Field(ge=0)
    conversions: int = Field(ge=0)


class ClipUpdateRequest(BaseModel):
    """Packaging edits. Timing is fixed once the MP4 is rendered."""

    title: str | None = Field(default=None, max_length=100)
    hook: str | None = Field(default=None, max_length=150)
    hashtags: list[str] | None = Field(default=None, max_length=10)
    deleted: bool | None = None


class ExportRequest(BaseModel):
    project_id: str
    clip_ids: list[str] = Field(default_factory=list)


class PublishRequest(BaseModel):
    platform: Literal["youtube", "youtube_shorts", "instagram"]
    account_id: str
    #: A file in object storage, or a rendered clip given by ``job_id`` + ``clip_id``.
    asset_key: str | None = Field(default=None, min_length=3, max_length=512)
    job_id: str | None = Field(default=None, max_length=64)
    clip_id: str | None = Field(default=None, max_length=64)
    title: str = Field(default="", max_length=100)
    description: str = Field(default="", max_length=5000)
    tags: list[str] = Field(default_factory=list, max_length=30)
    privacy: Literal["private", "unlisted", "public"] = "private"
    scheduled_for: datetime | None = None


class AssistantAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    conversation_id: str | None = None
