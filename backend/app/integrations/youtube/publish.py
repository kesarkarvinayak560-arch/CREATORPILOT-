"""Publish a video or Short to YouTube with the resumable upload protocol.

Needs a connected account with the ``youtube.upload`` scope. A video upload
costs 1,600 quota units, so callers reserve quota first via ``QuotaManager``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx

from app.core.errors import BadRequestError, ExternalServiceError

UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"
PRIVACY = {"private", "unlisted", "public"}


def build_metadata(
    *,
    title: str,
    description: str = "",
    tags: list[str] | None = None,
    privacy: str = "private",
    is_short: bool = False,
    publish_at: str | None = None,
) -> dict[str, Any]:
    """Build the ``videos.insert`` body. Shorts get ``#Shorts`` so YouTube files them."""
    if privacy not in PRIVACY:
        raise BadRequestError(f"privacy must be one of {sorted(PRIVACY)}")
    title = title.strip()[:100]
    if not title:
        raise BadRequestError("A title is required to publish.")
    if is_short and "#shorts" not in (title + description).lower():
        description = (description + "\n\n#Shorts").strip()
    status: dict[str, Any] = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if publish_at:
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at
    return {
        "snippet": {"title": title, "description": description[:5000], "tags": (tags or [])[:30]},
        "status": status,
    }


class YouTubePublisher:
    def __init__(self, access_token: str, *, client: httpx.AsyncClient | None = None) -> None:
        self._token = access_token
        self._client = client

    async def upload(self, video_path: Path, metadata: dict[str, Any]) -> str:
        """Upload ``video_path`` and return the new YouTube video id."""
        if not video_path.is_file():
            raise BadRequestError("The file to publish was not found.")
        http = self._client or httpx.AsyncClient(timeout=None)
        headers = {"Authorization": f"Bearer {self._token}"}
        try:
            start = await http.post(
                UPLOAD_URL,
                params={"uploadType": "resumable", "part": "snippet,status"},
                headers={**headers, "X-Upload-Content-Type": "video/*"},
                json=metadata,
            )
            if start.status_code >= 400 or "location" not in start.headers:
                raise ExternalServiceError(f"YouTube refused the upload ({start.status_code}).")
            with video_path.open("rb") as fh:
                done = await http.put(start.headers["location"], headers=headers, content=fh.read())
            if done.status_code >= 400:
                raise ExternalServiceError(f"YouTube upload failed ({done.status_code}).")
            return str(done.json()["id"])
        except httpx.HTTPError as exc:
            raise ExternalServiceError("YouTube could not be reached for the upload.") from exc
        finally:
            if self._client is None:
                await http.aclose()
