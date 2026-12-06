"""OAuth connections to publishing platforms, with tokens encrypted at rest.

Tokens are encrypted with Fernet (AES-128-CBC + HMAC). The key comes from
``TOKEN_ENCRYPTION_KEY`` or is derived from ``SECRET_KEY``, so a database
dump alone never exposes a creator's YouTube or Instagram access.
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from datetime import timedelta
from typing import Any
from urllib.parse import urlencode

import httpx
from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import BadRequestError, ExternalServiceError
from app.core.security import generate_id
from app.db.base import utc_now
from app.db.models import ConnectedAccount, OAuthState, User
from app.repositories import Repository

PROVIDERS: dict[str, dict[str, Any]] = {
    "youtube": {
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "scopes": [
            "https://www.googleapis.com/auth/youtube.readonly",
            "https://www.googleapis.com/auth/yt-analytics.readonly",
            "https://www.googleapis.com/auth/youtube.upload",
        ],
    },
    "instagram": {
        "auth_url": "https://www.facebook.com/v21.0/dialog/oauth",
        "token_url": "https://graph.facebook.com/v21.0/oauth/access_token",
        "scopes": [
            "instagram_basic",
            "instagram_content_publish",
            "instagram_manage_insights",
            "pages_show_list",
        ],
    },
}
STATE_TTL = timedelta(minutes=10)


class TokenCipher:
    def __init__(self, settings: Settings) -> None:
        key = settings.token_encryption_key
        if not key:
            digest = hashlib.sha256(settings.secret_key.encode("utf-8")).digest()
            key = base64.urlsafe_b64encode(digest).decode("ascii")
        self._fernet = Fernet(key.encode("ascii"))

    def encrypt(self, value: str | None) -> str | None:
        return None if value is None else self._fernet.encrypt(value.encode("utf-8")).decode()

    def decrypt(self, value: str | None) -> str | None:
        if value is None:
            return None
        try:
            return self._fernet.decrypt(value.encode("ascii")).decode("utf-8")
        except InvalidToken as exc:
            raise ExternalServiceError(
                "Stored credentials could not be read; reconnect the account.",
                code="token_decrypt_failed",
            ) from exc


def account_to_dict(acc: ConnectedAccount) -> dict[str, Any]:
    return {
        "id": acc.id,
        "provider": acc.provider,
        "display_name": acc.display_name,
        "external_account_id": acc.external_account_id,
        "scopes": acc.scopes,
        "expires_at": acc.expires_at,
        "is_active": acc.is_active,
    }


class OAuthService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self.cipher = TokenCipher(settings)

    def _credentials(self, provider: str) -> tuple[str, str]:
        if provider not in PROVIDERS:
            raise BadRequestError(f"Unknown provider {provider!r}.", code="unknown_provider")
        if provider == "youtube":
            cid, secret = self._settings.google_client_id, self._settings.google_client_secret
        else:
            cid, secret = self._settings.meta_app_id, self._settings.meta_app_secret
        if not cid or not secret:
            raise BadRequestError(
                f"{provider.title()} connection is not configured on this server.",
                title="Provider not configured",
                code="provider_not_configured",
            )
        return cid, secret

    def redirect_uri(self, provider: str) -> str:
        return f"{self._settings.oauth_redirect_base.rstrip('/')}/publish/oauth/{provider}/callback"

    def start(self, user: User, provider: str) -> str:
        cid, _ = self._credentials(provider)
        state = f"{user.id}.{secrets.token_urlsafe(24)}"
        now = utc_now()
        self._db.add(OAuthState(state=state, expires_at=now + STATE_TTL, created_at=now))
        self._db.commit()
        params: dict[str, str] = {
            "client_id": cid,
            "redirect_uri": self.redirect_uri(provider),
            "response_type": "code",
            "state": state,
            "scope": (" " if provider == "youtube" else ",").join(PROVIDERS[provider]["scopes"]),
        }
        if provider == "youtube":
            params.update(access_type="offline", prompt="consent", include_granted_scopes="true")
        return f"{PROVIDERS[provider]['auth_url']}?{urlencode(params)}"

    def _consume_state(self, state: str | None) -> str:
        row = self._db.get(OAuthState, state) if state else None
        if row is None:
            raise BadRequestError("This connection link is invalid.", code="oauth_state_invalid")
        expires = (
            row.expires_at
            if row.expires_at.tzinfo
            else row.expires_at.replace(tzinfo=utc_now().tzinfo)
        )
        self._db.delete(row)
        self._db.commit()
        if expires < utc_now():
            raise BadRequestError(
                "This connection link expired; try again.", code="oauth_state_expired"
            )
        return state.split(".", 1)[0]  # type: ignore[union-attr]

    async def complete(
        self,
        provider: str,
        code: str | None,
        state: str | None,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> dict[str, Any]:
        cid, secret = self._credentials(provider)
        user_id = self._consume_state(state)
        if not code:
            raise BadRequestError("The provider did not return an authorization code.")
        data = {
            "client_id": cid,
            "client_secret": secret,
            "code": code,
            "redirect_uri": self.redirect_uri(provider),
            "grant_type": "authorization_code",
        }
        http = client or httpx.AsyncClient(timeout=15.0)
        try:
            resp = await http.post(PROVIDERS[provider]["token_url"], data=data)
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "Could not reach the provider.", code="oauth_unreachable"
            ) from exc
        finally:
            if client is None:
                await http.aclose()
        if resp.status_code >= 400:
            raise ExternalServiceError(
                "The provider rejected the connection.", code="oauth_exchange_failed"
            )
        token = resp.json()
        return account_to_dict(self._save(user_id, provider, token))

    def _save(self, user_id: str, provider: str, token: dict[str, Any]) -> ConnectedAccount:
        acc = self._db.scalar(
            select(ConnectedAccount).where(
                ConnectedAccount.user_id == user_id, ConnectedAccount.provider == provider
            )
        )
        if acc is None:
            acc = ConnectedAccount(id=generate_id("acc"), user_id=user_id, provider=provider)
            self._db.add(acc)
        acc.access_token_encrypted = self.cipher.encrypt(token.get("access_token"))
        if token.get("refresh_token"):
            acc.refresh_token_encrypted = self.cipher.encrypt(token["refresh_token"])
        if token.get("expires_in"):
            acc.expires_at = utc_now() + timedelta(seconds=int(token["expires_in"]))
        acc.scopes = list(PROVIDERS[provider]["scopes"])
        acc.is_active = True
        self._db.commit()
        self._db.refresh(acc)
        return acc

    async def access_token(
        self, acc: ConnectedAccount, *, client: httpx.AsyncClient | None = None
    ) -> str:
        """Current access token, refreshed first when it expires within a minute (Google)."""
        if not acc.is_active:
            raise BadRequestError("That account is disconnected.", code="account_inactive")
        expires = acc.expires_at
        if expires is not None and expires.tzinfo is None:
            expires = expires.replace(tzinfo=utc_now().tzinfo)
        soon = expires is not None and expires < utc_now() + timedelta(seconds=60)
        if soon and acc.provider == "youtube" and acc.refresh_token_encrypted:
            cid, secret = self._credentials("youtube")
            http = client or httpx.AsyncClient(timeout=15.0)
            try:
                resp = await http.post(
                    PROVIDERS["youtube"]["token_url"],
                    data={
                        "client_id": cid,
                        "client_secret": secret,
                        "refresh_token": self.cipher.decrypt(acc.refresh_token_encrypted),
                        "grant_type": "refresh_token",
                    },
                )
            finally:
                if client is None:
                    await http.aclose()
            if resp.status_code >= 400:
                raise ExternalServiceError(
                    "Reconnect your YouTube account.", code="oauth_refresh_failed"
                )
            self._save(acc.user_id, "youtube", resp.json())
        token = self.cipher.decrypt(acc.access_token_encrypted)
        if not token:
            raise BadRequestError("Reconnect this account.", code="account_token_missing")
        return token

    def accounts(self, user: User) -> list[dict[str, Any]]:
        return [
            account_to_dict(a) for a in Repository(self._db, ConnectedAccount).list_owned(user.id)
        ]

    def get_account(self, user: User, account_id: str) -> ConnectedAccount:
        return Repository(self._db, ConnectedAccount, label="Account").get_owned(
            account_id, user.id
        )

    def disconnect(self, user: User, account_id: str) -> None:
        acc = self.get_account(user, account_id)
        acc.is_active = False
        acc.access_token_encrypted = None
        acc.refresh_token_encrypted = None
        self._db.commit()
