#!/usr/bin/env bash
#SBATCH --job-name=m54b3c2-build
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2-build-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2-build-%j.err
#SBATCH --time=08:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/share/process/anaconda3/bin/python scripts/m5_4b3c2_build_d4.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3c2_run_s2_s3_telemetry.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3c2_analyze_mechanism_gate.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3c2_build_splits.py --root /data/wushangge/eda-gradient-m3
