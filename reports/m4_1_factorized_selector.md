# M4.1 Internal E-class Factorized Selector

{
  "groups": 50,
  "internal_selectable_eclasses": 100,
  "legal_extraction_rate": 1.0,
  "cec_rate": 1.0,
  "max_gradient_error": 6.931804327585389e-11,
  "baselines": [
    {
      "method": "random",
      "mean_abc_area": 0.509,
      "mean_regret": 0.038400000000000004
    },
    {
      "method": "node_count",
      "mean_abc_area": 0.48979999999999996,
      "mean_regret": 0.0192
    },
    {
      "method": "proxy",
      "mean_abc_area": 0.4758,
      "mean_regret": 0.005199999999999999
    },
    {
      "method": "factorized_gradient",
      "mean_abc_area": 0.4758,
      "mean_regret": 0.005199999999999999
    }
  ],
  "scope": "two binary internal e-classes and four provenance-backed strict-equivalent extractions per group; no shared DAG"
}

M4 used one root selector. M4.1 uses independent logits for two internal e-classes, outer-product soft extraction probabilities, child-first dependency order, and per-class hardening. The predictor remains group-held-out Ridge. No shared-DAG, cycle-rich e-graph, SmoothE penalty, or M5 work is included.

Factorized gradient and proxy greedy both achieve mean ABC regret `0.0052`; factorization does not improve area in this restricted four-extraction dataset. Random regret is `0.0384` and node-count regret is `0.0192`. Slurm job `31974` completed successfully in 11 seconds and ran 89 tests across M0 through M4.1. The negative CEC fixture remained rejected; logs are under `logs/m4_1/slurm-31974.{out,err}`.
