#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd);PYTHON=${M3_PYTHON:-python3};ABC=${ABC_BIN:-$ROOT/artifacts/abc/build-src/abc}
mkdir -p "$ROOT/artifacts/m3" "$ROOT/logs/m3"
"$PYTHON" "$ROOT/scripts/m3_materialize_m1.py" --root "$ROOT" --config "$ROOT/configs/m3_config.yaml" --python "$PYTHON" --abc "$ABC"
"$PYTHON" "$ROOT/scripts/m3_build_topology_groups.py" --root "$ROOT" --config "$ROOT/configs/m3_config.yaml"
"$PYTHON" "$ROOT/scripts/m3_topology_selector.py" --groups "$ROOT/artifacts/m3/groups.json" --config "$ROOT/configs/m3_config.yaml" --output "$ROOT/artifacts/m3/training" --logs "$ROOT/logs/m3/training"
"$PYTHON" "$ROOT/scripts/m3_harden.py" --root "$ROOT" --groups "$ROOT/artifacts/m3/groups.json" --training "$ROOT/artifacts/m3/training" --abc "$ABC" --library "$ROOT/configs/m0_asap7_subset.genlib" --manifest "$ROOT/configs/m0_library_manifest.csv" --output "$ROOT/artifacts/m3/hardening" --logs "$ROOT/logs/m3/hardening"
"$PYTHON" "$ROOT/scripts/m3_analyze.py" --root "$ROOT" --config "$ROOT/configs/m3_config.yaml"
"$PYTHON" -m unittest discover -s "$ROOT/tests/m3" -p 'test_*.py' -v
