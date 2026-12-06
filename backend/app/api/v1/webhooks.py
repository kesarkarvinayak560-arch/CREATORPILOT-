"""Inbound webhooks: YouTube PubSubHubbub (new uploads) and Meta (Instagram).

Both are unauthenticated by design, so every request is verified: YouTube by
the hub challenge echo, Meta by the ``X-Hub-Signature-256`` HMAC of the body.
"""

from __future__ import annotations

import hashlib
import hmac
import re
from typing import Any

from fastapi import APIRouter, Query, Request, Response, status
from fastapi.responses import PlainTextResponse

from app.api.dependencies import DB, AppSettings
from app.core.errors import ForbiddenError
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import DataSourceRecord

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
_VIDEO_ID = re.compile(r"<yt:videoId>([\w-]{6,20})</yt:videoId>")
_CHANNEL_ID = re.compile(r"<yt:channelId>([\w-]{6,40})</yt:channelId>")


@router.get("/youtube", response_class=PlainTextResponse)
def youtube_verify(
    hub_challenge: str = Query(default="", alias="hub.challenge", max_length=200),
) -> str:
    return hub_challenge


@router.post("/youtube", status_code=status.HTTP_204_NO_CONTENT)
async def youtube_notify(request: Request, db: DB) -> Response:
    body = (await request.body())[:200_000].decode("utf-8", "replace")
    for video_id in set(_VIDEO_ID.findall(body)):
        channel = _CHANNEL_ID.search(body)
        db.add(
            DataSourceRecord(
                id=generate_id("dsr"),
                source="youtube_websub",
                external_id=video_id,
                url=f"https://www.youtube.com/watch?v={video_id}",
                payload={"channel_id": channel.group(1) if channel else None},
                fetched_at=utc_now(),
            )
        )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/meta", response_class=PlainTextResponse)
def meta_verify(
    settings: AppSettings,
    mode: str = Query(default="", alias="hub.mode"),
    token: str = Query(default="", alias="hub.verify_token"),
    challenge: str = Query(default="", alias="hub.challenge", max_length=200),
) -> str:
    expected = settings.meta_webhook_verify_token
    if mode != "subscribe" or not expected or not hmac.compare_digest(token, expected):
        raise ForbiddenError("Webhook verification failed.", code="webhook_verify_failed")
    return challenge


@router.post("/meta", status_code=status.HTTP_204_NO_CONTENT)
async def meta_notify(request: Request, settings: AppSettings, db: DB) -> Response:
    body = await request.body()
    sent = request.headers.get("X-Hub-Signature-256", "")
    secret = settings.meta_app_secret.encode()
    expected = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
    if not secret or not hmac.compare_digest(sent, expected):
        raise ForbiddenError("Invalid webhook signature.", code="webhook_signature_invalid")
    payload: dict[str, Any] = await request.json()
    db.add(
        DataSourceRecord(
            id=generate_id("dsr"),
            source="meta_webhook",
            external_id=str(payload.get("object", "")),
            payload=payload,
            fetched_at=utc_now(),
        )
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
