#!/usr/bin/env bash
#SBATCH --job-name=m54a-audit
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4a-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4a-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=12G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
python scripts/m5_4a_generalization_audit.py --root /data/wushangge/eda-gradient-m3
python -m pytest -q --import-mode=importlib tests/m5_4a/test_generalization_audit.py
