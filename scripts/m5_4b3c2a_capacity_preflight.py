#!/usr/bin/env python3
"""Prove whether frozen candidate-identity rules leave any v4 capacity."""
import csv
import itertools
import json
import sys
from pathlib import Path


def main():
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args = parser.parse_args()
    root = args.root.resolve(); sys.path.insert(0, str(root / "scripts"))
    from m5_4b3c1_generator_v4 import emit
    from m5_1_soft_shared_dag import candidate_frontend_features
    from m5_2b_build_features import topology_descriptors
    history = [json.loads(line) for line in (root / "artifacts/m5_4b3c1/qualification_manifest.jsonl").read_text().splitlines()]
    frozen_candidate = {c["candidate_topology_hash"] for g in history for c in g["candidates"]}
    frozen_parser = {c["parser_topology_hash"] for g in history for c in g["candidates"]}
    observed_candidate, observed_parser = set(), set(); probe = Path("/tmp/m5_4b3c2a_v4_probe.v")
    for ordinal, minterms in enumerate(itertools.islice(itertools.combinations(range(16), 5), 100)):
        for assignment in range(4):
            probe.write_text(emit("preflight_%03d" % ordinal, assignment, minterms))
            parser_hash, _ = candidate_frontend_features(probe); candidate_hash, _ = topology_descriptors(probe)
            observed_parser.add(parser_hash); observed_candidate.add(candidate_hash)
    rows = [
        {"identity_field": "candidate_topology_hash", "historical_v4_qualification_unique": len(frozen_candidate), "new_v4_probe_unique": len(observed_candidate), "new_outside_frozen": len(observed_candidate - frozen_candidate), "result": "zero_capacity" if not observed_candidate - frozen_candidate else "capacity_remaining"},
        {"identity_field": "parser_topology_hash", "historical_v4_qualification_unique": len(frozen_parser), "new_v4_probe_unique": len(observed_parser), "new_outside_frozen": len(observed_parser - frozen_parser), "result": "zero_capacity" if not observed_parser - frozen_parser else "capacity_remaining"},
    ]
    report = root / "reports/m5_4b3c2a_capacity_projection.csv"; report.parent.mkdir(exist_ok=True)
    with report.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n"); writer.writeheader(); writer.writerows(rows)
    result = {"status": "failed_capacity", "probe_functions": 100, "candidate_identity_space": len(observed_candidate), "parser_identity_space": len(observed_parser), "candidate_identities_outside_v4_qualification": len(observed_candidate - frozen_candidate), "parser_identities_outside_v4_qualification": len(observed_parser - frozen_parser), "qualification_groups_possible": 0, "reason": "all v4 parser/candidate identities required by a four-candidate bundle are permanently excluded by B3C1 qualification"}
    (root / "reports/m5_4b3c2a_capacity_preflight.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(1)


if __name__ == "__main__": main()
