from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utc_now


class VideoAnalysis(Base):
    """The stored result of one analysis run over a video."""

    __tablename__ = "video_analyses"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    video_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("videos.id", ondelete="CASCADE"), index=True, nullable=True
    )
    job_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("processing_jobs.id", ondelete="CASCADE"), index=True, nullable=True
    )
    user_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    overall_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    breakdown: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    strengths: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    fixes: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    dropoff: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    label: Mapped[str] = mapped_column(String(16), default="predicted", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
