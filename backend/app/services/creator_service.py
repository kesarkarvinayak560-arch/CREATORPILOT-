"""Creator profile, notification preferences and followed niche sources."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import generate_id
from app.db.models import Channel, ConnectedAccount, NicheSource, NotificationPreference, User
from app.repositories import Repository
from app.services.account_service import AccountService


class CreatorService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._accounts = AccountService(db, settings)

    def profile(self, user: User) -> dict[str, Any]:
        prefs = self._accounts.get_or_create_preferences(user)
        channel = self._db.scalar(
            select(Channel).where(Channel.user_id == user.id).order_by(Channel.created_at.desc())
        )
        linked = self._db.scalars(
            select(ConnectedAccount.provider).where(
                ConnectedAccount.user_id == user.id, ConnectedAccount.is_active.is_(True)
            )
        ).all()
        platforms = sorted({"youtube" if channel else None, *linked} - {None})
        return {
            "id": user.id,
            "name": user.name,
            "niche": prefs.niche,
            "language": prefs.language,
            "goal": prefs.goal,
            "brief_time": prefs.brief_time,
            "email_brief": prefs.email_brief,
            "plan": user.plan,
            "platforms": platforms,
            "channel_id": channel.id if channel else None,
            "subscribers": channel.subscribers if channel else None,
            "analytics_connected": bool(channel and channel.analytics_connected),
        }

    def update_profile(self, user: User, **fields: Any) -> dict[str, Any]:
        prefs = self._accounts.get_or_create_preferences(user)
        merged = {
            "niche": prefs.niche,
            "language": prefs.language,
            "goal": prefs.goal,
            "brief_time": prefs.brief_time,
            "email_brief": prefs.email_brief,
        }
        merged.update({k: v for k, v in fields.items() if v is not None})
        self._accounts.update_preferences(user, **merged)
        return self.profile(user)

    def notifications(self, user: User) -> NotificationPreference:
        pref = self._db.scalar(
            select(NotificationPreference).where(NotificationPreference.user_id == user.id)
        )
        if pref is None:
            pref = NotificationPreference(id=generate_id("ntf"), user_id=user.id)
            self._db.add(pref)
            self._db.commit()
            self._db.refresh(pref)
        return pref

    def update_notifications(self, user: User, **fields: Any) -> NotificationPreference:
        pref = self.notifications(user)
        for key, value in fields.items():
            setattr(pref, key, value)
        self._db.commit()
        return pref

    def sources(self, user: User) -> list[dict[str, Any]]:
        rows = Repository(self._db, NicheSource).list_owned(user.id, limit=100)
        return [
            {"id": r.id, "kind": r.kind, "url": r.url, "label": r.label, "region": r.region}
            for r in rows
        ]

    def add_source(self, user: User, **fields: Any) -> dict[str, Any]:
        row = NicheSource(id=generate_id("src"), user_id=user.id, **fields)
        Repository(self._db, NicheSource).add(row)
        return {
            "id": row.id,
            "kind": row.kind,
            "url": row.url,
            "label": row.label,
            "region": row.region,
        }

    def remove_source(self, user: User, source_id: str) -> None:
        Repository(self._db, NicheSource, label="Source").delete_owned(source_id, user.id)
