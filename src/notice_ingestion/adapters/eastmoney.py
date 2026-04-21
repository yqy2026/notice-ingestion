from __future__ import annotations

from notice_ingestion.adapters.base import FetchWindow, NoticeAdapter
from notice_ingestion.models import RawNotice


class EastmoneyAdapter(NoticeAdapter):
    source_name = "eastmoney"

    def fetch(self, window: FetchWindow) -> list[RawNotice]:
        raise NotImplementedError("eastmoney adapter not implemented yet")

    def healthcheck(self) -> bool:
        return False
