"""Publishing to YouTube / Instagram, immediately or when a scheduled time arrives."""

from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.db.base import utc_now
from app.db.models import PublishJob
from app.services.publish_service import PublishService
from app.workers.celery_app import celery_app
from app.workers.tasks import session_scope


@celery_app.task(name="publish.run")
def publish_task(job_id: str) -> str:
    settings = get_settings()
    with session_scope(settings) as db:
        asyncio.run(PublishService(db, settings).run(job_id))
    return job_id


@celery_app.task(name="publish.run_due")
def publish_due_task() -> int:
    """YouTube scheduling is handled by ``publishAt``; Instagram jobs wait here until due."""
    settings = get_settings()
    with session_scope(settings) as db:
        due = db.scalars(
            select(PublishJob.id).where(
                PublishJob.status == "queued",
                PublishJob.scheduled_for.is_not(None),
                PublishJob.scheduled_for <= utc_now(),
            )
        ).all()
    for job_id in due:
        publish_task(job_id)
    return len(due)
