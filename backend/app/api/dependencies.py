from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Any

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.rate_limits import enforce
from app.db.models import User
from app.db.session import get_db
from app.integrations.cache import CacheAndQuotaStore
from app.integrations.news import NewsIntegration
from app.integrations.trends import TrendsIntegration
from app.integrations.youtube import YouTubeIntegration
from app.services.account_service import AccountService
from app.services.auth_service import AuthService
from app.services.brief_service import BriefService
from app.services.channel_service import ChannelService
from app.services.creator_service import CreatorService
from app.services.experiment_service import ExperimentService
from app.services.export_service import ExportService
from app.services.job_service import JobService
from app.services.media_service import MediaService
from app.services.oauth_service import OAuthService
from app.services.privacy_service import PrivacyService
from app.services.publish_service import PublishService
from app.services.storage_service import StorageService
from app.services.tracking_service import TrackingService
from app.services.upload_service import UploadService
from app.services.video_service import VideoService

_bearer_scheme = HTTPBearer(auto_error=False)

DB = Annotated[Session, Depends(get_db)]


def get_app_settings(request: Request) -> Settings:
    """Return the settings this app instance was created with."""
    resolved = getattr(request.app.state, "settings", None)
    if isinstance(resolved, Settings):
        return resolved
    return get_settings()


AppSettings = Annotated[Settings, Depends(get_app_settings)]


@lru_cache
def _default_cache_store() -> CacheAndQuotaStore:
    return CacheAndQuotaStore(get_settings())


def get_cache_store(request: Request) -> CacheAndQuotaStore:
    """Return app-scoped cache/quota store from lifespan state if available."""
    store = getattr(request.app.state, "cache_store", None)
    if isinstance(store, CacheAndQuotaStore):
        return store
    return _default_cache_store()


def get_optional_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
) -> str | None:
    """Extract raw Bearer token if an Authorization header was sent."""
    if credentials is None:
        return None
    return credentials.credentials


def get_auth_service(db: DB, settings: AppSettings) -> AuthService:
    return AuthService(db, settings)


def get_current_user(
    token: Annotated[str | None, Depends(get_optional_token)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    return auth_service.resolve_user(token)


CurrentUser = Annotated[User, Depends(get_current_user)]


def rate_limited(group: str) -> Any:
    """Dependency factory: per-user sliding-window limit from ``app.core.rate_limits``."""

    def _check(user: CurrentUser) -> None:
        enforce(group, user.id)

    return Depends(_check)


def get_account_service(db: DB, settings: AppSettings) -> AccountService:
    return AccountService(db, settings)


def get_youtube_integration(
    settings: AppSettings, cache: Annotated[CacheAndQuotaStore, Depends(get_cache_store)]
) -> YouTubeIntegration:
    return YouTubeIntegration(settings, cache)


def get_trends_integration(
    settings: AppSettings, cache: Annotated[CacheAndQuotaStore, Depends(get_cache_store)]
) -> TrendsIntegration:
    return TrendsIntegration(settings, cache)


def get_news_integration(
    settings: AppSettings, cache: Annotated[CacheAndQuotaStore, Depends(get_cache_store)]
) -> NewsIntegration:
    return NewsIntegration(settings, cache)


def get_channel_service(
    db: DB,
    settings: AppSettings,
    youtube: Annotated[YouTubeIntegration, Depends(get_youtube_integration)],
    accounts: Annotated[AccountService, Depends(get_account_service)],
) -> ChannelService:
    return ChannelService(db, settings, youtube, accounts)


def get_brief_service(
    db: DB,
    settings: AppSettings,
    accounts: Annotated[AccountService, Depends(get_account_service)],
    channels: Annotated[ChannelService, Depends(get_channel_service)],
    youtube: Annotated[YouTubeIntegration, Depends(get_youtube_integration)],
    trends: Annotated[TrendsIntegration, Depends(get_trends_integration)],
    news: Annotated[NewsIntegration, Depends(get_news_integration)],
) -> BriefService:
    return BriefService(db, settings, accounts, channels, youtube, trends, news)


def get_media_service(
    db: DB,
    settings: AppSettings,
    accounts: Annotated[AccountService, Depends(get_account_service)],
) -> MediaService:
    return MediaService(db, settings, accounts)


def get_storage_service(settings: AppSettings) -> StorageService:
    return StorageService(settings)


def get_creator_service(db: DB, settings: AppSettings) -> CreatorService:
    return CreatorService(db, settings)


def get_video_service(db: DB, settings: AppSettings) -> VideoService:
    return VideoService(db, settings)


def get_upload_service(
    db: DB, settings: AppSettings, storage: Annotated[StorageService, Depends(get_storage_service)]
) -> UploadService:
    return UploadService(db, settings, storage)


def get_job_service(db: DB, settings: AppSettings) -> JobService:
    return JobService(db, settings)


def get_oauth_service(db: DB, settings: AppSettings) -> OAuthService:
    return OAuthService(db, settings)


def get_tracking_service(db: DB, settings: AppSettings) -> TrackingService:
    return TrackingService(db, settings)


def get_privacy_service(
    db: DB, settings: AppSettings, storage: Annotated[StorageService, Depends(get_storage_service)]
) -> PrivacyService:
    return PrivacyService(db, settings, storage)


def get_experiment_service(db: DB, settings: AppSettings) -> ExperimentService:
    return ExperimentService(db, settings)


def get_export_service(db: DB, settings: AppSettings) -> ExportService:
    return ExportService(db, settings)


def get_publish_service(db: DB, settings: AppSettings) -> PublishService:
    return PublishService(db, settings)
