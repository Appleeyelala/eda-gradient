#!/usr/bin/env bash
#SBATCH --job-name=m54b3b1-tel
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3b1-tel-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3b1-tel-%j.err
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ROOT=/data/wushangge/eda-gradient-m3
COMMIT=$(git -C "$ROOT" rev-parse HEAD)
/home/share/process/anaconda3/bin/python "$ROOT/scripts/m5_4b3b1_run_stage_telemetry.py" --root "$ROOT" --telemetry-code-freeze-commit "$COMMIT"
