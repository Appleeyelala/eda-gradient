#!/usr/bin/env bash
#SBATCH --job-name=m54b1-prep
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b1-prep-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b1-prep-%j.err
#SBATCH --partition=Compute
#SBATCH --time=24:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
cd /data/wushangge/eda-gradient-m3
python scripts/m5_4b1_build_larger_development.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_4b1_preabc_finalize.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_4b1_build_splits.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_4b1_verify_locks.py --root /data/wushangge/eda-gradient-m3
python scripts/m5_4b1_combine_development.py --root /data/wushangge/eda-gradient-m3
