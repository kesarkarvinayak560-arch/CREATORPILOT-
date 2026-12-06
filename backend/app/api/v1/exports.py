"""Exports: the rendered clips a creator took from a review project.

Rendering happens in the repurposing job; files are served by
``GET /repurposing/{job_id}/clips/{clip_id}/download``.
"""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.api.dependencies import CurrentUser, get_export_service
from app.schemas import ExportRequest
from app.services.export_service import ExportService

router = APIRouter(prefix="/exports", tags=["exports"])
Exports = Annotated[ExportService, Depends(get_export_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def request_export(payload: ExportRequest, user: CurrentUser, exports: Exports) -> dict[str, Any]:
    """Record the chosen clips (all kept clips when none are given) with download links."""
    return exports.request(user, payload.project_id, payload.clip_ids)


@router.get("")
def list_exports(user: CurrentUser, exports: Exports) -> list[dict[str, Any]]:
    return exports.list(user)


@router.get("/{export_id}")
def get_export(export_id: str, user: CurrentUser, exports: Exports) -> dict[str, Any]:
    return exports.get(user, export_id)
