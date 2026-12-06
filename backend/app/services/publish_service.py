"""Publish videos and clips to YouTube (incl. Shorts) and Instagram Reels."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import AppError, BadRequestError
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import ConnectedAccount, PublishJob, User
from app.integrations.instagram_facebook import InstagramGraphClient
from app.integrations.youtube.publish import YouTubePublisher, build_metadata
from app.repositories import Repository
from app.services.account_service import AccountService
from app.services.media_service import MediaService
from app.services.oauth_service import OAuthService
from app.services.storage_service import StorageService

logger = logging.getLogger(__name__)
#: asset_key prefix for clips rendered by the repurposing job (under rendered_clips_dir).
RENDERED_PREFIX = "clips/"
PROVIDER_FOR = {"youtube": "youtube", "youtube_shorts": "youtube", "instagram": "instagram"}


def publish_to_dict(j: PublishJob) -> dict[str, Any]:
    return {
        "id": j.id,
        "platform": j.platform,
        "status": j.status,
        "asset_key": j.asset_key,
        "scheduled_for": j.scheduled_for,
        "external_post_id": j.external_post_id,
        "error": j.error,
        "created_at": j.created_at,
    }


class PublishService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self._repo = Repository(db, PublishJob, label="Publish job")
        self._oauth = OAuthService(db, settings)
        self._storage = StorageService(settings)

    def create(
        self,
        user: User,
        *,
        platform: str,
        account_id: str,
        asset_key: str | None = None,
        job_id: str | None = None,
        clip_id: str | None = None,
        title: str,
        description: str,
        tags: list[str],
        privacy: str,
        scheduled_for: datetime | None,
    ) -> dict[str, Any]:
        account = self._oauth.get_account(user, account_id)
        if account.provider != PROVIDER_FOR[platform]:
            raise BadRequestError(
                f"That account cannot publish to {platform}.", code="account_mismatch"
            )
        if job_id and clip_id:
            # A clip rendered by the repurposing job (ownership checked there).
            MediaService(
                self._db, self._settings, AccountService(self._db, self._settings)
            ).get_repurposing_clip_path(user, job_id, clip_id)
            asset_key = f"{RENDERED_PREFIX}{job_id}/{clip_id}.mp4"
        elif not asset_key or not (
            self._storage.owns(asset_key, user.id) and self._storage.exists(asset_key)
        ):
            raise BadRequestError(
                "That file was not found in your storage.", code="asset_not_found"
            )
        if platform.startswith("youtube"):
            metadata = build_metadata(
                title=title,
                description=description,
                tags=tags,
                privacy=privacy,
                is_short=platform == "youtube_shorts",
                publish_at=scheduled_for.isoformat() if scheduled_for else None,
            )
        else:
            metadata = {"caption": f"{title}\n\n{description}".strip()}
        job = PublishJob(
            id=generate_id("pub"),
            user_id=user.id,
            connected_account_id=account.id,
            platform=platform,
            asset_key=asset_key,
            metadata_json=metadata,
            scheduled_for=scheduled_for,
            status="queued",
        )
        return publish_to_dict(self._repo.add(job))

    def _local_file(self, asset_key: str) -> Path | None:
        if asset_key.startswith(RENDERED_PREFIX):
            base = self._settings.rendered_clips_dir.resolve()
            path = (base / asset_key[len(RENDERED_PREFIX) :]).resolve()
            return path if path.is_relative_to(base) and path.is_file() else None
        return self._storage.local_path(asset_key)

    def list(self, user: User) -> list[dict[str, Any]]:
        return [publish_to_dict(j) for j in self._repo.list_owned(user.id)]

    def get(self, user: User, job_id: str) -> dict[str, Any]:
        return publish_to_dict(self._repo.get_owned(job_id, user.id))

    async def run(self, job_id: str) -> None:
        job = self._db.get(PublishJob, job_id)
        if job is None or job.status not in ("queued", "failed"):
            return
        account = self._db.get(ConnectedAccount, job.connected_account_id)
        job.status = "processing"
        self._db.commit()
        try:
            if account is None:
                raise BadRequestError("The connected account was removed.")
            token = await self._oauth.access_token(account)
            if job.platform.startswith("youtube"):
                path = self._local_file(job.asset_key or "")
                if path is None:
                    raise BadRequestError("Publishing to YouTube needs the file in local storage.")
                job.external_post_id = await YouTubePublisher(token).upload(path, job.metadata_json)
            else:
                base = self._settings.public_media_base_url.rstrip("/")
                if not base:
                    raise BadRequestError(
                        "Set PUBLIC_MEDIA_BASE_URL so Instagram can fetch the video."
                    )
                client = InstagramGraphClient(token, account.external_account_id or "")
                container = await client.create_reel(
                    f"{base}/{job.asset_key}", job.metadata_json["caption"]
                )
                for _ in range(30):
                    if await client.container_status(container) == "FINISHED":
                        break
                    await asyncio.sleep(5)
                job.external_post_id = await client.publish(container)
            job.status, job.error = "published", None
        except AppError as exc:
            job.status, job.error = "failed", exc.detail[:500]
        except Exception as exc:  # network and provider errors end the job, not the worker
            logger.exception("publish %s failed", job_id)
            job.status, job.error = "failed", str(exc)[:500]
        job.updated_at = utc_now()
        self._db.commit()
