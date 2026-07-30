# EDA Gradient Research: M0 Hard Technology Mapping

This repository contains the reproducible M0 baseline for fixed-topology,
hard/discrete standard-cell technology mapping. It does not contain SmoothE,
soft selection, gradients, learned QoR models, e-graphs, or M1 work.

The implementation enumerates 3-feasible cuts with mockturtle, verifies
phase-aware standard-cell matches by truth table, computes a tree-style minimum
area covering with dynamic programming, reconstructs mapped netlists, and
checks every result with Berkeley ABC CEC.

## Verified tool revisions

- mockturtle: `25beb0e294e4613bb9fe62319b91d9f2ab764e88`
- Berkeley ABC: `e76768b9d34f9dc67cb6608efecd55db271ff849`
- GCC/G++ 11.4.0, CMake 3.28.0-rc5, Python 3.11.5

Upstream tool source and local environments are intentionally not vendored.
Place mockturtle at `repos/mockturtle`, ABC at
`artifacts/abc/build-src/abc`, and a CMake/Ninja environment at
`envs/mockturtle-build`, or adjust the corresponding paths in the scripts.

Run the full quick check with:

```bash
sbatch slurm/13_m0.slurm
```

The verified results and limitations are documented in
`reports/m0_summary.md`. The ASAP7 GENLIB subset is a controlled research test
fixture copied from the mockturtle checkout; its values are not presented as
production process PPA.

