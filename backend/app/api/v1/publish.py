"""Connect YouTube / Instagram and publish (now or scheduled)."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response, status
from fastapi.responses import RedirectResponse

from app.api.dependencies import AppSettings, CurrentUser, get_oauth_service, get_publish_service
from app.core.errors import AppError
from app.schemas import PublishRequest
from app.services.oauth_service import OAuthService
from app.services.publish_service import PublishService
from app.workers.tasks.publish_tasks import publish_task

router = APIRouter(prefix="/publish", tags=["publish"])
OAuth = Annotated[OAuthService, Depends(get_oauth_service)]
Publisher = Annotated[PublishService, Depends(get_publish_service)]


@router.get("/accounts")
def list_accounts(user: CurrentUser, oauth: OAuth) -> list[dict[str, Any]]:
    return oauth.accounts(user)


@router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def disconnect(account_id: str, user: CurrentUser, oauth: OAuth) -> Response:
    oauth.disconnect(user, account_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/oauth/{provider}/start")
def oauth_start(provider: str, user: CurrentUser, oauth: OAuth) -> dict[str, str]:
    """URL of the provider consent screen. The frontend redirects the browser there."""
    return {"url": oauth.start(user, provider)}


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    oauth: OAuth,
    settings: AppSettings,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
) -> RedirectResponse:
    target = f"{settings.frontend_url.rstrip('/')}/settings?connected={provider}"
    try:
        await oauth.complete(provider, code, state)
    except AppError as exc:
        target = f"{settings.frontend_url.rstrip('/')}/settings?connect_error={exc.code}"
    return RedirectResponse(url=target, status_code=status.HTTP_302_FOUND)


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def publish(
    payload: PublishRequest,
    background_tasks: BackgroundTasks,
    user: CurrentUser,
    publisher: Publisher,
) -> dict[str, Any]:
    job = publisher.create(user, **payload.model_dump())
    # YouTube schedules natively via publishAt; Instagram waits for the publish.run_due task.
    if payload.scheduled_for is None or payload.platform != "instagram":
        background_tasks.add_task(publish_task.delay, job["id"])
    return job


@router.get("")
def list_publish_jobs(user: CurrentUser, publisher: Publisher) -> list[dict[str, Any]]:
    return publisher.list(user)


@router.get("/{job_id}")
def get_publish_job(job_id: str, user: CurrentUser, publisher: Publisher) -> dict[str, Any]:
    return publisher.get(user, job_id)
