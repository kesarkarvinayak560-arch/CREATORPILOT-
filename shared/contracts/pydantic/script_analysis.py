from __future__ import annotations

from pydantic import Field

from shared.contracts.pydantic._base import Contract
from shared.contracts.pydantic.analysis_result import DropOffSegment, Fix, ScorePart


class ScriptAnalysis(Contract):
    """Pre-production check on a script: cheaper and faster than a full video review."""

    id: str
    title: str | None = None
    word_count: int = Field(ge=0)
    estimated_duration_s: float = Field(ge=0)
    overall_score: int = Field(ge=0, le=100)
    breakdown: list[ScorePart]
    fixes: list[Fix] = Field(default_factory=list)
    predicted_dropoff: list[DropOffSegment] = Field(default_factory=list)
    hook_rewrite: str | None = None
