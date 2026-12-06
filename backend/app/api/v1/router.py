"""All ``/api/v1`` routers in one place."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import (
    analysis,
    analytics,
    assistant,
    audience,
    auth,
    channels,
    competitors,
    creators,
    discovery,
    experiments,
    exports,
    growth_plan,
    health,
    jobs,
    niche,
    outcomes,
    packaging,
    predictions,
    privacy,
    publish,
    recommendations,
    repurposing,
    retention,
    uploads,
    videos,
    webhooks,
)

MODULES = (
    health,
    auth,
    creators,
    channels,
    videos,
    uploads,
    jobs,
    analysis,
    packaging,
    retention,
    predictions,
    outcomes,
    recommendations,
    growth_plan,
    privacy,
    audience,
    competitors,
    analytics,
    experiments,
    repurposing,
    exports,
    publish,
    assistant,
    discovery,
    niche,
    webhooks,
)

api_router = APIRouter()
for _module in MODULES:
    api_router.include_router(_module.router)
