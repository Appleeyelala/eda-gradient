# M2 Method

M2 generated deterministic Boolean ASTs in three predeclared families: common-factor AND-over-OR, its OR-over-AND dual, and MUX SOP decompositions. Each AST was exhaustively simulated, serialized as ASCII AIGER, read by mockturtle, filtered for internal fanout at most one, assigned an ID-independent structural signature, and compared with its group reference by strict ABC CEC. Candidate inclusion never used mapped area.

All candidates used the unchanged M0 ASAP7 research subset, 3-feasible cuts, cut limit 16, NP phase matching, and inverter area 0.04. The primary metric is ABC fixed-flow area from mapped BLIF gate records. M0 hard DP and mockturtle emap are independent consistency measurements. ABC reference flow adds the previously fixed balance/rewrite/refactor sequence and is secondary.

Formal execution used Slurm job `31193` under `/data/wushangge` with the pinned mockturtle and ABC commits in `configs/m2_config.yaml`. The run performed two complete candidate passes; normalized result rows were identical (runtime is the only excluded field). Initial failed candidates from job `31190` are preserved under `logs/m2/attempts/job31190/` and were resolved by correcting PI-state tree accounting and replacing the unsupported MUX-POS fixture recipe, without relaxing tree-only or CEC checks.
