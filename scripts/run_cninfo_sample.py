from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from notice_ingestion.app import run_cninfo_once, to_json_ready


DEFAULT_FIXTURE = PROJECT_ROOT / "samples" / "cninfo_announcement_search.sample.json"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a local-only CNINFO sample through the notice pipeline."
    )
    parser.add_argument(
        "fixture",
        nargs="?",
        default=str(DEFAULT_FIXTURE),
        help="Path to a local CNINFO sample payload JSON file.",
    )
    args = parser.parse_args()

    fixture_path = Path(args.fixture).resolve()
    payload = json.loads(fixture_path.read_text(encoding="utf-8"))
    result = run_cninfo_once(payload=payload)

    print(
        json.dumps(
            {
                "fixture_path": str(fixture_path),
                "request": to_json_ready(result.request),
                "raw_records": to_json_ready(result.raw_records),
                "normalized_records": to_json_ready(result.normalized_records),
                "event_records": to_json_ready(result.event_records),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
