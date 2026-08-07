#!/usr/bin/env python3
"""Verify immutable B1 and C1 locks plus the B2 frozen-evaluation inputs."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m4_4b1_build_benchmark import digest
from m2_common import sha256_file


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); parser.add_argument("--require-predictions", action="store_true")
    args = parser.parse_args(); root = args.root.resolve()
    subprocess.run([sys.executable, str(root / "scripts/m4_4b1_verify_lock.py"), "--root", str(root)], check=True)
    cfg = json.loads((root / "configs/m4_4c1_replication.json").read_text())
    freeze = json.loads((root / "artifacts/m4_4b2/model_freeze.json").read_text())
    if freeze["selected_feature_set"] != "proxy_new_feature_absolute" or freeze["selected_target"] != cfg["frozen_b2"]["target"]:
        raise SystemExit("B2 feature/target freeze mismatch")
    if freeze["alpha"] != cfg["frozen_b2"]["ridge_alpha"] or freeze["gradient"] != cfg["frozen_b2"]["gradient"]:
        raise SystemExit("B2 alpha/gradient freeze mismatch")
    out = root / "artifacts/m4_4c1"; lock = json.loads((out / "replication_lock.json").read_text())
    actual = [{"path":x["path"], "sha256":sha256_file(root / x["path"])} for x in lock["artifacts"]]
    actual.sort(key=lambda x:x["path"])
    fingerprint = digest({"config":lock["config_sha256"], "manifest":lock["manifest_sha256"], "artifacts":actual})
    if actual != lock["artifacts"] or sha256_file(root / "configs/m4_4c1_replication.json") != lock["config_sha256"] or sha256_file(out / "replication_manifest.jsonl") != lock["manifest_sha256"] or fingerprint != lock["fingerprint"]:
        raise SystemExit("C1 replication lock verification failed")
    prediction = out / "prediction_lock.json"
    if args.require_predictions:
        if not prediction.exists(): raise SystemExit("C1 prediction lock is required before mapping")
        p = json.loads(prediction.read_text())
        if p["replication_lock_fingerprint"] != lock["fingerprint"] or p["b2_model_coefficients_hash"] != freeze["model_coefficients_hash"]:
            raise SystemExit("C1 prediction lock does not match frozen inputs")
    print(json.dumps({"verified":True, "b1_lock":"e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f", "replication_lock":lock["fingerprint"], "prediction_lock_verified":args.require_predictions}, sort_keys=True))


if __name__ == "__main__": main()
