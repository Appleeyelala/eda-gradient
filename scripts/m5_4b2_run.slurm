#!/usr/bin/env bash
#SBATCH --job-name=m54b2-audit
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b2-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b2-%j.err
#SBATCH --partition=Compute
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3:/data/wushangge/eda-gradient-m3/scripts
python scripts/m5_4b2_predictor_audit.py --root /data/wushangge/eda-gradient-m3
pytest -q --import-mode=importlib tests
