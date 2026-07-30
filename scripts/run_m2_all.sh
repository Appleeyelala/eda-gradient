#!/usr/bin/env bash
set -Eeuo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PYTHON=${M2_PYTHON:-python3}
ABC=${ABC_BIN:-$ROOT/artifacts/abc/build-src/abc}
MOCKTURTLE_ROOT=${MOCKTURTLE_ROOT:-$ROOT/repos/mockturtle}
BUILD_DIR=${M2_BUILD_DIR:-$ROOT/build/m0}
JOBS=${M2_JOBS:-8}
CONFIG=$ROOT/configs/m2_config.yaml

mkdir -p "$ROOT/logs/m2"/{preflight,build,run,tests,negative} "$ROOT/artifacts/m2"

cmake -S "$ROOT/src/m0" -B "$BUILD_DIR" -G Ninja -DMOCKTURTLE_ROOT="$MOCKTURTLE_ROOT" \
  >"$ROOT/logs/m2/build/configure.stdout.log" 2>"$ROOT/logs/m2/build/configure.stderr.log"
cmake --build "$BUILD_DIR" -j "$JOBS" \
  >"$ROOT/logs/m2/build/compile.stdout.log" 2>"$ROOT/logs/m2/build/compile.stderr.log"

"$PYTHON" -m unittest discover -s "$ROOT/tests/m0_5" -p 'test_*.py' -v \
  >"$ROOT/logs/m2/preflight/m0_5.stdout.log" 2>"$ROOT/logs/m2/preflight/m0_5.stderr.log"
"$PYTHON" -m unittest discover -s "$ROOT/tests/m1" -p 'test_*.py' -v \
  >"$ROOT/logs/m2/preflight/m1_unit.stdout.log" 2>"$ROOT/logs/m2/preflight/m1_unit.stderr.log"

PREFLIGHT_DIR=${TMPDIR:-/tmp}/eda-gradient-m2-m1-preflight-${SLURM_JOB_ID:-$$}
mkdir -p "$PREFLIGHT_DIR"
git -C "$ROOT" archive 2cafd062692720ee8737adc949b15aca947543a3 | tar -x -C "$PREFLIGHT_DIR"
ABC_BIN="$ABC" M1_PYTHON="$PYTHON" "$PREFLIGHT_DIR/scripts/run_m1_all.sh" \
  >"$ROOT/logs/m2/preflight/m1_pipeline.stdout.log" \
  2>"$ROOT/logs/m2/preflight/m1_pipeline.stderr.log"
"$PYTHON" - "$PREFLIGHT_DIR/artifacts/m1/results.json" >"$ROOT/logs/m2/preflight/m1_check.json" <<'PY'
import json,sys
rows=json.load(open(sys.argv[1]))
assert len(rows)==25 and all(row['cec'] and abs(row['hardened_area']-row['oracle_area'])<1e-9 for row in rows)
print(json.dumps({'runs':len(rows),'oracle_recovery':25,'cec':25},sort_keys=True))
PY

PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_generate_topologies.py" --root "$ROOT" --config "$CONFIG" \
  >"$ROOT/logs/m2/run/generate.stdout.log" 2>"$ROOT/logs/m2/run/generate.stderr.log"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -m unittest discover -s "$ROOT/tests/m2" -p 'test_unit.py' -v \
  >"$ROOT/logs/m2/tests/unit.stdout.log" 2>"$ROOT/logs/m2/tests/unit.stderr.log"

PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_run_candidates.py" --root "$ROOT" --config "$CONFIG" \
  --mapper "$BUILD_DIR/m0_mapper" --abc "$ABC" --python "$PYTHON" --jobs "$JOBS" \
  >"$ROOT/logs/m2/run/candidates.stdout.log" 2>"$ROOT/logs/m2/run/candidates.stderr.log"

cp "$ROOT/artifacts/m2/results.csv" "$ROOT/artifacts/m2/results.first_run.csv"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_run_candidates.py" --root "$ROOT" --config "$CONFIG" \
  --mapper "$BUILD_DIR/m0_mapper" --abc "$ABC" --python "$PYTHON" --jobs "$JOBS" \
  >"$ROOT/logs/m2/run/candidates_repeat.stdout.log" 2>"$ROOT/logs/m2/run/candidates_repeat.stderr.log"
"$PYTHON" - "$ROOT/artifacts/m2/results.first_run.csv" "$ROOT/artifacts/m2/results.csv" \
  >"$ROOT/logs/m2/run/determinism.json" <<'PY'
import csv,json,sys
def normalized(path):
    rows=list(csv.DictReader(open(path,newline='')))
    for row in rows:
        row.pop('runtime_seconds',None)
    return rows
first,second=normalized(sys.argv[1]),normalized(sys.argv[2])
if first != second:
    raise SystemExit('normalized candidate results changed across consecutive full runs')
print(json.dumps({'deterministic':True,'candidates':len(first),'ignored_fields':['runtime_seconds']},sort_keys=True))
PY

set +e
"$ROOT/scripts/run_logged.sh" "$ROOT/logs/m2/negative/inequivalent" "$ABC" -c \
  "cec -n $ROOT/artifacts/m2/topologies/g000/g000_c00.v $ROOT/tests/m2/fixtures/inequivalent_4input.v"
cec_process_rc=$?
"$PYTHON" "$ROOT/scripts/m0_check_cec.py" \
  "$ROOT/logs/m2/negative/inequivalent.stdout.log" "$ROOT/logs/m2/negative/inequivalent.stderr.log" \
  "$ROOT/logs/m2/negative/inequivalent.status.json" "$ROOT/artifacts/m2/cec_negative.json"
checker_rc=$?
set -e
[[ $cec_process_rc -eq 0 && $checker_rc -eq 1 ]] || { echo "negative CEC gate failed" >&2; exit 1; }

PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_analyze.py" --root "$ROOT" --config "$CONFIG" --allow-missing-m1 \
  >"$ROOT/logs/m2/run/preliminary_analysis.stdout.log" 2>"$ROOT/logs/m2/run/preliminary_analysis.stderr.log"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_validate_m1.py" --root "$ROOT" --config "$CONFIG" \
  --abc "$ABC" --python "$PYTHON" \
  >"$ROOT/logs/m2/run/m1_validation.stdout.log" 2>"$ROOT/logs/m2/run/m1_validation.stderr.log"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" "$ROOT/scripts/m2_analyze.py" --root "$ROOT" --config "$CONFIG" \
  >"$ROOT/logs/m2/run/final_analysis.stdout.log" 2>"$ROOT/logs/m2/run/final_analysis.stderr.log"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -m unittest discover -s "$ROOT/tests/m2" -p 'test_*.py' -v \
  >"$ROOT/logs/m2/tests/integration.stdout.log" 2>"$ROOT/logs/m2/tests/integration.stderr.log"
