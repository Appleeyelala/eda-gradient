# M3.2 Cross-Topology Calibration

## Confirmed facts

- **groups**: 50
- **candidates**: 300
- **failed_groups**: 10
- **pairwise_inversions**: 32
- **mean_spearman**: 0.8687363214882992
- **mean_kendall**: 0.8827738927738927
- **area_conflicts**: {'m0_vs_m1': 61, 'm0_vs_abc': 93, 'm0_vs_mockturtle': 102}
- **minimum_counterexample_group**: g001
- **minimum_counterexample_pair**: ['g001_c00', 'g001_c01']

The first blocking result is an area/candidate-space mismatch: M0 differs from M1 hardened for 61 candidates, from ABC fixed-flow for 93, and from mockturtle for 102. Consequently these rankings are separate measurement conventions; M0 is not labeled the unique real area. The ten failed groups are those where the M1-soft minimum has a strictly worse M0 area under epsilon `1e-9`. All recorded candidates are tree-like. The mechanically smallest inversion is `g001_c00` versus `g001_c01`: their M1-soft ordering is 0.31 < 0.35, while M0 orders 0.36 > 0.35 and ABC orders 0.36 > 0.35. For `g001_c00`, M1 hardened and mockturtle both report 0.31, so this is not a same-topology soft-to-hard numerical gap.

The legacy M2 `cut_count` field also contains unsigned-underflow values (for example `18446744073709540904`). M3.2 recomputes `cut_count` from the cut records and preserves the legacy value in `legacy_cut_count`; those values must not be used for causal interpretation.

## Possible causes

The M0 and M1 action/candidate sets, phase/inverter accounting, or artifact lineage may differ. Compound-cell availability, action-count imbalance, cut pruning, depth-dependent mixtures, and mapper-specific phase treatment are secondary hypotheses only. Library and fixed configuration hashes remain constant across M2 candidates. Per the stop rule, no causal structural interpretation is made while the 61 M0/M1 discrepancies and cut-counter underflow remain.

## Not proven

This analysis does not prove that depth, cuts, matches, or compound cells cause an inversion. It does not establish differentiability of ABC area or a new synthesis algorithm. The minimum counterexample retains both topology and full match/covering records, but the exact origin of the M0/M1 candidate-space mismatch remains unresolved.

## Follow-up calibration checks

First reconcile M0 and M1 action identities, inverter/phase costs, artifact provenance, and the legacy cut counter on `g001_c00`. Only after the area convention is resolved may future work test normalization or held-out monotonic calibration. None is implemented here, and M4 should not begin.

## Validation

Slurm job `31963` completed successfully. It regenerated the analysis and ran 69 tests across M0, M0.5, M1, M2, M3, M3.1, and M3.2. The deliberately inequivalent CEC fixture remained rejected. Logs are stored under `logs/m3_2/slurm-31963.{out,err}`.
