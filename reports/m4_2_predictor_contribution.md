# M4.2 Predictor Contribution and Selector Advantage Diagnosis

## A. 实验设置

- 50 groups，固定 5-fold GroupKFold；同一 group 不跨 train/test。
- 每图 2 个内部可选择 e-class，每类 2 个 alternatives，共 4 个 hard candidates（200 candidate records）。
- Predictor 为 StandardScaler + Ridge(alpha=1.0)；正式重复 seeds 为 [0, 1, 2]。
- ABC area 直接读取统一评估产物 `reports/m3_4_candidate_metrics.csv` 的 `abc_mapped_area`；所有候选继续要求已有 CEC 通过。

## B. 三种 selector 对比

```json
{
  "gradient_correction_rate": 0.0,
  "gradient_differs_predictor_groups": "g041;g042;g046",
  "gradient_matches_abc_optimum_exact_rate": 0.7,
  "gradient_matches_abc_optimum_tie_rate": 0.82,
  "groups": 50,
  "num_gradient_wrong": 9,
  "num_predictor_wrong": 8,
  "num_proxy_wrong_tie_aware": 7,
  "predictor_corrected_proxy_groups": "",
  "predictor_correction_rate": 0.0,
  "predictor_matches_abc_optimum_exact_rate": 0.76,
  "predictor_matches_abc_optimum_tie_rate": 0.84,
  "predictor_vs_gradient_same_rate": 0.94,
  "proxy_matches_abc_optimum_exact_rate": 0.82,
  "proxy_matches_abc_optimum_tie_rate": 0.86,
  "proxy_vs_gradient_same_rate": 0.88,
  "proxy_vs_predictor_same_rate": 0.94,
  "proxy_wrong_groups": "g001;g009;g011;g013;g019;g044;g049",
  "three_selectors_same_groups": 44
}
```

## C. 逐 group 一致性与纠错

逐候选记录见 `reports/m4_2_candidate_diagnostics.csv`，逐 group 选择见 `reports/m4_2_group_summary.csv`。Tie-aware epsilon 为 `1e-09`。纠错只在 proxy 非 ABC tie-optimal 的 group 上计算。

## D. 特征贡献

按 5 folds 的平均标准化 Ridge 系数绝对值排序：

```json
[
  [
    "proxy_action_area",
    0.07137490258132187
  ],
  [
    "hardened_proxy_area",
    0.07137490258131987
  ],
  [
    "node_count",
    0.03861905908166441
  ],
  [
    "match_count",
    0.022573354602112995
  ],
  [
    "depth",
    0.002811244848151886
  ],
  [
    "cut_count",
    0.0011827365189873487
  ]
]
```

`raw_weight_original_units` 为标准化系数除以训练 fold 的 feature scale；有效贡献排序使用标准化空间系数，避免只看原始单位权重。完整结果见 `reports/m4_2_feature_contributions.csv`。

## E. 消融结果

```json
[
  {
    "ablation": "proxy-only",
    "features": "proxy_action_area;hardened_proxy_area",
    "test_mae": 0.0271158778442795,
    "test_rmse": 0.03559602380989631,
    "spearman": 0.8425908639667462,
    "spearman_evaluable_groups": 48,
    "pairwise_ranking_accuracy": 0.888,
    "predictor_greedy_mean_abc_area": 0.47580000000000006,
    "predictor_greedy_mean_abc_regret": 0.005199999999999999,
    "factorized_gradient_mean_abc_area": 0.4764000000000001,
    "factorized_gradient_mean_abc_regret": 0.005799999999999997,
    "predictor_tie_aware_recovery": 0.86,
    "gradient_tie_aware_recovery": 0.84,
    "cec_pass_rate": 1.0,
    "legal_extraction_rate": 1.0,
    "gradient_recovers_predictor_rate": 0.9
  },
  {
    "ablation": "no-proxy",
    "features": "node_count;depth;cut_count;match_count",
    "test_mae": 5162911845650.713,
    "test_rmse": 18253649883639.676,
    "spearman": 0.29107282540311125,
    "spearman_evaluable_groups": 49,
    "pairwise_ranking_accuracy": 0.516,
    "predictor_greedy_mean_abc_area": 0.4952,
    "predictor_greedy_mean_abc_regret": 0.0246,
    "factorized_gradient_mean_abc_area": 0.4952,
    "factorized_gradient_mean_abc_regret": 0.0246,
    "predictor_tie_aware_recovery": 0.42,
    "gradient_tie_aware_recovery": 0.42,
    "cec_pass_rate": 1.0,
    "legal_extraction_rate": 1.0,
    "gradient_recovers_predictor_rate": 1.0
  },
  {
    "ablation": "structure-only",
    "features": "node_count;depth;cut_count;match_count",
    "test_mae": 5162911845650.713,
    "test_rmse": 18253649883639.676,
    "spearman": 0.29107282540311125,
    "spearman_evaluable_groups": 49,
    "pairwise_ranking_accuracy": 0.516,
    "predictor_greedy_mean_abc_area": 0.4952,
    "predictor_greedy_mean_abc_regret": 0.0246,
    "factorized_gradient_mean_abc_area": 0.4952,
    "factorized_gradient_mean_abc_regret": 0.0246,
    "predictor_tie_aware_recovery": 0.42,
    "gradient_tie_aware_recovery": 0.42,
    "cec_pass_rate": 1.0,
    "legal_extraction_rate": 1.0,
    "gradient_recovers_predictor_rate": 1.0
  },
  {
    "ablation": "full",
    "features": "proxy_action_area;hardened_proxy_area;node_count;depth;cut_count;match_count",
    "test_mae": 1971461798598.884,
    "test_rmse": 6970170033197.399,
    "spearman": 0.8131888742515244,
    "spearman_evaluable_groups": 49,
    "pairwise_ranking_accuracy": 0.8946666666666667,
    "predictor_greedy_mean_abc_area": 0.4764000000000001,
    "predictor_greedy_mean_abc_regret": 0.0058,
    "factorized_gradient_mean_abc_area": 0.4766,
    "factorized_gradient_mean_abc_regret": 0.006,
    "predictor_tie_aware_recovery": 0.84,
    "gradient_tie_aware_recovery": 0.82,
    "cec_pass_rate": 1.0,
    "legal_extraction_rate": 1.0,
    "gradient_recovers_predictor_rate": 0.94
  }
]
```

