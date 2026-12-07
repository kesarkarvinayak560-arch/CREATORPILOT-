from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.db.models.user import User

from app.db.base import Base, utc_now


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    niche: Mapped[str] = mapped_column(String(160), default="Creator education", nullable=False)
    language: Mapped[str] = mapped_column(String(32), default="English", nullable=False)
    goal: Mapped[str] = mapped_column(String(32), default="grow", nullable=False)
    brief_time: Mapped[str] = mapped_column(String(8), default="07:00", nullable=False)
    email_brief: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    user: Mapped[User] = relationship(back_populates="preferences")
