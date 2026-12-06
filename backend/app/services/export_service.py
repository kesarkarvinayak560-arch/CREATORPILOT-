"""Clip review projects and exports of rendered clips.

The MP4s themselves are rendered by the repurposing job
(``media_service.run_repurposing_job`` -> ``clip_renderer.render_clip``), one
file per selected moment under ``settings.rendered_clips_dir/<job_id>/``. The
source upload is deleted after rendering, so nothing here re-renders video:
a project edits clip packaging (title, hook, hashtags, keep/delete) and an
export records which rendered clips the creator took, with their download URLs.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import BadRequestError, NotFoundError
from app.core.security import generate_id
from app.db.models import ClipProject, ExportJob, ProcessingJob, User
from app.repositories import Repository

EDITABLE = ("title", "hook", "hashtags", "deleted")


def clip_urls(job_id: str, clip_id: str) -> dict[str, str]:
    base = f"/api/v1/repurposing/{job_id}/clips/{clip_id}"
    return {"preview_url": f"{base}/preview", "download_url": f"{base}/download"}


def project_to_dict(p: ClipProject) -> dict[str, Any]:
    return {
        "id": p.id,
        "job_id": p.job_id,
        "video_id": p.video_id,
        "aspect_ratio": p.aspect_ratio,
        "status": p.status,
        "clips": [c for c in p.clips if not c.get("deleted")],
    }


def export_to_dict(e: ExportJob, job_id: str | None) -> dict[str, Any]:
    clip_ids = [c for c in (e.output_key or "").split(",") if c]
    return {
        "id": e.id,
        "project_id": e.clip_project_id,
        "status": e.status,
        "format": e.format,
        "clips": [{"id": c, **clip_urls(job_id, c)} for c in clip_ids] if job_id else [],
        "error": e.error,
        "created_at": e.created_at,
    }


class ExportService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self._projects = Repository(db, ClipProject, label="Clip project")
        self._exports = Repository(db, ExportJob, label="Export")

    def project_from_job(self, user: User, job_id: str) -> dict[str, Any]:
        job = self._db.scalar(
            select(ProcessingJob).where(
                ProcessingJob.id == job_id,
                ProcessingJob.user_id == user.id,
                ProcessingJob.kind == "repurposing",
            )
        )
        if job is None:
            raise NotFoundError(
                "We couldn't find that clip job.",
                title="Clip job not found",
                code="repurposing_not_found",
            )
        if job.status != "done" or not isinstance(job.result_json, dict):
            raise BadRequestError("Clips are not ready yet.", code="clips_not_ready")
        existing = self._db.scalar(select(ClipProject).where(ClipProject.job_id == job_id))
        if existing is not None:
            return project_to_dict(existing)
        ready = [
            {**c, **clip_urls(job_id, c["id"])}
            for c in job.result_json.get("clips", [])
            if c.get("rendering_status") == "ready"
        ]
        project = ClipProject(
            id=generate_id("cpr"), user_id=user.id, job_id=job_id, clips=ready, status="review"
        )
        return project_to_dict(self._projects.add(project))

    def get_project(self, user: User, project_id: str) -> dict[str, Any]:
        return project_to_dict(self._projects.get_owned(project_id, user.id))

    def update_clip(
        self, user: User, project_id: str, clip_id: str, **patch: Any
    ) -> dict[str, Any]:
        project = self._projects.get_owned(project_id, user.id)
        clips = [dict(c) for c in project.clips]
        clip = next((c for c in clips if c.get("id") == clip_id), None)
        if clip is None:
            raise NotFoundError(
                "That clip is not in this project.", title="Clip not found", code="clip_not_found"
            )
        clip.update({k: v for k, v in patch.items() if k in EDITABLE and v is not None})
        project.clips = clips
        self._db.commit()
        return project_to_dict(project)

    def request(self, user: User, project_id: str, clip_ids: list[str]) -> dict[str, Any]:
        project = self._projects.get_owned(project_id, user.id)
        live = [c["id"] for c in project.clips if not c.get("deleted")]
        chosen = clip_ids or live
        unknown = set(chosen) - set(live)
        if unknown:
            raise BadRequestError(f"Unknown clips: {sorted(unknown)}", code="clip_not_found")
        export = ExportJob(
            id=generate_id("exp"),
            user_id=user.id,
            clip_project_id=project.id,
            kind="clip",
            status="done",
            output_key=",".join(chosen),
        )
        return export_to_dict(self._exports.add(export), project.job_id)

    def get(self, user: User, export_id: str) -> dict[str, Any]:
        export = self._exports.get_owned(export_id, user.id)
        project = self._db.get(ClipProject, export.clip_project_id)
        return export_to_dict(export, project.job_id if project else None)

    def list(self, user: User) -> list[dict[str, Any]]:
        rows = self._exports.list_owned(user.id, limit=50)
        jobs = {
            p.id: p.job_id
            for p in self._db.scalars(select(ClipProject).where(ClipProject.user_id == user.id))
        }
        return [export_to_dict(e, jobs.get(e.clip_project_id)) for e in rows]
