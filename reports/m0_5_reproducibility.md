# M0.5 Reproducibility

From a clean checkout run `scripts/bootstrap_m0.sh`, then `scripts/run_m0_all.sh`. Dependencies are pinned to mockturtle `25beb0e294e4613bb9fe62319b91d9f2ab764e88` and ABC `e76768b9d34f9dc67cb6608efecd55db271ff849`. Override `MOCKTURTLE_ROOT`, `ABC_BIN`, and `M0_BUILD_DIR` when using preinstalled tools; commit mismatches must not be accepted.
