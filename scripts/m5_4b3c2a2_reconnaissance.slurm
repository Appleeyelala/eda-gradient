#!/usr/bin/env bash
#SBATCH --job-name=m54b3c2a2-recon
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2a2-recon-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2a2-recon-%j.err
#SBATCH --time=06:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 scripts/m5_4b3c2a2_reconnaissance.py --root /data/wushangge/eda-gradient-m3
