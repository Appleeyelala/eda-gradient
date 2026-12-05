# M3.1 Summary

- **groups**: 50
- **candidates**: 300
- **runs**: 250
- **m3_soft_greedy_agreement**: 1.0
- **m3_oracle_recovery**: 0.8
- **soft_greedy_m0_gap_nonzero_groups**: 10
- **m3_m0_gap_nonzero_groups**: 10
- **soft_m0_spearman_mean**: 0.8687363214882992
- **soft_m0_kendall_mean**: 0.8827738927738927
- **soft_greedy_m0_gap_max**: 0.050000000000000044
- **m3_m0_gap_max**: 0.050000000000000044
- **soft_to_hard_gap_mean**: 2.7755575615628915e-18
- **soft_to_hard_gap_max**: 2.220446049250313e-16
- **objective_max_abs_error**: 1.1102230246251565e-16
- **cec_rate**: 1.0
- **diagnosis**: B: M3 matches M1 soft greedy, but M1 soft ranking is not equivalent to M0 hard ranking.

The result distinguishes implementation correctness (M3 versus its soft objective) from calibration (M1 soft area versus M0 hard area). No M4 algorithm is introduced.

Slurm validation job `31962` completed successfully and reran the M3 and M3.1 test suites.
