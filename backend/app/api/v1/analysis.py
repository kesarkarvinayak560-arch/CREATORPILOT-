"""Video review (virality potential, timestamped review, drop-off map) and script check."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile, status

from app.api.dependencies import (
    AppSettings,
    CurrentUser,
    get_account_service,
    get_media_service,
    rate_limited,
)
from app.orchestration.analysis_pipeline import analyse_script
from app.schemas import AnalysisResultSchema, JobStartedSchema, ScriptCheckRequest
from app.services.account_service import AccountService
from app.services.media_service import MediaService, run_analysis_job

router = APIRouter(tags=["analysis"])
Media = Annotated[MediaService, Depends(get_media_service)]


@router.post(
    "/analysis",
    response_model=JobStartedSchema,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[rate_limited("analysis")],
)
async def start_analysis(
    background_tasks: BackgroundTasks,
    user: CurrentUser,
    media: Media,
    settings: AppSettings,
    file: Annotated[UploadFile | None, File()] = None,
    script: Annotated[str | None, Form()] = None,
    title: Annotated[str | None, Form()] = None,
    niche: Annotated[str | None, Form()] = None,
) -> JobStartedSchema:
    """Queue a video or script review job and return its tracking ID."""
    job_id = await media.start_analysis(user, file=file, script=script, title=title, niche=niche)
    background_tasks.add_task(run_analysis_job, job_id, settings)
    return JobStartedSchema(id=job_id)


@router.get("/analysis/{job_id}", response_model=AnalysisResultSchema)
def get_analysis(job_id: str, user: CurrentUser, media: Media) -> AnalysisResultSchema:
    """Poll the status and scored feedback of a video/script review job."""
    return AnalysisResultSchema.model_validate(media.get_analysis_result(user, job_id))


@router.post("/analysis/script-check", dependencies=[rate_limited("analysis")])
def script_check(
    payload: ScriptCheckRequest,
    user: CurrentUser,
    accounts: Annotated[AccountService, Depends(get_account_service)],
) -> dict[str, Any]:
    """Instant pre-production check of a script: hook, pacing, story, predicted drop-off."""
    niche = payload.niche or accounts.get_or_create_preferences(user).niche
    return analyse_script(payload.script, title=payload.title, niche=niche)
