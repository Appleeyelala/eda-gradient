#!/usr/bin/env bash
#SBATCH --job-name=m54b3c1-qual
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3c1-qual-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3c1-qual-%j.err
#SBATCH --time=06:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ROOT=/data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python "$ROOT/scripts/m5_4b3c1_build_qualification.py" --root "$ROOT"
/home/share/process/anaconda3/bin/python "$ROOT/scripts/m5_4b3c1_run_s2_s3_telemetry.py" --root "$ROOT"
/home/share/process/anaconda3/bin/python "$ROOT/scripts/m5_4b3c1_analyze_survival.py" --root "$ROOT"
