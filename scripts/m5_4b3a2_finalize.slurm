#!/usr/bin/env bash
#SBATCH --job-name=m54b3a2-final
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-final-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b3a2-final-%j.err
#SBATCH --partition=Compute
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
#SBATCH --export=NONE
set -Eeuo pipefail
export PYTHONPATH=/data/wushangge/eda-gradient-m3/scripts:/data/wushangge/eda-gradient-m3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/share/process/anaconda3/bin/python scripts/m5_4b3a2_build_splits.py --root /data/wushangge/eda-gradient-m3
/home/share/process/anaconda3/bin/python scripts/m5_4b3a2_finalize_audits.py
/home/share/process/anaconda3/bin/python - <<'PY'
from m5_4b3a2_lock_and_verify import make_split_lock
print(make_split_lock()['fingerprint'])
PY
/home/share/process/anaconda3/bin/python scripts/m5_4b3a2_verify_pre_abc_lock.py
/home/share/process/anaconda3/bin/python scripts/m5_4b3a2_verify_splits.py
