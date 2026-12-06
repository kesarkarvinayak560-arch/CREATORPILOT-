from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.enums import ResultLabel
from shared.contracts.pydantic._base import Contract


class Prediction(Contract):
    """A model output, kept so it can be compared with the real outcome later."""

    id: str
    model_id: str
    model_version: str
    video_id: str | None = None
    value: float
    lower: float | None = None
    upper: float | None = None
    label: ResultLabel = ResultLabel.PREDICTED
    explanation: dict[str, float] = Field(default_factory=dict)
    created_at: datetime
