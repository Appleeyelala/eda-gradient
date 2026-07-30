#!/usr/bin/env python3
"""Run M1 as a consistency check on selected M2 candidates."""

import argparse
import json
import os
from pathlib import Path

import yaml

from m0_check_cec import classify
from m2_run_candidates import logged, require_command


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--abc", type=Path, required=True)
    parser.add_argument("--python", default=os.environ.get("M2_PYTHON", "python3"))
    args = parser.parse_args()
    root = args.root.resolve()
    with args.config.open() as handle:
        config = yaml.safe_load(handle)
    selection = json.loads((root / "artifacts/m2/m1_selection.json").read_text())
    results = []
    output_root = root / "artifacts/m2/m1_validation"
    log_root = root / "logs/m2/m1_validation"
    for candidate_id in selection["candidate_ids"]:
        mapping = root / "artifacts/m2/mapping" / candidate_id
        topology = mapping / "topology" / (candidate_id + ".json")
        matches = mapping / "matches" / (candidate_id + ".json")
        eligibility = mapping / "covering.json"
        action_graph = output_root / "action_graphs" / (candidate_id + ".json")
        require_command([args.python, root / "scripts/m1_build_action_graph.py",
                         "--topology", topology, "--matches", matches,
                         "--eligibility", eligibility, "--output", action_graph],
                        log_root / candidate_id / "action_graph")
        for seed in config["m1_seeds"]:
            prefix = "seed_{}".format(seed)
            train = output_root / "training" / candidate_id / (prefix + ".json")
            covering = output_root / "coverings" / candidate_id / (prefix + ".json")
            netlist = output_root / "netlists" / candidate_id / (prefix + ".v")
            train_log = log_root / candidate_id / (prefix + ".jsonl")
            require_command([args.python, root / "scripts/m1_soft_dp.py",
                             "--action-graph", action_graph, "--config", root / "configs/m1_config.yaml",
                             "--seed", str(seed), "--log", train_log, "--summary", train,
                             "--covering", covering, "--netlist", netlist],
                            log_root / candidate_id / (prefix + "_train"))
            data = json.loads(train.read_text())
            original = mapping / "aiger" / (candidate_id + ".aig")
            process, _ = logged([args.abc, "-c", "cec -n {} {}".format(original, netlist)],
                                log_root / candidate_id / (prefix + "_cec"))
            decision = classify(process.stdout, process.stderr, process.returncode)
            cec_path = output_root / "cec" / candidate_id / (prefix + ".json")
            cec_path.parent.mkdir(parents=True, exist_ok=True)
            cec_path.write_text(json.dumps(decision, indent=2, sort_keys=True) + "\n")
            recovered = abs(data["hardened_area"] - data["oracle_area"]) <= 1e-9
            row = {"candidate_id": candidate_id, "seed": seed,
                   "m0_area": data["oracle_area"], "m1_area": data["hardened_area"],
                   "recovered": recovered, "cec": decision["equivalent"]}
            results.append(row)
            if not recovered or not decision["equivalent"]:
                raise RuntimeError("M1 validation failed for {} seed {}".format(candidate_id, seed))
    (output_root / "results.json").parent.mkdir(parents=True, exist_ok=True)
    (output_root / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"runs": len(results), "recovered": sum(row["recovered"] for row in results),
                      "cec": sum(row["cec"] for row in results)}, sort_keys=True))


if __name__ == "__main__":
    main()
