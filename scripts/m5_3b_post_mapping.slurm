#!/usr/bin/env bash
#SBATCH --job-name=m53b-eval
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_3b-eval-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_3b-eval-%j.err
#SBATCH --time=00:20:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
python scripts/m5_3b_verify_ground_truth.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_3b_evaluate_confirmation.py --root /data/wushangge/eda-gradient-m3
python -m pytest -q --import-mode=importlib tests/m5_3b/test_independent_confirmation.py
