#!/usr/bin/env bash
#SBATCH --job-name=gradient-m0
#SBATCH --output=/data/wushangge/eda-gradient-repro/logs/m0/slurm-%j.out
#SBATCH --error=/data/wushangge/eda-gradient-repro/logs/m0/slurm-%j.err
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --partition=Compute
#SBATCH --chdir=/data/wushangge/eda-gradient-repro
#SBATCH --export=NONE
set -Eeuo pipefail
ROOT=/data/wushangge/eda-gradient-repro
export HOME="$ROOT/tmp/home" TMPDIR="$ROOT/tmp" XDG_CACHE_HOME="$ROOT/cache"
export PATH="$ROOT/tools/bin:/usr/local/bin:/usr/bin:/bin" OMP_NUM_THREADS=4
"$ROOT/scripts/run_m0_all.sh"
