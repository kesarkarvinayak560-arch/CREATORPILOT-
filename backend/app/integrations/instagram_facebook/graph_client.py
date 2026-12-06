"""Minimal Instagram Graph API client: Reels container, publish, and media insights."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.errors import BadRequestError, ExternalServiceError

GRAPH_API = "https://graph.facebook.com/v21.0"
MAX_CAPTION = 2200


def build_reel_container(
    video_url: str, caption: str, *, share_to_feed: bool = True
) -> dict[str, Any]:
    """Parameters of the ``/{ig-user-id}/media`` call for a Reel."""
    if not video_url.startswith("https://"):
        raise BadRequestError("Instagram needs a public https URL of the video.")
    return {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption[:MAX_CAPTION],
        "share_to_feed": "true" if share_to_feed else "false",
    }


class InstagramGraphClient:
    def __init__(
        self, access_token: str, ig_user_id: str, *, client: httpx.AsyncClient | None = None
    ) -> None:
        self._token = access_token
        self._user = ig_user_id
        self._client = client

    async def _call(self, method: str, path: str, params: dict[str, Any]) -> dict[str, Any]:
        http = self._client or httpx.AsyncClient(timeout=30.0)
        try:
            resp = await http.request(
                method, f"{GRAPH_API}/{path}", params={**params, "access_token": self._token}
            )
        except httpx.HTTPError as exc:
            raise ExternalServiceError("Instagram could not be reached.") from exc
        finally:
            if self._client is None:
                await http.aclose()
        if resp.status_code >= 400:
            raise ExternalServiceError(f"Instagram returned {resp.status_code}.")
        data: dict[str, Any] = resp.json()
        return data

    async def create_reel(self, video_url: str, caption: str) -> str:
        params = build_reel_container(video_url, caption)
        data = await self._call("POST", f"{self._user}/media", params)
        return str(data["id"])

    async def container_status(self, container_id: str) -> str:
        data = await self._call("GET", container_id, {"fields": "status_code"})
        return str(data.get("status_code", "UNKNOWN"))

    async def publish(self, container_id: str) -> str:
        params = {"creation_id": container_id}
        data = await self._call("POST", f"{self._user}/media_publish", params)
        return str(data["id"])

    async def media_insights(self, media_id: str) -> dict[str, Any]:
        params = {"metric": "plays,reach,likes,comments,shares,saved"}
        data = await self._call("GET", f"{media_id}/insights", params)
        return {m["name"]: m["values"][0]["value"] for m in data.get("data", []) if m.get("values")}
