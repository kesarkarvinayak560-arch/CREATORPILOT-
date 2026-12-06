"""Predicted drop-off map (and actual retention once Analytics is connected)."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, get_media_service
from app.orchestration.module_registry import load
from app.schemas import ScriptCheckRequest
from app.services.media_service import MediaService

router = APIRouter(prefix="/retention", tags=["retention"])


@router.post("/script")
def script_retention(payload: ScriptCheckRequest, user: CurrentUser) -> dict[str, Any]:
    """Predicted drop-off for a script. Labelled ``predicted``: it is not real retention."""
    report = load("retention")(script=payload.script, title=payload.title)
    return report.to_dict()


@router.get("/{job_id}")
def job_retention(
    job_id: str, user: CurrentUser, media: Annotated[MediaService, Depends(get_media_service)]
) -> dict[str, Any]:
    result = media.get_analysis_result(user, job_id)
    return {
        "job_id": job_id,
        "status": result.get("status"),
        "label": "predicted",
        "duration_s": result.get("duration_s"),
        "dropoff": result.get("dropoff", []),
    }
