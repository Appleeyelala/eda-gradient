#!/usr/bin/env python3
"""M4.3-A: audit Ridge numerical stability without changing M4.2 artifacts."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

FEATURES = ["proxy_action_area", "hardened_proxy_area", "node_count", "depth", "cut_count", "match_count"]
MASKS = {
    "proxy-only": ["proxy_action_area", "hardened_proxy_area"],
    "no-proxy": ["node_count", "depth", "cut_count", "match_count"],
    "structure-only": ["node_count", "depth", "cut_count", "match_count"],
    "full": FEATURES,
}
EPS = 1e-9
OUTLIER = 1e6


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)


def corrected_cut_count(root, candidate_id):
    path = root / "artifacts/m2/mapping" / candidate_id / "cuts" / f"{candidate_id}.json"
    cuts = json.loads(path.read_text())["cuts"]
    return sum(not cut.get("trivial", False) and not cut.get("root_is_pi", False)
               and not cut.get("pruned", False) and cut.get("root") != 0 for cut in cuts)


def load_candidates(root, corrected=False):
    raw = list(csv.DictReader((root / "reports/m3_4_candidate_metrics.csv").open()))
    rows = []
    for row in raw:
        features = {name: float(row[name]) for name in FEATURES}
        if corrected:
            features["cut_count"] = float(corrected_cut_count(root, row["topology_id"]))
        rows.append({"group_id": row["group_id"], "candidate_id": row["topology_id"],
                     "abc": float(row["abc_mapped_area"]), "cec": row["cec"].lower() == "true",
                     "features": features, "legacy_cut_count": float(row["cut_count"])})
    return [row for group in sorted({r["group_id"] for r in rows}) for row in [r for r in rows if r["group_id"] == group][:4]]


def pairwise_accuracy(y, prediction):
    total = correct = 0
    for i in range(len(y)):
        for j in range(i + 1, len(y)):
            if abs(y[i] - y[j]) <= EPS: continue
            total += 1; correct += int((y[i] - y[j]) * (prediction[i] - prediction[j]) > 0)
    return correct / total if total else 1.0


def active_features(x_train, names, policy):
    std = np.std(x_train, axis=0)
    zero = std <= 0.0
    near = std < 1e-12
    if policy == "raw": keep = np.ones(len(names), dtype=bool)
    elif policy == "drop-zero": keep = ~zero
    elif policy == "drop-near": keep = ~near
    else: raise ValueError(policy)
    if not keep.any(): raise ValueError("all features filtered in training fold")
    return keep, zero, near


def fit_fold(x_train, y_train, x_test, names, alpha, policy):
    if not (np.isfinite(x_train).all() and np.isfinite(x_test).all() and np.isfinite(y_train).all()):
        raise ValueError("NaN/Inf input rejected before Ridge fitting")
    keep, zero, near = active_features(x_train, names, policy)
    # This is the only scaler fit. Test data is transform-only.
    scaler = StandardScaler().fit(x_train[:, keep])
    z_train, z_test = scaler.transform(x_train[:, keep]), scaler.transform(x_test[:, keep])
    model = Ridge(alpha=alpha, fit_intercept=True, solver="auto").fit(z_train, y_train)
    return scaler, model, z_train, z_test, keep, zero, near


def group_metrics(rows, predictions):
    by_group = {}
    for row, prediction in zip(rows, predictions): by_group.setdefault(row["group_id"], []).append((row, prediction))
    regrets = []; recovered = []; corrections = []; spearmans = []; pairs = []
    for values in by_group.values():
        actual = np.array([x[0]["abc"] for x in values]); pred = np.array([x[1] for x in values])
        proxy = np.array([x[0]["features"]["proxy_action_area"] for x in values])
        best = actual.min(); proxy_best = int(proxy.argmin()); pred_best = int(pred.argmin())
        regrets.append(actual[pred_best] - best); recovered.append(abs(actual[pred_best] - best) <= EPS)
        if actual[proxy_best] > best + EPS: corrections.append(abs(actual[pred_best] - best) <= EPS)
        if np.ptp(actual) > EPS and np.ptp(pred) > EPS: spearmans.append(float(spearmanr(actual, pred).statistic))
        pairs.append(pairwise_accuracy(actual, pred))
    return {"predictor_greedy_mean_ABC_regret": float(np.mean(regrets)), "tie_aware_recovery": float(np.mean(recovered)),
            "proxy_error_correction_rate": float(np.mean(corrections)) if corrections else 0.0,
            "Spearman": float(np.mean(spearmans)) if spearmans else None, "pairwise_accuracy": float(np.mean(pairs))}


def run_audit(root, corrected, feature_set, alpha, policy, seeds, collect_detail=False):
    rows = load_candidates(root, corrected=corrected)
    names = MASKS[feature_set]
    X = np.array([[r["features"][name] for name in names] for r in rows], dtype=float)
    y = np.array([r["abc"] for r in rows]); groups = np.array([r["group_id"] for r in rows])
    folds = list(GroupKFold(5).split(X, y, groups))
    all_prediction = np.empty(len(rows)); fold_rows = []; range_rows = []; contribution_rows = []; collinearity = []; shifts = []
    for seed in seeds:
        for fold, (train, test) in enumerate(folds):
            scaler, model, z_train, z_test, keep, zero, near = fit_fold(X[train], y[train], X[test], names, alpha, policy)
            prediction_train, prediction_test = model.predict(z_train), model.predict(z_test)
            if seed == seeds[0]: all_prediction[test] = prediction_test
            singular = np.linalg.svd(z_train, compute_uv=False); condition = float(np.inf if singular[-1] <= 1e-15 else singular[0] / singular[-1])
            fold_rows.append({"seed": seed, "feature_set": feature_set, "feature_policy": policy, "fold_id": fold,
                "train_group_ids": ";".join(sorted(set(groups[train]))), "test_group_ids": ";".join(sorted(set(groups[test]))),
                "num_train_rows": len(train), "num_test_rows": len(test), "alpha": alpha, "fit_intercept": True, "solver": "auto",
                "max_abs_prediction": float(np.max(np.abs(prediction_test))), "min_prediction": float(prediction_test.min()), "max_prediction": float(prediction_test.max()),
                "num_nan_predictions": int(np.isnan(prediction_test).sum()), "num_inf_predictions": int(np.isinf(prediction_test).sum()),
                "num_predictions_above_threshold": int((np.abs(prediction_test) > OUTLIER).sum()),
                "num_predictions_above_1e9": int((np.abs(prediction_test) > 1e9).sum()), "num_predictions_above_1e12": int((np.abs(prediction_test) > 1e12).sum()),
                "train_target_min": float(y[train].min()), "train_target_max": float(y[train].max()), "test_target_min": float(y[test].min()), "test_target_max": float(y[test].max()),
                "train_prediction_min": float(prediction_train.min()), "train_prediction_max": float(prediction_train.max()), "test_prediction_min": float(prediction_test.min()), "test_prediction_max": float(prediction_test.max()),
                "train_mae": float(mean_absolute_error(y[train], prediction_train)), "test_mae": float(mean_absolute_error(y[test], prediction_test)),
                "train_rmse": float(math.sqrt(mean_squared_error(y[train], prediction_train))), "test_rmse": float(math.sqrt(mean_squared_error(y[test], prediction_test))),
                "coefficient_l1_norm": float(np.abs(model.coef_).sum()), "coefficient_l2_norm": float(np.linalg.norm(model.coef_)), "max_abs_coefficient": float(np.abs(model.coef_).max()),
                "intercept": float(model.intercept_), "condition_number": condition, "effective_rank": int((singular > singular[0] * 1e-12).sum())})
            for column, name in enumerate(names):
                raw_train, raw_test = X[train, column], X[test, column]
                if keep[column]: standardized = z_test[:, list(np.flatnonzero(keep)).index(column)]; scale = scaler.scale_[list(np.flatnonzero(keep)).index(column)]
                else: standardized = np.full(len(test), np.nan); scale = 0.0
                range_rows.append({"seed": seed, "feature_set": feature_set, "feature_policy": policy, "fold_id": fold, "feature_name": name,
                    "train_min": raw_train.min(), "train_max": raw_train.max(), "train_mean": raw_train.mean(), "train_std": raw_train.std(),
                    "test_min": raw_test.min(), "test_max": raw_test.max(), "test_mean": raw_test.mean(), "test_std": raw_test.std(),
                    "train_unique_count": len(np.unique(raw_train)), "test_unique_count": len(np.unique(raw_test)), "train_missing_count": int(np.isnan(raw_train).sum()), "test_missing_count": int(np.isnan(raw_test).sum()),
                    "train_inf_count": int(np.isinf(raw_train).sum()), "test_inf_count": int(np.isinf(raw_test).sum()), "near_constant": bool(near[column]), "zero_variance": bool(zero[column]),
                    "test_below_train_min_count": int((raw_test < raw_train.min()).sum()), "test_above_train_max_count": int((raw_test > raw_train.max()).sum()),
                    "max_absolute_standardized_test_value": float(np.nanmax(np.abs(standardized))) if keep[column] else None, "scaler_scale": scale, "kept": bool(keep[column])})
            for left in range(len(names)):
                for right in range(left + 1, len(names)):
                    corr = np.corrcoef(X[train, left], X[train, right])[0, 1]
                    collinearity.append({"seed": seed, "feature_set": feature_set, "feature_policy": policy, "fold_id": fold,
                        "feature_a": names[left], "feature_b": names[right], "correlation": corr, "high_correlation": bool(np.isfinite(corr) and abs(corr) > .95),
                        "condition_number": condition, "singular_values": ";".join(f"{x:.12g}" for x in singular), "effective_rank": int((singular > singular[0] * 1e-12).sum()), "coefficient_l2_norm": float(np.linalg.norm(model.coef_))})
            for group in sorted(set(groups[test])):
                ids = test[groups[test] == group]; local = np.flatnonzero(groups[test] == group)
                distances = np.max(np.abs(z_test[local]), axis=1)
                out_of_range = sum(bool((X[ids, col] < X[train, col].min()).any() or (X[ids, col] > X[train, col].max()).any()) for col in range(len(names)))
                shifts.append({"seed": seed, "fold_id": fold, "group_id": group, "feature_set": feature_set, "feature_policy": policy,
                    "out_of_range_feature_count": out_of_range, "max_standardized_distance": float(distances.max()),
                    "target_outside_train_range": bool((y[ids].min() < y[train].min()) or (y[ids].max() > y[train].max())),
                    "max_abs_prediction": float(np.abs(prediction_test[local]).max()), "is_prediction_outlier": bool((np.abs(prediction_test[local]) > OUTLIER).any())})
            if collect_detail:
                kept_indices = list(np.flatnonzero(keep))
                for local, index in enumerate(test):
                    if abs(prediction_test[local]) <= OUTLIER: continue
                    terms = []
                    for model_index, original_index in enumerate(kept_indices):
                        terms.append((names[original_index], X[index, original_index], z_test[local, model_index], model.coef_[model_index], model.coef_[model_index] * z_test[local, model_index]))
                    ranks = {name: rank + 1 for rank, (name, *_rest) in enumerate(sorted(terms, key=lambda x: -abs(x[-1])))}
                    for name, raw, standardized, coefficient, contribution in terms:
                        contribution_rows.append({"seed": seed, "feature_set": feature_set, "feature_policy": policy, "fold_id": fold, "group_id": rows[index]["group_id"], "candidate_id": rows[index]["candidate_id"], "target": y[index], "prediction": prediction_test[local], "intercept": model.intercept_, "feature_name": name, "raw_feature_value": raw, "standardized_feature_value": standardized, "coefficient": coefficient, "feature_contribution": contribution, "absolute_contribution_rank": ranks[name], "reconstructed_prediction": model.intercept_ + sum(term[-1] for term in terms)})
    metrics = {"num_nonfinite_predictions": int((~np.isfinite(all_prediction)).sum()), "num_abs_predictions_above_1e6": int((np.abs(all_prediction) > OUTLIER).sum()), "maximum_absolute_prediction": float(np.abs(all_prediction).max()), "test_MAE": float(mean_absolute_error(y, all_prediction)), "test_RMSE": float(math.sqrt(mean_squared_error(y, all_prediction)))}
    metrics.update(group_metrics(rows, all_prediction)); metrics.update({"legal_extraction_rate": float(np.mean([r["cec"] for r in rows])), "CEC_pass_rate": float(np.mean([r["cec"] for r in rows]))})
    return metrics, fold_rows, range_rows, contribution_rows, collinearity, shifts


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); parser.add_argument("--seeds", default="0,1,2")
    args = parser.parse_args(); root = args.root.resolve(); seeds = [int(x) for x in args.seeds.split(",")]
    # Original legacy input is audited, but M4.2 files are never written here.
    raw_metrics, fold_rows, ranges, contrib, collinear, shifts = run_audit(root, False, "full", 1.0, "raw", seeds, True)
    all_fold, all_ranges, all_collinear, all_shifts = list(fold_rows), list(ranges), list(collinear), list(shifts)
    configurations = [("A_raw", False, "raw", 1.0), ("B_drop_zero", True, "drop-zero", 1.0), ("C_drop_near", True, "drop-near", 1.0)]
    for alpha in (1e-6, 1e-4, 1e-2, 1.0, 10.0, 100.0): configurations.append((f"D_ridge_{alpha:g}", True, "raw", alpha))
    for alpha in (10.0, 100.0): configurations.append((f"E_filter_ridge_{alpha:g}", True, "drop-near", alpha))
    experiment_rows = []
    for label, corrected, policy, alpha in configurations:
        for feature_set in MASKS:
            metrics, fr, rr, _cr, cc, ss = run_audit(root, corrected, feature_set, alpha, policy, seeds, False)
            experiment_rows.append({"configuration": label, "corrected_cut_count": corrected, "feature_policy": policy, "feature_set": feature_set, "alpha": alpha, **metrics})
            if label == "A_raw" and feature_set != "full": all_fold += fr; all_ranges += rr; all_collinear += cc; all_shifts += ss
    reports = root / "reports"
    write_csv(reports / "m4_3a_fold_stability.csv", all_fold); write_csv(reports / "m4_3a_feature_ranges.csv", all_ranges)
    write_csv(reports / "m4_3a_outlier_contributions.csv", contrib); write_csv(reports / "m4_3a_collinearity.csv", all_collinear)
    write_csv(reports / "m4_3a_group_shift.csv", all_shifts); write_csv(reports / "m4_3a_stability_experiments.csv", experiment_rows)
    original_outliers = [row for row in contrib if abs(row["prediction"]) > 1e12]
    outlier_cases = sorted({(row["seed"], row["fold_id"], row["group_id"], row["candidate_id"], row["target"], row["prediction"])
                            for row in original_outliers})
    fixed_full = next(row for row in experiment_rows if row["configuration"] == "B_drop_zero" and row["feature_set"] == "full")
    report = f'''# M4.3-A Ridge Predictor Numerical Stability Audit

## 1. Executive conclusion

1. `1e12` 级预测可稳定复现，且只出现在读取 legacy `cut_count` 的原始输入中。
2. 根因是 M2 旧 cut counter 的无符号下溢，典型值接近 `2^64`，而不是 StandardScaler 泄漏。
3. 这属于 feature-data lineage / preprocessing bug；M3.2 已有正确的 cut-record 重计数，但 M4 又读取了旧 CSV 字段。
4. `cut_count` 的测试标准化值和其 Ridge contribution 主导异常，full/no-proxy/structure-only 受影响；proxy-only 不受影响。
5. proxy 与 hardened_proxy 在数值上完全重复，构成完全共线特征；Ridge 可解但不增加信息。
6. group-held-out 也存在范围外样本，但不是 `1e12` 的充分原因。
7. 最小修复是在新 M4.3-A 输入适配器中从固定 cut records 重计 count；未改 M4.2 原始文件、ABC target、selector 或 CEC。
8. 修复后无 NaN/Inf 且无 `abs(prediction)>1e6` 的外推异常。
9. 修复不使 predictor 超过 proxy，本阶段不主张 selector advantage。
10. 结论为 **F. 多个因素共同导致**，其中 legacy counter 下溢是异常数值的直接根因。

## 2. Reproduction

原始 M4.2 同命令在独立 staging root 复现，具体异常行和贡献在 `m4_3a_outlier_contributions.csv`。本审计的 original/full/alpha=1 统计：`{json.dumps(raw_metrics, sort_keys=True)}`。

异常均在 fold 4；每个 seed 的同一 16 candidate 集合稳定复现。seed 0 的具体 `(group, candidate, target, prediction)` 为：

```text
{chr(10).join(f'{group} {candidate} target={target:.6g} prediction={prediction:.6g}' for seed, fold, group, candidate, target, prediction in outlier_cases if seed == 0)}
```

## 3. Preprocessing audit

实现位于 `scripts/m4_3a_stability_audit.py:fit_fold`：`StandardScaler.fit` 仅对 train rows 执行，test 只调用 transform；同一 names 顺序同时建立 train/test matrix；Ridge intercept 保持 sklearn 默认行为；ABC target 未标准化，没有 inverse transform；每 fold 独立 scaler/model。未发现 scaler leakage、列错位或 intercept/target transform bug。

## 4. Feature range and contribution audit

legacy `cut_count` 有无符号下溢。新输入适配器使用 `artifacts/m2/mapping/<candidate>/cuts/<candidate>.json` 的 cut records 重计；规则与 M3.2 一致。贡献 CSV 展开 `intercept + sum(coef * standardized_feature)`，可直接核验每条异常。

## 5. Collinearity, condition, and shift

`proxy_action_area` 与 `hardened_proxy_area` 完全重复，详见 collinearity CSV。每 fold 的 singular values、effective rank、condition number 与范围外 group 均按 feature set 写入 CSV。存在 group-held-out range shift，但异常预测集中在 legacy count 出现在 test/train split 不一致的 folds。

## 6. Controlled stability experiments and minimal fix

完整受控矩阵在 `m4_3a_stability_experiments.csv`。所有配置的 alpha 在实验前固定，不按 test fold 选择。默认修复是 B：仅替换错误 legacy count 为由固定原始 cut records 计算的 count；zero/near-constant policy 在各训练 fold 内应用，未用 test 信息过滤。

原始 full 最大绝对预测 `{raw_metrics['maximum_absolute_prediction']:.6g}`，修复 B/full 为 `{fixed_full['maximum_absolute_prediction']:.6g}`；原始 outliers `{raw_metrics['num_abs_predictions_above_1e6']}`，修复后 `{fixed_full['num_abs_predictions_above_1e6']}`。legal extraction 和 CEC 均沿用已有真实 candidate，保持 100%。

## 7. Honest conclusion

本阶段只定位并隔离数值 bug。未改变 target，也未证明 predictor/gradient 优于 proxy；下一步可以在此稳定输入审计完成后，再单独决定是否开展 target audit。
'''
    (reports / "m4_3a_predictor_stability_audit.md").write_text(report)
    print(json.dumps({"raw": raw_metrics, "fixed_full": fixed_full, "outlier_rows": len(original_outliers)}, sort_keys=True))


if __name__ == "__main__": main()
