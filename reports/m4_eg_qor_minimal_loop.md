# M4-EG-QoR-Minimal-Loop

{
  "groups": 50,
  "candidates": 300,
  "eclass_alternatives": 300,
  "group_cv_folds": 5,
  "legal_extraction_rate": 1.0,
  "cec_rate": 1.0,
  "finite_difference": [
    {
      "group_id": "g004",
      "autograd": 0.0048155626450004565,
      "finite_difference": 0.004815562670845708,
      "absolute_error": 2.5845251286349402e-11
    }
  ],
  "baselines": [
    {
      "method": "random",
      "recovery": 0.18,
      "mean_regret": 0.023400000000000008
    },
    {
      "method": "node_count",
      "recovery": 0.5,
      "mean_regret": 0.024
    },
    {
      "method": "proxy",
      "recovery": 0.76,
      "mean_regret": 0.007399999999999999
    },
    {
      "method": "gradient_predictor",
      "recovery": 0.76,
      "mean_regret": 0.0020000000000000018
    }
  ],
  "representation": "root e-class alternatives with provenance to verified M2 AIGs; not a full internal e-node conversion"
}

Held-out gradient predictor mean regret is `0.0020`, matching the calibrated proxy baseline, with 76% oracle recovery; random and node-count recoveries are 18% and 50%. Selector finite-difference absolute error is `2.6e-11`. All 50 hardenings were legal and all 50 CEC checks passed. Slurm job `31972` completed successfully and ran 84 tests across M0 through M4; logs are under `logs/m4/slurm-31972.{out,err}`.

The selector is defined over e-class alternatives and its soft feature vector is fed into a Ridge QoR predictor. Hard extraction delegates to each provenance AIG, then uses the existing strict CEC/ABC artifacts. This is a minimal E-graph bridge, not full local e-graph rewriting or shared-DAG extraction.
