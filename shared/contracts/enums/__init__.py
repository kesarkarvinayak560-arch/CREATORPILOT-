"""Enumerations shared by every service. Values are stable wire strings."""

from __future__ import annotations

from enum import StrEnum


class Platform(StrEnum):
    YOUTUBE = "youtube"
    YOUTUBE_SHORTS = "youtube_shorts"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TIKTOK = "tiktok"


class Goal(StrEnum):
    GROW = "grow"
    EARN = "earn"


class JobKind(StrEnum):
    VIDEO_ANALYSIS = "video_analysis"
    SCRIPT_ANALYSIS = "script_analysis"
    REPURPOSING = "repurposing"
    RENDER = "render"
    PUBLISH = "publish"
    ANALYTICS_SYNC = "analytics_sync"
    OUTCOME_TRACKING = "outcome_tracking"
    TOPIC_REFRESH = "topic_refresh"


class JobState(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SignalLevel(StrEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Risk(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ResultLabel(StrEnum):
    """Whether a number is a model estimate or a measured fact."""

    PREDICTED = "predicted"
    ACTUAL = "actual"


class Module(StrEnum):
    CONTENT = "content"
    AUDIENCE = "audience"
    COMPETITOR = "competitor"
    PACKAGING = "packaging"
    RETENTION = "retention"
    REPURPOSING = "repurposing"
    CREATOR_RADAR = "creator_radar"
    ASSISTANT = "assistant"


class PackagingKind(StrEnum):
    TITLE = "title"
    THUMBNAIL = "thumbnail"
    HOOK = "hook"


class TitleAngle(StrEnum):
    CURIOSITY = "curiosity"
    BENEFIT = "benefit"
    NUMBER = "number"
    QUESTION = "question"
    CONTRARIAN = "contrarian"
    HOW_TO = "how_to"
    STORY = "story"


class ExperimentStatus(StrEnum):
    DRAFT = "draft"
    RUNNING = "running"
    STOPPED = "stopped"
    DECIDED = "decided"


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


def signal_level(value: float) -> SignalLevel:
    """Map a 0..1 value to Low / Medium / High (same cut points as the UI)."""
    if value >= 0.67:
        return SignalLevel.HIGH
    if value >= 0.34:
        return SignalLevel.MEDIUM
    return SignalLevel.LOW
