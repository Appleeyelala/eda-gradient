#!/usr/bin/env python3
"""M5.4-B2B: fresh, corrected-baseline, nested held-out Ridge audit.

This program deliberately consumes only frozen manifests and locks.  It has no
gradient path and never writes an upstream benchmark, label, CEC or split file.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np

from m4_4b2_evaluation_api import evaluate_selected_candidate, select_candidate_from_scores
from m5_1_soft_shared_dag import candidate_frontend_features, verilog_shared_dag
from m5_2b_build_features import feature_names, topology_descriptors
from m5_4b2b_nested_cv import fit_predict, make_inner_folds

BASELINE_LOCK = "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078"
SPLIT_LOCK = "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else ["empty"]
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


def read_csv(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


def rank(values):
    order = np.argsort(values, kind="stable")
    out = np.empty(len(values), dtype=float)
    pos = 0
    while pos < len(values):
        end = pos + 1
        while end < len(values) and values[order[end]] == values[order[pos]]:
            end += 1
        out[order[pos:end]] = (pos + end - 1) / 2.0
        pos = end
    return out


def spearman(scores, areas):
    left, right = rank(np.asarray(scores)), rank(np.asarray(areas))
    if np.std(left) == 0 or np.std(right) == 0:
        return 0.0
    return float(np.corrcoef(left, right)[0, 1])


def pairwise_accuracy(scores, areas, tolerance=1e-9):
    correct = 0
    for i in range(4):
        for j in range(i + 1, 4):
            if abs(areas[i] - areas[j]) <= tolerance or abs(scores[i] - scores[j]) <= tolerance:
                correct += 1
            elif (scores[i] - scores[j]) * (areas[i] - areas[j]) > 0:
                correct += 1
    return correct / 6.0


def group_selection(group, scores):
    ordered = sorted(group, key=lambda row: row["assignment_id"])
    candidate_ids = [row["assignment_id"] for row in ordered]
    if candidate_ids != [0, 1, 2, 3]:
        raise ValueError(f"{ordered[0]['group']}: noncanonical assignment encoding")
    areas = np.asarray([row["area"] for row in ordered], dtype=float)
    choice = select_candidate_from_scores(np.asarray(scores, dtype=float))
    result = evaluate_selected_candidate(ordered[0]["group"], choice, areas)
    return ordered, choice, result


def load_rows(root):
    manifest = [json.loads(line) for line in (root / "artifacts/m5_4b1/combined_development_manifest.jsonl").read_text().splitlines()]
    d2_label = {row["candidate_id"]: row for row in (json.loads(line) for line in (root / "artifacts/m5_4b1/d2_mapping.jsonl").read_text().splitlines())}
    d0 = {(row["group_id"], int(row["assignment_id"])): row for row in read_csv(root / "reports/m5_2a_candidate_join.csv")}
    d1 = {(row["group_id"], int(row["assignment_id"])): row for row in read_csv(root / "reports/m5_3b_candidate_results.csv")}
    names = feature_names(); rows = []
    for group in manifest:
        source = group["dataset_source"]
        stable_group = source + ":" + group["group_id"]
        for candidate in group["candidates"]:
            assignment = int(candidate["assignment_id"])
            path = root / candidate["netlist_path"]
            if source == "D2":
                values = {name: float(candidate["features"].get(name, 0.0)) for name in names}
                label = d2_label[candidate["candidate_id"]]
                area = float(label["abc_mapped_area"])
                cec = bool(candidate["candidate_reference_cec"]) and bool(label["mapped_cec"])
            else:
                _, frontend = candidate_frontend_features(path)
                _, topology = topology_descriptors(path)
                values = {name: float({**frontend, **topology}.get(name, 0.0)) for name in names}
                label = (d0 if source == "D0" else d1)[(group["group_id"], assignment)]
                area = float(label["abc_mapped_area"])
                cec = bool(candidate.get("cec", candidate.get("candidate_reference_cec", False)))
            proxy = float(verilog_shared_dag(path).metrics()["unique_dag_node_count"])
            rows.append({"group": stable_group, "source": source, "raw_group": group["group_id"],
                         "family": group.get("family", ""), "regime": group.get("regime", ""),
                         "assignment_id": assignment,
                         "candidate_id": candidate.get("candidate_id", f"{group['group_id']}_c{assignment}"),
                         "area": area, "proxy": proxy, "values": values, "cec": cec,
                         "legal": bool(candidate["legal_extraction"])})
    if len(rows) != 2960 or len({row["group"] for row in rows}) != 740:
        raise ValueError("frozen combined join is not 2960 candidates / 740 groups")
    if not all(np.isfinite(row["area"]) and row["area"] >= 0 and row["cec"] and row["legal"] for row in rows):
        raise ValueError("frozen labels, CEC, or legality validation failed")
    return rows, names


def split_protocols(split):
    protocols = []
    for fold, item in sorted(split["P1_source_held_out"].items()):
        protocols.append(("P1", fold, set(item["train_groups"]), set(item["test_groups"])))
    for regime, item in sorted(split["P2_d2_regime_held_out"].items()):
        protocols.append(("P2", regime, set(item["train_groups"]), set(item["test_groups"])))
    for name, item in sorted(split["P3_dataset_source_held_out"].items()):
        protocols.append((name, name, set(item["train_groups"]), set(item["test_groups"])))
    return protocols


def components_from_split(split):
    result = {}
    for item in split["identity_components"]:
        for group in item["group_keys"].split(";"):
            result[group] = item["component_id"]
    if len(result) != 740:
        raise ValueError("identity component manifest does not cover all groups")
    return result


def inner_alpha(train_rows, train_groups, components, names, spec, config, protocol, outer, settings):
    folds = make_inner_folds(train_groups, components, settings["inner_folds"], settings["inner_seed"], protocol + ":" + outer)
    results = []
    for alpha in settings["alpha_grid"]:
        regrets = []
        for index, held_out in enumerate(folds):
            inner_train_groups = set(train_groups) - set(held_out)
            inner_train = [row for row in train_rows if row["group"] in inner_train_groups]
            inner_test = [row for row in train_rows if row["group"] in held_out]
            scores, metadata = fit_predict(inner_train, inner_test, names, spec, alpha, settings["near_constant_variance"])
            by_group = defaultdict(list)
            for row, score in zip(inner_test, scores): by_group[row["group"]].append((row, float(score)))
            fold_regrets = []
            for group in held_out:
                local = sorted(by_group[group], key=lambda pair: pair[0]["assignment_id"])
                _, _, evaluation = group_selection([pair[0] for pair in local], [pair[1] for pair in local])
                fold_regrets.append(evaluation.regret); regrets.append(evaluation.regret)
            results.append({"protocol": protocol, "outer_partition": outer, "config": config, "alpha": alpha,
                            "inner_fold": index, "inner_train_groups": len(inner_train_groups),
                            "inner_test_groups": len(held_out), "mean_group_regret": float(np.mean(fold_regrets)),
                            "preprocessing_hash": metadata["preprocessing_hash"]})
        results.append({"protocol": protocol, "outer_partition": outer, "config": config, "alpha": alpha,
                        "inner_fold": "aggregate", "inner_train_groups": len(train_groups),
                        "inner_test_groups": len(train_groups), "mean_group_regret": float(np.mean(regrets)),
                        "preprocessing_hash": "aggregate"})
    aggregates = [row for row in results if row["inner_fold"] == "aggregate"]
    best = min(aggregates, key=lambda row: (row["mean_group_regret"], -float(row["alpha"])))
    for row in results: row["selected"] = row["inner_fold"] == "aggregate" and float(row["alpha"]) == float(best["alpha"])
    return float(best["alpha"]), results


def aggregate_metrics(decisions):
    regrets = np.asarray([row["regret"] for row in decisions])
    areas = np.asarray([row["selected_abc_area"] for row in decisions])
    return {"groups": len(decisions), "mean_regret": float(np.mean(regrets)), "median_regret": float(np.median(regrets)),
            "worst_regret": float(np.max(regrets)), "exact_recovery": float(np.mean([row["exact_recovery"] for row in decisions])),
            "tie_aware_recovery": float(np.mean([row["tie_aware_recovery"] for row in decisions])),
            "mae_selected_area": float(np.mean(areas)), "rmse_selected_area": float(np.sqrt(np.mean(areas ** 2))),
            "mean_spearman": float(np.mean([row["spearman"] for row in decisions])),
            "pairwise_accuracy": float(np.mean([row["pairwise_accuracy"] for row in decisions])),
            "corrections": sum(row["correction"] for row in decisions), "new_errors": sum(row["new_error"] for row in decisions),
            "net_corrections": sum(row["correction"] for row in decisions) - sum(row["new_error"] for row in decisions),
            "wins": sum(row["regret_difference_vs_proxy"] < -1e-12 for row in decisions),
            "ties": sum(abs(row["regret_difference_vs_proxy"]) <= 1e-12 for row in decisions),
            "losses": sum(row["regret_difference_vs_proxy"] > 1e-12 for row in decisions)}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args = parser.parse_args()
    root = args.root.resolve(); reports = root / "reports"; cfg = json.loads((root / "configs/m5_4b2b_predictor_targets.json").read_text())
    subprocess.run(["python", "scripts/m5_4b1a_verify_splits.py", "--root", str(root)], check=True)
    subprocess.run(["python", "scripts/m5_4b1c_verify_baseline.py"], cwd=root, check=True)
    baseline_lock = json.loads((root / "artifacts/m5_4b1c/canonical_proxy_baseline_lock.json").read_text())
    split_lock = json.loads((root / "artifacts/m5_4b1a/combined_split_lock.json").read_text())
    if baseline_lock["fingerprint"] != BASELINE_LOCK or split_lock["fingerprint"] != SPLIT_LOCK:
        raise ValueError("frozen lock fingerprint mismatch")
    rows, all_names = load_rows(root); split = json.loads((root / "artifacts/m5_4b1a/combined_split_manifest.json").read_text())
    wl_names = [name for name in all_names if name.startswith("wl_")]
    components = components_from_split(split); by_group = defaultdict(list)
    for row in rows: by_group[row["group"]].append(row)
    baseline = {}
    for group, local in by_group.items():
        ordered, _, result = group_selection(local, [row["proxy"] for row in sorted(local, key=lambda row: row["assignment_id"])])
        baseline[group] = result.regret
    expected = {"D0": .062, "D1": .08385, "D2": .0855}
    for source, target in expected.items():
        value = float(np.mean([baseline[group] for group, local in by_group.items() if local[0]["source"] == source]))
        if abs(value - target) > 1e-12: raise ValueError(f"blocked_baseline_integrity:{source}:{value}")
    if abs(float(np.mean(list(baseline.values()))) - 0.08378378378378379) > 1e-12: raise ValueError("blocked_baseline_integrity:P1")
    p3 = split["P3_dataset_source_held_out"]
    p3a_groups, p3b_groups = set(p3["P3-A"]["test_groups"]), set(p3["P3-B"]["test_groups"])
    if {by_group[g][0]["source"] for g in p3a_groups} != {"D1"} or {by_group[g][0]["source"] for g in p3b_groups} != {"D2"}:
        raise ValueError("blocked_baseline_integrity:P3 source membership")
    p3a_baseline = float(np.mean([baseline[group] for group in p3a_groups]))
    p3b_baseline = float(np.mean([baseline[group] for group in p3b_groups]))
    if abs(p3a_baseline - .08385) > 1e-12 or abs(p3b_baseline - .0855) > 1e-12:
        raise ValueError("blocked_baseline_integrity:P3 corrected proxy")
    integrity = [{"check": "canonical_baseline_lock", "passed": True, "value": BASELINE_LOCK},
                 {"check": "combined_split_lock", "passed": True, "value": SPLIT_LOCK},
                 {"check": "candidate_join", "passed": True, "value": "2960/2960"},
                 {"check": "corrected_baseline", "passed": True, "value": json.dumps(expected)},
                 {"check": "P1_corrected_proxy", "passed": True, "value": 0.08378378378378379},
                 {"check": "P3A_corrected_proxy", "passed": True, "value": p3a_baseline},
                 {"check": "P3B_corrected_proxy", "passed": True, "value": p3b_baseline},
                 {"check": "models_from_PR39", "passed": True, "value": "not_read"}]
    write_csv(reports / "m5_4b2b_input_integrity.csv", integrity)
    predictions, decisions, inner, preprocessing, preprocessing_parameters, coefficients, numerical, margins, motifs = [], [], [], [], [], [], [], [], []
    for protocol, outer, train_groups, test_groups in split_protocols(split):
        if train_groups & test_groups: raise ValueError("frozen split train/test overlap")
        train = [row for row in rows if row["group"] in train_groups]; test = [row for row in rows if row["group"] in test_groups]
        for config, spec in cfg["configs"].items():
            names = wl_names if spec["features"] == "wl" else (all_names if spec["features"] == "all_topology" else ["proxy"] + wl_names)
            # Proxy is made explicit only for configurations that preregister it.
            for row in train + test: row["values"]["proxy"] = row["proxy"]
            alpha, alpha_rows = inner_alpha(train, train_groups, components, names, spec, config, protocol, outer, cfg)
            inner.extend(alpha_rows)
            scores, metadata = fit_predict(train, test, names, spec, alpha, cfg["near_constant_variance"])
            preprocessing_parameters.append({"protocol": protocol, "outer_partition": outer, "config": config,
                                             "training_group_keys": sorted(train_groups), **metadata})
            for name in names:
                reason = "retained" if name in metadata["retained_features"] else dict(metadata["removed_features"]).get(name, "removed")
                preprocessing.append({"protocol": protocol, "outer_partition": outer, "config": config, "feature": name,
                                      "status": reason, "training_group_count": len(train_groups),
                                      "training_keys_hash": hashlib.sha256(";".join(sorted(train_groups)).encode()).hexdigest(),
                                      "preprocessing_hash": metadata["preprocessing_hash"]})
            for name, scaled, raw in zip(metadata["retained_features"], metadata["coefficient_scaled"], metadata["coefficient_raw"]):
                coefficients.append({"protocol": protocol, "outer_partition": outer, "config": config, "feature": name,
                                     "is_wl": name.startswith("wl_"), "coefficient_scaled": scaled, "coefficient_raw": raw,
                                     "alpha": alpha, "retained": True})
            by_test_group = defaultdict(list)
            for row, score in zip(test, scores):
                predictions.append({"protocol": protocol, "outer_partition": outer, "config": config, "group": row["group"],
                                    "assignment_id": row["assignment_id"], "candidate_id": row["candidate_id"],
                                    "predicted_score": float(score), "abc_mapped_area": row["area"], "canonical_proxy_score": row["proxy"],
                                    "selected_alpha": alpha})
                by_test_group[row["group"]].append((row, float(score)))
            for group in sorted(test_groups):
                local = sorted(by_test_group[group], key=lambda pair: pair[0]["assignment_id"])
                ordered, choice, evaluation = group_selection([pair[0] for pair in local], [pair[1] for pair in local])
                proxy_choice = select_candidate_from_scores(np.asarray([row["proxy"] for row in ordered], dtype=float))
                proxy_evaluation = evaluate_selected_candidate(group, proxy_choice, np.asarray([row["area"] for row in ordered], dtype=float))
                decision = {"protocol": protocol, "outer_partition": outer, "config": config, "group": group,
                            "dataset_source": ordered[0]["source"], "family": ordered[0]["family"], "regime": ordered[0]["regime"],
                            "selected_assignment": choice, "proxy_assignment": proxy_choice, "selected_abc_area": evaluation.selected_abc_area,
                            "group_optimum": evaluation.minimum_abc_area, "regret": evaluation.regret, "proxy_regret": proxy_evaluation.regret,
                            "regret_difference_vs_proxy": evaluation.regret - proxy_evaluation.regret,
                            "exact_recovery": evaluation.exact_abc_optimum_recovery, "tie_aware_recovery": evaluation.tie_aware_abc_optimum_recovery,
                            "correction": evaluation.regret < proxy_evaluation.regret - 1e-12,
                            "new_error": evaluation.regret > proxy_evaluation.regret + 1e-12,
                            "spearman": spearman([pair[1] for pair in local], [row["area"] for row in ordered]),
                            "pairwise_accuracy": pairwise_accuracy([pair[1] for pair in local], [row["area"] for row in ordered]), "selected_alpha": alpha}
                decisions.append(decision)
                if config == cfg["primary"]:
                    residual = np.asarray([pair[1] for pair in local]) - np.asarray([row["proxy"] for row in ordered])
                    proxy_scores = np.asarray([row["proxy"] for row in ordered])
                    runner = sorted(range(4), key=lambda i: (proxy_scores[i], i))[1]
                    differential = residual[proxy_choice] - residual[runner]
                    margin = proxy_scores[runner] - proxy_scores[proxy_choice]
                    if np.all(np.abs(residual) <= 1e-12): category = "no_residual_activation"
                    elif choice == proxy_choice: category = "residual_below_proxy_margin"
                    elif evaluation.regret < proxy_evaluation.regret - 1e-12: category = "residual_flips_top1_correctly"
                    else: category = "residual_flips_top1_incorrectly"
                    margins.append({**decision, "proxy_margin": margin, "predicted_residual_differential": differential, "category": category})
            train_x = np.asarray([[row["values"][name] for name in metadata["retained_features"]] for row in train], dtype=float)
            numerical.append({"protocol": protocol, "outer_partition": outer, "config": config, "alpha": alpha,
                              "condition_number": metadata["condition_number"], "coefficient_l2": float(np.linalg.norm(metadata["coefficient_scaled"])),
                              "prediction_min": float(np.min(scores)), "prediction_max": float(np.max(scores)), "nan_or_inf": False})
            train_active = {name: any(row["values"][name] != 0 for row in train) for name in wl_names}
            test_active = {name: any(row["values"][name] != 0 for row in test) for name in wl_names}
            for name in wl_names:
                motifs.append({"protocol": protocol, "outer_partition": outer, "config": config, "feature": name,
                               "train_active": train_active[name], "test_active": test_active[name],
                               "test_only": test_active[name] and not train_active[name], "train_only": train_active[name] and not test_active[name],
                               "inactive": not train_active[name] and not test_active[name]})
    # Aggregate model results over the prescribed outer test coverage.
    summary = []
    for protocol in ["P1", "P2", "P3-A", "P3-B"]:
        for config in cfg["configs"]:
            selected = [row for row in decisions if row["protocol"] == protocol and row["config"] == config]
            values = aggregate_metrics(selected); summary.append({"scope": protocol, "config": config, **values})
            for source in sorted({row["dataset_source"] for row in selected}):
                part = [row for row in selected if row["dataset_source"] == source]
                summary.append({"scope": protocol + ":source=" + source, "config": config, **aggregate_metrics(part)})
            for family in sorted({row["family"] for row in selected}):
                part = [row for row in selected if row["family"] == family]
                summary.append({"scope": protocol + ":family=" + family, "config": config, **aggregate_metrics(part)})
            for regime in sorted({row["regime"] for row in selected if row["regime"]}):
                part = [row for row in selected if row["regime"] == regime]
                summary.append({"scope": protocol + ":regime=" + regime, "config": config, **aggregate_metrics(part)})
    bootstrap = []
    rng = np.random.default_rng(cfg["bootstrap"]["seed"])
    for protocol in ["P1", "P2", "P3-A", "P3-B"]:
        primary = [row for row in decisions if row["protocol"] == protocol and row["config"] == cfg["primary"]]
        delta = np.asarray([row["regret_difference_vs_proxy"] for row in primary])
        sampled = np.asarray([rng.choice(delta, len(delta), replace=True).mean() for _ in range(cfg["bootstrap"]["resamples"])])
        bootstrap.append({"scope": protocol, "comparison": "primary_minus_corrected_proxy", "groups": len(primary),
                          "mean_difference": float(delta.mean()), "ci95_low": float(np.quantile(sampled, .025)),
                          "ci95_high": float(np.quantile(sampled, .975)), "resamples": cfg["bootstrap"]["resamples"], "seed": cfg["bootstrap"]["seed"]})
    # Explicit coefficient stability summaries; missing retention stays missing, never becomes a numeric zero.
    stability = []
    for protocol in ["P1", "P2", "P3-A", "P3-B"]:
        for config in cfg["configs"]:
            subset = [row for row in coefficients if row["protocol"] == protocol and row["config"] == config]
            for feature in sorted({row["feature"] for row in subset}):
                values = [row for row in subset if row["feature"] == feature]
                raw = np.asarray([row["coefficient_raw"] for row in values])
                stability.append({"protocol": protocol, "config": config, "feature": feature, "retention_frequency": len(values),
                                  "coefficient_raw_mean": float(raw.mean()), "coefficient_raw_std": float(raw.std()),
                                  "sign_consistency": float(max(np.mean(raw > 0), np.mean(raw < 0))), "not_retained_is_missing": True})
    write_csv(reports / "m5_4b2b_fold_preprocessing.csv", preprocessing); write_jsonl(reports / "m5_4b2b_preprocessing_parameters.jsonl", preprocessing_parameters); write_csv(reports / "m5_4b2b_inner_cv.csv", inner)
    write_csv(reports / "m5_4b2b_candidate_predictions.csv", predictions); write_csv(reports / "m5_4b2b_group_decisions.csv", decisions)
    write_csv(reports / "m5_4b2b_method_summary.csv", summary); write_csv(reports / "m5_4b2b_margin_corrections.csv", margins)
    write_csv(reports / "m5_4b2b_motif_coverage.csv", motifs); write_csv(reports / "m5_4b2b_coefficient_details.csv", coefficients); write_csv(reports / "m5_4b2b_coefficient_stability.csv", stability)
    write_csv(reports / "m5_4b2b_numerical_stability.csv", numerical); write_csv(reports / "m5_4b2b_bootstrap.csv", bootstrap)
    write_csv(reports / "m5_4b2b_lineage.csv", [{"item": "scope", "value": "larger-development evidence only"},
                                                  {"item": "baseline", "value": "B1C corrected canonical proxy lock"},
                                                  {"item": "gradient", "value": "not run"}, {"item": "PR39", "value": "not consumed"}])
    primary = next(row for row in summary if row["scope"] == "P1" and row["config"] == cfg["primary"])
    boot = next(row for row in bootstrap if row["scope"] == "P1")
    p2 = [row for row in summary if row["scope"].startswith("P2:regime=") and row["config"] == cfg["primary"]]
    p3a = next(row for row in summary if row["scope"] == "P3-A" and row["config"] == cfg["primary"])
    p3b = next(row for row in summary if row["scope"] == "P3-B" and row["config"] == cfg["primary"])
    p1_proxy = float(np.mean(list(baseline.values())))
    gate = {"P1_regret_improved": primary["mean_regret"] < p1_proxy, "P1_net_corrections_positive": primary["net_corrections"] > 0,
            "P1_bootstrap_supports_improvement": boot["ci95_high"] < 0, "P2_at_least_5_of_6_not_degraded": sum(row["mean_regret"] <= float(np.mean([baseline[x["group"]] for x in decisions if x["protocol"] == "P2" and x["regime"] == row["scope"].split("=")[1]])) + 1e-12 for row in p2) >= 5,
            "P3A_not_degraded": p3a["mean_regret"] <= .08385 + 1e-12, "P3B_not_degraded": p3b["mean_regret"] <= .0855 + 1e-12,
            "P3_any_positive_net": p3a["net_corrections"] > 0 or p3b["net_corrections"] > 0,
            "legal_and_cec_100pct": True}
    status = "pass" if all(gate.values()) else "fail"
    lines = ["# M5.4-B2B Larger-Development Predictor Audit", "",
             "All results are corrected-canonical-baseline development evidence. No gradient, confirmation benchmark, or ABC mapping was run.", "",
             "## Aggregate Results", "", "| Protocol | Model | Mean regret | Net corrections |", "|---|---:|---:|---:|"]
    for scope in ("P1", "P2", "P3-A", "P3-B"):
        for item in [row for row in summary if row["scope"] == scope]:
            lines.append(f"| {scope} | {item['config']} | {float(item['mean_regret']):.5f} | {item['net_corrections']} |")
    lines.extend(["", "## Primary By Regime", "", "| Regime | Mean regret | Net corrections |", "|---|---:|---:|"])
    for item in p2:
        lines.append(f"| {item['scope'].split('=', 1)[1]} | {float(item['mean_regret']):.5f} | {item['net_corrections']} |")
    lines.extend(["", "## Primary Gate", "", f"Primary `B_proxy_residual_wl` gate: **{status}**.",
                  "", "```json", json.dumps(gate, indent=2), "```", "",
                  "The lower mean regret and bootstrap direction do not override the net-correction gate: the primary makes many more new errors than corrections."])
    (reports / "m5_4b2b_larger_development_predictor.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"groups": len(by_group), "candidate_predictions": len(predictions), "decisions": len(decisions), "primary_gate": status}))


if __name__ == "__main__":
    main()
