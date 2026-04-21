from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = PROJECT_ROOT / "scripts" / "run_cninfo_sample.py"


def run_script(*args: str) -> dict[str, object]:
    completed = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def test_run_cninfo_sample_uses_default_fixture() -> None:
    output = run_script()

    assert output["fixture_path"].endswith("samples/cninfo_announcement_search.sample.json")
    assert output["request"] == {"operation": "announcement_search", "params": {}}
    assert len(output["raw_records"]) == 1
    assert len(output["normalized_records"]) == 1
    assert len(output["event_records"]) == 1

    raw_record = output["raw_records"][0]
    normalized_record = output["normalized_records"][0]
    event_record = output["event_records"][0]

    assert raw_record["source_name"] == "cninfo"
    assert raw_record["source_notice_id"] == "A202604210001"
    assert normalized_record["title"] == "关于回购事项的公告"
    assert event_record["event_type"] == "share_buyback"


def test_run_cninfo_sample_accepts_custom_fixture(tmp_path: Path) -> None:
    fixture_path = tmp_path / "custom_cninfo.json"
    fixture_path.write_text(
        json.dumps(
            {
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
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    output = run_script(str(fixture_path))

    assert output["fixture_path"] == str(fixture_path.resolve())
    assert len(output["raw_records"]) == 1
    assert output["raw_records"][0]["security_code"] == "000001"
    assert output["event_records"] == []
