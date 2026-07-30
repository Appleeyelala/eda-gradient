#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
ENV="$ROOT/envs/mockturtle-build"
MM="$ROOT/tools/bin/micromamba"
export MAMBA_ROOT_PREFIX="$ROOT/cache/mamba-root"
mkdir -p "$ROOT/build/m0" "$ROOT/artifacts/m0"/{cuts,matches,coverings,topology,aiger,mockturtle,netlists,abc}
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/build/configure" "$MM" run -p "$ENV" cmake -S "$ROOT/src/m0" -B "$ROOT/build/m0" -G Ninja -DMOCKTURTLE_ROOT="$ROOT/repos/mockturtle"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/build/compile" "$MM" run -p "$ENV" cmake --build "$ROOT/build/m0" -j4
for name in case1_and2 case2_and_tree case3_and_or case4_distributive_a case5_distributive_b case6_shared; do
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/run/${name}_extract" "$ROOT/build/m0/m0_mapper" "$name" \
    "$ROOT/circuits/m0/$name.v" "$ROOT/configs/m0_asap7_subset.genlib" "$ROOT/artifacts/m0" "$ROOT/artifacts/m0/netlists/${name}_mockturtle.v"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/run/${name}_dp" python3 "$ROOT/scripts/m0_hard_dp.py" "$name" \
    "$ROOT/artifacts/m0/topology/$name.json" "$ROOT/artifacts/m0/matches/$name.json" \
    "$ROOT/artifacts/m0/coverings/$name.json" "$ROOT/artifacts/m0/netlists/${name}_our.v"
done
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/run/case3_no_compound_dp" python3 "$ROOT/scripts/m0_hard_dp.py" case3_and_or \
  "$ROOT/artifacts/m0/topology/case3_and_or.json" "$ROOT/artifacts/m0/matches/case3_and_or.json" \
  "$ROOT/artifacts/m0/coverings/case3_and_or_no_compound.json" "$ROOT/artifacts/m0/netlists/case3_and_or_no_compound.v" \
  --exclude-cell-substring AO21 --exclude-cell-substring OA21
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/run/case3_repeat_dp" python3 "$ROOT/scripts/m0_hard_dp.py" case3_and_or \
  "$ROOT/artifacts/m0/topology/case3_and_or.json" "$ROOT/artifacts/m0/matches/case3_and_or.json" \
  "$ROOT/artifacts/m0/coverings/case3_and_or_repeat.json" "$ROOT/artifacts/m0/netlists/case3_and_or_repeat.v"
"$ROOT/scripts/run_m0_abc.sh"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/run/collect" python3 "$ROOT/scripts/m0_collect.py" "$ROOT"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/tests/unittest" python3 -m unittest discover -s "$ROOT/tests/m0" -v
