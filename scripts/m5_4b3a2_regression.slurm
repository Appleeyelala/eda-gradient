#!/usr/bin/env bash
#SBATCH --job-name=m54b3a2-reg
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-reg-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-reg-%j.err
#SBATCH --partition=Compute
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests/m5_4b3a2
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests
