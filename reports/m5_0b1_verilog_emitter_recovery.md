# M5.0-B1 Verilog emitter recovery

The failed v1 output is isolated under `artifacts/m5_0b_invalid_v1/` and is invalid: Slurm 32109 failed before usable CEC/ABC ground truth because declarations were concatenated onto the `module` line. No v1 area or ordering is used.

The repaired emitter uses non-ANSI Verilog with one declaration per line, explicit semicolons, one shared wire declaration, deterministic source-module instantiation, and separate `assign` statements. v2 is independent under `artifacts/m5_0b_v2/`: 40 groups and 160 assignments, with M2 topology source reuse explicitly recorded in lineage. All v2 candidates are parser/CEC accepted and the pre-ABC lock is verified. A complete first group passed 4/4 fixed `strash; map -a` smoke mappings and mapped CEC. No formal v2 ABC area summary was generated; the smoke BLIFs are only parser/mapping validation.
