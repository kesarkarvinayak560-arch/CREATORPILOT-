from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import CurrentUser, get_privacy_service
from app.core.errors import BadRequestError
from app.services.privacy_service import PrivacyService

router = APIRouter(prefix="/privacy", tags=["privacy"])
Privacy = Annotated[PrivacyService, Depends(get_privacy_service)]


@router.get("/export")
def export_data(user: CurrentUser, privacy: Privacy) -> dict[str, Any]:
    """Everything stored about the creator, as JSON (secrets excluded)."""
    return privacy.export(user)


@router.post("/erase")
def erase_account(
    user: CurrentUser,
    privacy: Privacy,
    confirm: str = Query(...),
    reason: str | None = Query(default=None),
) -> dict[str, Any]:
    """Permanently delete the account, its data and files. Requires ``confirm=DELETE``."""
    if confirm != "DELETE":
        raise BadRequestError(
            "Pass confirm=DELETE to erase your account.", code="confirmation_required"
        )
    return privacy.erase(user, reason)
