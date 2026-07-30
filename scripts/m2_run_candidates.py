#!/usr/bin/env python3
"""Run the fixed M0/mockturtle/ABC pipeline for M2 candidates."""

import argparse
import csv
import json
import os
import shlex
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import yaml

from m0_check_cec import classify
from m2_common import (RESULT_FIELDS, blif_cells_and_area, config_fingerprint,
                       load_areas, sha256_file, topology_metrics)


def logged(command, prefix):
    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    prefix.with_suffix(".command.txt").write_text(shlex.join([str(x) for x in command]) + "\n")
    start = time.monotonic()
    process = subprocess.run([str(x) for x in command], text=True, capture_output=True)
    elapsed = time.monotonic() - start
    prefix.with_suffix(".stdout.log").write_text(process.stdout)
    prefix.with_suffix(".stderr.log").write_text(process.stderr)
    prefix.with_suffix(".status.json").write_text(json.dumps({
        "exit_code": process.returncode, "runtime_seconds": elapsed,
    }, indent=2, sort_keys=True) + "\n")
    return process, elapsed


def require_command(command, prefix):
    process, elapsed = logged(command, prefix)
    if process.returncode != 0:
        raise RuntimeError("command failed ({}): {}".format(
            process.returncode, shlex.join([str(x) for x in command])))
    return process, elapsed


def strict_cec(abc, library, original, mapped, prefix, output):
    command = [abc, "-c", "read_library {}; cec -n {} {}".format(
        library, original, mapped)]
    process, elapsed = logged(command, prefix)
    decision = classify(process.stdout, process.stderr, process.returncode)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(decision, indent=2, sort_keys=True) + "\n")
    if not decision["equivalent"]:
        raise RuntimeError("strict CEC failed: {} vs {} ({})".format(
            original, mapped, decision["status"]))
    return elapsed


def count_selected_cells(covering):
    cells = {}
    for item in covering["expanded_selections"]:
        selection = item["selection"]
        if selection["kind"] in ("match", "inv"):
            cell = selection["cell_name"]
            cells[cell] = cells.get(cell, 0) + 1
    return cells


