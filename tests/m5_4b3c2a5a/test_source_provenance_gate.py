import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_source_provenance_failure_stops_before_backend_build():
    result = json.loads((ROOT / "reports/m5_4b3c2a5a_source_provenance_failure.json").read_text())
    assert result["status"] == "failed_source_provenance"
    assert result["insecure_download_used"] is False
    assert result["external_data_source_used"] is False
    assert result["backend_build_started"] is False
