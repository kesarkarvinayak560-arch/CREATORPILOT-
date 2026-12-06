"""Validated, size-capped uploads streamed into object storage."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Literal

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import BadRequestError, PayloadTooLargeError
from app.core.security import generate_id
from app.db.models import User, Video, VideoAsset
from app.services.storage_service import StorageService

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
CHUNK = 1024 * 1024


class UploadService:
    def __init__(self, db: Session, settings: Settings, storage: StorageService) -> None:
        self._db = db
        self._settings = settings
        self._storage = storage

    async def save(
        self,
        user: User,
        file: UploadFile,
        *,
        kind: Literal["video", "thumbnail"],
        video_id: str | None = None,
        title: str | None = None,
    ) -> dict[str, Any]:
        ext = Path(file.filename or "").suffix.lower()
        allowed = VIDEO_EXT if kind == "video" else IMAGE_EXT
        if ext not in allowed:
            raise BadRequestError(
                f"Unsupported file type {ext or '(none)'}; use one of {sorted(allowed)}.",
                code="unsupported_file_type",
            )
        limit_mb = (
            self._settings.max_upload_mb if kind == "video" else self._settings.max_thumbnail_mb
        )
        limit = limit_mb * 1024 * 1024
        if video_id is not None:
            video = self._db.get(Video, video_id)
            if video is None or video.user_id != user.id:
                raise BadRequestError("That video does not exist.", code="video_not_found")
        asset_id = generate_id("ast")
        bucket = "uploads" if kind == "video" else "thumbnails"
        key = self._storage.key(bucket, user.id, f"{asset_id}{ext}")
        digest = hashlib.sha256()
        size = 0
        chunks: list[bytes] = []
        target = self._storage.local_path(key)
        handle = None
        if target is not None:
            target.parent.mkdir(parents=True, exist_ok=True)
            handle = target.open("wb")
        try:
            while chunk := await file.read(CHUNK):
                size += len(chunk)
                if size > limit:
                    raise PayloadTooLargeError(f"Files are limited to {limit_mb} MB.")
                digest.update(chunk)
                if handle is not None:
                    handle.write(chunk)
                else:
                    chunks.append(chunk)
        except Exception:
            if handle is not None:
                handle.close()
                target.unlink(missing_ok=True)  # type: ignore[union-attr]
            raise
        if handle is not None:
            handle.close()
        else:
            self._storage.put_bytes(key, b"".join(chunks), file.content_type)
        if size == 0:
            self._storage.delete(key)
            raise BadRequestError("The uploaded file is empty.", code="empty_upload")
        if video_id is None:
            video_id = generate_id("vid")
            name = title or Path(file.filename or "upload").stem
            self._db.add(Video(id=video_id, user_id=user.id, title=name[:300], status="uploaded"))
        asset = VideoAsset(
            id=asset_id,
            video_id=video_id,
            kind="source" if kind == "video" else "thumbnail",
            storage_key=key,
            content_type=file.content_type,
            size_bytes=size,
            checksum_sha256=digest.hexdigest(),
        )
        self._db.add(asset)
        self._db.commit()
        return {
            "id": asset_id,
            "video_id": video_id,
            "kind": asset.kind,
            "storage_key": key,
            "size_bytes": size,
            "checksum_sha256": asset.checksum_sha256,
        }
