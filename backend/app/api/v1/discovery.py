"""Daily brief, scored ideas, content kits and the content calendar."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import CurrentUser, get_brief_service, rate_limited
from app.orchestration.module_registry import load
from app.schemas import ContentKitSchema, IdeaSchema, TodayBriefSchema
from app.services.brief_service import BriefService

router = APIRouter(tags=["discovery"])
Briefs = Annotated[BriefService, Depends(get_brief_service)]


@router.get("/today", response_model=TodayBriefSchema)
async def read_today_brief(
    user: CurrentUser, briefs: Briefs, channel_id: str | None = Query(default=None)
) -> TodayBriefSchema:
    """Return the creator's daily niche brief, channel snapshot, ranked ideas, and news."""
    data = await briefs.get_today_brief(user, channel_id=channel_id)
    return TodayBriefSchema.model_validate(data)


@router.get("/ideas/{idea_id}", response_model=IdeaSchema)
def read_idea(idea_id: str, user: CurrentUser, briefs: Briefs) -> IdeaSchema:
    """Return a single scored video idea with its supporting evidence."""
    return IdeaSchema.model_validate(briefs.get_idea(user, idea_id))


@router.post(
    "/ideas/{idea_id}/kit",
    response_model=ContentKitSchema,
    dependencies=[rate_limited("generation")],
)
def create_content_kit(idea_id: str, user: CurrentUser, briefs: Briefs) -> ContentKitSchema:
    """Build or retrieve the ready-to-publish content kit for an idea."""
    return ContentKitSchema.model_validate(briefs.get_or_create_content_kit(user, idea_id))


@router.get("/discovery/calendar")
async def content_calendar(
    user: CurrentUser,
    briefs: Briefs,
    weeks: int = Query(default=2, ge=1, le=6),
    per_week: int = Query(default=2, ge=1, le=7),
) -> dict[str, Any]:
    """Suggested calendar: today's ideas spread over the next weeks, with Shorts follow-ups."""
    load("radar")  # ensures the intelligence packages are importable
    from intelligence.module_08_creator_assistant.content_calendar import build_calendar

    brief = await briefs.get_today_brief(user)
    plan = build_calendar(brief["ideas"], start=date.today(), weeks=weeks, per_week=per_week)
    return {"weeks": weeks, "items": plan}
