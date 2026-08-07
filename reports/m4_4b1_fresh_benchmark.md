# M4.4-B1 Fresh Locked Tree-like Benchmark

## Frozen protocol

The pre-registered minimum scale was fixed before formal ABC: 100 development, 50 locked validation, and 100 final-test groups, plus 20 permanently excluded pilot groups. Every group has exactly two binary internal e-classes and four `(0, 0)/(0, 1)/(1, 0)/(1, 1)` hard candidates. Acceptance reads only deterministic AST/AAG topology, truth-table equivalence, legal tree status, file completeness, and strict CEC; it does not read ABC, proxy, predictor, or gradient fields.

## Pilot and acceptance

Pilot generated 20 excluded groups / 80 candidates. Formal generation accepted 250 groups / 1000 candidates; all recorded rejection attempts are in `m4_4b1_rejections.csv`. All formal candidates are legal and passed candidate-vs-reference strict ABC CEC before lock.

## Lock

The pre-ABC lock fingerprint is `e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f`. `split_lock.json` hashes config, manifest and every candidate AAG/Verilog/egraph artifact. `m4_4b1_verify_lock.py` fails on any mutation. Final-test mapping is denied by default and requires the three explicit unlock arguments.

The frozen mapping protocol is ABC `strash; map -a` using `configs/m0_asap7_subset.genlib` and `configs/m0_library_manifest.csv`; tie tolerance is `1e-09`. Candidate/reference and mapped/reference checks use `cec -n`; the existing negative CEC fixture remains rejected. The M4.3-A legacy unsigned cut counter is not read: these direct tree artifacts have no inherited cut record and store no legacy count.

## Leakage and final labels

`m4_4b1_split_overlap.csv` records split function-signature/topology checks and legacy comparison. Final contains 100 groups / 400 candidates and has no `abc_mapped_area` label in its manifest or any final mapping CSV.

## Development/validation acceptance only

Development: {'groups': 100, 'informative': 95, 'proxy_hard': 50, 'mean_regret': 0.020299999999999995, 'total_headroom': 2.0299999999999994}. Locked validation: {'groups': 50, 'informative': 46, 'proxy_hard': 27, 'mean_regret': 0.018199999999999977, 'total_headroom': 0.9099999999999988}. These are benchmark descriptors, not model-selection results. The reported proxy is a label-free front-end AIG-node action-count proxy recorded distinctly from fixed-flow ABC area; no Ridge or selector gradient was run.

## Power planning

`m4_4b1_power_analysis.csv` contains fixed-seed IID bootstrap planning curves for 50/100/200/500 groups and 10/25/50% reductions of observed proxy regret. It is not an algorithmic significance result.

## Acceptance status

Accepted subject to the stated scope: frozen independent function splits, four legal strict-equivalent tree candidates per group, 100% pre-map CEC, and final test withheld from ABC. This benchmark does not establish predictor or gradient improvement and does not add shared-DAG/reconvergence, a new selector, feature redesign, GNN, or changed ABC/CEC flow. The rejected v1 construction is retained under `artifacts/m4_4b1_invalid_split_overlap_v1`; v2 added global pre-lock uniqueness and was regenerated before its valid ABC acceptance mapping.
