#!/usr/bin/env bash
#SBATCH --job-name=m54b3a2-gen
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-gen-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-gen-%j.err
#SBATCH --partition=Compute
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/share/process/anaconda3/bin/python scripts/m5_4b3a1_verify_generator_qualification.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3a2_build_d3.py --root /data/wushangge/eda-gradient-m3
