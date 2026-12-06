"""Video and script review jobs. Clip rendering lives in ``rendering_tasks``."""

from __future__ import annotations

from app.core.config import get_settings
from app.services.media_service import run_analysis_job
from app.workers.celery_app import celery_app


@celery_app.task(name="video.analyse")
def analyse_video_task(job_id: str) -> str:
    run_analysis_job(job_id, get_settings())
    return job_id
