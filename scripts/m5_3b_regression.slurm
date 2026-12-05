#!/usr/bin/env bash
#SBATCH --job-name=m53b-regression
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_3b-regression-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_3b-regression-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
python -m pytest -q --import-mode=importlib tests
