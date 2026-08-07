# M5.0 Shared-DAG Semantics

This is a minimal congruence-aware shared-DAG bridge, **not** a complete congruence-closed equality-saturation e-graph: it has no union-find/rebuild or rewrite engine. An ENode canonical key is `(operator, ordered child EClass references with phase, PI)`; EClass identity is preserved during DFS extraction.

Reachable EClasses select one ENode, memoization creates each reachable EClass once, and unreachable selections are ignored. A recursion stack rejects cycles before netlist construction and reports the path. Topology hashing canonically serializes graph references, preserving sharing identity.

`unique_dag_node_count` counts non-PI operator nodes once; `tree_unfolded_node_count` recursively counts each parent-child occurrence; `reachable_eclass_count` includes reachable PI and operator EClasses. Complemented edges are recorded as edge inversions rather than separate DAG nodes. The generated Verilog has one wire/assign per unique logic node; its instance count is checked against the DAG count.

## Controlled result

The controlled diagnostic has 20 groups, 80 selector assignments, 40 unique reachable extractions, and 40 duplicate assignments. Every group has four legal assignments; the explicit cycle fixture is rejected in all 20 groups before a netlist is generated. All 40 unique netlists pass candidate-reference CEC and fixed `strash; map -a` mapping. Sharing structure changes in 13/20 groups. ABC area spread is `0.0` in all 20 groups, so tree-unfolded and unique-DAG discrete baselines have zero observed ranking conflict with ABC in this fixture; this is a null observation, not an area-optimized selection.

All results are exact exhaustive hard extractions, mapped with the fixed ABC flow and mapped CEC. They are discrete proxy diagnostics only: no Ridge, predictor, Softmax, or gradient was trained or run. A negative non-equivalent CEC fixture remains rejected by the existing M0 fixture. A soft shared-DAG representation is not entered by this stage; M5.1 requires an independently specified objective and cycle semantics.
