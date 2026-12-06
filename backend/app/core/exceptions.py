"""Public exception names of the API (CIOS layout).

The implementations live in ``app.core.errors`` together with the RFC 9457
problem-details handlers. Import from either module; this one adds
``RateLimitedError`` and ``PermissionDeniedError``.
"""

from __future__ import annotations

from fastapi import status

from app.core.errors import (
    AppError,
    AuthenticationError,
    BadRequestError,
    ConflictError,
    ExternalServiceError,
    ForbiddenError,
    NotFoundError,
    PayloadTooLargeError,
    QuotaExceededError,
    register_exception_handlers,
)


class RateLimitedError(AppError):
    """Too many requests in a short window (429 with a Retry-After header)."""

    def __init__(self, retry_after_s: int, *, detail: str | None = None) -> None:
        super().__init__(
            detail or f"Too many requests. Try again in {retry_after_s} seconds.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            title="Slow down",
            code="rate_limited",
            headers={"Retry-After": str(retry_after_s)},
        )
        self.retry_after_s = retry_after_s


class PermissionDeniedError(ForbiddenError):
    """The user is signed in but their plan or role does not allow the action."""


__all__ = [
    "AppError",
    "AuthenticationError",
    "BadRequestError",
    "ConflictError",
    "ExternalServiceError",
    "ForbiddenError",
    "NotFoundError",
    "PayloadTooLargeError",
    "PermissionDeniedError",
    "QuotaExceededError",
    "RateLimitedError",
    "register_exception_handlers",
]
