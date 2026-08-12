#!/usr/bin/env python3
"""Shared immutable-input and stable-key helpers for M5.4-B3B."""
from __future__ import annotations
import csv, hashlib, json
from pathlib import Path

PROTOCOL = "5472805eddda5a11a67af53a98bf0502cba9817f222caeef0d6997adc3bf7e32"
BASELINE = "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078"
COMBINED = "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"
QUALIFICATION = "7cebc5293f1a435b0af380e5e78405fdaacb0556315e8a6d6a405fc172d1b4b2"
PRE_ABC = "9a0b8f50265920b63d8a0062a3f5a4bba2c367d50a98af754f4756a4c56c27ca"
SPLIT = "63283e5e4590c4d78300ed46dc05287c8f41a837d5cac32b39891d4965dc4cf9"
KEY_FIELDS = ("dataset_id", "group_id", "candidate_id", "assignment_id", "function_signature", "source_topology_hash", "embedded_context_hash", "candidate_topology_hash", "parser_topology_hash", "netlist_sha256")

def sha(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def jsonl(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")

def write_csv(path: Path, rows, fields=None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    fields = fields or (list(rows[0]) if rows else [])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def flatten_formal(root: Path):
    groups = jsonl(root / "artifacts/m5_4b3a2/d3_formal_manifest.jsonl")
    return groups, [{**candidate, "group_id": group["group_id"], "family": group["family"], "regime": group["regime"], "dataset_id": group["dataset_id"]} for group in groups for candidate in group["candidates"]]

def key(row):
    return tuple(str(row[field]) for field in KEY_FIELDS)

def historical_lock_checks(root: Path):
    from m5_4b3a2_lock_and_verify import verify_pre, verify_split
    protocol = json.loads((root / "artifacts/m5_4b2c/protocol_lock.json").read_text())
    baseline = json.loads((root / "artifacts/m5_4b1c/canonical_proxy_baseline_lock.json").read_text())
    qualification = json.loads((root / "artifacts/m5_4b3a1/generator_v3_qualification_lock.json").read_text())
    return {
        "b2c_protocol": protocol["fingerprint"] == PROTOCOL,
        "canonical_baseline": baseline["fingerprint"] == BASELINE,
        "combined_split": baseline["split_lock"] == COMBINED,
        "generator_qualification": qualification["fingerprint"] == QUALIFICATION,
        "d3_pre_abc": verify_pre() == PRE_ABC,
        "d3_split": verify_split() == SPLIT,
    }
