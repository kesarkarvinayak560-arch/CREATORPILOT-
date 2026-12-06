from __future__ import annotations

from pydantic import Field

from shared.contracts.enums import Module
from shared.contracts.pydantic._base import Contract


class Recommendation(Contract):
    """One ranked action. ``why`` must cite the evidence; generic advice is not allowed."""

    id: str
    module: Module
    kind: str
    text: str = Field(min_length=3)
    why: str = Field(min_length=3)
    priority: float = Field(ge=0, le=1)
    at_s: float | None = Field(default=None, ge=0)
    evidence: list[str] = Field(default_factory=list)
