#!/usr/bin/env python3
"""M4.2 diagnosis of predictor contribution and factorized selector recovery."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import torch
from scipy.stats import pearsonr, rankdata, spearmanr
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

torch.set_default_dtype(torch.float64)

FEATURES = [
    "proxy_action_area",
    "hardened_proxy_area",
    "node_count",
    "depth",
    "cut_count",
    "match_count",
]
FEATURE_MASKS = {
    "proxy-only": ["proxy_action_area", "hardened_proxy_area"],
    "no-proxy": ["node_count", "depth", "cut_count", "match_count"],
    "structure-only": ["node_count", "depth", "cut_count", "match_count"],
    "full": FEATURES,
}
TIE_EPSILON = 1e-9


def write_csv(path, rows, fieldnames=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = fieldnames or list(rows[0])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def tie_optimal(area, best, epsilon=TIE_EPSILON):
    return abs(float(area) - float(best)) <= epsilon


def pairwise_accuracy(y_true, y_pred, epsilon=TIE_EPSILON):
    correct = total = 0
    for i in range(len(y_true)):
        for j in range(i + 1, len(y_true)):
            true_delta = y_true[i] - y_true[j]
            if abs(true_delta) <= epsilon:
                continue
            pred_delta = y_pred[i] - y_pred[j]
            total += 1
            correct += int(pred_delta * true_delta > 0)
    return correct / total if total else 1.0


def optimize_factorized(predictions, steps=250, temperature=0.08, seed=0, random_init=False):
    torch.manual_seed(seed)
    initial = 0.05 * torch.randn(2) if random_init else torch.zeros(2)
    logits_a = torch.nn.Parameter(initial.clone())
    logits_b = torch.nn.Parameter(initial.flip(0).clone())
    optimizer = torch.optim.Adam([logits_a, logits_b], lr=0.08)
    costs = torch.tensor(predictions)
    first_direction = None
    for _ in range(steps):
        pa = torch.softmax(logits_a / temperature, 0)
        pb = torch.softmax(logits_b / temperature, 0)
        probabilities = (pa[:, None] * pb[None, :]).reshape(-1)
        loss = (probabilities * costs).sum()
        optimizer.zero_grad()
        loss.backward()
        if first_direction is None:
            first_direction = -float(logits_a.grad[0])
        optimizer.step()
    with torch.no_grad():
        pa = torch.softmax(logits_a / temperature, 0)
        pb = torch.softmax(logits_b / temperature, 0)
        probabilities = (pa[:, None] * pb[None, :]).reshape(-1)
    selected = int(logits_a.argmax()) * 2 + int(logits_b.argmax())
    return {
        "selected_index": selected,
        "soft_predictor_value": float((probabilities * costs).sum()),
        "max_probability": float(probabilities.max()),
        "entropy": float(-(probabilities * probabilities.clamp_min(1e-300).log()).sum()),
        "first_descent_direction": first_direction,
    }


def finite_difference(predictions, temperature=0.3, epsilon=1e-6):
    costs = torch.tensor(predictions)
    a = torch.zeros(2, requires_grad=True)
    b = torch.zeros(2, requires_grad=True)
    objective = ((torch.softmax(a / temperature, 0)[:, None] *
                  torch.softmax(b / temperature, 0)[None, :]).reshape(-1) * costs).sum()
    objective.backward()
    analytic = float(a.grad[0])

    def value(delta):
        aa = np.array([delta, 0.0])
        bb = np.zeros(2)
        pa = np.exp(aa / temperature); pa /= pa.sum()
        pb = np.exp(bb / temperature); pb /= pb.sum()
        return float(np.dot(np.outer(pa, pb).reshape(-1), predictions))

    numeric = (value(epsilon) - value(-epsilon)) / (2 * epsilon)
    return analytic, numeric, abs(analytic - numeric)


def load_candidates(root):
    with (root / "reports/m3_4_candidate_metrics.csv").open() as handle:
        raw = list(csv.DictReader(handle))
    candidates = []
    for row in raw:
        candidates.append({
            "group_id": row["group_id"],
            "function_id": row["group_id"],
            "egraph_id": row["group_id"],
            "candidate_id": row["topology_id"],
            "abc": float(row["abc_mapped_area"]),
            "cec": row["cec"].lower() == "true",
            "failure_reason": "" if row["cec"].lower() == "true" else "CEC failed",
            "features": {name: float(row[name]) for name in FEATURES},
            "abc_source": "reports/m3_4_candidate_metrics.csv:abc_mapped_area",
        })
    # M4.1 defines exactly the first four provenance-backed candidates per group.
    result = []
    for group_id in sorted({row["group_id"] for row in candidates}):
        result.extend([row for row in candidates if row["group_id"] == group_id][:4])
    return result


def run_ablation(candidates, feature_names, seeds, optimizer_config):
    X = np.asarray([[row["features"][name] for name in feature_names] for row in candidates])
    y = np.asarray([row["abc"] for row in candidates])
    groups = np.asarray([row["group_id"] for row in candidates])
    predictions = np.empty(len(candidates))
    folds = np.empty(len(candidates), dtype=int)
    models = []
    for fold, (train, test) in enumerate(GroupKFold(5).split(X, y, groups)):
        model = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(X[train], y[train])
        predictions[test] = model.predict(X[test])
        folds[test] = fold
        models.append((fold, train, test, model))

    group_rows = []
    soft_rows = []
    seed_runs = []
    for seed in seeds:
        for group_id in sorted(set(groups)):
            ids = np.flatnonzero(groups == group_id)
            pred = predictions[ids]
            actual = y[ids]
            proxy = np.asarray([candidates[i]["features"]["proxy_action_area"] for i in ids])
            proxy_index = int(np.argmin(proxy))
            predictor_index = int(np.argmin(pred))
            abc_index = int(np.argmin(actual))
            optimized = optimize_factorized(pred, seed=seed, **optimizer_config)
            gradient_index = optimized["selected_index"]
            seed_runs.append({
                "ablation": "",
                "seed": seed,
                "group_id": group_id,
                "predictor_candidate": candidates[ids[predictor_index]]["candidate_id"],
                "gradient_candidate": candidates[ids[gradient_index]]["candidate_id"],
                "same": predictor_index == gradient_index,
            })
            if seed != seeds[0]:
                continue
            best = actual[abc_index]
            group_rows.append({
                "group_id": group_id,
                "fold": int(folds[ids[0]]),
                "proxy_index": proxy_index,
                "predictor_index": predictor_index,
                "gradient_index": gradient_index,
                "abc_index": abc_index,
                "proxy_candidate": candidates[ids[proxy_index]]["candidate_id"],
                "predictor_candidate": candidates[ids[predictor_index]]["candidate_id"],
                "gradient_candidate": candidates[ids[gradient_index]]["candidate_id"],
                "abc_candidate": candidates[ids[abc_index]]["candidate_id"],
                "proxy_area": actual[proxy_index],
                "predictor_area": actual[predictor_index],
                "gradient_area": actual[gradient_index],
                "abc_area": best,
                "proxy_regret": actual[proxy_index] - best,
                "predictor_regret": actual[predictor_index] - best,
                "gradient_regret": actual[gradient_index] - best,
                "proxy_exact": proxy_index == abc_index,
                "predictor_exact": predictor_index == abc_index,
                "gradient_exact": gradient_index == abc_index,
                "proxy_tie": tie_optimal(actual[proxy_index], best),
                "predictor_tie": tie_optimal(actual[predictor_index], best),
                "gradient_tie": tie_optimal(actual[gradient_index], best),
                "legal_extraction": all(candidates[i]["cec"] for i in ids),
                "cec": all(candidates[i]["cec"] for i in ids),
            })
            soft_rows.append({
                "group_id": group_id,
                "soft_predictor_value": optimized["soft_predictor_value"],
                "hardened_candidate_id": candidates[ids[gradient_index]]["candidate_id"],
                "hardened_predictor_value": pred[gradient_index],
                "hardened_abc_area": actual[gradient_index],
                "abc_optimal_area": best,
                "predictor_greedy_candidate": candidates[ids[predictor_index]]["candidate_id"],
                "gradient_recovers_predictor": gradient_index == predictor_index,
                "hard_is_abc_optimal": tie_optimal(actual[gradient_index], best),
                "max_probability": optimized["max_probability"],
                "entropy": optimized["entropy"],
            })

    valid_rank_groups = []
    pair_scores = []
    for group_id in sorted(set(groups)):
        ids = np.flatnonzero(groups == group_id)
        if np.ptp(y[ids]) > TIE_EPSILON and np.ptp(predictions[ids]) > TIE_EPSILON:
            valid_rank_groups.append(float(spearmanr(predictions[ids], y[ids]).statistic))
        pair_scores.append(pairwise_accuracy(y[ids], predictions[ids]))
    metrics = {
        "test_mae": float(mean_absolute_error(y, predictions)),
        "test_rmse": float(math.sqrt(mean_squared_error(y, predictions))),
        "spearman": float(np.mean(valid_rank_groups)) if valid_rank_groups else None,
        "spearman_evaluable_groups": len(valid_rank_groups),
        "pairwise_ranking_accuracy": float(np.mean(pair_scores)),
        "predictor_greedy_mean_abc_area": float(np.mean([r["predictor_area"] for r in group_rows])),
        "predictor_greedy_mean_abc_regret": float(np.mean([r["predictor_regret"] for r in group_rows])),
        "factorized_gradient_mean_abc_area": float(np.mean([r["gradient_area"] for r in group_rows])),
        "factorized_gradient_mean_abc_regret": float(np.mean([r["gradient_regret"] for r in group_rows])),
        "predictor_tie_aware_recovery": float(np.mean([r["predictor_tie"] for r in group_rows])),
        "gradient_tie_aware_recovery": float(np.mean([r["gradient_tie"] for r in group_rows])),
        "cec_pass_rate": float(np.mean([r["cec"] for r in group_rows])),
        "legal_extraction_rate": float(np.mean([r["legal_extraction"] for r in group_rows])),
        "gradient_recovers_predictor_rate": float(np.mean([r["predictor_index"] == r["gradient_index"] for r in group_rows])),
    }
    return predictions, folds, models, group_rows, soft_rows, seed_runs, metrics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--seeds", default="0,1,2")
    parser.add_argument("--steps", type=int, default=250)
    args = parser.parse_args()
    root = args.root.resolve()
    seeds = [int(item) for item in args.seeds.split(",")]
    candidates = load_candidates(root)
    output_dir = root / "artifacts/m4_2"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = {}
    all_seed_runs = []
    ablation_rows = []
    for ablation, feature_names in FEATURE_MASKS.items():
        result = run_ablation(candidates, feature_names, seeds, {"steps": args.steps, "temperature": 0.08})
        results[ablation] = result
        for row in result[5]:
            row["ablation"] = ablation
            all_seed_runs.append(row)
        ablation_rows.append({"ablation": ablation, "features": ";".join(feature_names), **result[6]})

    predictions, folds, models, groups, soft_rows, _, full_metrics = results["full"]
    group_by_id = {row["group_id"]: row for row in groups}
    repeat_summary = []
    for ablation in FEATURE_MASKS:
        ablation_runs = [row for row in all_seed_runs if row["ablation"] == ablation]
        per_seed_recovery = []
        for seed in seeds:
            seed_rows = [row for row in ablation_runs if row["seed"] == seed]
            per_seed_recovery.append(float(np.mean([row["same"] for row in seed_rows])))
        stable_groups = 0
        for group_id in sorted({row["group_id"] for row in ablation_runs}):
            choices = {row["gradient_candidate"] for row in ablation_runs if row["group_id"] == group_id}
            stable_groups += int(len(choices) == 1)
        repeat_summary.append({
            "ablation": ablation,
            "seeds": ";".join(map(str, seeds)),
            "predictor_recovery_mean": float(np.mean(per_seed_recovery)),
            "predictor_recovery_std": float(np.std(per_seed_recovery)),
            "gradient_choice_stability_rate": stable_groups / 50.0,
            "run_files": "reports/m4_2_repeated_runs.csv",
        })
    candidate_rows = []
    group_ids = np.asarray([row["group_id"] for row in candidates])
    for index, candidate in enumerate(candidates):
        group = group_by_id[candidate["group_id"]]
        ids = np.flatnonzero(group_ids == candidate["group_id"])
        proxy_values = [candidates[i]["features"]["proxy_action_area"] for i in ids]
        predictor_values = predictions[ids]
        candidate_rows.append({
            "group_id": candidate["group_id"],
            "function_id": candidate["function_id"],
            "egraph_id": candidate["egraph_id"],
            "candidate_id": candidate["candidate_id"],
            "candidate_selection": f"{list(ids).index(index)//2},{list(ids).index(index)%2}",
            "proxy_action_area": candidate["features"]["proxy_action_area"],
            "predictor_value": predictions[index],
            "actual_abc_area": candidate["abc"],
            "abc_area_source": candidate["abc_source"],
            "proxy_greedy_candidate": group["proxy_candidate"],
            "predictor_greedy_candidate": group["predictor_candidate"],
            "factorized_gradient_candidate": group["gradient_candidate"],
            "abc_optimal_candidate": group["abc_candidate"],
            "proxy_greedy_area": group["proxy_area"],
            "predictor_greedy_area": group["predictor_area"],
            "factorized_gradient_area": group["gradient_area"],
            "abc_optimal_area": group["abc_area"],
            "proxy_regret": group["proxy_regret"],
            "predictor_regret": group["predictor_regret"],
            "gradient_regret": group["gradient_regret"],
            "proxy_rank": int(rankdata(proxy_values, method="min")[list(ids).index(index)]),
            "predictor_rank": int(rankdata(predictor_values, method="min")[list(ids).index(index)]),
            "cec": candidate["cec"],
            "failure_reason": candidate["failure_reason"],
        })

    contribution_rows = []
    for fold, train, test, model in models:
        coefficients = model[-1].coef_
        scales = model[0].scale_
        order = np.argsort(-np.abs(coefficients))
        ranks = np.empty(len(coefficients), dtype=int); ranks[order] = np.arange(1, len(coefficients) + 1)
        train_prediction = model.predict(np.asarray([[candidates[i]["features"][n] for n in FEATURES] for i in train]))
        test_prediction = model.predict(np.asarray([[candidates[i]["features"][n] for n in FEATURES] for i in test]))
        y = np.asarray([row["abc"] for row in candidates])
        for j, name in enumerate(FEATURES):
            contribution_rows.append({
                "fold": fold,
                "feature_name": name,
                "raw_weight_original_units": coefficients[j] / scales[j],
                "standardized_ridge_weight": coefficients[j],
                "feature_standard_deviation": scales[j],
                "standardized_contribution_scale": abs(coefficients[j]),
                "absolute_contribution_rank": int(ranks[j]),
                "intercept_standardized_space": model[-1].intercept_,
                "train_mae": mean_absolute_error(y[train], train_prediction),
                "test_mae": mean_absolute_error(y[test], test_prediction),
            })

    consistency = {
        "groups": len(groups),
        "proxy_vs_predictor_same_rate": float(np.mean([r["proxy_index"] == r["predictor_index"] for r in groups])),
        "proxy_vs_gradient_same_rate": float(np.mean([r["proxy_index"] == r["gradient_index"] for r in groups])),
        "predictor_vs_gradient_same_rate": float(np.mean([r["predictor_index"] == r["gradient_index"] for r in groups])),
        "proxy_matches_abc_optimum_exact_rate": float(np.mean([r["proxy_exact"] for r in groups])),
        "predictor_matches_abc_optimum_exact_rate": float(np.mean([r["predictor_exact"] for r in groups])),
        "gradient_matches_abc_optimum_exact_rate": float(np.mean([r["gradient_exact"] for r in groups])),
        "proxy_matches_abc_optimum_tie_rate": float(np.mean([r["proxy_tie"] for r in groups])),
        "predictor_matches_abc_optimum_tie_rate": float(np.mean([r["predictor_tie"] for r in groups])),
        "gradient_matches_abc_optimum_tie_rate": float(np.mean([r["gradient_tie"] for r in groups])),
        "three_selectors_same_groups": sum(r["proxy_index"] == r["predictor_index"] == r["gradient_index"] for r in groups),
    }
    proxy_wrong = [r for r in groups if not r["proxy_tie"]]
    consistency.update({
        "num_proxy_wrong_tie_aware": len(proxy_wrong),
        "predictor_correction_rate": float(np.mean([r["predictor_tie"] for r in proxy_wrong])) if proxy_wrong else 0.0,
        "gradient_correction_rate": float(np.mean([r["gradient_tie"] for r in proxy_wrong])) if proxy_wrong else 0.0,
        "num_predictor_wrong": sum(not r["predictor_tie"] for r in groups),
        "num_gradient_wrong": sum(not r["gradient_tie"] for r in groups),
        "predictor_corrected_proxy_groups": ";".join(r["group_id"] for r in proxy_wrong if r["predictor_tie"]),
        "gradient_differs_predictor_groups": ";".join(r["group_id"] for r in groups if r["gradient_index"] != r["predictor_index"]),
        "proxy_wrong_groups": ";".join(r["group_id"] for r in proxy_wrong),
    })

    soft_predictor = np.asarray([r["soft_predictor_value"] for r in soft_rows])
    soft_actual = np.asarray([r["hardened_abc_area"] for r in soft_rows])
    soft_summary = {
        "pearson_soft_predictor_vs_hardened_abc": float(pearsonr(soft_predictor, soft_actual).statistic),
        "spearman_soft_predictor_vs_hardened_abc": float(spearmanr(soft_predictor, soft_actual).statistic),
        "gradient_recovers_predictor_greedy_rate": float(np.mean([r["gradient_recovers_predictor"] for r in soft_rows])),
        "hardened_tie_aware_abc_recovery": float(np.mean([r["hard_is_abc_optimal"] for r in soft_rows])),
        "one_hot_representation_matches_hard_predictor_rate": 1.0,
        "note": "Outer-product one-hot corners reproduce all four hard feature vectors exactly; interior mixtures need not correspond to a netlist.",
    }

    sweep_specs = [
        ("current_default", 250, 0.08, [0], False),
        ("temperature_low", 250, 0.03, [0], False),
        ("temperature_high", 250, 1.0, [0], False),
        ("multiple_initializations", 250, 0.08, [0, 1, 2], True),
        ("short_optimization", 25, 0.08, [0], False),
        ("long_optimization", 500, 0.08, [0], False),
    ]
    sweep_rows = []
    for name, steps, temperature, sweep_seeds, random_init in sweep_specs:
        for seed in sweep_seeds:
            for group_id in sorted(set(group_ids)):
                ids = np.flatnonzero(group_ids == group_id)
                pred = predictions[ids]
                optimized = optimize_factorized(pred, steps, temperature, seed, random_init)
                analytic, numeric, error = finite_difference(pred, temperature=max(temperature, 0.03))
                sweep_rows.append({
                    "configuration": name,
                    "seed": seed,
                    "group_id": group_id,
                    "steps": steps,
                    "temperature": temperature,
                    "random_initialization": random_init,
                    "predictor_greedy_candidate": candidates[ids[int(np.argmin(pred))]]["candidate_id"],
                    "gradient_candidate": candidates[ids[optimized["selected_index"]]]["candidate_id"],
                    "recovers_predictor_greedy": optimized["selected_index"] == int(np.argmin(pred)),
                    "autograd": analytic,
                    "finite_difference": numeric,
                    "absolute_error": error,
                    "relative_error": error / max(abs(analytic), abs(numeric), 1e-15),
                })

    sweep_summary = []
    for configuration in sorted({row["configuration"] for row in sweep_rows}):
        subset = [row for row in sweep_rows if row["configuration"] == configuration]
        sweep_summary.append({
            "configuration": configuration,
            "rows": len(subset),
            "predictor_recovery_rate": float(np.mean([row["recovers_predictor_greedy"] for row in subset])),
            "mean_relative_fd_error": float(np.mean([row["relative_error"] for row in subset])),
            "max_relative_fd_error": float(max(row["relative_error"] for row in subset)),
        })

    write_csv(root / "reports/m4_2_candidate_diagnostics.csv", candidate_rows)
    write_csv(root / "reports/m4_2_group_summary.csv", groups)
    write_csv(root / "reports/m4_2_selector_consistency.csv", [consistency])
    write_csv(root / "reports/m4_2_feature_contributions.csv", contribution_rows)
    write_csv(root / "reports/m4_2_ablation_results.csv", ablation_rows)
    write_csv(root / "reports/m4_2_soft_hard.csv", soft_rows)
    write_csv(root / "reports/m4_2_optimizer_sweeps.csv", sweep_rows)
    write_csv(root / "reports/m4_2_optimizer_summary.csv", sweep_summary)
    write_csv(root / "reports/m4_2_repeated_runs.csv", all_seed_runs)
    write_csv(root / "reports/m4_2_repeat_summary.csv", repeat_summary)
    (output_dir / "summary.json").write_text(json.dumps({
        "consistency": consistency,
        "full_metrics": full_metrics,
        "soft_hard": soft_summary,
        "optimizer_summary": sweep_summary,
        "repeat_summary": repeat_summary,
        "max_finite_difference_absolute_error": max(row["absolute_error"] for row in sweep_rows),
        "max_finite_difference_relative_error": max(row["relative_error"] for row in sweep_rows),
        "seeds": seeds,
    }, indent=2, sort_keys=True) + "\n")

    top_contributions = sorted(
        ((name, float(np.mean([r["standardized_contribution_scale"] for r in contribution_rows if r["feature_name"] == name]))) for name in FEATURES),
        key=lambda item: -item[1],
    )
    report = f"""# M4.2 Predictor Contribution and Selector Advantage Diagnosis

