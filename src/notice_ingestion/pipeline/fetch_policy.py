from __future__ import annotations

from datetime import datetime, timedelta

from notice_ingestion.adapters import FetchWindow
from notice_ingestion.storage import SourceState


def build_fetch_window(
    state: SourceState | None,
    now: datetime,
    overlap: timedelta = timedelta(minutes=3),
    bootstrap_lookback: timedelta = timedelta(hours=12),
) -> FetchWindow:
    if state is None or state.last_success_at is None:
        return FetchWindow(
            start_at=now - bootstrap_lookback,
            end_at=now,
            cursor=None,
        )

    return FetchWindow(
        start_at=state.last_success_at - overlap,
        end_at=now,
        cursor=state.last_cursor,
    )
