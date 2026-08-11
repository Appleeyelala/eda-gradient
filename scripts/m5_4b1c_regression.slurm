#!/usr/bin/env bash
#SBATCH --job-name=m54b1c-reg
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b1c-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b1c-%j.err
#SBATCH --partition=Compute
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
python scripts/m5_4b1c_adjudicate_baseline.py
python scripts/m5_4b1c_verify_baseline.py
pytest -q --import-mode=importlib tests
