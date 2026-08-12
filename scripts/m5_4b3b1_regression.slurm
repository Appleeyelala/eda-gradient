#!/usr/bin/env bash
#SBATCH --job-name=m54b3b1-reg
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3b1-reg-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3b1-reg-%j.err
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ROOT=/data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests/m5_4b3b1
/home/share/process/anaconda3/bin/python scripts/m5_4b3b1_verify_telemetry.py --root "$ROOT"
/home/share/process/anaconda3/bin/python scripts/m5_4b3b1_verify_telemetry_lock.py --root "$ROOT"
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests
