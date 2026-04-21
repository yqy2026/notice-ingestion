from datetime import datetime

from notice_ingestion.models import RawNotice
from notice_ingestion.pipeline import classify_notice, normalize_notice


def test_normalize_notice_builds_stable_uid_and_trimmed_title() -> None:
    raw = RawNotice(
        source_name="demo",
        source_notice_id="123",
        security_code="600000",
        security_name="浦发银行",
        title="  关于回购事项的公告  ",
        published_at=datetime(2026, 4, 21, 9, 30),
        detail_url="https://example.com/notices/123",
    )

    normalized = normalize_notice(raw)

    assert normalized.notice_uid
    assert normalized.title == "关于回购事项的公告"


def test_classify_notice_matches_title_keywords() -> None:
    raw = RawNotice(
        source_name="demo",
        source_notice_id="123",
        security_code="600000",
        security_name="浦发银行",
        title="关于回购事项的公告",
        published_at=datetime(2026, 4, 21, 9, 30),
        detail_url="https://example.com/notices/123",
    )

    event = classify_notice(normalize_notice(raw))

    assert event is not None
    assert event.event_type == "share_buyback"
