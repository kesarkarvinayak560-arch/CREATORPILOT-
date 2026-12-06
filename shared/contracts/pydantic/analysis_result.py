from __future__ import annotations

from pydantic import Field

from shared.contracts.enums import ResultLabel, Risk
from shared.contracts.pydantic._base import Contract


class ScorePart(Contract):
    key: str
    label: str
    score: int = Field(ge=0, le=100)
    note: str = ""


class TimedNote(Contract):
    at_s: float = Field(ge=0)
    text: str


class Fix(TimedNote):
    priority: int = Field(ge=1)


class DropOffSegment(Contract):
    start_s: float = Field(ge=0)
    end_s: float = Field(ge=0)
    risk: Risk
    reason: str
    fix: str | None = None


class AnalysisResult(Contract):
    """Video review: potential score with breakdown, timed review, drop-off map."""

    job_id: str
    overall_score: int = Field(ge=0, le=100)
    duration_s: float = Field(ge=0)
    breakdown: list[ScorePart]
    strengths: list[TimedNote] = Field(default_factory=list)
    fixes: list[Fix] = Field(default_factory=list)
    dropoff: list[DropOffSegment] = Field(default_factory=list)
    label: ResultLabel = ResultLabel.PREDICTED
