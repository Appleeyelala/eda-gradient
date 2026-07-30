# M0 Hard Technology-Mapping Summary

## Implemented cost

For PI leaves, `cost = 0`. For each phase-aware legal match `m` rooted at node `v`, M0 computes `cell_area(m) + sum(cost(leaf_state))`; it selects the lexicographically deterministic minimum by cost, cell count, covered-node count, cell name, cut ID, and match ID. The DP stores every candidate, best and second-best choices. Starting at the PO phase, recursive backtracking emits selected matches, cut leaves, covered internal nodes, repeated states, tree-expanded area, unique-selected-cell area, and a reconstructable Verilog cell graph.

Cuts and cut truth tables come from mockturtle `cut_enumeration<aig_network,true>`. mockturtle `tech_library` confirms the relevant supergate class exists; M0 then exhaustively verifies every recorded permutation/input-phase/output-phase match against the cut truth table. mockturtle `emap` and ABC provide independent mature baselines. ABC is the final CEC authority.

Automated tests cover the simple AND, hand-computed recursion, compound-cell covering, removal of compound cells, truth tables, match verification, all mapped CECs, deterministic repetition, and DAG-sharing reporting. Nine tests passed in Slurm job 31011. Manual truth-table checks for cases 1, 2, and 3 are respectively `0x8`, `0x80`, and `0xf8`; cases 4 and 5 both give `0xa8`.

| Circuit | Original nodes | Cut count | Match count | Our DP area | Mockturtle area | ABC fixed-flow area | ABC reference-flow area | CEC | Difference explanation |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| case1_and2 | 1 | 1 | 8 | 0.09 | 0.09 | 0.09 | 0.09 | pass (all) | exact agreement |
| case2_and_tree | 2 | 3 | 16 | 0.18 | 0.18 | 0.18 | 0.18 | pass (all) | exact agreement |
| case3_and_or | 2 | 3 | 20 | 0.09 | 0.09 | 0.09 | 0.09 | pass (all) | one AO21 covers both nodes |
| case4_distributive_a | 3 | 6 | 36 | 0.10 | 0.10 | 0.10 | 0.10 | pass (all) | one OA21; topology differs from case5 but area ties |
| case5_distributive_b | 2 | 3 | 20 | 0.10 | 0.10 | 0.10 | 0.10 | pass (all) | one OA21; topology differs from case4 but area ties |
| case6_shared | 6 | 12 | 56 | 0.54 | 0.45 | 0.45 | 0.37 | pass (all) | tree DP repeats shared state; unique area is 0.45; reference rewrites to 0.37 |

M0 meets the technical prerequisite for considering M1 on tree-like windows: cuts, phase-aware matching, hard cost, covering reconstruction, mature-mapper comparison, and CEC are all operational and reproducible. It does not establish a correct differentiable or globally shared-DAG cost. Entry into M1 should therefore retain case6 as a mandatory risk test and must be explicitly approved; this work stops at M0.

Run the complete quick pipeline with `scripts/run_m0_all.sh` (normally through `slurm/13_m0.slurm`). Commands, stdout, stderr, elapsed/resource reports, and exit status are retained under `logs/m0/`; machine-readable results are under `artifacts/m0/`.
