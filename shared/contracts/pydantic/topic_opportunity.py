from __future__ import annotations

from pydantic import Field

from shared.contracts.enums import SignalLevel
from shared.contracts.pydantic._base import Contract


class Signal(Contract):
    value: float = Field(ge=0, le=1)
    label: SignalLevel


class Source(Contract):
    label: str
    url: str


class TopicOpportunity(Contract):
    """A ranked video idea. Demand is estimated from proxies, so treat it as directional."""

    id: str
    title: str
    why: str
    reasons: list[str] = Field(default_factory=list)
    demand: Signal
    competition: Signal
    earning: Signal
    score: int = Field(ge=0, le=100)
    sources: list[Source] = Field(default_factory=list)
