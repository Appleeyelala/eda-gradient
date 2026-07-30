# M1 Limitations

Only fixed single-output tree-like AIGs and area-only mapping are supported.
Case 6 is rejected before training, not deduplicated after training. The
tree-expanded recurrence is not a correct general shared-DAG objective; global
covering and shared-state accounting remain deferred.

Equivalent symmetric actions can retain entropy even when all probability has
concentrated on the optimal equivalence class. Consequently, low entropy is
not itself an acceptance criterion; hardened area and strict CEC are.

The controlled GENLIB emitter supports only the current tested cell subset. M1
does not add a general Liberty parser, timing, e-graphs, topology selection,
SmoothE, shared-DAG differentiable area, GNN/QoR prediction, or any M2 feature.
The five formal seeds do not establish stochastic robustness because zero-logit
initialization and the current optimizer path are deterministic.
