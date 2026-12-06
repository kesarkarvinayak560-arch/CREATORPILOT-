"""Celery tasks. Each opens its own database session via ``session_scope``."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_runtime


@contextmanager
def session_scope(settings: Settings | None = None) -> Iterator[Session]:
    session = get_runtime(settings or get_settings()).session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
