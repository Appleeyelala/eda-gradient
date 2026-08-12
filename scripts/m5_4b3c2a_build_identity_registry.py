#!/usr/bin/env python3
"""Build the single immutable historical identity registry from manifest sources."""
import hashlib
import json
from pathlib import Path

SOURCES = (
    ("M4/M4.4", "historical", "artifacts/m4_4b1/benchmark_manifest.jsonl"),
    ("M4/M4.4 pilot", "historical_pilot", "artifacts/m4_4b1/pilot_manifest.jsonl"),
    ("M5.0", "historical", "artifacts/m5_0a/benchmark_manifest.jsonl"),
    ("M5.0 invalid", "invalid", "artifacts/m5_0b_invalid_v1/benchmark_manifest.jsonl"),
    ("D1", "consumed", "artifacts/m5_3a/fresh_manifest.jsonl"),
    ("D1 pilot", "historical_pilot", "artifacts/m5_3a/pilot_manifest.jsonl"),
    ("D2", "consumed", "artifacts/m5_4b1/d2_manifest.jsonl"),
    ("D2 pilot", "historical_pilot", "artifacts/m5_4b1/pilot_manifest.jsonl"),
    ("v3 qualification", "qualification", "artifacts/m5_4b3a1/qualification_manifest.jsonl"),
    ("D3 pilot", "historical_pilot", "artifacts/m5_4b3a2/d3_pilot_manifest.jsonl"),
    ("D3 formal", "consumed", "artifacts/m5_4b3a2/d3_formal_manifest.jsonl"),
    ("v4 qualification", "qualification", "artifacts/m5_4b3c1/qualification_manifest.jsonl"),
    ("invalid D4 identity v1 pilot", "invalid", "artifacts/m5_4b3c2/d4_pilot_manifest.jsonl"),
    ("invalid D4 identity v1 formal", "invalid", "artifacts/m5_4b3c2/d4_formal_manifest.jsonl"),
)
FIELDS = ("function_signature", "source_topology_hash", "embedded_context_hash", "candidate_topology_hash", "parser_topology_hash", "netlist_sha256", "group_identity", "stable_key")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args = parser.parse_args()
    root = args.root.resolve(); out = root / "artifacts/m5_4b3c2a"; out.mkdir(exist_ok=True)
    registry, inventory = [], []
    for stage, status, relative in SOURCES:
        path = root / relative
        if not path.exists():
            inventory.append({"source_stage": stage, "path": relative, "present": False, "rows": 0, "sha256": ""}); continue
        groups = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        manifest_hash = sha(path)
        inventory.append({"source_stage": stage, "path": relative, "present": True, "rows": sum(len(g.get("candidates", [])) for g in groups), "sha256": manifest_hash})
        for group in groups:
            for candidate in group.get("candidates", []):
                row = {field: (candidate.get(field) if field in candidate else group.get(field)) for field in FIELDS}
                row.update({"source_stage": stage, "source_status": status, "dataset_id": group.get("dataset_id"), "group_id": group.get("group_id"), "candidate_id": candidate.get("candidate_id"), "eligibility_status": status, "source_manifest": relative, "source_manifest_hash": manifest_hash})
                row["stable_key"] = row["stable_key"] or (str(row["dataset_id"]) + ":" + str(row["group_id"]) + ":" + str(row["candidate_id"]))
                row["identity_field_missing"] = any(row[field] is None for field in FIELDS)
                row["missing_reason"] = "source_schema_does_not_supply_field" if row["identity_field_missing"] else None
                registry.append(row)
    registry.sort(key=lambda row: (row["source_manifest"], str(row["group_id"]), str(row["candidate_id"])))
    registry_path = out / "historical_identity_registry.jsonl"
    registry_path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in registry))
    inv_path = root / "reports/m5_4b3c2a_registry_source_inventory.csv"; inv_path.parent.mkdir(exist_ok=True)
    import csv
    with inv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(inventory[0]), lineterminator="\n"); writer.writeheader(); writer.writerows(inventory)
    lock = {"schema_version": "identity_registry_v1", "source_inventory_sha256": sha(inv_path), "registry_sha256": sha(registry_path), "registry_rows": len(registry), "source_count": len(inventory), "missing_field_policy": "missing_is_not_clearance_and_is_reported", "source_hashes": {row["path"]: row["sha256"] for row in inventory}}
    lock["fingerprint"] = hashlib.sha256(json.dumps(lock, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    (out / "historical_identity_registry_lock.json").write_text(json.dumps(lock, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"rows": len(registry), "fingerprint": lock["fingerprint"]}))


if __name__ == "__main__": main()
