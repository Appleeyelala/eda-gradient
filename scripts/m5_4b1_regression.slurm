#!/usr/bin/env bash
#SBATCH --job-name=m54b1-reg
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b1-reg-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b1-reg-%j.err
#SBATCH --partition=Compute
#SBATCH --time=24:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
cd /data/wushangge/eda-gradient-m3
export PYTHONPATH=/data/wushangge/eda-gradient-m3
pytest -q --import-mode=importlib tests
