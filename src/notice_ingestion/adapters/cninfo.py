from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Callable, Iterable, Mapping

from notice_ingestion.adapters.base import FetchWindow, NoticeAdapter
from notice_ingestion.models import RawNotice


@dataclass(slots=True, frozen=True)
class CninfoRequest:
    operation: str
    params: dict[str, str]


class CninfoAdapter(NoticeAdapter):
    source_name = "cninfo"

    def __init__(
        self,
        fetcher: Callable[[CninfoRequest], object] | None = None,
        healthcheck_fn: Callable[[], bool] | None = None,
    ) -> None:
        self._fetcher = fetcher
        self._healthcheck_fn = healthcheck_fn

    def build_request(self, window: FetchWindow) -> CninfoRequest:
        params: dict[str, str] = {}
        if window.start_at is not None:
            params["start_at"] = self._format_datetime(window.start_at)
        if window.end_at is not None:
            params["end_at"] = self._format_datetime(window.end_at)
        if window.cursor is not None:
            params["cursor"] = window.cursor

        return CninfoRequest(operation="announcement_search", params=params)

    def fetch(self, window: FetchWindow) -> list[RawNotice]:
        if self._fetcher is None:
            raise RuntimeError("cninfo fetcher is not configured")

        response = self._fetcher(self.build_request(window))
        return self.parse_payload(response)

    def parse_payload(self, payload: object) -> list[RawNotice]:
        if isinstance(payload, Mapping):
            items = payload.get("announcements")
            if items is None:
                items = payload.get("items")
        else:
            items = payload

        if not isinstance(items, Iterable) or isinstance(items, (str, bytes, bytearray)):
            return []

        notices: list[RawNotice] = []
        for item in items:
            if not isinstance(item, Mapping):
                continue
            notices.append(self.parse_notice(item))
        return notices

    def parse_notice(self, item: Mapping[str, Any]) -> RawNotice:
        source_notice_id = self._first_str(
            item,
            "announcementId",
            "announcement_id",
            "noticeId",
            "notice_id",
            "id",
        )
        if source_notice_id is None:
            raise ValueError("cninfo notice payload missing notice identifier")

        title = self._first_str(
            item,
            "announcementTitle",
            "noticeTitle",
            "title",
        )
        if title is None:
            raise ValueError("cninfo notice payload missing title")

        return RawNotice(
            source_name=self.source_name,
            source_notice_id=source_notice_id,
            security_code=self._first_str(
                item,
                "secCode",
                "securityCode",
                "security_code",
            ),
            security_name=self._first_str(
                item,
                "secName",
                "securityName",
                "security_name",
            ),
            title=title,
            published_at=self._parse_datetime(
                self._first_value(
                    item,
                    "announcementTime",
                    "publishTime",
                    "published_at",
                )
            ),
            detail_url=self._first_str(
                item,
                "detailUrl",
                "detail_url",
                "noticeUrl",
                "notice_url",
            )
            or "",
            attachment_url=self._first_str(
                item,
                "adjunctUrl",
                "attachmentUrl",
                "attachment_url",
            ),
            payload=dict(item),
        )

    def healthcheck(self) -> bool:
        if self._healthcheck_fn is None:
            return False
        return self._healthcheck_fn()

    @staticmethod
    def _first_value(item: Mapping[str, Any], *keys: str) -> Any:
        for key in keys:
            if key in item and item[key] not in (None, ""):
                return item[key]
        return None

    @classmethod
    def _first_str(cls, item: Mapping[str, Any], *keys: str) -> str | None:
        value = cls._first_value(item, *keys)
        if value is None:
            return None
        return str(value)

    @staticmethod
    def _format_datetime(value: datetime) -> str:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC).isoformat()
        return value.isoformat()

    @staticmethod
    def _parse_datetime(value: Any) -> datetime | None:
        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(float(value) / 1000, tz=UTC)
        if isinstance(value, str):
            normalized = value.strip()
            if not normalized:
                return None
            if normalized.endswith("Z"):
                normalized = normalized[:-1] + "+00:00"
            parsed = datetime.fromisoformat(normalized)
            if parsed.tzinfo is None:
                return parsed.replace(tzinfo=UTC)
            return parsed
        raise TypeError(f"unsupported cninfo datetime value: {value!r}")
