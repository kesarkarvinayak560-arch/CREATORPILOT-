from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.dependencies import AppSettings, CurrentUser, get_cache_store, get_tracking_service
from app.integrations.cache import CacheAndQuotaStore
from app.integrations.youtube.quota_manager import QuotaManager
from app.services.tracking_service import TrackingService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
def overview(
    user: CurrentUser, tracking: Annotated[TrackingService, Depends(get_tracking_service)]
) -> dict[str, Any]:
    """Creator baselines (median and quartiles) used to judge each new video."""
    return {"baselines": tracking.baselines(user)}


@router.get("/quota")
def youtube_quota(
    user: CurrentUser,
    settings: AppSettings,
    cache: Annotated[CacheAndQuotaStore, Depends(get_cache_store)],
) -> dict[str, Any]:
    status = QuotaManager(cache, settings.youtube_daily_quota_limit).status()
    return {
        "used": status.used,
        "limit": status.limit,
        "remaining": status.remaining,
        "fraction_used": round(status.fraction_used, 4),
    }
