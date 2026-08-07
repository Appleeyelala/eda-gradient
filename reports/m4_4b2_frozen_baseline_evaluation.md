# M4.4-B2 Frozen Baseline and Final Evaluation

## Protocol and Leakage Control

The B1 lock verified as `e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f`; formal function/topology overlap is zero. The final mapping had no area labels before the freeze record. All predictor configurations, `alpha=1.0`, train-only `StandardScaler`, seeds `0,1,2`, tie tolerance `1e-9`, and factorized-gradient temperature `0.08` / 250 steps / zero initialization were pre-registered in `configs/m4_4b2_frozen_eval.json`.

The canonical proxy is exactly the locked B1 `proxy_action_area` (`aig_nodes * 0.04`). Candidate/group identifiers and test ABC labels are not model features. Development was used for OOF workflow checks; locked validation was evaluated once with models/scalers fitted only on development.

## Development and Locked Validation

Across all three fixed seeds, each absolute/residual Ridge configuration selected exactly the same candidate as canonical proxy: development regret `0.0203`, tie-aware recovery `0.50`; locked-validation regret `0.0182`, tie-aware recovery `0.46`. Their correction, new-error, and net-correction counts are all zero.

The prescribed factorized gradient recovers its predictor-greedy candidate at 100%, with finite-difference error `1.11e-10`, but has worse locked-validation regret `0.0252` versus proxy `0.0182`. Its paired regret difference is `+0.0070`, 95% bootstrap CI `[+0.0024,+0.0116]`, with 12/11/27 win/tie/loss groups.

## Freeze and Final Test

The code/config commit is `3ff88a3047549e807404f400678282720e54074b`; the recorded freeze commit is `ec3e3423e551d81f080558c0f0c7fad27d84c44b`. `model_freeze.json` records the development scaler fingerprint `5af0fea7bd4b7418183d2e3a81f47a536db31612eb7cc70891fd816f33b64c73` and model hash `2e8322e8f1546cfed2439fd2ce3df47531155e43a9a209ec08094ce2c203a927`.

Final ABC was explicitly unlocked only after this record. The frozen configuration was refit on development+locked-validation; retrain hash is `c0c81be8a3940cb896d088edcfe75dfee57c812e9511694c514fbe72206bb1a2`.

On final test, canonical proxy and every Ridge variant have mean/median/worst regret `0.0210/0.0300/0.0700`, exact/tie-aware recovery `0.41/0.44`, and zero correction/new-error/net-correction. Thus Ridge point prediction changes MAE/RMSE but does not change hard selector choices. The factorized gradient has `0.0268/0.0300/0.0900`, exact/tie-aware `0.19/0.36`, corrections/new errors/net `19/27/-8`, and 29/25/46 win/tie/loss. Its paired difference is `+0.0058`, 95% CI `[+0.00227,+0.00927]`.

All final 400 candidates are legal and mapped CEC passes. The final result does not satisfy selector advantage: no predictor improves proxy regret or net corrections, and gradient is significantly worse under this bootstrap diagnostic. This supports that the current tree-like front-end feature/representation is insufficient for predictor-over-proxy selection; it does not support a predictor or gradient benefit claim.
