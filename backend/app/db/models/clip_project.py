from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, utc_now


class ClipProject(Base):
    """A repurposing project: one long video turned into vertical clips."""

    __tablename__ = "clip_projects"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    video_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("videos.id", ondelete="CASCADE"), index=True, nullable=True
    )
    job_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("processing_jobs.id", ondelete="CASCADE"), index=True, nullable=True
    )
    aspect_ratio: Mapped[str] = mapped_column(String(8), default="9:16", nullable=False)
    caption_style: Mapped[str] = mapped_column(String(32), default="bold", nullable=False)
    clips: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="draft", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )
