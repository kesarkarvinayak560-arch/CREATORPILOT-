"""Background job status in the shared ``JobStatus`` contract shape."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import ConflictError
from app.db.base import utc_now
from app.db.models import ProcessingJob, User
from app.repositories import Repository

STATE = {
    "queued": "queued",
    "processing": "processing",
    "running": "processing",
    "done": "complete",
    "complete": "complete",
    "failed": "failed",
    "cancelled": "cancelled",
}


def job_to_status(job: ProcessingJob) -> dict[str, Any]:
    return {
        "id": job.id,
        "kind": job.kind,
        "state": STATE.get(job.status, job.status),
        "progress": float(job.progress or 0.0),
        "message": job.input_title,
        "error": job.error,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }


class JobService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._repo = Repository(db, ProcessingJob, label="Job")

    def get(self, user: User, job_id: str) -> dict[str, Any]:
        return job_to_status(self._repo.get_owned(job_id, user.id))

    def list(self, user: User, *, kind: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
        return [job_to_status(j) for j in self._repo.list_owned(user.id, limit=limit, kind=kind)]

    def cancel(self, user: User, job_id: str) -> dict[str, Any]:
        job = self._repo.get_owned(job_id, user.id)
        if job.status not in ("queued", "processing"):
            raise ConflictError(
                "Only queued or running jobs can be cancelled.", code="job_not_cancellable"
            )
        job.status = "cancelled"
        job.error = "Cancelled by the creator."
        job.completed_at = utc_now()
        self._db.commit()
        return job_to_status(job)
