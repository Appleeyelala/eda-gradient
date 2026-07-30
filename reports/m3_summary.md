# M3 Summary

M3 uses topology-level logits over complete M2 candidates and precomputed M1 soft mapped area. It is a bridge experiment, not e-graph or SmoothE optimization.

The selector variable is one logit per complete topology within each group. The training cost is M1 `final_soft_area`, not M0 area. The group cost is `sum(softmax(logits / temperature) * m1_soft_area)`. Finite-difference and autograd gradients passed the M3 unit test. All 250 hardened choices were members of their source candidate groups and passed strict CEC.

M3 recovered the M0-area oracle in 76% of group/seed runs and the M1 soft-cost greedy choice in 100% of runs. The selected ABC area averaged 0.4764 versus 0.5204 for the fixed random baseline; node-count oracle recovery was 46%. M3 and M1 greedy therefore agree in this candidate space, so M3 does not demonstrate superiority over direct enumeration or greedy selection. Repeated selector execution with identical inputs produced identical selections and probabilities.

The result supports a limited M4 bridge condition: at least 20 groups, finite gradients, complete CEC success, stable seeds, and no average random-baseline regression are satisfied. It does not justify claiming e-graph optimization, e-node selection, local factorization, topology-changing synthesis, shared-DAG support, or gradient superiority over discrete search.

- groups: 50
- candidates: 300
- seeds: 5
- runs: 250
- m3_oracle_recovery_rate: 0.76
- m1_soft_greedy_recovery_rate: 1.0
- node_count_recovery_rate: 0.46
- average_selected_abc_area: 0.4764
- random_average_area: 0.5204
- average_relative_area_gap: 0.006639099367928307
- median_relative_area_gap: 0.0
- worst_relative_area_gap: 0.22033898305084748
- cec_rate: 1.0
- all_seed_choices_stable: True

M3 does not establish superiority over discrete enumeration, e-node selection, local factorization, shared-DAG optimization, or topology-changing synthesis.
