"""Creator account (``/me``) and profile, notifications."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, get_account_service, get_creator_service
from app.schemas import (
    AccountSchema,
    NotificationPrefsSchema,
    PreferencesSchema,
    ProfileUpdateRequest,
)
from app.services.account_service import AccountService
from app.services.creator_service import CreatorService

router = APIRouter(tags=["creators"])
Creators = Annotated[CreatorService, Depends(get_creator_service)]


@router.get("/me", response_model=AccountSchema)
def read_account(
    user: CurrentUser, accounts: Annotated[AccountService, Depends(get_account_service)]
) -> AccountSchema:
    """Return the creator's profile, connected channel, preferences, and monthly usage."""
    return AccountSchema.model_validate(accounts.get_account(user))


@router.put("/me/preferences", response_model=PreferencesSchema)
def update_preferences(
    payload: PreferencesSchema,
    user: CurrentUser,
    accounts: Annotated[AccountService, Depends(get_account_service)],
) -> PreferencesSchema:
    """Save niche, language, goal, and daily brief delivery preferences."""
    updated = accounts.update_preferences(
        user,
        niche=payload.niche,
        language=payload.language,
        goal=payload.goal,
        brief_time=payload.brief_time,
        email_brief=payload.email_brief,
    )
    return PreferencesSchema.model_validate(updated)


@router.get("/creators/me")
def read_profile(user: CurrentUser, creators: Creators) -> dict[str, Any]:
    """Creator profile used by every recommendation (niche, language, goal, platforms)."""
    return creators.profile(user)


@router.patch("/creators/me")
def update_profile(
    payload: ProfileUpdateRequest, user: CurrentUser, creators: Creators
) -> dict[str, Any]:
    return creators.update_profile(user, **payload.model_dump(exclude_none=True))


@router.get("/creators/me/notifications", response_model=NotificationPrefsSchema)
def read_notifications(user: CurrentUser, creators: Creators) -> NotificationPrefsSchema:
    return NotificationPrefsSchema.model_validate(
        creators.notifications(user), from_attributes=True
    )


@router.put("/creators/me/notifications", response_model=NotificationPrefsSchema)
def update_notifications(
    payload: NotificationPrefsSchema, user: CurrentUser, creators: Creators
) -> NotificationPrefsSchema:
    pref = creators.update_notifications(user, **payload.model_dump())
    return NotificationPrefsSchema.model_validate(pref, from_attributes=True)