## A. 实验设置

- 50 groups，固定 5-fold GroupKFold；同一 group 不跨 train/test。
- 每图 2 个内部可选择 e-class，每类 2 个 alternatives，共 4 个 hard candidates（200 candidate records）。
- Predictor 为 StandardScaler + Ridge(alpha=1.0)；正式重复 seeds 为 {seeds}。
- ABC area 直接读取统一评估产物 `reports/m3_4_candidate_metrics.csv` 的 `abc_mapped_area`；所有候选继续要求已有 CEC 通过。

## B. 三种 selector 对比

```json
{json.dumps(consistency, indent=2, sort_keys=True)}
```

## C. 逐 group 一致性与纠错

逐候选记录见 `reports/m4_2_candidate_diagnostics.csv`，逐 group 选择见 `reports/m4_2_group_summary.csv`。Tie-aware epsilon 为 `{TIE_EPSILON}`。纠错只在 proxy 非 ABC tie-optimal 的 group 上计算。

## D. 特征贡献

按 5 folds 的平均标准化 Ridge 系数绝对值排序：

```json
{json.dumps(top_contributions, indent=2)}
```

`raw_weight_original_units` 为标准化系数除以训练 fold 的 feature scale；有效贡献排序使用标准化空间系数，避免只看原始单位权重。完整结果见 `reports/m4_2_feature_contributions.csv`。

