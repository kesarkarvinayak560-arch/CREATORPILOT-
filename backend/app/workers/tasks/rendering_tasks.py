"""Clip rendering: select moments and render them to MP4 (repurposing jobs).

Runs ``media_service.run_repurposing_job``, which renders every selected
moment with ``clip_renderer.render_clip`` (FFmpeg). Routed to the ``render``
queue, served by ``infrastructure/docker/render.Dockerfile``.
"""

from __future__ import annotations

from app.core.config import get_settings
from app.services.media_service import run_repurposing_job
from app.workers.celery_app import celery_app


@celery_app.task(name="render.clips")
def render_clips_task(job_id: str) -> str:
    run_repurposing_job(job_id, get_settings())
    return job_id
