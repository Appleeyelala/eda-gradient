#!/usr/bin/env bash
#SBATCH --job-name=m54b2a-stop
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b2a-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b2a-%j.err
#SBATCH --partition=Compute
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
python scripts/m5_4b2a_baseline_integrity.py
pytest -q --import-mode=importlib tests
