#!/usr/bin/env bash
#SBATCH --job-name=m53a-freeze
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_3a-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_3a-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=4
python scripts/m5_3a_train_final_model.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_3a_build_fresh_benchmark.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_3a_freeze_predictions.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_3a_verify_locks.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_3a_finalize_reports.py --root /data/wushangge/eda-gradient-m3
python -m pytest -q tests/m5_3a/test_final_freeze.py
