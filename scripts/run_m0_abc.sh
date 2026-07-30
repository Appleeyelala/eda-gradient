#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
ABC="$ROOT/artifacts/abc/build-src/abc"
LIB="$ROOT/configs/m0_asap7_subset.genlib"
for name in case1_and2 case2_and_tree case3_and_or case4_distributive_a case5_distributive_b case6_shared; do
  aig="$ROOT/artifacts/m0/aiger/$name.aig"; src="$ROOT/circuits/m0/$name.v"
  for flow in fixed reference; do
    out="$ROOT/artifacts/m0/abc/${name}_${flow}"
    opt=""
    [[ $flow == reference ]] && opt="balance; rewrite; refactor; balance; rewrite -z; refactor -z; balance;"
    "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/${name}_${flow}" "$ABC" -c \
      "read_library $LIB; read $aig; strash; print_stats; $opt map -a; print_stats; print_gates; write_verilog ${out}.v; write_blif ${out}.blif"
    "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/${name}_${flow}_cec" "$ABC" -c \
      "read_library $LIB; cec -n $src ${out}.blif"
  done
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/${name}_our_cec" "$ABC" -c \
    "cec -n $src $ROOT/artifacts/m0/netlists/${name}_our.v"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/${name}_mockturtle_convert" "$ABC" -c \
    "read_library $LIB; read_verilog -m $ROOT/artifacts/m0/netlists/${name}_mockturtle.v; write_blif $ROOT/artifacts/m0/netlists/${name}_mockturtle.blif"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/${name}_mockturtle_cec" "$ABC" -c \
    "read_library $LIB; cec -n $src $ROOT/artifacts/m0/netlists/${name}_mockturtle.blif"
done
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/case3_and_or_no_compound_cec" "$ABC" -c \
  "cec -n $ROOT/circuits/m0/case3_and_or.v $ROOT/artifacts/m0/netlists/case3_and_or_no_compound.v"
