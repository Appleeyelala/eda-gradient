# M0 Mapper Comparison

All areas are sums of the unchanged areas in `configs/m0_asap7_subset.genlib`. ABC gate multisets are read from its mapped BLIF `.gate` records, not parsed from terminal formatting. All four CEC columns (our DP, mockturtle, ABC fixed, ABC reference) passed for every circuit.

| Circuit | Our cells | mockturtle cells | ABC fixed cells | ABC reference cells |
|---|---|---|---|---|
| case1_and2 | AND2 x1 | AND2 x1 | AND2 x1 | AND2 x1 |
| case2_and_tree | AND2 x2 | AND2 x2 | AND2 x2 | AND2 x2 |
| case3_and_or | AO21 x1 | AO21 x1 | AO21 x1 | AO21 x1 |
| case4_distributive_a | OA21 x1 | OA21 x1 | OA21 x1 | OA21 x1 |
| case5_distributive_b | OA21 x1 | OA21 x1 | OA21 x1 | OA21 x1 |
| case6_shared | tree-expanded AND2 x5 + AO21 x1; unique AND2 x4 + AO21 x1 | AND2 x4 + AO21 x1 | AND2 x4 + AO21 x1 | AND2 x3 + OA21 x1 |

Cases 1-5 agree exactly between the hard DP, mockturtle `emap`, and both ABC flows. Case 3 demonstrates compound covering: AO21 costs 0.09 and covers both fixed-topology nodes. When AO21/OA21 matches are excluded, the same DP deterministically falls back to AND2 + OR2 with area 0.21; that netlist also passes CEC.

Case 4 and Case 5 implement the same truth table (`0xa8`) with different fixed AIG topology and node count (3 versus 2). Both happen to match one OA21 of area 0.10 under allowed input permutation and phase handling. Thus this library/cut setting does not produce an area difference between them; no contrary claim is made.

Case 6 is the expected DAG-sharing limitation. The local recurrence reaches the shared `a&b` state twice and reports tree-expanded area 0.54. Deduplicating selected states gives 0.45, equal to mockturtle and ABC fixed flow. ABC reference flow is 0.37 because its explicit balance/rewrite/refactor sequence changes the logic before mapping. It is not a fixed-topology DP discrepancy.

Phase policy is explicit: input permutation, input negation, and output negation are enumerated; an explicit inverter costs 0.04. Constants cost zero, and buffers are not forced at POs. mockturtle/ABC may internally represent inversion with complemented AIG edges, but mapped cell areas and emitted networks are checked against the same GENLIB and by CEC.
