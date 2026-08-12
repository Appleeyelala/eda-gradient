import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_current_d4_batch_is_stopped_before_pre_abc_lock():
    result = subprocess.run(
        [sys.executable, "scripts/m5_4b3c2_overlap_audit.py", "--root", str(ROOT)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    status = json.loads((ROOT / "reports/m5_4b3c2_overlap_audit_status.json").read_text())
    assert status["status"] == "failed_integrity"
    assert status["failure_count"] > 0
    artifacts = ROOT / "artifacts/m5_4b3c2"
    assert not (artifacts / "d4_pre_abc_lock.json").exists()
    assert not (artifacts / "d4_split_lock.json").exists()


def test_d4_batch_has_no_qor_mapping_outputs():
    artifacts = ROOT / "artifacts/m5_4b3c2"
    assert not list((artifacts / "s4").glob("*")) if (artifacts / "s4").exists() else True
    assert not list(artifacts.rglob("*mapped*.blif"))

