# M0 Limitations

- The DP is exact for the tested single-output tree-like covering model, not for general DAG covering. Shared states can be counted more than once; case6 reports both tree-expanded and unique-selected-cell area to make this visible.
- Unique-selected-cell area is diagnostic deduplication, not a global optimization algorithm. No ILP, accumulated-weight method, or multi-output optimization was added.
- Cut size is fixed at 3 and cut count at 16. Larger cells and cuts are outside this run.
- The cell subset and its numeric areas are a controlled test fixture copied from mockturtle's ASAP7 GENLIB. The GENLIB has no separate license/provenance notice, so results are not real-process PPA claims.
- The independent matcher exhaustively verifies truth tables and records permutation/phases, but only supports the selected 2- and 3-input cells. Delay, slew, load, pin timing, and power are ignored.
- Fixed topology means the canonical AIG is constructed directly with mockturtle APIs. Lorina source-Verilog parsing was abandoned after two recorded syntax fixes failed. ABC CEC against the original Verilog guards against construction mistakes.
- ABC's fixed flow still performs its required `strash` and mapper-internal operations. The reference flow deliberately performs additional balance/rewrite/refactor steps and is not expected to equal the fixed DP.
- Only six small, combinational, single-output examples were run. Case 4/5 are topologically different but map to equal area with this library.
- No Softmax, smooth-min, Gumbel-Softmax, gradient, e-graph, learned model, SmoothE integration, or M1 work exists in this implementation.

