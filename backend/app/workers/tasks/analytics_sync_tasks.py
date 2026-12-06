"""Daily channel analytics -> creator baselines."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import ConnectedAccount, CreatorBaseline
from app.integrations.youtube.analytics_client import YouTubeAnalyticsClient
from app.services.oauth_service import OAuthService
from app.workers.celery_app import celery_app
from app.workers.tasks import session_scope

logger = logging.getLogger(__name__)


async def _sync(db, settings, account: ConnectedAccount) -> None:
    token = await OAuthService(db, settings).access_token(account)
    end = utc_now().date()
    start = end - timedelta(days=90)
    days = await YouTubeAnalyticsClient(token).channel_daily(start, end)
    views = sorted(float(d.get("views") or 0) for d in days)
    if not views:
        return
    row = db.scalar(
        select(CreatorBaseline).where(
            CreatorBaseline.user_id == account.user_id, CreatorBaseline.metric == "daily_views"
        )
    )
    if row is None:
        row = CreatorBaseline(
            id=generate_id("bsl"), user_id=account.user_id, metric="daily_views", median=0
        )
        db.add(row)
    n = len(views)
    row.median, row.p25, row.p75 = views[n // 2], views[n // 4], views[(3 * n) // 4]
    row.sample_size = n
    db.commit()


@celery_app.task(name="analytics.sync_all")
def sync_all_task() -> int:
    settings = get_settings()
    done = 0
    with session_scope(settings) as db:
        for account in db.scalars(
            select(ConnectedAccount).where(
                ConnectedAccount.provider == "youtube", ConnectedAccount.is_active.is_(True)
            )
        ).all():
            try:
                asyncio.run(_sync(db, settings, account))
                done += 1
            except Exception:
                logger.exception("analytics sync failed for account %s", account.id)
    return done
