# M5.0-B3 Post-formal telemetry

Telemetry is post-formal diagnostic only. For each frozen v2 candidate it runs `read_verilog; print_stats; write_blif; strash; print_stats; write_blif; map -a; print_stats; write_blif` in a separate artifact root. B3 and B2 agree on all 160 mapped areas, cells, and CEC results.

S2/S3 raw BLIF SHA-256 is used as telemetry identity; it is not a source topology hash and is not a frontend predictor feature. All 40 groups retain distinct S3 snapshot hashes, and 24 groups have nonzero mapped-area spread. Thus the QoR gate (60% spread) and the mechanism gate (40 S3-surviving groups) are satisfied. This does not isolate an independent causal contribution of shared context; the supported statement is that topology alternatives survive inside the shared context.
