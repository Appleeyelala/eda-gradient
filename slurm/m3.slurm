#!/usr/bin/env bash
#SBATCH --job-name=gradient-m3
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
set -Eeuo pipefail
: "${M3_ROOT:?set M3_ROOT}";export TMPDIR="$M3_ROOT/tmp/m3-${SLURM_JOB_ID}";mkdir -p "$TMPDIR";cd "$M3_ROOT";"$M3_ROOT/scripts/run_m3_all.sh"
