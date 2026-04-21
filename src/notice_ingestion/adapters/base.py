from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from notice_ingestion.models import RawNotice


@dataclass(slots=True)
class FetchWindow:
    start_at: datetime | None
    end_at: datetime | None
    cursor: str | None = None


class NoticeAdapter(ABC):
    source_name: str

    @abstractmethod
    def fetch(self, window: FetchWindow) -> list[RawNotice]:
        """Fetch raw notices for a bounded incremental window."""

    @abstractmethod
    def healthcheck(self) -> bool:
        """Return whether the remote source appears reachable."""
