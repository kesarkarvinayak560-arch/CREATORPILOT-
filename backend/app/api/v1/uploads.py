from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.api.dependencies import CurrentUser, get_upload_service, rate_limited
from app.services.upload_service import UploadService

router = APIRouter(prefix="/uploads", tags=["uploads"], dependencies=[rate_limited("upload")])
Uploads = Annotated[UploadService, Depends(get_upload_service)]


@router.post("/video", status_code=status.HTTP_201_CREATED)
async def upload_video(
    user: CurrentUser,
    uploads: Uploads,
    file: Annotated[UploadFile, File()],
    title: Annotated[str | None, Form()] = None,
    video_id: Annotated[str | None, Form()] = None,
) -> dict[str, Any]:
    """Store a source video (size-capped, checksummed) and attach it to a video."""
    return await uploads.save(user, file, kind="video", video_id=video_id, title=title)


@router.post("/thumbnail", status_code=status.HTTP_201_CREATED)
async def upload_thumbnail(
    user: CurrentUser,
    uploads: Uploads,
    file: Annotated[UploadFile, File()],
    video_id: Annotated[str | None, Form()] = None,
) -> dict[str, Any]:
    return await uploads.save(user, file, kind="thumbnail", video_id=video_id)
