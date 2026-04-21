from __future__ import annotations

from hashlib import sha1

from notice_ingestion.models import NormalizedNotice, RawNotice


def build_notice_uid(raw_notice: RawNotice) -> str:
    basis = "|".join([
        raw_notice.source_name,
        raw_notice.source_notice_id,
        raw_notice.security_code or "",
        raw_notice.title.strip(),
    ])
    return sha1(basis.encode("utf-8")).hexdigest()


def normalize_notice(raw_notice: RawNotice) -> NormalizedNotice:
    return NormalizedNotice(
        notice_uid=build_notice_uid(raw_notice),
        source_name=raw_notice.source_name,
        source_notice_id=raw_notice.source_notice_id,
        security_code=raw_notice.security_code,
        security_name=raw_notice.security_name,
        title=raw_notice.title.strip(),
        published_at=raw_notice.published_at,
        detail_url=raw_notice.detail_url,
        attachment_url=raw_notice.attachment_url,
        metadata={"payload": raw_notice.payload},
    )
