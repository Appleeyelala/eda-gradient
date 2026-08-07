# M4.4-B2.1 Predictor/Gradient Decision Consistency Audit

## Root Cause

**D. gradient hardening candidate mapping error**, with **B. ambiguous recovery reporting**. B2 correctly computed gradient hard choice and compared it to Ridge hard greedy (`recovery=100%`), but passed `one_hot(hard_choice)` to a helper that selects `argmin(score)`. Thus the published gradient decision was candidate 0 for hard choices 1/2/3, and candidate 1 for hard choice 0, rather than the hardened candidate. No ABC mapping, model, feature, target, alpha, temperature, step, initialization, or seed changed here.

## Candidate Encoding and Corners

The manifest and mapping rows prove `encode(a,b)=2*a+b`: `(0,0)->0`, `(0,1)->1`, `(1,0)->2`, `(1,1)->3`. All 250 groups satisfy encode/decode round trips and candidate/topology/ABC joins. Every one-hot soft corner score equals its hard Ridge score within `1e-09`.

## Corrected Result

The summary below is derived from frozen B2 scores and the already frozen/mapped ABC CSVs. Corrected gradient hardening exactly equals Ridge hard greedy and soft-corner global optimum for every group; both equal proxy's deterministic first-tie candidate in this benchmark. Therefore B2's reported worse gradient regret is a post-final implementation/reporting error, not optimizer failure. The correction changes reported hard candidate choices and is explicitly diagnostic, not a new unbiased final confirmation.

```json
[
  {
    "split": "development",
    "method": "original_gradient",
    "mean_regret": 0.029500000000000002,
    "median_regret": 0.039999999999999925,
    "worst_regret": 0.08999999999999997,
    "tie_aware_recovery": 0.29,
    "exact_recovery": 0.13
  },
  {
    "split": "development",
    "method": "corrected_gradient",
    "mean_regret": 0.0203,
    "median_regret": 0.0050000000000000044,
    "worst_regret": 0.08000000000000007,
    "tie_aware_recovery": 0.5,
    "exact_recovery": 0.46
  },
  {
    "split": "development",
    "method": "ridge_hard",
    "mean_regret": 0.0203,
    "median_regret": 0.0050000000000000044,
    "worst_regret": 0.08000000000000007,
    "tie_aware_recovery": 0.5,
    "exact_recovery": 0.46
  },
  {
    "split": "development",
    "method": "proxy",
    "mean_regret": 0.0203,
    "median_regret": 0.0050000000000000044,
    "worst_regret": 0.08000000000000007,
    "tie_aware_recovery": 0.5,
    "exact_recovery": 0.46
  },
  {
    "split": "locked_validation",
    "method": "original_gradient",
    "mean_regret": 0.025199999999999986,
    "median_regret": 0.010000000000000009,
    "worst_regret": 0.07999999999999996,
    "tie_aware_recovery": 0.28,
    "exact_recovery": 0.16
  },
  {
    "split": "locked_validation",
    "method": "corrected_gradient",
    "mean_regret": 0.018199999999999977,
    "median_regret": 0.009999999999999953,
    "worst_regret": 0.06999999999999984,
    "tie_aware_recovery": 0.46,
    "exact_recovery": 0.44
  },
  {
    "split": "locked_validation",
    "method": "ridge_hard",
    "mean_regret": 0.018199999999999977,
    "median_regret": 0.009999999999999953,
    "worst_regret": 0.06999999999999984,
    "tie_aware_recovery": 0.46,
    "exact_recovery": 0.44
  },
  {
    "split": "locked_validation",
    "method": "proxy",
    "mean_regret": 0.018199999999999977,
    "median_regret": 0.009999999999999953,
    "worst_regret": 0.06999999999999984,
    "tie_aware_recovery": 0.46,
    "exact_recovery": 0.44
  },
  {
    "split": "final_test",
    "method": "original_gradient",
    "mean_regret": 0.026799999999999997,
    "median_regret": 0.030000000000000027,
    "worst_regret": 0.08999999999999986,
    "tie_aware_recovery": 0.36,
    "exact_recovery": 0.19
  },
  {
    "split": "final_test",
    "method": "corrected_gradient",
    "mean_regret": 0.02099999999999999,
    "median_regret": 0.029999999999999805,
    "worst_regret": 0.07000000000000006,
    "tie_aware_recovery": 0.44,
    "exact_recovery": 0.41
  },
  {
    "split": "final_test",
    "method": "ridge_hard",
    "mean_regret": 0.02099999999999999,
    "median_regret": 0.029999999999999805,
    "worst_regret": 0.07000000000000006,
    "tie_aware_recovery": 0.44,
    "exact_recovery": 0.41
  },
  {
    "split": "final_test",
    "method": "proxy",
    "mean_regret": 0.02099999999999999,
    "median_regret": 0.029999999999999805,
    "worst_regret": 0.07000000000000006,
    "tie_aware_recovery": 0.44,
    "exact_recovery": 0.41
  }
]
```

Affected validation and final examples are all rows where `choice_changed=true` in `m4_4b2_1_original_vs_corrected.csv`; e.g. the first such row in each split is mechanically traceable there. Legal extraction and CEC remain 100% because only result interpretation changed.
