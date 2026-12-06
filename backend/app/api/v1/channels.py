from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, get_channel_service
from app.schemas import ChannelSchema, ConnectChannelRequest
from app.services.channel_service import ChannelService

router = APIRouter(prefix="/channels", tags=["channels"])


@router.post("", response_model=ChannelSchema)
async def connect_channel(
    payload: ConnectChannelRequest,
    user: CurrentUser,
    channels: Annotated[ChannelService, Depends(get_channel_service)],
) -> ChannelSchema:
    """Resolve and connect a YouTube channel URL or `@handle`."""
    data = await channels.connect_channel(user, url=payload.url, language=payload.language)
    return ChannelSchema.model_validate(data)
