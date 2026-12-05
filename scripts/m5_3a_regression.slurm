#!/usr/bin/env bash
#SBATCH --job-name=m53a-regression
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_3a-regression-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_3a-regression-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=4
python -m pytest -q --import-mode=importlib tests
