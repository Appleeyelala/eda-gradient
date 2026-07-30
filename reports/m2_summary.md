# M2 Summary

1. Generated 50 distinct Boolean functions and 300 valid topologies.
2. Equivalence was checked first by exhaustive truth tables and then by strict ABC CEC against each group reference; all accepted candidates passed.
3. Topologies were distinguished after mockturtle read using an ID-independent, phase-aware recursive AIG signature; every group has six unique signatures.
4. 49 of 50 groups (98.0%) have a nonzero ABC fixed-flow area gap.
5. Maximum gap is 0.24; median group gap is 0.08.
6. Global node-count/area Spearman is 0.8311382490036838; node count ranks the optimum incorrectly in 11 groups (22.0%), so it is not a reliable mapped-area substitute under the preregistered criterion.
7. Gap groups change the available cut/match counts and selected compound-cell coverings; detailed examples are in `m2_case_studies.md`.
8. ABC reference rewriting leaves a nonzero gap in 0 groups.
9. M1 recovered the candidate-specific M0 optimum and passed strict CEC in 60/60 selected runs.
10. The preregistered evidence gate for considering M3 is met.
11. M2 does not prove gradients can choose among topologies or generalize beyond this library, cut setting, and deterministic function family.
12. Recommendation: continue the multi-topology direction, subject to review before any M3 implementation.
