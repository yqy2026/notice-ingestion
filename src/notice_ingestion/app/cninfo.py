from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
from datetime import datetime
from typing import Any, Callable

from notice_ingestion.adapters import CninfoAdapter, FetchWindow
from notice_ingestion.adapters.cninfo import CninfoRequest
from notice_ingestion.models import EventCandidate, NormalizedNotice, RawNotice
from notice_ingestion.pipeline import classify_notice, normalize_notice


@dataclass(slots=True, frozen=True)
class CninfoRunResult:
    request: CninfoRequest
    raw_records: list[RawNotice]
    normalized_records: list[NormalizedNotice]
    event_records: list[EventCandidate]


def run_cninfo_once(
    *,
    payload: object | None = None,
    fetcher: Callable[[CninfoRequest], object] | None = None,
    window: FetchWindow | None = None,
) -> CninfoRunResult:
    if payload is not None and fetcher is not None:
        raise ValueError("provide either payload or fetcher, not both")
    if payload is None and fetcher is None:
        raise ValueError("payload or fetcher is required")

    effective_fetcher = fetcher
    if payload is not None:
        effective_fetcher = lambda request: payload

    assert effective_fetcher is not None
    effective_window = window or FetchWindow(start_at=None, end_at=None)
    adapter = CninfoAdapter(fetcher=effective_fetcher)
    request = adapter.build_request(effective_window)
    raw_records = adapter.parse_payload(effective_fetcher(request))
    normalized_records = [normalize_notice(record) for record in raw_records]
    event_records = [
        event
        for event in (classify_notice(record) for record in normalized_records)
        if event is not None
    ]
    return CninfoRunResult(
        request=request,
        raw_records=raw_records,
        normalized_records=normalized_records,
        event_records=event_records,
    )


def to_json_ready(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if is_dataclass(value):
        return to_json_ready(asdict(value))
    if isinstance(value, dict):
        return {key: to_json_ready(item) for key, item in value.items()}
    if isinstance(value, list):
        return [to_json_ready(item) for item in value]
    return value
