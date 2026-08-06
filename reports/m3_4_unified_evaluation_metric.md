# M3.4 Unified Evaluation Metric and Proxy Validation

## Definitions

- `proxy_action_area`: M1 action-graph recursive cost, the differentiable proxy.
- `hardened_proxy_area`: M1 argmax action trace recomputed discretely.
- `abc_mapped_area`: ABC fixed-flow area of the original candidate AIG.

## Results

- **groups**: 50
- **candidates**: 300
- **proxy_abc_spearman_mean**: 0.8425927021727178
- **proxy_abc_kendall_mean**: 0.858991008991009
- **hardened_abc_spearman_mean**: 0.8425927021727178
- **hardened_abc_kendall_mean**: 0.858991008991009
- **exact_recovery**: 0.76
- **tie_aware_recovery**: 0.82
- **mean_regret**: 0.007399999999999999
- **median_regret**: 0.0
- **max_regret**: 0.07
- **p95_regret**: 0.040000000000000036
- **mean_relative_regret**: 0.015428802298101516
- **ranking_inversions**: 36
- **abc_rerun_candidates**: 300

## Interpretation

The proxy is a valid internally consistent action cost after the M3.3 M0 phase-order fix, but it is not automatically the final ABC metric. ABC may choose a different cover after reading the behavioral hardened netlist; this is visible in the saved cell histograms and per-candidate CEC records. Proxy-guided cross-topology selection should therefore be reported with ABC regret, not proxy area alone. This stage does not modify M1 loss or add a selector.

The all-candidate ABC rerun on M1 hardened behavioral netlists completed for 300/300 candidates with strict CEC. Their mapped areas differ from original-topology ABC fixed areas for 89 candidates; the mean hardened-minus-original difference is `-0.0064` and the maximum is `0.13`. This confirms that original-topology mapping and remapping a hardened netlist are distinct measurements. The proxy-to-hardened-ABC difference has mean `-0.0120`.

## Reproducibility

All candidates use the committed M2 result rows, the same library/configuration hashes, and strict CEC flags. ABC rerun mode is available through `--run-abc`; failures are retained as structured records rather than silently omitted.

Slurm job `31968` completed successfully in 34 seconds and ran the full 300-candidate ABC/CEC evaluation plus M3.4 tests. Logs are stored under `logs/m3_4/slurm-31968.{out,err}`. Earlier jobs `31965` and `31966` failed before producing accepted metrics due to script/path errors and are not used as results.

Regression job `31969` completed successfully in eight seconds and ran 76 tests across M0, M0.5, M1, M2, M3, M3.1, M3.2, M3.3, and M3.4. Its logs are stored under `logs/m3_4/regression-31969.{out,err}`.
