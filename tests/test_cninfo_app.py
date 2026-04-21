from __future__ import annotations

from datetime import UTC, datetime

import pytest

from notice_ingestion.adapters import FetchWindow
from notice_ingestion.app import run_cninfo_once, to_json_ready


def test_run_cninfo_once_accepts_payload_and_returns_structured_result() -> None:
    payload = {
        "items": [
            {
                "id": "A202604210001",
                "securityCode": "600000",
                "securityName": "浦发银行",
                "title": "关于回购事项的公告",
                "publishTime": "2026-04-21T09:30:00+00:00",
                "detail_url": "https://example.com/notices/A202604210001",
            }
        ]
    }

    result = run_cninfo_once(payload=payload)

    assert result.request.operation == "announcement_search"
    assert result.request.params == {}
    assert len(result.raw_records) == 1
    assert result.normalized_records[0].title == "关于回购事项的公告"
    assert len(result.event_records) == 1
    assert result.event_records[0].event_type == "share_buyback"


def test_run_cninfo_once_uses_fetcher_and_window() -> None:
    seen_requests = []

    def fetcher(request: object) -> object:
        seen_requests.append(request)
        return {
            "items": [
                {
                    "id": "A202604210002",
                    "securityCode": "000001",
                    "securityName": "平安银行",
                    "title": "关于股份质押的公告",
                    "publishTime": "2026-04-21T09:45:00+00:00",
                    "detail_url": "https://example.com/notices/A202604210002",
                }
            ]
        }

    window = FetchWindow(
        start_at=datetime(2026, 4, 21, 9, 0, tzinfo=UTC),
        end_at=datetime(2026, 4, 21, 10, 0, tzinfo=UTC),
        cursor="cursor-1",
    )
    result = run_cninfo_once(fetcher=fetcher, window=window)

    assert len(seen_requests) == 1
    assert result.request is seen_requests[0]
    assert result.request.params == {
        "start_at": "2026-04-21T09:00:00+00:00",
        "end_at": "2026-04-21T10:00:00+00:00",
        "cursor": "cursor-1",
    }
    assert len(result.raw_records) == 1
    assert result.event_records == []


def test_run_cninfo_once_rejects_invalid_input_combinations() -> None:
    with pytest.raises(ValueError, match="payload or fetcher is required"):
        run_cninfo_once()

    with pytest.raises(ValueError, match="provide either payload or fetcher"):
        run_cninfo_once(payload={}, fetcher=lambda request: {})


def test_to_json_ready_serializes_nested_dataclasses() -> None:
    result = run_cninfo_once(
        payload={
            "items": [
                {
                    "id": "A202604210001",
                    "securityCode": "600000",
                    "securityName": "浦发银行",
                    "title": "关于回购事项的公告",
                    "publishTime": "2026-04-21T09:30:00+00:00",
                    "detail_url": "https://example.com/notices/A202604210001",
                }
            ]
        }
    )

    serialized = to_json_ready(result)

    assert serialized["request"]["operation"] == "announcement_search"
    assert serialized["raw_records"][0]["published_at"] == "2026-04-21T09:30:00+00:00"
    assert serialized["event_records"][0]["event_type"] == "share_buyback"
