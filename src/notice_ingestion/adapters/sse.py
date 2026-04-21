from __future__ import annotations

from notice_ingestion.adapters.base import FetchWindow, NoticeAdapter
from notice_ingestion.models import RawNotice


class SseAdapter(NoticeAdapter):
    source_name = "sse"

    def fetch(self, window: FetchWindow) -> list[RawNotice]:
        raise NotImplementedError("sse adapter not implemented yet")

    def healthcheck(self) -> bool:
        return False
