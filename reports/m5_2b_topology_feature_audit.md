# M5.2-B Topology-Aware Frontend Feature Design Audit

This is a feature/representation audit only. The frozen 40-group/160-candidate v2 benchmark is read without regeneration. New descriptors are recomputed from the emitted shared DAG and use fixed level/path/edge/motif/cut/shared-context bins. No ABC/S2/S3/mapped/ID/hash value enters a feature.

Soft aggregation reuses the exact M5.1 four-assignment joint expectation; one-hot corners, random logits and finite-difference checks are recorded in `m5_2b_soft_topology_checks.csv`. Feature rules and ordering are frozen in `configs/m5_2b_topology_features.json`.

Feature variation is descriptive only and is not selected with outer-test ABC results. The frozen group split is audited in `m5_2b_split_audit.csv`; no function/topology leakage is present. This stage does not train a predictor or run a selector.
