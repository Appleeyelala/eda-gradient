# M1 Results

Formal pipeline: Slurm job `31183`, state `COMPLETED`, elapsed `00:01:11`,
MaxRSS `273228K`, exit `0:0`. Every row represents seeds 0 through 4; metrics
are identical across seeds except measured runtime.

| Case | Seed | Initial soft area | Final soft area | M0 optimum | M1 hard | Gap | Initial root entropy | Final root entropy | Final max p | Gradient check | CEC | Steps | Runtime (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| case1_and2 | 0-4 | 0.1575 | 0.09 | 0.09 | 0.09 | 0 | 2.07944 | 0.69315 | 0.5 | finite autograd | 5/5 | 1000 | 0.74-1.08 |
| case2_and_tree | 0-4 | 0.2950 | 0.18 | 0.18 | 0.18 | 0 | 2.07944 | 0.69315 | 0.5 | finite autograd | 5/5 | 1000 | 1.38-1.40 |
| case3_and_or | 0-4 | 0.2550 | 0.09 | 0.09 | 0.09 | 0 | 2.48491 | 0.69315 | 0.5 | finite difference pass | 5/5 | 1000 | 1.55-1.58 |
| case4_distributive_a | 0-4 | 0.3330 | 0.10 | 0.10 | 0.10 | 0 | 2.99573 | 0.69315 | 0.5 | finite autograd | 5/5 | 1000 | 2.47-2.49 |
| case5_distributive_b | 0-4 | 0.2550 | 0.10 | 0.10 | 0.10 | 0 | 2.48491 | 0.69315 | 0.5 | finite autograd | 5/5 | 1000 | 1.53-1.57 |

Recovery and strict CEC are both 25/25. Case 3 central finite differences
passed at relative tolerance `1e-5`. The final root probability is split
equally across two functionally equivalent, equal-area optimal actions, hence
max probability `0.5` and entropy `ln(2)`; probability concentrated on the
optimal equivalence class rather than a unique action.

| Random hard baseline | min | mean | max |
|---|---:|---:|---:|
| case1_and2 | 0.09 | 0.146 | 0.17 |
| case2_and_tree | 0.22 | 0.338 | 0.41 |
| case3_and_or | 0.21 | 0.268 | 0.36 |
| case4_distributive_a | 0.31 | 0.386 | 0.55 |
| case5_distributive_b | 0.10 | 0.282 | 0.36 |

Detailed per-seed probabilities, selected actions, logs, runtimes, and CEC
decisions are in `artifacts/m1/results.json`, `artifacts/m1/training/`, and
`logs/m1/`. The final unit-test Slurm job `31186` passed 12 tests; the formal
integration run generated 25 action-to-netlist-to-CEC results.
