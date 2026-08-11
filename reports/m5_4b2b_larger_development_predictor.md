# M5.4-B2B Larger-Development Predictor Audit

All results are corrected-canonical-baseline development evidence. No gradient, confirmation benchmark, or ABC mapping was run.

## Aggregate Results

| Protocol | Model | Mean regret | Net corrections |
|---|---:|---:|---:|
| P1 | A_absolute_proxy_wl | 0.05484 | -71 |
| P1 | B_proxy_residual_wl | 0.05505 | -73 |
| P1 | C_pairwise_proxy_wl | 0.05520 | -73 |
| P1 | D_absolute_wl_only | 0.05499 | -72 |
| P1 | E_proxy_residual_all_topology | 0.05491 | -73 |
| P2 | A_absolute_proxy_wl | 0.05652 | -48 |
| P2 | B_proxy_residual_wl | 0.05652 | -48 |
| P2 | C_pairwise_proxy_wl | 0.05652 | -48 |
| P2 | D_absolute_wl_only | 0.05652 | -48 |
| P2 | E_proxy_residual_all_topology | 0.05652 | -48 |
| P3-A | A_absolute_proxy_wl | 0.05355 | -32 |
| P3-A | B_proxy_residual_wl | 0.05355 | -32 |
| P3-A | C_pairwise_proxy_wl | 0.05355 | -32 |
| P3-A | D_absolute_wl_only | 0.05355 | -32 |
| P3-A | E_proxy_residual_all_topology | 0.05355 | -32 |
| P3-B | A_absolute_proxy_wl | 0.05652 | -48 |
| P3-B | B_proxy_residual_wl | 0.05652 | -48 |
| P3-B | C_pairwise_proxy_wl | 0.05652 | -48 |
| P3-B | D_absolute_wl_only | 0.05652 | -48 |
| P3-B | E_proxy_residual_all_topology | 0.05652 | -48 |

## Primary By Regime

| Regime | Mean regret | Net corrections |
|---|---:|---:|
| R0_small_shallow | 0.07631 | -25 |
| R1_medium_deeper | 0.05476 | -14 |
| R2_high_fanout_shared | 0.05614 | -12 |
| R3_nested_reconvergent | 0.04831 | 4 |
| R4_polarity_heavy | 0.05470 | -4 |
| R5_two_eclass_interaction | 0.04867 | 3 |

## Primary Gate

Primary `B_proxy_residual_wl` gate: **fail**.

```json
{
  "P1_regret_improved": true,
  "P1_net_corrections_positive": false,
  "P1_bootstrap_supports_improvement": true,
  "P2_at_least_5_of_6_not_degraded": true,
  "P3A_not_degraded": true,
  "P3B_not_degraded": true,
  "P3_any_positive_net": false,
  "legal_and_cec_100pct": true
}
```

The lower mean regret and bootstrap direction do not override the net-correction gate: the primary makes many more new errors than corrections.
