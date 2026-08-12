#!/usr/bin/env bash
#SBATCH --job-name=m54b3a1-qual
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b3a1-qual-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b3a1-qual-%j.err
#SBATCH --partition=Compute
#SBATCH --time=06:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/share/process/anaconda3/bin/python scripts/m5_4b2c_verify_protocol.py
/home/share/process/anaconda3/bin/python scripts/m5_4b3a1_build_qualification.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3a1_audit_identity_collapse.py
/home/share/process/anaconda3/bin/python scripts/m5_4b3a1_lock_generator_qualification.py
/home/share/process/anaconda3/bin/python scripts/m5_4b3a1_verify_generator_qualification.py --root /data/wushangge/eda-gradient-m3
