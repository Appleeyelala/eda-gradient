# M2 Limitations

The experiment uses a small controlled GENLIB rather than production PPA, a fixed cut size of three, single-output tree-like AIGs, and deterministic algebraic fixture families. Polarity variants increase functional coverage but are not a substitute for an industrial benchmark distribution. ABC reference flow deliberately changes topology, so it is not a fixed-topology oracle. M1 validation is restricted to a selected consistency subset and does not optimize across topologies.

M2 does not implement or validate an e-graph, joint topology probabilities, shared-DAG cost, SmoothE integration, delay, placement, routing, or any M3 algorithm.
