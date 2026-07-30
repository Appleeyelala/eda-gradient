#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
MOCKTURTLE_ROOT=${MOCKTURTLE_ROOT:-$ROOT/repos/mockturtle}; M0_BUILD_DIR=${M0_BUILD_DIR:-$ROOT/build/m0}
mkdir -p "$M0_BUILD_DIR" "$ROOT/artifacts/m0_5"/{cuts,matches,coverings,topology,aiger,mockturtle,netlists,abc}
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/build/configure" cmake -S "$ROOT/src/m0" -B "$M0_BUILD_DIR" -G Ninja -DMOCKTURTLE_ROOT="$MOCKTURTLE_ROOT"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/build/compile" cmake --build "$M0_BUILD_DIR" -j4
for name in case1_and2 case2_and_tree case3_and_or case4_distributive_a case5_distributive_b case6_shared; do
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/run/${name}_extract" "$M0_BUILD_DIR/m0_mapper" --input-aiger "$ROOT/artifacts/m0/aiger/$name.aig" --case-id "$name" \
    --genlib "$ROOT/configs/m0_asap7_subset.genlib" --artifact-root "$ROOT/artifacts/m0_5" --mock-verilog "$ROOT/artifacts/m0_5/netlists/${name}_mockturtle.v"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/run/${name}_dp" python3 "$ROOT/scripts/m0_hard_dp.py" "$name" \
    "$ROOT/artifacts/m0_5/topology/$name.json" "$ROOT/artifacts/m0_5/matches/$name.json" \
    "$ROOT/artifacts/m0_5/coverings/$name.json" "$ROOT/artifacts/m0_5/netlists/${name}_our.v" --sharing-policy "$([[ $name == case6_shared ]] && echo report || echo reject)"
done
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/run/case3_no_compound_dp" python3 "$ROOT/scripts/m0_hard_dp.py" case3_and_or \
  "$ROOT/artifacts/m0_5/topology/case3_and_or.json" "$ROOT/artifacts/m0_5/matches/case3_and_or.json" \
  "$ROOT/artifacts/m0_5/coverings/case3_and_or_no_compound.json" "$ROOT/artifacts/m0_5/netlists/case3_and_or_no_compound.v" \
  --exclude-cell-substring AO21 --exclude-cell-substring OA21
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/run/case3_repeat_dp" python3 "$ROOT/scripts/m0_hard_dp.py" case3_and_or \
  "$ROOT/artifacts/m0_5/topology/case3_and_or.json" "$ROOT/artifacts/m0_5/matches/case3_and_or.json" \
  "$ROOT/artifacts/m0_5/coverings/case3_and_or_repeat.json" "$ROOT/artifacts/m0_5/netlists/case3_and_or_repeat.v"
"$ROOT/scripts/run_m0_abc.sh"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/run/collect" python3 "$ROOT/scripts/m0_collect.py" "$ROOT"
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/tests/unittest" python3 -m unittest discover -s "$ROOT/tests/m0" -v
