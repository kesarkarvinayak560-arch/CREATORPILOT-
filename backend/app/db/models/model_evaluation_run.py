from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utc_now


class ModelEvaluationRun(Base):
    """A backtest or live-accuracy evaluation of a model version."""

    __tablename__ = "model_evaluation_runs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    model_version_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("model_versions.id", ondelete="CASCADE"), index=True, nullable=True
    )
    model_id: Mapped[str] = mapped_column(String(64), nullable=False)
    kind: Mapped[str] = mapped_column(String(24), default="backtest", nullable=False)
    n_samples: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    report_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
