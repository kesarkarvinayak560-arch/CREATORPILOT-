from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.dependencies import DB, CurrentUser, get_account_service
from app.db.models import Channel, IdeaRecord
from app.integrations.platform import ensure_repo_packages
from app.services.account_service import AccountService

router = APIRouter(prefix="/growth-plan", tags=["growth plan"])


@router.get("")
def read_growth_plan(
    user: CurrentUser,
    db: DB,
    accounts: Annotated[AccountService, Depends(get_account_service)],
) -> dict[str, Any]:
    """Four-week plan: cadence target, focus areas and topics from the latest ideas."""
    ensure_repo_packages()
    from planning.growth_plan import growth_plan

    channel = db.scalar(
        select(Channel).where(Channel.user_id == user.id).order_by(Channel.created_at.desc())
    )
    # Only ideas for the niche the creator works in now; ideas from a niche they
    # switched away from would otherwise leak into the plan.
    niche = accounts.get_or_create_preferences(user).niche
    ideas = db.scalars(
        select(IdeaRecord)
        .where(IdeaRecord.user_id == user.id, IdeaRecord.niche == niche)
        .order_by(IdeaRecord.created_at.desc())
        .limit(12)
    ).all()
    stats = {"uploads_30d": channel.uploads_30d if channel else 0}
    return growth_plan(stats, ideas=[{"title": i.title} for i in ideas])


@router.get("/posting-time")
def posting_time(
    user: CurrentUser, db: DB, region: str = "US", utc_offset_minutes: int = 0
) -> dict[str, Any]:
    """Best day and hour to publish, from the channel's own recent uploads (or niche defaults)."""
    ensure_repo_packages()
    from planning.posting_time import best_posting_time

    channel = db.scalar(
        select(Channel).where(Channel.user_id == user.id).order_by(Channel.created_at.desc())
    )
    videos = channel.recent_videos_json if channel else []
    return best_posting_time(videos, region=region, utc_offset_minutes=utc_offset_minutes)


@router.post("/checklist")
def checklist(payload: dict[str, Any], user: CurrentUser) -> list[dict[str, Any]]:
    """Pre-publish checklist from an analysis and packaging result."""
    ensure_repo_packages()
    from planning.checklist import build_checklist

    return build_checklist(
        analysis=payload.get("analysis"),
        packaging=payload.get("packaging"),
        has_captions=bool(payload.get("has_captions")),
        has_chapters=bool(payload.get("has_chapters")),
        has_end_screen=bool(payload.get("has_end_screen")),
    )
