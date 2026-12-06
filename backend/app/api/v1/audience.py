from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.api.dependencies import DB, AppSettings, CurrentUser
from app.core.security import generate_id
from app.db.models import AudienceInsight
from app.orchestration.module_registry import load
from app.repositories import Repository
from app.schemas import AudienceRequest
from app.services.account_service import AccountService

router = APIRouter(prefix="/audience", tags=["audience"])


@router.post("/analyze")
def analyze_audience(
    payload: AudienceRequest, user: CurrentUser, db: DB, settings: AppSettings
) -> dict[str, Any]:
    """Questions, requests, segments, interests and disengagement from comments and stats."""
    niche = AccountService(db, settings).get_or_create_preferences(user).niche
    result = load("audience")(
        payload.comments,
        stats=payload.stats,
        retention_curve=payload.retention_curve,
        duration_s=payload.duration_s,
        niche=niche,
    )
    db.add(
        AudienceInsight(
            id=generate_id("aud"),
            user_id=user.id,
            video_id=payload.video_id,
            kind="comments",
            payload=result,
            comment_count=result["comment_count"],
        )
    )
    db.commit()
    return result


@router.get("/insights")
def list_insights(user: CurrentUser, db: DB) -> list[dict[str, Any]]:
    rows = Repository(db, AudienceInsight).list_owned(user.id, limit=20)
    return [
        {"id": r.id, "video_id": r.video_id, "created_at": r.created_at, **r.payload} for r in rows
    ]
