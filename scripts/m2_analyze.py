#!/usr/bin/env python3
"""Analyze M2 mapping results and write reproducible reports."""

import argparse
import csv
import json
import statistics
from pathlib import Path

import yaml

from m2_common import RESULT_FIELDS, spearman


JSON_FIELDS = {"selected_cells", "mockturtle_cells", "abc_fixed_cells", "abc_reference_cells"}
INT_FIELDS = {"pi_count", "po_count", "aig_nodes", "depth", "edge_count", "cut_count", "match_count"}
FLOAT_FIELDS = {"m0_area", "mockturtle_area", "abc_fixed_area", "abc_reference_area", "runtime_seconds"}
BOOL_FIELDS = {"tree_like", "reference_cec", "m0_cec", "mockturtle_cec", "abc_fixed_cec", "abc_reference_cec"}


def read_results(path):
    rows = []
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            for field in JSON_FIELDS:
                row[field] = json.loads(row[field]) if row[field] else None
            for field in INT_FIELDS:
                row[field] = int(row[field]) if row[field] else None
            for field in FLOAT_FIELDS:
                row[field] = float(row[field]) if row[field] else None
            for field in BOOL_FIELDS:
                row[field] = row[field].lower() == "true" if row[field] else None
            rows.append(row)
    return rows


def group_analysis(rows, tolerance):
    output = []
    for group_id in sorted({row["group_id"] for row in rows}):
        group = sorted((row for row in rows if row["group_id"] == group_id),
                       key=lambda row: row["candidate_id"])
        areas = [row["abc_fixed_area"] for row in group]
        ref_areas = [row["abc_reference_area"] for row in group]
        best, worst = min(areas), max(areas)
        best_ids = [row["candidate_id"] for row in group if abs(row["abc_fixed_area"] - best) <= tolerance]
        worst_ids = [row["candidate_id"] for row in group if abs(row["abc_fixed_area"] - worst) <= tolerance]
        min_nodes = min(row["aig_nodes"] for row in group)
        min_node_ids = [row["candidate_id"] for row in group if row["aig_nodes"] == min_nodes]
        gap = worst - best
        ref_gap = max(ref_areas) - min(ref_areas)
        output.append({
            "group_id": group_id, "candidate_count": len(group),
            "unique_topologies": len({row["structural_signature"] for row in group}),
            "unique_mapped_areas": len({round(area, 12) for area in areas}),
            "best_area": best, "worst_area": worst, "absolute_gap": gap,
            "relative_gap": gap / best if best else None,
            "best_candidates": best_ids, "worst_candidates": worst_ids,
            "minimum_node_count": min_nodes, "minimum_node_candidates": min_node_ids,
            "minimum_node_is_area_optimal": bool(set(min_node_ids) & set(best_ids)),
            "node_count_area_spearman": spearman(
                [row["aig_nodes"] for row in group], areas),
            "cut_count_min": min(row["cut_count"] for row in group),
            "cut_count_max": max(row["cut_count"] for row in group),
            "match_count_min": min(row["match_count"] for row in group),
            "match_count_max": max(row["match_count"] for row in group),
            "abc_reference_gap": ref_gap,
        })
    return output


def select_m1(groups, count):
    gaps = [group for group in groups if group["absolute_gap"] > 1e-9]
    gaps.sort(key=lambda group: (-group["absolute_gap"], group["group_id"]))
    if len(gaps) < count:
        raise RuntimeError("only {} nonzero-gap groups; need {} for M1 validation".format(len(gaps), count))
    selection = []
    for group in gaps[:count]:
        selection.extend([group["best_candidates"][0], group["worst_candidates"][0]])
    return {"selection_rule": "top absolute ABC fixed gap; best/worst IDs with lexical tie-break",
            "group_ids": [group["group_id"] for group in gaps[:count]],
            "candidate_ids": selection}


def write_group_csv(path, groups):
    fields = list(groups[0])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for group in groups:
            writer.writerow({key: json.dumps(value, sort_keys=True) if isinstance(value, list) else value
                             for key, value in group.items()})


def cell_text(cells):
    if not cells:
        return "none"
    return ", ".join("{} x{}".format(cell, count) for cell, count in sorted(cells.items()))


