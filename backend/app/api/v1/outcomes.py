"""Real outcomes after publishing, compared with what was predicted."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.api.dependencies import CurrentUser, get_tracking_service
from app.schemas import OutcomeRequest
from app.services.tracking_service import TrackingService

router = APIRouter(prefix="/outcomes", tags=["outcomes"])
Tracking = Annotated[TrackingService, Depends(get_tracking_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def record_outcome(
    payload: OutcomeRequest, user: CurrentUser, tracking: Tracking
) -> dict[str, Any]:
    data = payload.model_dump(exclude={"video_id", "observed_at"})
    return tracking.record(user, payload.video_id, observed_at=payload.observed_at, **data)


@router.get("/{video_id}")
def video_outcomes(video_id: str, user: CurrentUser, tracking: Tracking) -> dict[str, Any]:
    return {
        "video_id": video_id,
        "observations": tracking.observations(user, video_id),
        "comparison": tracking.compare(user, video_id),
    }
