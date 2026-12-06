"""Domain events published on the job event bus (``data-platform/eventing``).

Events are immutable facts named in the past tense. ``topic`` is the routing
key; consumers must ignore fields they do not know (forward compatibility).
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict, Field

from shared.contracts.enums import JobKind, JobState


def _now() -> datetime:
    return datetime.now(UTC)


class Event(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    topic: ClassVar[str] = "event"
    occurred_at: datetime = Field(default_factory=_now)

    def envelope(self) -> dict[str, Any]:
        return {"topic": self.topic, "payload": self.model_dump(mode="json")}


class JobQueued(Event):
    topic: ClassVar[str] = "job.queued"
    job_id: str
    kind: JobKind
    user_id: str


class JobProgressed(Event):
    topic: ClassVar[str] = "job.progressed"
    job_id: str
    progress: float = Field(ge=0, le=1)
    message: str | None = None


class JobFinished(Event):
    topic: ClassVar[str] = "job.finished"
    job_id: str
    state: JobState
    error: str | None = None


class VideoPublished(Event):
    topic: ClassVar[str] = "video.published"
    video_id: str
    platform: str
    external_id: str


class OutcomeObserved(Event):
    topic: ClassVar[str] = "outcome.observed"
    video_id: str
    hours_since_publish: int | None = None


EVENT_TYPES: dict[str, type[Event]] = {
    cls.topic: cls
    for cls in (JobQueued, JobProgressed, JobFinished, VideoPublished, OutcomeObserved)
}


def parse_event(envelope: dict[str, Any]) -> Event:
    """Rebuild an event from its envelope; unknown topics raise ``KeyError``."""
    return EVENT_TYPES[envelope["topic"]].model_validate(envelope["payload"])
