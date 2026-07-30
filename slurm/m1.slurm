#!/usr/bin/env bash
#SBATCH --job-name=gradient-m1
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
set -Eeuo pipefail
: "${M1_ROOT:?submit with M1_ROOT}"; cd "$M1_ROOT"; "$M1_ROOT/scripts/run_m1_all.sh"
