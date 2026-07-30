#!/usr/bin/env bash
#SBATCH --job-name=gradient-m2
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G

set -Eeuo pipefail
: "${M2_ROOT:?submit with M2_ROOT set to the repository checkout}"
export TMPDIR="$M2_ROOT/tmp/m2-${SLURM_JOB_ID}"
export XDG_CACHE_HOME="$M2_ROOT/cache/m2-${SLURM_JOB_ID}"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
cd "$M2_ROOT"
"$M2_ROOT/scripts/run_m2_all.sh"
