#!/usr/bin/env bash
#SBATCH --job-name=m54b2c-reg
#SBATCH --output=/data/wushangge/eda-gradient-m3/slurm-m54b2c-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/slurm-m54b2c-%j.err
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
/home/share/process/anaconda3/bin/python - <<'PY'
import sys, numpy, scipy, sklearn
print({'python': sys.version.split()[0], 'numpy': numpy.__version__, 'scipy': scipy.__version__, 'scikit_learn': sklearn.__version__})
PY
/home/share/process/anaconda3/bin/python scripts/m5_4b2c_verify_protocol.py
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests/m5_4b2c
/home/share/process/anaconda3/bin/python -m pytest -q --import-mode=importlib tests
