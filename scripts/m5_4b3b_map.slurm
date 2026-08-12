#!/usr/bin/env bash
#SBATCH --job-name=m54b3b-map
#SBATCH --output=/data/wushangge/eda-gradient-m3/logs/m5_4b3b-map-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-m3/logs/m5_4b3b-map-%j.err
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --chdir=/data/wushangge/eda-gradient-m3
set -Eeuo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ROOT=/data/wushangge/eda-gradient-m3
COMMIT=$(git -C "$ROOT" rev-parse HEAD)
/home/share/process/anaconda3/bin/python "$ROOT/scripts/m5_4b3b_map_d3.py" --root "$ROOT" --unlock-d3-ground-truth --acknowledge-one-shot-development-mapping --mapping-code-freeze-commit "$COMMIT" --expected-protocol-lock 5472805eddda5a11a67af53a98bf0502cba9817f222caeef0d6997adc3bf7e32 --expected-pre-abc-lock 9a0b8f50265920b63d8a0062a3f5a4bba2c367d50a98af754f4756a4c56c27ca --expected-split-lock 63283e5e4590c4d78300ed46dc05287c8f41a837d5cac32b39891d4965dc4cf9
