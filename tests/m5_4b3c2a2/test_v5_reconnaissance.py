import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_v5_reconnaissance_passed_without_qor_outputs():
    report = json.loads((ROOT / "reports/m5_4b3c2a2_capacity_reconnaissance.json").read_text())
    assert report["status"] == "passed"
    assert report["attempted_probes"] == 500
    assert report["unique_candidate_topology_identities"] >= 48
    assert report["unique_parser_topology_identities"] >= 48
    assert report["map_a_executions"] == 0

def test_phase_b_never_started_after_protocol_failure():
    status = json.loads((ROOT / "reports/m5_4b3c2a2_stage_status.json").read_text())
    assert status["status"] == "failed_protocol"
    assert not status["phase_b_qualification_started"]
    assert not (ROOT / "artifacts/m5_4b3c2a2/qualification_manifest.jsonl").exists()
