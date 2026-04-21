from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class SourceState:
    source_name: str
    last_success_at: datetime | None = None
    last_cursor: str | None = None
    last_error: str | None = None
