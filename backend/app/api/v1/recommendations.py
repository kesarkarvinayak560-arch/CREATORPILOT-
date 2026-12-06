from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import DB, CurrentUser, get_media_service
from app.db.models import Recommendation
from app.orchestration import recommendation_orchestrator as orchestrator
from app.repositories import Repository
from app.schemas import RecommendationUpdateRequest
from app.services.media_service import MediaService

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


def _to_dict(r: Recommendation) -> dict[str, Any]:
    return {
        "id": r.id,
        "module": r.module,
        "kind": r.kind,
        "text": r.text,
        "why": r.why,
        "priority": r.priority,
        "at_s": r.at_s,
        "status": r.status,
        "video_id": r.video_id,
    }


@router.get("")
def list_recommendations(
    user: CurrentUser,
    db: DB,
    status: str | None = Query(default="open"),
    module: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    rows = Repository(db, Recommendation).list_owned(
        user.id, limit=100, status=status, module=module
    )
    return sorted((_to_dict(r) for r in rows), key=lambda r: -r["priority"])


@router.patch("/{rec_id}")
def update_recommendation(
    rec_id: str, payload: RecommendationUpdateRequest, user: CurrentUser, db: DB
) -> dict[str, Any]:
    row = Repository(db, Recommendation, label="Recommendation").get_owned(rec_id, user.id)
    row.status = payload.status
    db.commit()
    return _to_dict(row)


@router.post("/from-analysis/{job_id}")
def from_analysis(
    job_id: str,
    user: CurrentUser,
    db: DB,
    media: Annotated[MediaService, Depends(get_media_service)],
) -> list[dict[str, Any]]:
    """Turn a finished review into ranked, explained recommendations and store them."""
    result = media.get_analysis_result(user, job_id)
    rows = orchestrator.persist(db, user.id, orchestrator.from_analysis(result), module=None)
    return [_to_dict(r) for r in rows]
