from __future__ import annotations

from datetime import datetime

from pydantic import Field

from shared.contracts.enums import JobKind, JobState
from shared.contracts.pydantic._base import Contract


class JobStatus(Contract):
    id: str
    kind: JobKind
    state: JobState
    progress: float = Field(default=0.0, ge=0, le=1)
    message: str | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime
