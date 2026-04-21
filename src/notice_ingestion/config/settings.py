from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Settings:
    enabled_sources: list[str] = field(default_factory=list)
    poll_interval_seconds: int = 300
    storage_backend: str = "local"