def write_reports(root, rows, groups, summary, m1_rows):
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    method = """# M2 Method

M2 generated deterministic Boolean ASTs in three predeclared families: common-factor AND-over-OR, its OR-over-AND dual, and MUX SOP decompositions. Each AST was exhaustively simulated, serialized as ASCII AIGER, read by mockturtle, filtered for internal fanout at most one, assigned an ID-independent structural signature, and compared with its group reference by strict ABC CEC. Candidate inclusion never used mapped area.

All candidates used the unchanged M0 ASAP7 research subset, 3-feasible cuts, cut limit 16, NP phase matching, and inverter area 0.04. The primary metric is ABC fixed-flow area from mapped BLIF gate records. M0 hard DP and mockturtle emap are independent consistency measurements. ABC reference flow adds the previously fixed balance/rewrite/refactor sequence and is secondary.
"""
    (reports / "m2_method.md").write_text(method)

    result_lines = ["# M2 Results", "", "| Metric | Value |", "|---|---:|",
                    "| Boolean-function groups | {} |".format(summary["groups"]),
                    "| Valid topology candidates | {} |".format(summary["candidates"]),
                    "| Nonzero fixed-area gap groups | {} ({:.1%}) |".format(summary["gap_groups"], summary["gap_group_fraction"]),
                    "| Gap at least 0.04 | {} ({:.1%}) |".format(summary["unit_gap_groups"], summary["unit_gap_fraction"]),
                    "| Relative gap over 5% | {} ({:.1%}) |".format(summary["relative_gap_groups"], summary["relative_gap_fraction"]),
                    "| Maximum absolute gap | {:.6g} |".format(summary["maximum_gap"]),
                    "| Median absolute gap | {:.6g} |".format(summary["median_gap"]),
                    "| Global node/area Spearman | {} |".format(summary["global_spearman"]),
                    "| Node-count ordering errors | {} ({:.1%}) |".format(summary["node_order_errors"], summary["node_order_error_fraction"]),
                    "| Reference-flow nonzero gaps | {} |".format(summary["reference_gap_groups"]), ""]
    result_lines += ["Complete candidate and group data are in `artifacts/m2/results.csv` and `artifacts/m2/group_results.csv`."]
    (reports / "m2_results.md").write_text("\n".join(result_lines) + "\n")

    by_id = {row["candidate_id"]: row for row in rows}
    interesting = []
    node_errors = [group for group in groups if not group["minimum_node_is_area_optimal"]]
    interesting.extend(node_errors[:2])
    interesting.extend(sorted(groups, key=lambda group: (-group["absolute_gap"], group["group_id"]))[:2])
    no_gap = next((group for group in groups if group["absolute_gap"] <= 1e-9), None)
    if no_gap:
        interesting.append(no_gap)
    unique = []
    for group in interesting:
        if group["group_id"] not in [item["group_id"] for item in unique]:
            unique.append(group)
    case_lines = ["# M2 Case Studies", ""]
    for group in unique[:5]:
        candidate_ids = []
        for candidate_id in (group["best_candidates"][:1] + group["worst_candidates"][:1] + group["minimum_node_candidates"][:1]):
            if candidate_id not in candidate_ids:
                candidate_ids.append(candidate_id)
        case_lines += ["## {}".format(group["group_id"]), "",
                       "Gap `{:.6g}`; minimum-node candidate is{} area-optimal.".format(
                           group["absolute_gap"], "" if group["minimum_node_is_area_optimal"] else " not"), "",
                       "| Candidate | Nodes | Cuts | Matches | M0 | mockturtle | ABC fixed | ABC reference | Fixed cells |",
                       "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for candidate_id in candidate_ids:
            row = by_id[candidate_id]
            case_lines.append("| {} | {} | {} | {} | {:.6g} | {:.6g} | {:.6g} | {:.6g} | {} |".format(
                candidate_id, row["aig_nodes"], row["cut_count"], row["match_count"], row["m0_area"],
                row["mockturtle_area"], row["abc_fixed_area"], row["abc_reference_area"], cell_text(row["abc_fixed_cells"])))
        case_lines.append("")
    (reports / "m2_case_studies.md").write_text("\n".join(case_lines) + "\n")

    limitations = """# M2 Limitations

The experiment uses a small controlled GENLIB rather than production PPA, a fixed cut size of three, single-output tree-like AIGs, and deterministic algebraic fixture families. Polarity variants increase functional coverage but are not a substitute for an industrial benchmark distribution. ABC reference flow deliberately changes topology, so it is not a fixed-topology oracle. M1 validation is restricted to a selected consistency subset and does not optimize across topologies.

M2 does not implement or validate an e-graph, joint topology probabilities, shared-DAG cost, SmoothE integration, delay, placement, routing, or any M3 algorithm.
"""
    (reports / "m2_limitations.md").write_text(limitations)

    recovery = sum(row.get("recovered", False) and row.get("cec", False) for row in m1_rows)
    summary_lines = ["# M2 Summary", "",
        "1. Generated {} distinct Boolean functions and {} valid topologies.".format(summary["groups"], summary["candidates"]),
        "2. Equivalence was checked first by exhaustive truth tables and then by strict ABC CEC against each group reference; all accepted candidates passed.",
        "3. Topologies were distinguished after mockturtle read using an ID-independent, phase-aware recursive AIG signature; every group has six unique signatures.",
        "4. {} of {} groups ({:.1%}) have a nonzero ABC fixed-flow area gap.".format(summary["gap_groups"], summary["groups"], summary["gap_group_fraction"]),
        "5. Maximum gap is {:.6g}; median group gap is {:.6g}.".format(summary["maximum_gap"], summary["median_gap"]),
        "6. Global node-count/area Spearman is {}; node count ranks the optimum incorrectly in {} groups ({:.1%}), so it is{} a reliable mapped-area substitute under the preregistered criterion.".format(summary["global_spearman"], summary["node_order_errors"], summary["node_order_error_fraction"], "" if summary["node_order_errors"] == 0 else " not"),
        "7. Gap groups change the available cut/match counts and selected compound-cell coverings; detailed examples are in `m2_case_studies.md`.",
        "8. ABC reference rewriting leaves a nonzero gap in {} groups.".format(summary["reference_gap_groups"]),
        "9. M1 recovered the candidate-specific M0 optimum and passed strict CEC in {}/{} selected runs.".format(recovery, len(m1_rows)),
        "10. The preregistered evidence gate for considering M3 is {}.".format("met" if summary["m3_gate_met"] else "not met"),
        "11. M2 does not prove gradients can choose among topologies or generalize beyond this library, cut setting, and deterministic function family.",
        "12. Recommendation: {} the multi-topology direction, subject to review before any M3 implementation.".format("continue" if summary["m3_gate_met"] else "stop"), ""]
    (reports / "m2_summary.md").write_text("\n".join(summary_lines))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--allow-missing-m1", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    with args.config.open() as handle:
        config = yaml.safe_load(handle)
    rows = read_results(root / "artifacts/m2/results.csv")
    failed = [row for row in rows if row["status"] != "ok"]
    if failed:
        raise RuntimeError("cannot analyze {} failed candidates".format(len(failed)))
    expected = config["groups"] * config["candidates_per_group"]
    if len(rows) != expected:
        raise RuntimeError("expected {} candidates, found {}".format(expected, len(rows)))
    if len({row["config_sha256"] for row in rows}) != 1:
        raise RuntimeError("candidate configuration fingerprints differ")
    groups = group_analysis(rows, config["nonzero_tolerance"])
    if any(group["candidate_count"] != config["candidates_per_group"] or
           group["unique_topologies"] != config["candidates_per_group"] for group in groups):
        raise RuntimeError("group candidate or topology uniqueness invariant failed")
    selection = select_m1(groups, config["m1_validation_groups"])
    (root / "artifacts/m2/m1_selection.json").write_text(json.dumps(selection, indent=2, sort_keys=True) + "\n")
    write_group_csv(root / "artifacts/m2/group_results.csv", groups)
    gaps = [group["absolute_gap"] for group in groups]
    gap_groups = [group for group in groups if group["absolute_gap"] > config["nonzero_tolerance"]]
    unit_groups = [group for group in groups if group["absolute_gap"] + config["nonzero_tolerance"] >= config["minimum_cell_area_unit"]]
    relative_groups = [group for group in groups if group["relative_gap"] > config["relative_gap_threshold"]]
    node_errors = [group for group in groups if not group["minimum_node_is_area_optimal"]]
    correlations = [group["node_count_area_spearman"] for group in groups if group["node_count_area_spearman"] is not None]
    summary = {
        "groups": len(groups), "candidates": len(rows), "gap_groups": len(gap_groups),
        "gap_group_fraction": len(gap_groups) / len(groups),
        "unit_gap_groups": len(unit_groups), "unit_gap_fraction": len(unit_groups) / len(groups),
        "relative_gap_groups": len(relative_groups), "relative_gap_fraction": len(relative_groups) / len(groups),
        "maximum_gap": max(gaps), "median_gap": statistics.median(gaps),
        "global_spearman": spearman([row["aig_nodes"] for row in rows], [row["abc_fixed_area"] for row in rows]),
        "median_within_group_spearman": statistics.median(correlations) if correlations else None,
        "node_order_errors": len(node_errors), "node_order_error_fraction": len(node_errors) / len(groups),
        "reference_gap_groups": sum(group["abc_reference_gap"] > config["nonzero_tolerance"] for group in groups),
    }
    summary["m3_gate_met"] = (summary["gap_group_fraction"] >= config["m3_min_gap_group_fraction"]
                               and summary["unit_gap_groups"] > 0 and summary["node_order_errors"] > 0)
    m1_path = root / "artifacts/m2/m1_validation/results.json"
    if m1_path.exists():
        m1_rows = json.loads(m1_path.read_text())
    elif args.allow_missing_m1:
        m1_rows = []
    else:
        raise RuntimeError("M1 validation results are missing")
    (root / "artifacts/m2/analysis.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    write_reports(root, rows, groups, summary, m1_rows)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
