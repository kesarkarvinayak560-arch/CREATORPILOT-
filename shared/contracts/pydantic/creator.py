from __future__ import annotations

from pydantic import Field

from shared.contracts.enums import Goal, Platform
from shared.contracts.pydantic._base import Contract


class CreatorProfile(Contract):
    """Who the creator is: drives every recommendation."""

    id: str
    name: str
    niche: str = Field(min_length=2, max_length=160)
    language: str = "English"
    region: str = "US"
    goal: Goal = Goal.GROW
    platforms: list[Platform] = Field(default_factory=lambda: [Platform.YOUTUBE])
    channel_id: str | None = None
    subscribers: int | None = Field(default=None, ge=0)
    brief_time: str = Field(default="07:00", pattern=r"^\d{2}:\d{2}$")
    analytics_connected: bool = False
