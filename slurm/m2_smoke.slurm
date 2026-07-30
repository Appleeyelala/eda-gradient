#!/usr/bin/env bash
#SBATCH --job-name=gradient-m2-smoke
#SBATCH --time=00:10:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G

set -Eeuo pipefail
: "${M2_ROOT:?submit with M2_ROOT}"
: "${MOCKTURTLE_ROOT:?set MOCKTURTLE_ROOT}"
: "${ABC_BIN:?set ABC_BIN}"
: "${M2_PYTHON:?set M2_PYTHON}"
cd "$M2_ROOT"
mkdir -p build/m2-smoke logs/m2/smoke
cmake -S src/m0 -B build/m2-smoke -G Ninja -DMOCKTURTLE_ROOT="$MOCKTURTLE_ROOT" \
  >logs/m2/smoke/configure.stdout.log 2>logs/m2/smoke/configure.stderr.log
cmake --build build/m2-smoke -j 2 \
  >logs/m2/smoke/compile.stdout.log 2>logs/m2/smoke/compile.stderr.log
PYTHONDONTWRITEBYTECODE=1 "$M2_PYTHON" scripts/m2_generate_topologies.py --root "$M2_ROOT" --config configs/m2_config.yaml \
  >logs/m2/smoke/generate.stdout.log 2>logs/m2/smoke/generate.stderr.log
candidate_args=(--limit 2)
if [[ -n "${M2_SMOKE_IDS:-}" ]]; then
  candidate_args=()
  read -r -a smoke_ids <<<"$M2_SMOKE_IDS"
  for candidate_id in "${smoke_ids[@]}"; do candidate_args+=(--candidate-id "$candidate_id"); done
fi
PYTHONDONTWRITEBYTECODE=1 "$M2_PYTHON" scripts/m2_run_candidates.py --root "$M2_ROOT" --config configs/m2_config.yaml \
  --mapper build/m2-smoke/m0_mapper --abc "$ABC_BIN" --python "$M2_PYTHON" --jobs 1 "${candidate_args[@]}" \
  >logs/m2/smoke/run.stdout.log 2>logs/m2/smoke/run.stderr.log
