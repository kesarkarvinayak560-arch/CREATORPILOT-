from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.dependencies import DB, CurrentUser, get_youtube_integration, rate_limited
from app.core.security import generate_id
from app.db.models import Channel, CompetitorSnapshot
from app.integrations.youtube import YouTubeIntegration
from app.orchestration.module_registry import load
from app.repositories import Repository
from app.schemas import CompetitorRequest

router = APIRouter(prefix="/competitors", tags=["competitors"])


def _videos(data: Any) -> list[dict[str, Any]]:
    return [
        {
            "title": v.title,
            "views": v.view_count,
            "published_at": v.published_at.isoformat(),
            "duration_seconds": v.duration_seconds,
            "channel_subscribers": data.subscribers,
            "channel_title": data.name,
        }
        for v in data.recent_videos
    ]


@router.post("/analyze", dependencies=[rate_limited("youtube")])
async def analyze_competitors(
    payload: CompetitorRequest,
    user: CurrentUser,
    db: DB,
    youtube: Annotated[YouTubeIntegration, Depends(get_youtube_integration)],
) -> dict[str, Any]:
    """Benchmark against public competitor channels: patterns, posting times, gaps, breakouts."""
    competitors = list(payload.competitors)
    for ref in payload.channel_refs:
        data = await youtube.fetch_channel(youtube.parse_channel_url(ref), "English")
        competitors.append(
            {
                "channel": {
                    "name": data.name,
                    "subscribers": data.subscribers,
                    "channel_id": data.external_channel_id,
                },
                "videos": _videos(data),
            }
        )
        db.add(
            CompetitorSnapshot(
                id=generate_id("cmp"),
                user_id=user.id,
                external_channel_id=data.external_channel_id or ref,
                name=data.name,
                subscribers=data.subscribers,
                video_count=len(data.recent_videos),
                top_videos=_videos(data)[:5],
            )
        )
    mine = db.scalar(
        select(Channel).where(Channel.user_id == user.id).order_by(Channel.created_at.desc())
    )
    creator = {"name": mine.name, "subscribers": mine.subscribers} if mine else {"name": user.name}
    creator_videos = [
        {"title": v.get("title"), "views": v.get("views"), "published_at": v.get("published_at")}
        for v in (mine.recent_videos_json if mine else [])
    ]
    db.commit()
    return load("competitor")(
        creator, creator_videos, competitors, demand_topics=payload.demand_topics
    )


@router.get("/snapshots")
def snapshots(user: CurrentUser, db: DB) -> list[dict[str, Any]]:
    rows = Repository(db, CompetitorSnapshot).list_owned(user.id, limit=50)
    return [
        {
            "id": r.id,
            "channel_id": r.external_channel_id,
            "name": r.name,
            "subscribers": r.subscribers,
            "created_at": r.created_at,
        }
        for r in rows
    ]
