from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from notice_ingestion.storage.state import SourceState


class JsonStateStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self, source_name: str) -> SourceState | None:
        data = self._read_all()
        payload = data.get(source_name)
        if payload is None:
            return None
        return SourceState(
            source_name=payload["source_name"],
            last_success_at=_parse_datetime(payload.get("last_success_at")),
            last_cursor=payload.get("last_cursor"),
            last_error=payload.get("last_error"),
        )

    def save(self, state: SourceState) -> None:
        data = self._read_all()
        payload = asdict(state)
        payload["last_success_at"] = (
            state.last_success_at.isoformat() if state.last_success_at else None
        )
        data[state.source_name] = payload
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

    def _read_all(self) -> dict[str, dict]:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding='utf-8'))


def _parse_datetime(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value)
