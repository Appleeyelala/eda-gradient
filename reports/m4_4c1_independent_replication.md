# M4.4-C1 Independent Frozen Replication

## Status: blocked before prediction lock and ABC mapping

The independent pre-ABC benchmark was generated under the fixed B1 v2 tree-like protocol: 200 groups and 800 legal candidate/reference-CEC-passing candidates. It has pre-ABC lock fingerprint `6d1d9dad4f670135ca135250211aa1d0fa72d7f4345cd9e642d125724454c063`; overlap checks against legacy M2, all B1 valid splits/pilot, and retained invalid B1 v1 artifacts report zero function and topology collisions. No proxy, Ridge, gradient, or ABC value participated in acceptance.

C1 must reuse the B2 frozen model rather than retrain. The B2 freeze record contains only a coefficient hash (`2e8322e8f1546cfed2439fd2ce3df47531155e43a9a209ec08094ce2c203a927`) and scaler hash, not the serialized scaler mean/scale or Ridge coefficients. Deterministic restoration from the documented B1 development inputs in the original B2 Slurm Python environment produced model hash `8c6febe6b609358a23a71505d985216f77fc42c4a64fe8e60a4a860f58837aa4`, which does not match the freeze record. The prediction-freeze script therefore stops before writing `frozen_predictions.csv` or `prediction_lock.json`.

Accordingly, no C1 ABC mapping, mapped CEC, candidate selection, regret, correction, bootstrap, or selector-advantage result exists. The pre-ABC benchmark remains unconsumed. Reconstructing with the mismatching model would violate the frozen-model protocol; the required next action is to recover the original B2 serialized coefficients/scaler from an authoritative artifact or explicitly create a new, separately governed model-freeze record before any C1 prediction or mapping.
