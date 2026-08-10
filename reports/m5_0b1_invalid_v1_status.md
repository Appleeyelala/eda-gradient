# M5.0-B invalid-v1 status

`artifacts/m5_0b_invalid_v1/` is an immutable diagnostic copy of the failed v1 output. Slurm job `32109` failed on `m5b_g000_c0` before mapping and before usable CEC/ABC ground truth. ABC reported `Cannot parse signal line (expected , or ;)` because the wrapper placed declarations on the module declaration line. Status is `invalid`; `abc_ground_truth_usable=false`; `eligible_for_formal_benchmark=false`. v1 hashes and logs are retained only for audit and are forbidden as formal inputs.
