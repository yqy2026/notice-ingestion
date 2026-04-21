from datetime import datetime, timezone

from notice_ingestion.adapters import CninfoAdapter, FetchWindow


def test_cninfo_build_request_includes_fetch_window_fields() -> None:
    adapter = CninfoAdapter()
    window = FetchWindow(
        start_at=datetime(2026, 4, 21, 9, 30, tzinfo=timezone.utc),
        end_at=datetime(2026, 4, 21, 10, 0, tzinfo=timezone.utc),
        cursor="cursor-1",
    )

    request = adapter.build_request(window)

    assert request.operation == "announcement_search"
    assert request.params == {
        "start_at": "2026-04-21T09:30:00+00:00",
        "end_at": "2026-04-21T10:00:00+00:00",
        "cursor": "cursor-1",
    }


def test_cninfo_parse_payload_maps_notice_items_to_raw_notice() -> None:
    adapter = CninfoAdapter()

    notices = adapter.parse_payload(
        {
            "announcements": [
                {
                    "announcementId": "A202604210001",
                    "secCode": "600000",
                    "secName": "浦发银行",
                    "announcementTitle": "关于回购事项的公告",
                    "announcementTime": 1776763800000,
                    "detailUrl": "https://example.com/notices/A202604210001",
                    "adjunctUrl": "https://example.com/files/A202604210001.pdf",
                }
            ]
        }
    )

    assert len(notices) == 1
    notice = notices[0]
    assert notice.source_name == "cninfo"
    assert notice.source_notice_id == "A202604210001"
    assert notice.security_code == "600000"
    assert notice.security_name == "浦发银行"
    assert notice.title == "关于回购事项的公告"
    assert notice.published_at == datetime(2026, 4, 21, 9, 30, tzinfo=timezone.utc)
    assert notice.detail_url == "https://example.com/notices/A202604210001"
    assert notice.attachment_url == "https://example.com/files/A202604210001.pdf"
    assert notice.payload["announcementId"] == "A202604210001"


def test_cninfo_fetch_uses_injected_transport_and_parses_response() -> None:
    captured_request = None

    def fetcher(request):
        nonlocal captured_request
        captured_request = request
        return {
            "items": [
                {
                    "id": "2026-001",
                    "securityCode": "000001",
                    "securityName": "平安银行",
                    "title": "关于股份质押的公告",
                    "publishTime": "2026-04-21T09:45:00+00:00",
                    "detail_url": "https://example.com/notices/2026-001",
                }
            ]
        }

    adapter = CninfoAdapter(fetcher=fetcher)
    window = FetchWindow(
        start_at=datetime(2026, 4, 21, 9, 0, tzinfo=timezone.utc),
        end_at=datetime(2026, 4, 21, 10, 0, tzinfo=timezone.utc),
    )

    notices = adapter.fetch(window)

    assert captured_request is not None
    assert captured_request.params["start_at"] == "2026-04-21T09:00:00+00:00"
    assert captured_request.params["end_at"] == "2026-04-21T10:00:00+00:00"
    assert notices[0].source_notice_id == "2026-001"
    assert notices[0].security_code == "000001"
    assert notices[0].published_at == datetime(2026, 4, 21, 9, 45, tzinfo=timezone.utc)
