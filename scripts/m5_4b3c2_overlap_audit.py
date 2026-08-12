#!/usr/bin/env python3
"""Read-only D4 identity audit. A failed audit must never trigger replacement."""
import csv
import json
from collections import Counter
from pathlib import Path

GROUP_FIELDS = ("function_signature", "source_topology_hash", "embedded_context_hash", "group_identity")
CANDIDATE_FIELDS = ("candidate_topology_hash", "parser_topology_hash", "netlist_sha256")


def read_manifest(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def values(groups, field):
    if field in GROUP_FIELDS:
        return {g[field] for g in groups if g.get(field)}
    return {c[field] for g in groups for c in g.get("candidates", []) if c.get(field)}


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    out = root / "artifacts/m5_4b3c2"
    reports = root / "reports"
    formal = read_manifest(out / "d4_formal_manifest.jsonl")
    pilot = read_manifest(out / "d4_pilot_manifest.jsonl")

    # Deliberately enumerate the frozen registry roots.  Telemetry and report
    # copies are evidence, not independent identity-registry members.
    registry_roots = (
        "artifacts/m4_4b1/benchmark_manifest.jsonl",
        "artifacts/m4_4b1/pilot_manifest.jsonl",
        "artifacts/m4_4c1/replication_manifest.jsonl",
        "artifacts/m5_0a/benchmark_manifest.jsonl",
        "artifacts/m5_0b/benchmark_manifest.jsonl",
        "artifacts/m5_0b_invalid_v1/benchmark_manifest.jsonl",
        "artifacts/m5_0b_v2/benchmark_manifest.jsonl",
        "artifacts/m5_3a/fresh_manifest.jsonl",
        "artifacts/m5_3a/pilot_manifest.jsonl",
        "artifacts/m5_4b1/d2_manifest.jsonl",
        "artifacts/m5_4b1/pilot_manifest.jsonl",
        "artifacts/m5_4b3a1/qualification_manifest.jsonl",
        "artifacts/m5_4b3a2/d3_pilot_manifest.jsonl",
        "artifacts/m5_4b3a2/d3_formal_manifest.jsonl",
        "artifacts/m5_4b3c1/qualification_manifest.jsonl",
    )
    history_paths = [root / path for path in registry_roots if (root / path).exists()]
    history = [(str(path.relative_to(root)), read_manifest(path)) for path in history_paths]
    rows = []
    failures = []
    for scope, current, peers in (("formal", formal, [("pilot", pilot), *history]),
                                  ("pilot", pilot, history)):
        # Only group identity and candidate stable keys are required to be
        # internally unique. Structural template hashes may intentionally recur
        # among candidates and are audited against history below.
        for field in (*GROUP_FIELDS, *CANDIDATE_FIELDS):
            current_values = values(current, field)
            expected = len(current) if field in GROUP_FIELDS else len(current) * 4
            duplicate_count = field in GROUP_FIELDS and len(current_values) != expected
            row = {
                "scope": scope,
                "peer": "internal",
                "identity_field": field,
                "current_values": len(current_values),
                "peer_values": len(current_values),
                "overlap": expected - len(current_values),
                "result": "fail" if duplicate_count else "pass",
            }
            rows.append(row)
            if duplicate_count:
                failures.append(row)
            for peer_name, peer in peers:
                overlap = len(current_values & values(peer, field))
                row = {
                    "scope": scope,
                    "peer": peer_name,
                    "identity_field": field,
                    "current_values": len(current_values),
                    "peer_values": len(values(peer, field)),
                    "overlap": overlap,
                    "result": "fail" if overlap else "pass",
                }
                rows.append(row)
                if overlap:
                    failures.append(row)
    write_csv(reports / "m5_4b3c2_overlap_audit.csv", rows)
    write_csv(reports / "m5_4b3c2_overlap_audit_failures.csv", failures or [{**rows[0], "peer": "none", "overlap": 0, "result": "pass"}])
    result = {
        "status": "failed_integrity" if failures else "passed",
        "formal_groups": len(formal),
        "formal_candidates": len(formal) * 4,
        "pilot_groups": len(pilot),
        "historical_manifest_count": len(history),
        "failure_count": len(failures),
        "rule": "all frozen identity fields require zero historical, pilot/formal, and internal overlap",
    }
    (reports / "m5_4b3c2_overlap_audit_status.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
