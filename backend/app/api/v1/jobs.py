from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import CurrentUser, get_job_service
from app.services.job_service import JobService

router = APIRouter(prefix="/jobs", tags=["jobs"])
Jobs = Annotated[JobService, Depends(get_job_service)]


@router.get("")
def list_jobs(
    user: CurrentUser,
    jobs: Jobs,
    kind: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict[str, Any]]:
    return jobs.list(user, kind=kind, limit=limit)


@router.get("/{job_id}")
def get_job(job_id: str, user: CurrentUser, jobs: Jobs) -> dict[str, Any]:
    return jobs.get(user, job_id)


@router.post("/{job_id}/cancel")
def cancel_job(job_id: str, user: CurrentUser, jobs: Jobs) -> dict[str, Any]:
    return jobs.cancel(user, job_id)
