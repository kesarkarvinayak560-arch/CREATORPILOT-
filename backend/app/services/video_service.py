"""Creator videos: drafts, uploads and published videos with their assets."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import generate_id
from app.db.models import User, Video, VideoAsset
from app.repositories import Repository
from app.services.storage_service import StorageService


def video_to_dict(video: Video, assets: list[VideoAsset] | None = None) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": video.id,
        "title": video.title,
        "description": video.description,
        "niche": video.niche,
        "language": video.language,
        "duration_seconds": video.duration_seconds,
        "external_video_id": video.external_video_id,
        "published_at": video.published_at,
        "status": video.status,
        "created_at": video.created_at,
    }
    if assets is not None:
        data["assets"] = [
            {
                "id": a.id,
                "kind": a.kind,
                "storage_key": a.storage_key,
                "content_type": a.content_type,
                "size_bytes": a.size_bytes,
            }
            for a in assets
        ]
    return data


class VideoService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self._repo = Repository(db, Video)

    def create(self, user: User, **fields: Any) -> dict[str, Any]:
        video = Video(id=generate_id("vid"), user_id=user.id, status="draft", **fields)
        return video_to_dict(self._repo.add(video), [])

    def list(
        self, user: User, *, limit: int = 50, status: str | None = None
    ) -> list[dict[str, Any]]:
        return [
            video_to_dict(v) for v in self._repo.list_owned(user.id, limit=limit, status=status)
        ]

    def _assets(self, video_id: str) -> list[VideoAsset]:
        return list(self._db.scalars(select(VideoAsset).where(VideoAsset.video_id == video_id)))

    def get(self, user: User, video_id: str) -> dict[str, Any]:
        video = self._repo.get_owned(video_id, user.id)
        return video_to_dict(video, self._assets(video.id))

    def update(self, user: User, video_id: str, **fields: Any) -> dict[str, Any]:
        video = self._repo.get_owned(video_id, user.id)
        for key, value in fields.items():
            if value is not None:
                setattr(video, key, value)
        self._db.commit()
        return video_to_dict(video, self._assets(video.id))

    def delete(self, user: User, video_id: str) -> None:
        video = self._repo.get_owned(video_id, user.id)
        storage = StorageService(self._settings)
        for asset in self._assets(video.id):
            storage.delete(asset.storage_key)
        self._repo.delete_owned(video_id, user.id)

    def source_path(self, user: User, video_id: str) -> str | None:
        """Local path of the uploaded source file, for analysis jobs."""
        self._repo.get_owned(video_id, user.id)
        asset = self._db.scalar(
            select(VideoAsset).where(VideoAsset.video_id == video_id, VideoAsset.kind == "source")
        )
        if asset is None:
            return None
        path = StorageService(self._settings).local_path(asset.storage_key)
        return str(path) if path else None
