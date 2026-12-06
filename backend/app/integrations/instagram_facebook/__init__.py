"""Instagram and Facebook Graph API integration (Reels publishing and insights).

Instagram publishing works only for Business or Creator accounts linked to a
Facebook Page, through the Graph API container flow: create a media container
from a public video URL, wait until it finishes processing, then publish it.
"""

from __future__ import annotations

from app.integrations.instagram_facebook.graph_client import (
    GRAPH_API,
    InstagramGraphClient,
    build_reel_container,
)

__all__ = ["GRAPH_API", "InstagramGraphClient", "build_reel_container"]
