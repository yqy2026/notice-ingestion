from datetime import datetime, timedelta, timezone

from notice_ingestion.storage import SourceState
from notice_ingestion.storage.state_store import JsonStateStore
from notice_ingestion.pipeline.fetch_policy import build_fetch_window


def test_json_state_store_round_trip(tmp_path) -> None:
    state_file = tmp_path / "state.json"
    store = JsonStateStore(state_file)
    state = SourceState(
        source_name="cninfo",
        last_success_at=datetime(2026, 4, 21, 9, 30, tzinfo=timezone.utc),
        last_cursor="cursor-1",
        last_error=None,
    )

    store.save(state)
    loaded = store.load("cninfo")

    assert loaded == state


def test_build_fetch_window_uses_last_success_with_overlap() -> None:
    state = SourceState(
        source_name="cninfo",
        last_success_at=datetime(2026, 4, 21, 9, 30, tzinfo=timezone.utc),
        last_cursor="cursor-1",
    )
    now = datetime(2026, 4, 21, 10, 0, tzinfo=timezone.utc)

    window = build_fetch_window(state=state, now=now, overlap=timedelta(minutes=5))

    assert window.start_at == datetime(2026, 4, 21, 9, 25, tzinfo=timezone.utc)
    assert window.end_at == now
    assert window.cursor == "cursor-1"


def test_build_fetch_window_uses_bootstrap_lookback_for_new_source() -> None:
    now = datetime(2026, 4, 21, 10, 0, tzinfo=timezone.utc)

    window = build_fetch_window(state=None, now=now, bootstrap_lookback=timedelta(hours=6))

    assert window.start_at == datetime(2026, 4, 21, 4, 0, tzinfo=timezone.utc)
    assert window.end_at == now
    assert window.cursor is None
