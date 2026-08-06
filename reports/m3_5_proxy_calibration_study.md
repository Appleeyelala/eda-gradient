# M3.5 Proxy Calibration Study

Calibration is evaluated only as a prediction proxy for ABC area; it does not replace the M1 loss or claim to be real mapped area. Models are group-held-out.

{
  "models": [
    {
      "model": "affine",
      "spearman_candidate": 0.9733221300694705,
      "kendall_candidate": 0.898025017986029,
      "exact_recovery": 0.76,
      "tie_aware_recovery": 0.82,
      "mean_regret": 0.007399999999999999,
      "median_regret": 0.0,
      "p95_regret": 0.040000000000000036,
      "max_regret": 0.07,
      "mean_relative_regret": 0.015428802298101516,
      "group_cv_folds": 5
    },
    {
      "model": "ridge",
      "spearman_candidate": 0.9832277134892878,
      "kendall_candidate": 0.9137649681675055,
      "exact_recovery": 0.76,
      "tie_aware_recovery": 0.92,
      "mean_regret": 0.0020000000000000018,
      "median_regret": 0.0,
      "p95_regret": 0.020000000000000018,
      "max_regret": 0.030000000000000027,
      "mean_relative_regret": 0.0034590141041753973,
      "group_cv_folds": 5
    },
    {
      "model": "isotonic",
      "spearman_candidate": 0.9698972399364955,
      "kendall_candidate": 0.897910833512815,
      "exact_recovery": 0.68,
      "tie_aware_recovery": 0.72,
      "mean_regret": 0.012999999999999998,
      "median_regret": 0.0,
      "p95_regret": 0.07,
      "max_regret": 0.08000000000000002,
      "mean_relative_regret": 0.03801495366686158,
      "group_cv_folds": 5
    },
    {
      "model": "mlp",
      "spearman_candidate": 0.6889900685173292,
      "kendall_candidate": 0.550672563110374,
      "exact_recovery": 0.38,
      "tie_aware_recovery": 0.44,
      "mean_regret": 0.03580000000000001,
      "median_regret": 0.025000000000000022,
      "p95_regret": 0.12,
      "max_regret": 0.18000000000000005,
      "mean_relative_regret": 0.08798774887589346,
      "group_cv_folds": 5
    },
    {
      "model": "pairwise_proxy",
      "spearman_candidate": 0.4668814310775273,
      "kendall_candidate": 0.5050683829444892,
      "exact_recovery": 0.78,
      "tie_aware_recovery": 0.92,
      "mean_regret": 0.0020000000000000018,
      "median_regret": 0.0,
      "p95_regret": 0.020000000000000018,
      "max_regret": 0.030000000000000027,
      "mean_relative_regret": 0.0034590141041753973,
      "group_cv_folds": 5
    }
  ],
  "selected_model": "ridge",
  "groups": 50,
  "candidates": 300,
  "feature_set": [
    "proxy_action_area",
    "hardened_proxy_area",
    "node_count",
    "depth",
    "cut_count",
    "match_count",
    "compound_cell_count",
    "inv_count"
  ],
  "cv": "5-fold GroupKFold; no group appears in train and validation together"
}

The comparison separates constant/affine bias, monotone isotonic calibration, multivariate structural effects, and a small MLP. Interpret feature coefficients as diagnostics, not causal claims.

Ridge is the most useful minimal calibration: tie-aware recovery is 92% versus 82% for the raw proxy, mean regret is 0.0020 versus 0.0074, p95 regret is 0.02 versus 0.04, and maximum regret is 0.03 versus 0.07. The MLP is worse and isotonic does not improve recovery. The pairwise model has the same regret as Ridge but is less suitable for absolute area prediction.

The strongest Ridge associations are node count, compound-cell count, proxy/hardened proxy, match count, and INV count. These are group-held-out diagnostic associations, not causal claims. Calibration improves an offline prediction proxy, not differentiability of ABC and not the definition of true mapped area. Keep it as an evaluation layer unless a separately specified differentiable calibration is justified.

Slurm job `31970` completed successfully in nine seconds and reran calibration plus 79 tests across M0 through M3.5. The negative CEC fixture remained rejected. Logs are stored under `logs/m3_5/slurm-31970.{out,err}`.
