# M4.4-C1B Canonical Independent Confirmation

## Scope and frozen inputs

This is an **independent confirmation of a newly canonicalized frozen model**, not an exact replication of the unrecoverable B2 model artifact.  The C1 benchmark contains 200 groups and 800 tree-like hard candidates.  Its pre-ABC lock is `6d1d9dad4f670135ca135250211aa1d0fa72d7f4345cd9e642d125724454c063`; C1A recorded zero function and topology overlap with all historical data.

The canonical freeze was deserialized without retraining.  Its parameter, training-lineage, and bundle hashes are respectively `b48839bdda24589e1c2634b5fdca1e76b38c1d6b669d4a0d68420e1db40a4171`, `67213bcf4e6c0798a01ab0e89dc15f562034e8409e5b37a36d7a1ce6ac1562cf`, and `f887626aec4cdc18c9d03cba705b19ccf5447fafbf164c49d8710c66278c2144`.  Features were `proxy_action_area`, `inversion_edges`, and `depth`; target was absolute mapped area; alpha was 1.0.  Gradient used zero logits, temperature 0.08, learning rate 0.08, 250 steps, and seeds 0/1/2.

Prediction code was frozen at `d59b8332eb79d744e2eea9ede0c4739eeab13cae` and uses the B2.2 explicit selection/evaluation API.  Before ABC, the committed prediction CSV had SHA-256 `b4313a35c1950be1f45620fc0dde62ebd3c1937dee14a967d3a06617d34b9ad7`, 800 rows, and no ABC columns.  The prediction lock binds that digest, the C1 lock, canonical hashes, feature schema, and gradient protocol.  The pre-unlock audit is `reports/m4_4c1b_pre_unlock_audit.csv`.

## One-time mapping and correctness

After both locks verified, one Slurm mapping pass (job 32040) used `read_library configs/m0_asap7_subset.genlib; read_verilog <candidate>; strash; map -a`.  Mapping completed for 800/800 candidates; legal extraction, candidate-reference CEC, mapped CEC, and finite nonnegative areas were all 800/800.  No retry was needed.  The mapping status is in `reports/m4_4c1b_mapping_status.csv`.

Evaluation joined this sole candidate-level mapping output to the frozen prediction IDs.  It did not rerun inference.  Candidate IDs were sorted by frozen joint candidate ID, topology hashes were retained in the join, and the explicit API evaluated an already selected integer candidate.  The one-hot soft-corner and hard Ridge scores agree within `1e-9`; encode/decode and gradient-to-Ridge recovery invariants hold.

## Results

All methods selected exactly the same candidate in every group: canonical proxy, canonical Ridge hard greedy, soft-corner global optimum, and factorized gradient for each of seeds 0, 1, and 2.  Thus proxy/Ridge, Ridge/soft-corner, Ridge/gradient, and proxy/gradient exact-candidate agreement are all 1.0, and gradient recovers Ridge in all groups and seeds.

Each method has mean/median/worst ABC regret `0.0197/0.0100/0.0800`, selected mean ABC area `0.85645`, exact recovery `0.44`, and tie-aware recovery `0.48`.  Proxy has 104 tie-aware hard groups.  For Ridge and each gradient seed, corrections, new errors, and net corrections are all zero; win/tie/loss against proxy is `0/200/0`.  Paired mean regret difference versus proxy is `0.0`, with fixed-seed 5,000-resample bootstrap 95% CI `[0.0, 0.0]`.

The machine-readable candidate, group, method, pairwise, and bootstrap results are `reports/m4_4c1b_candidate_results.csv`, `reports/m4_4c1b_group_results.csv`, `reports/m4_4c1b_method_summary.csv`, `reports/m4_4c1b_pairwise_method_comparison.csv`, and `reports/m4_4c1b_bootstrap.csv`.

## Decision and boundary

The selector-advantage rule is not met.  On this independent C1 benchmark, the newly canonicalized frozen Ridge score contains no hard-candidate ranking information beyond canonical proxy; gradient correctly recovers that score but has no selector advantage.  This supports neither a predictor-over-proxy advantage nor an optimizer failure.

C1 is now consumed: its single mapping has revealed all 800 ABC labels.  It must not be described as an untouched final or used for subsequent model/feature/optimizer changes followed by retesting.  This result is limited to the frozen canonical model and fixed tree-like 2x2 candidate protocol; it does not rule out different representations or candidate generators.  Legal extraction and CEC evidence only establishes the correctness of this benchmark/evaluation path.

The appropriate next stage is a separately generated and pre-locked benchmark, after any future method change is fully frozen.  Do not tune the current method against C1.
