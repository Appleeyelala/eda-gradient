#!/usr/bin/env python3
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from m5_2b_build_features import feature_names
from m5_4b2c_hard_selection_protocol import protocol_fingerprint

BASELINE = "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078"
SPLIT = "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    root = Path(__file__).parents[1]
    subprocess.run([sys.executable, "scripts/m5_4b1c_verify_baseline.py"], cwd=root, check=True)
    subprocess.run([sys.executable, "scripts/m5_4b1a_verify_splits.py", "--root", str(root)], cwd=root, check=True)
    config = root / "configs/m5_4b2c_hard_selection_protocol.json"
    lock = json.loads((root / "artifacts/m5_4b2c/protocol_lock.json").read_text())
    assert lock["config_sha256"] == sha(config)
    assert lock["historical_locks"] == {"canonical_baseline": BASELINE, "combined_split": SPLIT}
    assert lock["feature_schema_sha256"] == hashlib.sha256("\n".join(feature_names()).encode()).hexdigest()
    assert lock["evaluation_api_sha256"] == sha(root / "scripts/m4_4b2_evaluation_api.py")
    body = dict(lock); fingerprint = body.pop("fingerprint")
    assert fingerprint == protocol_fingerprint(body)
    print(json.dumps({"verified": True, "fingerprint": fingerprint, "protocol_preregistered": True}))

if __name__ == "__main__": main()