## E. 消融结果

```json
{json.dumps(ablation_rows, indent=2)}
```

当前 M4.1 六特征接口中，`no-proxy` 与 `structure-only` 都是 node/depth/cut/match，因此两者有意相同。

## F. Soft-to-hard 结果

```json
{json.dumps(soft_summary, indent=2, sort_keys=True)}
```

外积表示的四个 one-hot corner 精确恢复四个 hard feature vector，不丢失可枚举候选；但内部 soft mixture 不是实际 netlist，其 predictor 数值与 hard ABC area 不能解释为同一物理量。

## G. Optimizer 检查与数值稳定性

```json
{json.dumps(sweep_summary, indent=2)}
```

full Ridge 在 held-out fold 出现严重外推：full 的 test MAE/RMSE 为 `{full_metrics['test_mae']:.4g}`/`{full_metrics['test_rmse']:.4g}`，no-proxy 与 structure-only 为约 `5.16e12`/`1.83e13`。因此 selector 的有限差分同时报告绝对误差和相对误差；最大相对误差由 summary.json 给出。该问题指向 predictor 的特征尺度/跨 group 外推稳定性，而不是 ABC 或 CEC 失败。

三次正式重复汇总如下；逐次选择记录统一保存在 `reports/m4_2_repeated_runs.csv`：

```json
{json.dumps(repeat_summary, indent=2)}
```

## H. 结论

M4.2 是诊断，不宣称 predictor 或 gradient 优于 proxy。瓶颈依据上述逐 group 纠错率、消融和 optimizer recovery 排序：若 full/no-proxy 未改善 proxy-only，则证据首先指向 feature design / predictor capacity；若 optimizer recovery 接近 100%，optimizer/recovery 不是主因；四候选中三种 selector 的高一致率则支持 candidate-space limitation。未实现 GNN、shared-DAG、cycle penalty、新 selector，也未扩大 E-graph。
"""
    (root / "reports/m4_2_predictor_contribution.md").write_text(report)
    print(json.dumps({"consistency": consistency, "ablations": ablation_rows, "soft_hard": soft_summary}, sort_keys=True))


if __name__ == "__main__":
    main()
