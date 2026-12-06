"""Data export and erasure (GDPR / India DPDP): every user-owned row, plus files."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import generate_id
from app.db.base import Base, utc_now
from app.db.models import AuditLog, DeletionRequest, User
from app.repositories import Repository
from app.services.storage_service import StorageService

SECRET_COLUMNS = {"password_hash", "access_token_encrypted", "refresh_token_encrypted"}


def _plain(value: Any) -> Any:
    return value.isoformat() if isinstance(value, datetime | date) else value


class PrivacyService:
    def __init__(self, db: Session, settings: Settings, storage: StorageService) -> None:
        self._db = db
        self._storage = storage

    def audit(self, user_id: str | None, action: str, **details: Any) -> None:
        self._db.add(
            AuditLog(id=generate_id("aud"), user_id=user_id, action=action, details=details)
        )

    def export(self, user: User) -> dict[str, Any]:
        out: dict[str, Any] = {
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "plan": user.plan,
                "created_at": _plain(user.created_at),
            },
            "tables": {},
            "exported_at": utc_now().isoformat(),
        }
        for table in Base.metadata.sorted_tables:
            if "user_id" not in table.c or table.name == "audit_logs":
                continue
            rows = self._db.execute(select(table).where(table.c.user_id == user.id)).mappings()
            items = [
                {k: _plain(v) for k, v in row.items() if k not in SECRET_COLUMNS} for row in rows
            ]
            if items:
                out["tables"][table.name] = items
        self.audit(user.id, "privacy.export", tables=len(out["tables"]))
        self._db.commit()
        return out

    def requests(self, user: User) -> list[dict[str, Any]]:
        rows = Repository(self._db, DeletionRequest).list_owned(user.id)
        return [
            {"id": r.id, "kind": r.kind, "status": r.status, "created_at": r.created_at}
            for r in rows
        ]

    def erase(self, user: User, reason: str | None = None) -> dict[str, Any]:
        """Delete files, then the user row; foreign keys cascade to every owned table."""
        if user.is_demo:
            from app.core.errors import ForbiddenError

            raise ForbiddenError("The shared demo account cannot be erased.", code="demo_account")
        files = self._storage.delete_user(user.id)
        self.audit(None, "privacy.erase", erased_user_id=user.id, files=files, reason=reason or "")
        user_id = user.id
        self._db.expunge(user)
        self._db.execute(delete(User).where(User.id == user_id))
        self._db.commit()
        return {"erased_user_id": user_id, "files_removed": files, "status": "completed"}
