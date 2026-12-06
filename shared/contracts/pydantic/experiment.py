from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.enums import ExperimentStatus
from shared.contracts.pydantic._base import Contract


class Variant(Contract):
    key: str
    label: str
    impressions: int = Field(default=0, ge=0)
    conversions: int = Field(default=0, ge=0)


class Experiment(Contract):
    id: str
    name: str
    kind: str = "title"
    metric: str = "ctr"
    status: ExperimentStatus = ExperimentStatus.DRAFT
    variants: list[Variant] = Field(min_length=2)
    started_at: datetime | None = None


class ExperimentResult(Contract):
    experiment_id: str
    winner: str | None = None
    lift: float | None = None
    p_value: float | None = Field(default=None, ge=0, le=1)
    probability_best: dict[str, float] = Field(default_factory=dict)
    is_final: bool = False
    message: str = ""
