#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd);mkdir -p "$ROOT/logs/m1"
sbatch --chdir="$ROOT" --output="$ROOT/logs/m1/slurm-%j.out" --error="$ROOT/logs/m1/slurm-%j.err" --export=ALL,M1_ROOT="$ROOT" ${M1_SLURM_PARTITION:+--partition="$M1_SLURM_PARTITION"} "$ROOT/slurm/m1.slurm"
