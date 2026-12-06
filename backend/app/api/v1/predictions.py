from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query

from app.api.dependencies import DB, CurrentUser
from app.db.models import ModelPrediction
from app.repositories import Repository

router = APIRouter(prefix="/predictions", tags=["predictions"])


def _to_dict(p: ModelPrediction) -> dict[str, Any]:
    return {
        "id": p.id,
        "model_id": p.model_id,
        "video_id": p.video_id,
        "value": p.value,
        "lower": p.lower,
        "upper": p.upper,
        "explanation": p.explanation,
        "label": "predicted",
        "created_at": p.created_at,
    }


@router.get("")
def list_predictions(
    user: CurrentUser,
    db: DB,
    video_id: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[dict[str, Any]]:
    rows = Repository(db, ModelPrediction).list_owned(user.id, limit=limit, video_id=video_id)
    return [_to_dict(p) for p in rows]


@router.get("/{prediction_id}")
def get_prediction(prediction_id: str, user: CurrentUser, db: DB) -> dict[str, Any]:
    return _to_dict(
        Repository(db, ModelPrediction, label="Prediction").get_owned(prediction_id, user.id)
    )
