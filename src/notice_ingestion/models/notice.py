from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class RawNotice:
    source_name: str
    source_notice_id: str
    security_code: str | None
    security_name: str | None
    title: str
    published_at: datetime | None
    detail_url: str
    attachment_url: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    fetched_at: datetime | None = None


@dataclass(slots=True)
class NormalizedNotice:
    notice_uid: str
    source_name: str
    source_notice_id: str
    security_code: str | None
    security_name: str | None
    title: str
    published_at: datetime | None
    detail_url: str
    attachment_url: str | None = None
    content_text: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class EventCandidate:
    notice_uid: str
    event_type: str
    event_direction: str | None = None
    confidence: float | None = None
    rationale: str | None = None
    tags: list[str] = field(default_factory=list)
    extracted_fields: dict[str, Any] = field(default_factory=dict)
