#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); PY=${M1_PYTHON:-python3}; ABC=${ABC_BIN:-$ROOT/artifacts/abc/build-src/abc}; CFG=$ROOT/configs/m1_config.yaml
cases=(case1_and2 case2_and_tree case3_and_or case4_distributive_a case5_distributive_b); seeds=(0 1 2 3 4)
mkdir -p "$ROOT/artifacts/m1"/{action_graphs,training,coverings,netlists,cec} "$ROOT/logs/m1"/{train,cec,tests}
for c in "${cases[@]}"; do
 "$PY" "$ROOT/scripts/m1_build_action_graph.py" --topology "$ROOT/artifacts/m0_5/topology/$c.json" --matches "$ROOT/artifacts/m0_5/matches/$c.json" --eligibility "$ROOT/artifacts/m0_5/coverings/$c.json" --output "$ROOT/artifacts/m1/action_graphs/$c.json"
done
"$PY" -m unittest discover -s "$ROOT/tests/m1" -v >"$ROOT/logs/m1/tests/unit.stdout.log" 2>"$ROOT/logs/m1/tests/unit.stderr.log"
for c in "${cases[@]}"; do for s in "${seeds[@]}"; do
 "$PY" "$ROOT/scripts/m1_soft_dp.py" --action-graph "$ROOT/artifacts/m1/action_graphs/$c.json" --config "$CFG" --seed "$s" --log "$ROOT/logs/m1/train/$c/seed_$s.jsonl" --summary "$ROOT/artifacts/m1/training/$c/seed_$s.json" --covering "$ROOT/artifacts/m1/coverings/$c/seed_$s.json" --netlist "$ROOT/artifacts/m1/netlists/$c/seed_$s.v"
 p="$ROOT/logs/m1/cec/${c}_seed_$s"; "$ROOT/scripts/run_logged.sh" "$p" "$ABC" -c "cec -n $ROOT/circuits/m0/$c.v $ROOT/artifacts/m1/netlists/$c/seed_$s.v"
 "$PY" "$ROOT/scripts/m0_check_cec.py" "$p.stdout.log" "$p.stderr.log" "$p.status.json" "$ROOT/artifacts/m1/cec/$c/seed_$s.json"
done; done
"$PY" "$ROOT/scripts/m1_summarize.py" "$ROOT"
