#!/usr/bin/env bash
#SBATCH --job-name=m53b-map
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_3b-map-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_3b-map-%j.err
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=12G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=4
ROOT=/data/wushangge/eda-gradient-m3
B=$(python - <<'PY'
import json
print(json.load(open('artifacts/m5_3a/fresh_benchmark_lock.json'))['fingerprint'])
PY
)
P=$(python - <<'PY'
import json
print(json.load(open('artifacts/m5_3a/prediction_lock.json'))['fingerprint'])
PY
)
M=$(python - <<'PY'
import json
print(json.load(open('artifacts/m5_3a/final_model_freeze.json'))['freeze_bundle_hash'])
PY
)
E=$(sha256sum configs/m5_3b_independent_evaluation.json | cut -d' ' -f1)
python scripts/m5_3b_unlock_and_map.py --root "$ROOT" --unlock-formal --benchmark-fingerprint "$B" --prediction-fingerprint "$P" --model-freeze-bundle "$M" --evaluation-config-hash "$E" --acknowledge-one-shot
python scripts/m5_3b_verify_ground_truth.py --root "$ROOT"
python scripts/m5_3b_evaluate_confirmation.py --root "$ROOT"
python -m pytest -q --import-mode=importlib tests/m5_3b/test_independent_confirmation.py
