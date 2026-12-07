from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utc_now


class ModelPrediction(Base):
    """One prediction made by a model, kept so it can be scored against the real outcome later."""

    __tablename__ = "model_predictions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    model_version_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("model_versions.id", ondelete="CASCADE"), index=True, nullable=True
    )
    video_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("videos.id", ondelete="CASCADE"), index=True, nullable=True
    )
    user_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    feature_snapshot_id: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("feature_snapshots.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    model_id: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    lower: Mapped[float | None] = mapped_column(Float, nullable=True)
    upper: Mapped[float | None] = mapped_column(Float, nullable=True)
    explanation: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
