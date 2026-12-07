from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utc_now


class ExperimentResult(Base):
    """The statistical read-out of an experiment."""

    __tablename__ = "experiment_results"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    experiment_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("experiments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    winner: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lift: Mapped[float | None] = mapped_column(Float, nullable=True)
    p_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    probability_best: Mapped[float | None] = mapped_column(Float, nullable=True)
    per_variant: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    is_final: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
