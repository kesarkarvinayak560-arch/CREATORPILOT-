from __future__ import annotations

from pydantic import Field

from shared.contracts.enums import TitleAngle
from shared.contracts.pydantic._base import Contract


class TitleVariant(Contract):
    text: str = Field(min_length=1, max_length=120)
    angle: TitleAngle
    score: int = Field(ge=0, le=100)
    notes: list[str] = Field(default_factory=list)


class ThumbnailCheck(Contract):
    key: str
    label: str
    status: str = Field(pattern="^(pass|warn|fail)$")
    detail: str


class PackagingReport(Contract):
    """Title variants, thumbnail checks and platform fit. A quality check, not a CTR forecast."""

    titles: list[TitleVariant]
    thumbnail_score: int | None = Field(default=None, ge=0, le=100)
    thumbnail_checks: list[ThumbnailCheck] = Field(default_factory=list)
    alignment: float | None = Field(default=None, ge=0, le=1)
    platform_fit: dict[str, int] = Field(default_factory=dict)
