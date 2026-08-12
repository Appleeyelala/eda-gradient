import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_exact_backend_gate_stops_before_schema_lock():
    result = json.loads((ROOT / "reports/m5_4b3c2a5_backend_audit.json").read_text())
    assert result["status"] == "failed_exact_backend_unavailable"
    assert result["production_canonicalizer_created"] is False
    assert not list((ROOT / "artifacts").glob("**/*canonical_structural_identity_v2_lock*"))
