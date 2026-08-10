# M5.1 Exact Soft Shared-DAG Representation

This stage defines a differentiable representation, not a QoR predictor or an
ABC experiment. For each of 20 M5.0 acyclic groups, the two binary
selector e-classes are exhaustively extracted as the four joint assignments.
Each hard feature is computed from the memoized reachable shared DAG, so a
reachable EClass is represented once. The soft vector is exactly
`sum_(i,j) softmax(a)[i] softmax(b)[j] f_ij`.

The implementation does not use a node-inclusion independence formula. This
avoids treating parent paths that share selectors as independent. Exact one-hot
probability corners recover every hard vector with maximum error
`0.0e+00`. The maximum central finite-difference error for the
analytic structural-feature derivative is `3.889e-10`.

There are 40 duplicate hard-assignment occurrences by topology
hash; they retain identical hard feature rows. 20/20
cycle fixtures were rejected before feature construction. A frontend-only
synthetic sharing cost recovered an exhaustive tie-aware hard optimum for all
20 groups. This is a representation sanity check, not a claim about
ABC area or predictor/gradient advantage.

Only frontend extraction metrics are features. S2/S3 telemetry, mapped cells,
ABC area, and winners are excluded. The representation remains restricted to
two binary selectors, exact enumeration, and acyclic legal extractions. It
does not establish an independent causal QoR contribution from shared context.

The frozen M5.0-B3 B2-equivalence verifier remains a separate integrity check:
it joins 160/160 candidates and checks mapped area, cells, and CEC without
feeding those values into this representation.
