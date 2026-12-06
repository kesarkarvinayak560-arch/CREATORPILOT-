from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencies import CurrentUser, get_video_service
from app.schemas import VideoCreateRequest, VideoUpdateRequest
from app.services.video_service import VideoService

router = APIRouter(prefix="/videos", tags=["videos"])
Videos = Annotated[VideoService, Depends(get_video_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_video(payload: VideoCreateRequest, user: CurrentUser, videos: Videos) -> dict[str, Any]:
    return videos.create(user, **payload.model_dump())


@router.get("")
def list_videos(
    user: CurrentUser,
    videos: Videos,
    status_: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[dict[str, Any]]:
    return videos.list(user, limit=limit, status=status_)


@router.get("/{video_id}")
def get_video(video_id: str, user: CurrentUser, videos: Videos) -> dict[str, Any]:
    return videos.get(user, video_id)


@router.patch("/{video_id}")
def update_video(
    video_id: str, payload: VideoUpdateRequest, user: CurrentUser, videos: Videos
) -> dict[str, Any]:
    return videos.update(user, video_id, **payload.model_dump(exclude_none=True))


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_video(video_id: str, user: CurrentUser, videos: Videos) -> Response:
    videos.delete(user, video_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
