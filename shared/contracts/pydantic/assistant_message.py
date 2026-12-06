from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.enums import MessageRole
from shared.contracts.pydantic._base import Contract


class Citation(Contract):
    label: str
    url: str | None = None


class AssistantMessage(Contract):
    id: str
    conversation_id: str
    role: MessageRole
    content: str = Field(min_length=1)
    citations: list[Citation] = Field(default_factory=list)
    created_at: datetime