当前 M4.1 六特征接口中，`no-proxy` 与 `structure-only` 都是 node/depth/cut/match，因此两者有意相同。

## F. Soft-to-hard 结果

```json
{
  "gradient_recovers_predictor_greedy_rate": 0.94,
  "hardened_tie_aware_abc_recovery": 0.82,
  "note": "Outer-product one-hot corners reproduce all four hard feature vectors exactly; interior mixtures need not correspond to a netlist.",
  "one_hot_representation_matches_hard_predictor_rate": 1.0,
  "pearson_soft_predictor_vs_hardened_abc": 0.6659418376114493,
  "spearman_soft_predictor_vs_hardened_abc": 0.9654637750708571
}
```

外积表示的四个 one-hot corner 精确恢复四个 hard feature vector，不丢失可枚举候选；但内部 soft mixture 不是实际 netlist，其 predictor 数值与 hard ABC area 不能解释为同一物理量。

## G. Optimizer 检查与数值稳定性

```json
[
  {
    "configuration": "current_default",
    "rows": 50,
    "predictor_recovery_rate": 0.94,
    "mean_relative_fd_error": 5.114234368484869e-10,
    "max_relative_fd_error": 5.190596279057163e-09
  },
  {
    "configuration": "long_optimization",
    "rows": 50,
    "predictor_recovery_rate": 0.94,
    "mean_relative_fd_error": 5.114234368484869e-10,
    "max_relative_fd_error": 5.190596279057163e-09
  },
  {
    "configuration": "multiple_initializations",
    "rows": 150,
    "predictor_recovery_rate": 0.66,
    "mean_relative_fd_error": 5.11423436848487e-10,
    "max_relative_fd_error": 5.190596279057163e-09
  },
  {
    "configuration": "short_optimization",
    "rows": 50,
    "predictor_recovery_rate": 0.94,
    "mean_relative_fd_error": 5.114234368484869e-10,
    "max_relative_fd_error": 5.190596279057163e-09
  },
  {
    "configuration": "temperature_high",
    "rows": 50,
    "predictor_recovery_rate": 0.94,
    "mean_relative_fd_error": 1.0095357759608584e-08,
    "max_relative_fd_error": 1.0546929437114407e-07
  },
  {
    "configuration": "temperature_low",
    "rows": 50,
    "predictor_recovery_rate": 0.92,
    "mean_relative_fd_error": 3.799989206366364e-10,
    "max_relative_fd_error": 5.174211474282615e-09
  }
]
```

full Ridge 在 held-out fold 出现严重外推：full 的 test MAE/RMSE 为 `1.971e+12`/`6.97e+12`，no-proxy 与 structure-only 为约 `5.16e12`/`1.83e13`。因此 selector 的有限差分同时报告绝对误差和相对误差；最大相对误差由 summary.json 给出。该问题指向 predictor 的特征尺度/跨 group 外推稳定性，而不是 ABC 或 CEC 失败。

三次正式重复汇总如下；逐次选择记录统一保存在 `reports/m4_2_repeated_runs.csv`：

```json
[
  {
    "ablation": "proxy-only",
    "seeds": "0;1;2",
    "predictor_recovery_mean": 0.9,
    "predictor_recovery_std": 0.0,
    "gradient_choice_stability_rate": 1.0,
    "run_files": "reports/m4_2_repeated_runs.csv"
  },
  {
    "ablation": "no-proxy",
    "seeds": "0;1;2",
    "predictor_recovery_mean": 1.0,
    "predictor_recovery_std": 0.0,
    "gradient_choice_stability_rate": 1.0,
    "run_files": "reports/m4_2_repeated_runs.csv"
  },
  {
    "ablation": "structure-only",
    "seeds": "0;1;2",
    "predictor_recovery_mean": 1.0,
    "predictor_recovery_std": 0.0,
    "gradient_choice_stability_rate": 1.0,
    "run_files": "reports/m4_2_repeated_runs.csv"
  },
  {
    "ablation": "full",
    "seeds": "0;1;2",
    "predictor_recovery_mean": 0.94,
    "predictor_recovery_std": 0.0,
    "gradient_choice_stability_rate": 1.0,
    "run_files": "reports/m4_2_repeated_runs.csv"
  }
]
```

## H. 结论

M4.2 是诊断，不宣称 predictor 或 gradient 优于 proxy。瓶颈依据上述逐 group 纠错率、消融和 optimizer recovery 排序：若 full/no-proxy 未改善 proxy-only，则证据首先指向 feature design / predictor capacity；若 optimizer recovery 接近 100%，optimizer/recovery 不是主因；四候选中三种 selector 的高一致率则支持 candidate-space limitation。未实现 GNN、shared-DAG、cycle penalty、新 selector，也未扩大 E-graph。
