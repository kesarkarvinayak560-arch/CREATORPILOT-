from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.dependencies import AppSettings, get_cache_store
from app.db.session import check_database_health, get_runtime
from app.integrations.cache import CacheAndQuotaStore
from app.orchestration.module_registry import status as module_status
from app.schemas import HealthSchema

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthSchema)
def health_check(
    settings: AppSettings,
    cache: Annotated[CacheAndQuotaStore, Depends(get_cache_store)],
) -> HealthSchema:
    """Report service, database, and cache readiness."""
    db_ok = check_database_health(get_runtime(settings))
    cache_ok = cache.ping()
    return HealthSchema(
        status="ok" if db_ok else "degraded",
        database="ok" if db_ok else "degraded",
        cache="ok" if cache_ok else "memory_fallback",
        version="0.1.0",
    )


@router.get("/health/modules")
def modules_health() -> list[dict[str, Any]]:
    """Which of the eight intelligence modules can be loaded in this deployment."""
    return module_status()
