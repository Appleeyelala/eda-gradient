#!/usr/bin/env python3
"""Fail-closed verifier for the B3A1 generator qualification lock."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from m5_2b_build_features import feature_names
from m5_4b3a1_generator_v3 import load_registry

BASELINE = "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078"
SPLIT = "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"
PROTOCOL = "5472805eddda5a11a67af53a98bf0502cba9817f222caeef0d6997adc3bf7e32"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True)
    root = parser.parse_args().root.resolve()
    subprocess.run([sys.executable, "scripts/m5_4b2c_verify_protocol.py"], cwd=root, check=True)
    artifact = root / "artifacts/m5_4b3a1"
    lock_path = artifact / "generator_v3_qualification_lock.json"
    assert lock_path.is_file(), "missing qualification lock"
    lock = json.loads(lock_path.read_text())
    body = dict(lock); actual = body.pop("fingerprint")
    assert actual == fingerprint(body), "qualification lock fingerprint mismatch"
    assert body["historical_locks"] == {"b2c_protocol": PROTOCOL, "canonical_baseline": BASELINE, "combined_split": SPLIT}
    assert body["config_sha256"] == sha(root / "configs/m5_4b3a1_generator_v3_qualification.json")
    assert body["generator_code_sha256"] == sha(root / "scripts/m5_4b3a1_generator_v3.py")
    assert body["qualification_manifest_sha256"] == sha(artifact / "qualification_manifest.jsonl")
    assert body["qualification_rejections_sha256"] == sha(artifact / "qualification_rejections.jsonl")
    assert body["feature_schema_sha256"] == hashlib.sha256("\n".join(feature_names()).encode()).hexdigest()
    groups = [json.loads(line) for line in (artifact / "qualification_manifest.jsonl").read_text().splitlines() if line]
    candidates = [candidate for group in groups for candidate in group["candidates"]]
    assert len(groups) == 100 and len(candidates) == 400
    assert all(group["status"] == "generator_qualification_only" and not group["eligible_for_training"] and not group["eligible_for_evaluation"] and not group["eligible_for_formal_d3"] for group in groups)
    assert len({candidate["candidate_topology_hash"] for candidate in candidates}) == 400
    assert len({candidate["parser_topology_hash"] for candidate in candidates}) == 400
    assert all(len(group["candidates"]) == 4 for group in groups)
    assert not (root / "artifacts/m5_4b3a/d3_formal_manifest.jsonl").exists()
    assert not (root / "artifacts/m5_4b3a/d3_pre_abc_lock.json").exists()
    assert not (root / "artifacts/m5_4b3a/d3_split_lock.json").exists()
    # B3A1's zero-label gate applies to its own qualification scope. Later
    # phases may legitimately carry a pre-ABC *lock*, which is not an ABC row.
    forbidden = [path for path in (root / "artifacts/m5_4b3a1").glob("**/*") if any(token in path.name.lower() for token in ("mapped", "prediction", "gradient")) or ("abc" in path.name.lower() and "lock" not in path.name.lower())]
    assert not forbidden, f"zero-label/model gate failed: {forbidden}"
    print(json.dumps({"verified": True, "fingerprint": actual, "qualification_groups": 100, "qualification_candidates": 400, "formal_D3": False, "ABC_labels": 0, "model_rows": 0, "gradient_rows": 0}))


if __name__ == "__main__":
    main()
