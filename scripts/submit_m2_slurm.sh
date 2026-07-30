#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
mkdir -p "$ROOT/logs/m2"
sbatch --chdir="$ROOT" --output="$ROOT/logs/m2/slurm-%j.out" --error="$ROOT/logs/m2/slurm-%j.err" \
  --export=ALL,M2_ROOT="$ROOT" ${M2_SLURM_PARTITION:+--partition="$M2_SLURM_PARTITION"} "$ROOT/slurm/m2.slurm"
