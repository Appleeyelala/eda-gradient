#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
ABC="${ABC_BIN:-$ROOT/artifacts/abc/build-src/abc}"
LIB="$ROOT/configs/m0_asap7_subset.genlib"
check_cec(){ local p=$1 out=$2; python3 "$ROOT/scripts/m0_check_cec.py" "$p.stdout.log" "$p.stderr.log" "$p.status.json" "$out"; }
mkdir -p "$ROOT/artifacts/m0_5/cec"
for name in case1_and2 case2_and_tree case3_and_or case4_distributive_a case5_distributive_b case6_shared; do
  aig="$ROOT/artifacts/m0_5/aiger/$name.aig"; src="$ROOT/circuits/m0/$name.v"
  for flow in fixed reference; do
    out="$ROOT/artifacts/m0_5/abc/${name}_${flow}"
    opt=""
    [[ $flow == reference ]] && opt="balance; rewrite; refactor; balance; rewrite -z; refactor -z; balance;"
    "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/abc/${name}_${flow}" "$ABC" -c \
      "read_library $LIB; read $aig; strash; print_stats; $opt map -a; print_stats; print_gates; write_verilog ${out}.v; write_blif ${out}.blif"
    "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/abc/${name}_${flow}_cec" "$ABC" -c \
      "read_library $LIB; cec -n $src ${out}.blif"
    check_cec "$ROOT/logs/m0_5/abc/${name}_${flow}_cec" "$ROOT/artifacts/m0_5/cec/${name}_${flow}.json"
  done
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/abc/${name}_our_cec" "$ABC" -c \
    "cec -n $src $ROOT/artifacts/m0_5/netlists/${name}_our.v"
  check_cec "$ROOT/logs/m0_5/abc/${name}_our_cec" "$ROOT/artifacts/m0_5/cec/${name}_our.json"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/abc/${name}_mockturtle_convert" "$ABC" -c \
    "read_library $LIB; read_verilog -m $ROOT/artifacts/m0_5/netlists/${name}_mockturtle.v; write_blif $ROOT/artifacts/m0_5/netlists/${name}_mockturtle.blif"
  "$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0_5/abc/${name}_mockturtle_cec" "$ABC" -c \
    "read_library $LIB; cec -n $src $ROOT/artifacts/m0_5/netlists/${name}_mockturtle.blif"
  check_cec "$ROOT/logs/m0_5/abc/${name}_mockturtle_cec" "$ROOT/artifacts/m0_5/cec/${name}_mockturtle.json"
done
neg="$ROOT/logs/m0_5/cec_negative/and_vs_or"
"$ROOT/scripts/run_logged.sh" "$neg" "$ABC" -c "cec -n $ROOT/circuits/m0/case1_and2.v $ROOT/tests/m0/fixtures/inequivalent_and.v"
set +e
python3 "$ROOT/scripts/m0_check_cec.py" "$neg.stdout.log" "$neg.stderr.log" "$neg.status.json" "$ROOT/artifacts/m0_5/cec_negative_result.json"
rc=$?; set -e
[[ $rc -eq 1 ]] || { echo "negative CEC was not classified inequivalent" >&2; exit 1; }
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m0/abc/case3_and_or_no_compound_cec" "$ABC" -c \
  "cec -n $ROOT/circuits/m0/case3_and_or.v $ROOT/artifacts/m0/netlists/case3_and_or_no_compound.v"
