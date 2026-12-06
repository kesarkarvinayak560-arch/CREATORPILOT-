"""Niche sources, RPM range and the daily / weekly / monthly digests."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencies import CurrentUser, get_brief_service, get_creator_service
from app.orchestration.module_registry import load
from app.schemas import NicheSourceRequest
from app.services.brief_service import BriefService
from app.services.creator_service import CreatorService

router = APIRouter(prefix="/niche", tags=["niche"])
Creators = Annotated[CreatorService, Depends(get_creator_service)]


@router.get("/sources")
def list_sources(user: CurrentUser, creators: Creators) -> list[dict[str, Any]]:
    return creators.sources(user)


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def add_source(
    payload: NicheSourceRequest, user: CurrentUser, creators: Creators
) -> dict[str, Any]:
    return creators.add_source(user, **payload.model_dump())


@router.delete("/sources/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_source(source_id: str, user: CurrentUser, creators: Creators) -> Response:
    creators.remove_source(user, source_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/rpm")
def rpm_range(
    user: CurrentUser,
    creators: Creators,
    region: str | None = Query(default=None, max_length=8),
    shorts: bool = Query(default=False),
) -> dict[str, Any]:
    """RPM estimate as a range, in the audience's currency. Sharper once Analytics is connected.

    Without ``region`` the creator's likely audience is used, so this matches the Today brief.
    """
    load("radar")
    from intelligence.module_07_creator_radar.rpm_estimator import (
        creator_rpm,
        estimate_rpm,
        localize,
    )

    profile = creators.profile(user)
    if region is None:
        return creator_rpm(profile["niche"], profile["language"], shorts=shorts).to_dict()
    return localize(estimate_rpm(profile["niche"], region=region, shorts=shorts), region).to_dict()


@router.get("/digest/{kind}")
async def digest(
    kind: Literal["daily", "weekly", "monthly"],
    user: CurrentUser,
    creators: Creators,
    briefs: Annotated[BriefService, Depends(get_brief_service)],
) -> dict[str, Any]:
    load("assistant")
    from intelligence.module_07_creator_radar.digest_scheduler import SECTIONS
    from intelligence.module_07_creator_radar.rpm_estimator import creator_rpm
    from intelligence.module_08_creator_assistant import summaries

    brief = await briefs.get_today_brief(user)
    if kind == "daily":
        body = summaries.daily_summary(brief["ideas"], brief.get("news", []), [])
    elif kind == "weekly":
        recent = (brief.get("channel") or {}).get("recent_videos", [])
        body = summaries.weekly_summary(recent, [])
    else:
        profile = creators.profile(user)
        rpm = creator_rpm(profile["niche"], profile["language"]).to_dict()
        body = summaries.monthly_summary([rpm], [], {})
    return {"kind": kind, "sections": SECTIONS[kind], **body}
