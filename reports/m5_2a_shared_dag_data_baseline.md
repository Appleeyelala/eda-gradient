# M5.2-A Shared-DAG Label, Feature and Baseline Audit

Frozen v2 contains 40 groups and 160 candidates. Stable-key join covers 160/160; hashes, legal extraction, CEC and finite non-negative ABC labels are audited from B2/B3. Frontend features are recomputed from frozen Verilog through the M5.1 shared-DAG parser.

Soft checks use the unchanged exact joint expectation for random logits and temperatures. One-hot corners and finite-difference gradients are checked in `m5_2a_soft_feature_checks.csv`. ABC/S2/S3/mapped fields, identity and family labels are excluded from the feature schema.

Baselines are random, tree-unfolded, unique-DAG and sharing-aware frontend cost. ABC is used only for post-hoc regret and tie-aware recovery; proxy ties use minimum assignment ID. The 40 groups remain development/diagnostic data, not an independent final benchmark.

A group-aware 5-fold split is frozen using source function/topology connected components. No matched topology-only/shared-context embeddings exist, so shared context independent causal contribution is not identifiable.
