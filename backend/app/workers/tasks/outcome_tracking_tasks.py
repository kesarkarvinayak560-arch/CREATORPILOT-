"""Pull real performance of published videos and score predictions against it."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from sqlalchemy import select

from app.core.config import get_settings
from app.db.base import utc_now
from app.db.models import ConnectedAccount, User, Video
from app.integrations.youtube.analytics_client import YouTubeAnalyticsClient
from app.services.oauth_service import OAuthService
from app.services.tracking_service import TrackingService
from app.workers.celery_app import celery_app
from app.workers.tasks import session_scope

logger = logging.getLogger(__name__)
WINDOW_DAYS = 28


async def _track_account(db, settings, account: ConnectedAccount) -> int:
    token = await OAuthService(db, settings).access_token(account)
    client = YouTubeAnalyticsClient(token)
    user = db.get(User, account.user_id)
    since = utc_now() - timedelta(days=WINDOW_DAYS)
    videos = db.scalars(
        select(Video).where(
            Video.user_id == account.user_id,
            Video.external_video_id.is_not(None),
            Video.published_at.is_not(None),
            Video.published_at >= since,
        )
    ).all()
    tracker = TrackingService(db, settings)
    today = utc_now().date()
    for v in videos:
        metrics = await client.video_metrics(v.external_video_id, v.published_at.date(), today)
        curve = await client.retention_curve(v.external_video_id, v.published_at.date(), today)
        hours = int((utc_now() - v.published_at).total_seconds() // 3600)
        tracker.record(
            user,
            v.id,
            source="youtube_analytics",
            hours_since_publish=hours,
            retention_curve=curve,
            **{
                k: metrics.get(k)
                for k in (
                    "views",
                    "avg_view_percentage",
                    "avg_view_duration_s",
                    "likes",
                    "comments",
                )
            },
        )
    return len(videos)


@celery_app.task(name="outcomes.track_recent")
def track_recent_task() -> int:
    settings = get_settings()
    tracked = 0
    with session_scope(settings) as db:
        accounts = db.scalars(
            select(ConnectedAccount).where(
                ConnectedAccount.provider == "youtube", ConnectedAccount.is_active.is_(True)
            )
        ).all()
        for account in accounts:
            try:
                tracked += asyncio.run(_track_account(db, settings, account))
            except Exception:  # one creator's expired token must not stop the rest
                logger.exception("outcome tracking failed for account %s", account.id)
    return tracked
