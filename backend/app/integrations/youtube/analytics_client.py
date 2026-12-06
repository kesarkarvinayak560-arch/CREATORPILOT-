"""YouTube Analytics API v2 client (needs the creator to connect their channel).

Public data cannot show CTR, average view percentage or retention curves. These
come from the Analytics API with the creator OAuth token (scope
``yt-analytics.readonly``) and feed outcome tracking, creator baselines and the
"actual" retention view.
"""

from __future__ import annotations

from datetime import date
from typing import Any

import httpx

from app.core.errors import ExternalServiceError
from app.integrations.youtube.data_mapper import map_analytics_report, map_retention_curve

API = "https://youtubeanalytics.googleapis.com/v2/reports"
SCOPE = "https://www.googleapis.com/auth/yt-analytics.readonly"


class YouTubeAnalyticsClient:
    def __init__(self, access_token: str, *, client: httpx.AsyncClient | None = None) -> None:
        self._token = access_token
        self._client = client

    async def _query(self, params: dict[str, Any]) -> dict[str, Any]:
        http = self._client or httpx.AsyncClient(timeout=15.0)
        try:
            resp = await http.get(
                API, params=params, headers={"Authorization": f"Bearer {self._token}"}
            )
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "YouTube Analytics could not be reached.", title="YouTube Analytics error"
            ) from exc
        finally:
            if self._client is None:
                await http.aclose()
        if resp.status_code >= 400:
            raise ExternalServiceError(
                f"YouTube Analytics returned {resp.status_code}.", title="YouTube Analytics error"
            )
        data: dict[str, Any] = resp.json()
        return data

    async def video_metrics(self, video_id: str, start: date, end: date) -> dict[str, Any]:
        """Views, average view percentage and duration, likes and comments of one video."""
        report = await self._query(
            {
                "ids": "channel==MINE",
                "startDate": start.isoformat(),
                "endDate": end.isoformat(),
                "metrics": "views,averageViewPercentage,averageViewDuration,likes,comments",
                "filters": f"video=={video_id}",
            }
        )
        rows = map_analytics_report(report)
        return rows[0] if rows else {}

    async def retention_curve(self, video_id: str, start: date, end: date) -> list[list[float]]:
        """Audience retention as ``[[elapsed_ratio, watch_ratio], ...]``."""
        report = await self._query(
            {
                "ids": "channel==MINE",
                "startDate": start.isoformat(),
                "endDate": end.isoformat(),
                "metrics": "audienceWatchRatio",
                "dimensions": "elapsedVideoTimeRatio",
                "filters": f"video=={video_id}",
            }
        )
        return map_retention_curve(map_analytics_report(report))

    async def channel_daily(self, start: date, end: date) -> list[dict[str, Any]]:
        """Daily channel views, watch minutes and subscribers gained."""
        report = await self._query(
            {
                "ids": "channel==MINE",
                "startDate": start.isoformat(),
                "endDate": end.isoformat(),
                "metrics": "views,estimatedMinutesWatched,subscribersGained",
                "dimensions": "day",
            }
        )
        return map_analytics_report(report)
