from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, status

from app.api.dependencies import CurrentUser, get_experiment_service
from app.schemas import ExperimentCreateRequest, ExperimentEventRequest
from app.services.experiment_service import ExperimentService

router = APIRouter(prefix="/experiments", tags=["experiments"])
Experiments = Annotated[ExperimentService, Depends(get_experiment_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_experiment(
    payload: ExperimentCreateRequest, user: CurrentUser, svc: Experiments
) -> dict[str, Any]:
    return svc.create(user, **payload.model_dump())


@router.get("")
def list_experiments(user: CurrentUser, svc: Experiments) -> list[dict[str, Any]]:
    return svc.list(user)


@router.get("/{exp_id}")
def get_experiment(exp_id: str, user: CurrentUser, svc: Experiments) -> dict[str, Any]:
    return {**svc.get(user, exp_id), "results": svc.results(user, exp_id)}


@router.post("/{exp_id}/events")
def record_events(
    exp_id: str, payload: ExperimentEventRequest, user: CurrentUser, svc: Experiments
) -> dict[str, Any]:
    return svc.record(user, exp_id, payload.variant, payload.impressions, payload.conversions)


@router.post("/{exp_id}/evaluate")
def evaluate(exp_id: str, user: CurrentUser, svc: Experiments) -> dict[str, Any]:
    return svc.evaluate(user, exp_id)
