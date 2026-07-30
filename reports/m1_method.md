# M1 Method

M1 starts from the complete M0.5 match artifacts rather than from M0's chosen
best match. Each mapping state is `(AIG node, output phase)`. Each action records
its match/cut IDs, cells, local area, child states, covered nodes, phase, and
hard-netlist information. A match of the opposite phase followed by an inverter
is expanded into one explicit action whose local area includes the inverter.
It does not recurse from one phase of a node to the other, so internal actions
only reference lower topological nodes. A negative PI has a one-way inverter
action; positive PIs and constants are terminals under M0's rules.

For every nonterminal state, M1 has float64 trainable logits initialized to
zero. At temperature `T` it computes:

```
p[s,a] = softmax(theta[s,a] / T)
Q[s,a] = local_area[s,a] + sum(C[child])
C[s]   = sum(p[s,a] * Q[s,a])
```

Costs are evaluated bottom-up on CPU. Adam uses learning rate `0.05` for 1000
steps while temperature decreases exponentially from `1.0` to `0.05`.
Argmax hardening recursively selects actions from the root with the same
tree-expanded semantics as M0, emits a behavioral mapped Verilog netlist, and
uses M0.5's strict ABC CEC parser as the functional authority.

The formal baselines are M0 hard DP, uniform zero-logit soft cost, random hard
actions over five seeds, and trained M1. The five formal M1 seeds have identical
trajectories because initialization and computation are deterministic; they
are a seed-interface/determinism check, not independent random restarts.
