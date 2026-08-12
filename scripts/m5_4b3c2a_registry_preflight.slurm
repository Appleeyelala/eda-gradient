#!/usr/bin/env bash
#SBATCH --job-name=m54b3c2a-registry
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2a-registry-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3c2a-registry-%j.err
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 scripts/m5_4b3c2a_build_identity_registry.py --root /data/wushangge/eda-gradient-m3
python3 scripts/m5_4b3c2a_verify_identity_registry.py --root /data/wushangge/eda-gradient-m3
python3 scripts/m5_4b3c2a_audit_acceptance_path.py --root /data/wushangge/eda-gradient-m3
pytest -q tests/m5_4b3c2a/test_identity_registry_enforcement.py
# A nonzero exit here is the required capacity gate outcome, not a job error.
python3 scripts/m5_4b3c2a_capacity_preflight.py --root /data/wushangge/eda-gradient-m3 || test $? -eq 1
