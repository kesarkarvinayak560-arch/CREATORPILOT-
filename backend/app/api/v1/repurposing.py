"""Long video -> vertical clips, and the clip review editor."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile, status
from fastapi.responses import FileResponse

from app.api.dependencies import (
    AppSettings,
    CurrentUser,
    get_export_service,
    get_media_service,
    rate_limited,
)
from app.schemas import ClipsResultSchema, ClipUpdateRequest, JobStartedSchema
from app.services.export_service import ExportService
from app.services.media_service import MediaService, run_repurposing_job

router = APIRouter(tags=["repurposing"])
Media = Annotated[MediaService, Depends(get_media_service)]
Exports = Annotated[ExportService, Depends(get_export_service)]


@router.post(
    "/repurposing",
    response_model=JobStartedSchema,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[rate_limited("analysis")],
)
async def start_repurposing(
    background_tasks: BackgroundTasks,
    user: CurrentUser,
    media: Media,
    settings: AppSettings,
    file: Annotated[UploadFile | None, File()] = None,
) -> JobStartedSchema:
    """Queue a long-form video repurposing job to extract short-form clips."""
    job_id = await media.start_repurposing(user, file=file)
    background_tasks.add_task(run_repurposing_job, job_id, settings)
    return JobStartedSchema(id=job_id)


@router.get("/repurposing/{job_id}", response_model=ClipsResultSchema)
def get_repurposing(job_id: str, user: CurrentUser, media: Media) -> ClipsResultSchema:
    """Poll the status and extracted Shorts candidates for a repurposing job."""
    return ClipsResultSchema.model_validate(media.get_repurposing_result(user, job_id))


@router.get("/repurposing/{job_id}/clips/{clip_id}/preview")
def preview_repurposing_clip(
    job_id: str, clip_id: str, user: CurrentUser, media: Media
) -> FileResponse:
    """Stream a rendered clip only to its owning authenticated creator."""
    path = media.get_repurposing_clip_path(user, job_id, clip_id)
    return FileResponse(
        path,
        media_type="video/mp4",
        filename=f"{clip_id}.mp4",
        content_disposition_type="inline",
        headers={"Cache-Control": "private, no-store"},
    )


@router.get("/repurposing/{job_id}/clips/{clip_id}/download")
def download_repurposing_clip(
    job_id: str, clip_id: str, user: CurrentUser, media: Media
) -> FileResponse:
    """Download a rendered clip after checking job ownership."""
    path = media.get_repurposing_clip_path(user, job_id, clip_id)
    return FileResponse(
        path,
        media_type="video/mp4",
        filename=f"{clip_id}.mp4",
        content_disposition_type="attachment",
        headers={"Cache-Control": "private, no-store"},
    )


@router.post("/repurposing/{job_id}/project", status_code=status.HTTP_201_CREATED)
def open_project(job_id: str, user: CurrentUser, exports: Exports) -> dict[str, Any]:
    """Open the review editor for a finished clip job."""
    return exports.project_from_job(user, job_id)


@router.get("/clip-projects/{project_id}")
def get_project(project_id: str, user: CurrentUser, exports: Exports) -> dict[str, Any]:
    return exports.get_project(user, project_id)


@router.patch("/clip-projects/{project_id}/clips/{clip_id}")
def edit_clip(
    project_id: str, clip_id: str, payload: ClipUpdateRequest, user: CurrentUser, exports: Exports
) -> dict[str, Any]:
    """Retitle, change the hook or hashtags, or delete a rendered clip."""
    return exports.update_clip(user, project_id, clip_id, **payload.model_dump(exclude_none=True))
