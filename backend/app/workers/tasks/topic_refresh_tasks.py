"""Refresh every creator's daily brief before their brief time; purge expired data."""

from __future__ import annotations

import asyncio
import logging

from sqlalchemy import delete, select

from app.core.config import get_settings
from app.db.base import utc_now
from app.db.models import DataSourceRecord, User
from app.integrations.cache import CacheAndQuotaStore
from app.integrations.news import NewsIntegration
from app.integrations.trends import TrendsIntegration
from app.integrations.youtube import YouTubeIntegration
from app.services.account_service import AccountService
from app.services.brief_service import BriefService
from app.services.channel_service import ChannelService
from app.workers.celery_app import celery_app
from app.workers.tasks import session_scope

logger = logging.getLogger(__name__)


@celery_app.task(name="topics.refresh_all")
def refresh_all_task() -> int:
    settings = get_settings()
    cache = CacheAndQuotaStore(settings)
    refreshed = 0
    try:
        with session_scope(settings) as db:
            youtube = YouTubeIntegration(settings, cache)
            accounts = AccountService(db, settings)
            channels = ChannelService(db, settings, youtube, accounts)
            briefs = BriefService(
                db,
                settings,
                accounts,
                channels,
                youtube,
                TrendsIntegration(settings, cache),
                NewsIntegration(settings, cache),
            )
            for user in db.scalars(select(User)).all():
                try:
                    asyncio.run(briefs.get_today_brief(user))
                    refreshed += 1
                except Exception:
                    logger.exception("brief refresh failed for %s", user.id)
    finally:
        cache.close()
    return refreshed


@celery_app.task(name="topics.purge_expired")
def purge_expired_task() -> int:
    """External data is kept only as long as its source terms allow (``expires_at``)."""
    with session_scope() as db:
        result = db.execute(
            delete(DataSourceRecord).where(
                DataSourceRecord.expires_at.is_not(None), DataSourceRecord.expires_at < utc_now()
            )
        )
        return int(result.rowcount or 0)
