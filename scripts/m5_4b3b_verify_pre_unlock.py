#!/usr/bin/env python3
"""Verify all B3B immutable inputs before any explicit mapping unlock."""
from __future__ import annotations
import argparse, json
from collections import Counter
from pathlib import Path
from m5_4b3b_common import *

FORBIDDEN = {"abc_mapped_area", "mapped_cells", "abc_winner", "abc_rank", "regret", "proxy_score", "proxy_choice", "predictor_score", "challenger_probability", "gradient_logits", "gradient_choice"}

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args = parser.parse_args()
    root = args.root.resolve(); groups, candidates = flatten_formal(root); checks = historical_lock_checks(root)
    candidate_hashes = all(sha(root / row["netlist_path"]) == row["netlist_sha256"] for row in candidates)
    schedule = Counter((group["family"], group["regime"]) for group in groups)
    gates = {
        **checks, "formal_groups": len(groups) == 600, "formal_candidates": len(candidates) == 2400,
        "stable_keys_unique": len({key(row) for row in candidates}) == 2400,
        "candidate_artifact_hashes": candidate_hashes,
        "assignments": all(sorted(row["assignment_id"] for row in candidates if row["group_id"] == group["group_id"]) == [0,1,2,3] for group in groups),
        "family_schedule": set(Counter(g["family"] for g in groups).values()) == {75},
        "regime_schedule": set(Counter(g["regime"] for g in groups).values()) == {100},
        "txr_schedule": all(count in {12,13} for count in schedule.values()) and len(schedule) == 48,
        "legal_parser_reference_cec": all(row["legal_extraction"] and row["parser_ok"] and row["candidate_reference_cec"] for row in candidates),
        "no_label_fields": all(not (set(row) & FORBIDDEN) for row in candidates),
        "pilot_excluded": not any("pilot" in row["candidate_id"] for row in candidates),
        "invalid_attempts_excluded": not any(token in row["candidate_id"].lower() for row in candidates for token in ("qual", "v1", "v2", "32454")),
    }
    old_gate = json.loads((root / "reports/m5_4b3a2_zero_label_gate.json").read_text())
    gates["zero_label_before_unlock"] = all(old_gate[name] == 0 for name in ("formal_ABC_label_count", "mapped_BLIF_count", "mapped_CEC_count", "prediction_rows", "predictor_model_artifacts", "gradient_rows", "gradient_artifacts"))
    rows = [{"check": name, "passed": value} for name, value in gates.items()]
    write_json(root / "reports/m5_4b3b_pre_unlock_audit.json", {"pre_unlock_status": "passed" if all(gates.values()) else "failed", "mapping_input_candidates": len(candidates), "formal_abc_label_count": 0, "checks": gates})
    write_csv(root / "reports/m5_4b3b_pre_unlock_candidate_status.csv", [{"candidate_id": r["candidate_id"], "group_id": r["group_id"], "stable_key_sha256": digest(key(r)), "eligible_for_mapping": all(gates.values())} for r in candidates])
    if not all(gates.values()): raise SystemExit("pre-unlock audit failed: " + ", ".join(name for name, value in gates.items() if not value))
    print(json.dumps({"pre_unlock_status": "passed", "mapping_input_candidates": len(candidates)}))
if __name__ == "__main__": main()
