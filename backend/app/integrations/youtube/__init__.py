"""YouTube integration: Data API client, Analytics client, quota manager and publisher.

``from app.integrations.youtube import YouTubeIntegration`` keeps working: the
public names of the original single-module client are re-exported here.
"""

from __future__ import annotations

from app.integrations.youtube.client import (
    ParsedChannelRef,
    YouTubeChannelData,
    YouTubeIntegration,
    YouTubeVideoData,
    parse_iso_duration,
)

__all__ = [
    "ParsedChannelRef",
    "YouTubeChannelData",
    "YouTubeIntegration",
    "YouTubeVideoData",
    "parse_iso_duration",
]
