import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_legacy_fingerprint_and_migration_failure_are_explicit():
    status = json.loads((ROOT / "reports/m5_4b3c2a4_registry_migration_status.json").read_text())
    assert status["legacy_rows"] == 10200
    assert status["legacy_fingerprint"] == "60c8ec94d2cb39edfa3e870f80aa21f99a5da47ede782f1f00961b2ede44f4f6"
    assert status["status"] == "failed_registry_migration_incomplete"
    assert status["migration_started"] is False
    assert status["reconnaissance_started"] is False

def test_no_forbidden_stage_outputs():
    status = json.loads((ROOT / "reports/m5_4b3c2a4_registry_migration_status.json").read_text())
    assert status["formal_D4_groups"] == 0
    assert status["qualification_groups"] == 0
    assert status["map_a_executions"] == 0
