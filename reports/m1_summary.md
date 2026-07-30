# M1 Summary

Base commit: `0a4ff7bb095f7bc8ea88130775893af0317d4681` on
`m0.5-hardening`.

1. M0 hard minimization is continuousized by placing trainable logits over the
   complete legal action set and replacing local `min` with a Softmax-weighted
   expected action cost.
2. A state is `(AIG node, output phase)`. An action is a direct cut/cell match
   or an opposite-phase match plus an explicitly costed inverter.
3. Softmax acts only across the actions of one state.
4. Recursive soft area is evaluated bottom-up as local cell area plus child
   state costs, then probability-weighted at each state.
5. Match-plus-INV is one action with the base match's lower-topology children;
   the two phases of an internal node never recursively call each other.
6. All reachable logits received finite autograd gradients. Case 3 passed a
   central finite-difference comparison at relative tolerance `1e-5`.
7. Cases 1-5 recovered `0.09, 0.18, 0.09, 0.10, 0.10` for every seed 0-4.
8. All 25 hardened mapped netlists passed the strict M0.5 ABC CEC checker.
9. Selected actions and areas were stable across the deterministic seed set.
10. Case 6 has repeated tree states, remains `m1_eligible=false`, and the M1
    action-graph builder rejects it before training with a structured artifact.
11. Soft loss and hard area agree in these controlled cases, but this does not
    establish that decreasing soft loss always guarantees correct hard area.
12. The fixed tree-like continuousization is ready for review before any M2
    design; general DAG and topology-changing objectives are not ready.
13. M1 has not proved that gradients outperform discrete dynamic programming,
    and has not handled shared DAGs, e-graphs, topology changes, or SmoothE.

The formal integration run was Slurm job `31183`; the final 12-test unit run was
job `31186`. M1 only validates whether the continuous model hardens back to the
known discrete optimum. No M2 functionality was implemented.
