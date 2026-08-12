#!/usr/bin/env python3
"""Create the immutable interpretation lock for a passed v3 qualification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from m5_2b_build_features import feature_names


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    root = Path(__file__).parents[1]
    artifact = root / "artifacts/m5_4b3a1"
    report = root / "reports"
    required = [artifact / "qualification_manifest.jsonl", artifact / "qualification_rejections.jsonl", report / "m5_4b3a1_identity_collapse_audit.csv", report / "m5_4b3a1_capacity_projection.csv", report / "m5_4b3a1_family_regime_capacity.csv"]
    assert all(path.is_file() for path in required)
    body = {
        "stage": "M5.4-B3A1 D3 Structural-Identity Generator Recovery",
        "generator_version": "v3",
        "historical_locks": {"b2c_protocol": "5472805eddda5a11a67af53a98bf0502cba9817f222caeef0d6997adc3bf7e32", "canonical_baseline": "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078", "combined_split": "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"},
        "config_sha256": sha(root / "configs/m5_4b3a1_generator_v3_qualification.json"),
        "generator_code_sha256": sha(root / "scripts/m5_4b3a1_generator_v3.py"),
        "identity_schema_sha256": hashlib.sha256("function_signature\nsource_topology_hash\nembedded_context_hash\ncandidate_topology_hash\nparser_topology_hash\nnetlist_sha256".encode()).hexdigest(),
        "parser_topology_implementation_sha256": sha(root / "scripts/m5_1_soft_shared_dag.py"),
        "historical_registry_sha256": sha(root / "reports/m5_4b3a_invalid_attempt_inventory.csv"),
        "v1_v2_invalid_inventory_sha256": sha(root / "reports/m5_4b3a_invalid_attempt_status.json"),
        "qualification_seed": 5502026,
        "qualification_manifest_sha256": sha(artifact / "qualification_manifest.jsonl"),
        "qualification_rejections_sha256": sha(artifact / "qualification_rejections.jsonl"),
        "collision_audit_sha256": sha(report / "m5_4b3a1_identity_collapse_audit.csv"),
        "capacity_report_sha256": sha(report / "m5_4b3a1_capacity_projection.csv"),
        "family_regime_capacity_sha256": sha(report / "m5_4b3a1_family_regime_capacity.csv"),
        "feature_schema_sha256": hashlib.sha256("\n".join(feature_names()).encode()).hexdigest(),
        "qualification_groups": 100, "qualification_candidates": 400,
        "legal_parser_reference_cec": "400/400", "historical_overlap": 0,
        "projected_620_groups_wall_seconds": 120.3224,
        "zero_counts": {"formal_d3_manifest": 0, "formal_d3_groups": 0, "formal_abc_labels": 0, "mapped_blif": 0, "mapped_cec": 0, "predictor_rows": 0, "gradient_rows": 0, "d3_splits": 0},
        "same_master_seed": True, "same_generator_semantics": False, "v1_v2_outputs_reused": False,
    }
    body["fingerprint"] = fingerprint(body)
    (artifact / "generator_v3_qualification_lock.json").write_text(json.dumps(body, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"fingerprint": body["fingerprint"]}))


if __name__ == "__main__":
    main()