def run_one(row, root, config, fingerprint, mapper, abc, python, areas, references):
    candidate_id = row["candidate_id"]
    group_id = row["group_id"]
    started = time.monotonic()
    artifact = root / "artifacts/m2/mapping" / candidate_id
    log_root = root / "logs/m2/candidates" / candidate_id
    for directory in (artifact / "aiger", artifact / "topology", artifact / "cuts",
                      artifact / "matches", artifact / "mockturtle", artifact / "netlists",
                      artifact / "abc", artifact / "cec", log_root):
        directory.mkdir(parents=True, exist_ok=True)
    aag = root / row["aiger_path"]
    reference = root / references[group_id]
    result = {field: None for field in RESULT_FIELDS}
    result.update({
        "group_id": group_id, "candidate_id": candidate_id,
        "config_sha256": fingerprint, "status": "failed", "failure_reason": None,
        "aiger_sha256": sha256_file(aag), "truth_table_hex": row["truth_table_hex"],
    })
    try:
        mock_verilog = artifact / "netlists" / (candidate_id + "_mockturtle.v")
        require_command([
            mapper, "--input-aiger", aag, "--case-id", candidate_id,
            "--genlib", root / config["library"], "--artifact-root", artifact,
            "--mock-verilog", mock_verilog,
        ], log_root / "extract")

        binary_aig = artifact / "aiger" / (candidate_id + ".aig")
        topology_path = artifact / "topology" / (candidate_id + ".json")
        matches_path = artifact / "matches" / (candidate_id + ".json")
        cuts_path = artifact / "cuts" / (candidate_id + ".json")
        topology = json.loads(topology_path.read_text())
        metrics = topology_metrics(topology)
        if not metrics["tree_like"]:
            raise RuntimeError("mockturtle-read topology is not tree-like")
        if topology["truth_table_hex"].lower().lstrip("0") != row["truth_table_hex"].lower().lstrip("0"):
            raise RuntimeError("truth table changed after AIGER read")

        covering_path = artifact / "covering.json"
        m0_netlist = artifact / "netlists" / (candidate_id + "_m0.v")
        require_command([
            python, root / "scripts/m0_hard_dp.py", candidate_id, topology_path,
            matches_path, covering_path, m0_netlist, "--sharing-policy", "reject",
        ], log_root / "hard_dp")
        covering = json.loads(covering_path.read_text())
        if not covering["m1_eligible"] or covering["has_repeated_counting"]:
            raise RuntimeError("hard DP did not confirm tree-only eligibility")

        elapsed = 0.0
        elapsed += strict_cec(abc, root / config["library"], reference, binary_aig,
                              log_root / "reference_cec", artifact / "cec/reference.json")
        elapsed += strict_cec(abc, root / config["library"], binary_aig, m0_netlist,
                              log_root / "m0_cec", artifact / "cec/m0.json")

        mock_blif = artifact / "netlists" / (candidate_id + "_mockturtle.blif")
        require_command([abc, "-c", "read_library {}; read_verilog -m {}; write_blif {}".format(
            root / config["library"], mock_verilog, mock_blif)], log_root / "mockturtle_convert")
        elapsed += strict_cec(abc, root / config["library"], binary_aig, mock_blif,
                              log_root / "mockturtle_cec", artifact / "cec/mockturtle.json")

        abc_results = {}
        for flow in ("fixed", "reference"):
            script = config["abc_fixed_script"] if flow == "fixed" else config["abc_reference_script"]
            out_blif = artifact / "abc" / (flow + ".blif")
            out_verilog = artifact / "abc" / (flow + ".v")
            command = "read_library {}; read {}; print_stats; {}; print_stats; print_gates; write_verilog {}; write_blif {}".format(
                root / config["library"], binary_aig, script, out_verilog, out_blif)
            _, mapping_elapsed = require_command([abc, "-c", command], log_root / ("abc_" + flow))
            elapsed += mapping_elapsed
            elapsed += strict_cec(abc, root / config["library"], binary_aig, out_blif,
                                  log_root / ("abc_" + flow + "_cec"),
                                  artifact / "cec" / ("abc_" + flow + ".json"))
            cells, area = blif_cells_and_area(out_blif, areas)
            abc_results[flow] = {"cells": cells, "area": area}

        cuts = json.loads(cuts_path.read_text())
        matches = json.loads(matches_path.read_text())
        mock = json.loads((artifact / "mockturtle" / (candidate_id + ".json")).read_text())
        result.update({
            "status": "ok", "failure_reason": "", "pi_count": topology["pis"],
            "po_count": topology["pos"], "aig_nodes": topology["aig_nodes"],
            "depth": metrics["depth"], "edge_count": metrics["edge_count"],
            "tree_like": metrics["tree_like"],
            "structural_signature": metrics["structural_signature"],
            "cut_count": cuts["mapping_candidate_cuts"],
            "match_count": len(matches["matches"]),
            "selected_cells": count_selected_cells(covering),
            "m0_area": covering["tree_expanded_area"],
            "mockturtle_area": mock["area"], "mockturtle_cells": mock["cells"],
            "abc_fixed_area": abc_results["fixed"]["area"],
            "abc_fixed_cells": abc_results["fixed"]["cells"],
            "abc_reference_area": abc_results["reference"]["area"],
            "abc_reference_cells": abc_results["reference"]["cells"],
            "reference_cec": True, "m0_cec": True, "mockturtle_cec": True,
            "abc_fixed_cec": True, "abc_reference_cec": True,
        })
    except Exception as error:
        result["failure_reason"] = str(error)
    result["runtime_seconds"] = time.monotonic() - started
    (artifact / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def encode_csv(row):
    return {key: (json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else value)
            for key, value in row.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--mapper", type=Path, required=True)
    parser.add_argument("--abc", type=Path, required=True)
    parser.add_argument("--python", default=os.environ.get("M2_PYTHON", "python3"))
    parser.add_argument("--jobs", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--candidate-id", action="append", default=[])
    args = parser.parse_args()
    root = args.root.resolve()
    with args.config.open() as handle:
        config = yaml.safe_load(handle)
    fingerprint = config_fingerprint(config, root)
    areas = load_areas(root / config["library_manifest"])
    with (root / "artifacts/m2/candidates.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    all_rows = list(rows)
    if args.candidate_id:
        requested = set(args.candidate_id)
        rows = [row for row in rows if row["candidate_id"] in requested]
        found = {row["candidate_id"] for row in rows}
        if found != requested:
            raise ValueError("unknown candidate IDs: " + ", ".join(sorted(requested - found)))
    if args.limit:
        rows = rows[:args.limit]
    groups = json.loads((root / "artifacts/m2/groups.json").read_text())
    references = {group["group_id"]: next(
        row["source_verilog"] for row in all_rows if row["candidate_id"] == group["reference_candidate"])
        for group in groups if any(row["group_id"] == group["group_id"] for row in rows)}
    jobs = args.jobs or config["parallel_jobs"]
    results = []
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        futures = [executor.submit(run_one, row, root, config, fingerprint,
                                   str(args.mapper), str(args.abc), args.python, areas, references)
                   for row in rows]
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(json.dumps({"candidate": result["candidate_id"], "status": result["status"],
                              "reason": result["failure_reason"]}, sort_keys=True), flush=True)
    results.sort(key=lambda row: row["candidate_id"])
    output = root / "artifacts/m2/results.csv"
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        writer.writerows(encode_csv(row) for row in results)
    summary = {"config_sha256": fingerprint, "candidates": len(results),
               "successful": sum(row["status"] == "ok" for row in results),
               "failed": sum(row["status"] != "ok" for row in results)}
    (root / "artifacts/m2/run_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
