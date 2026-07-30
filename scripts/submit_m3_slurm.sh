#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd);mkdir -p "$ROOT/logs/m3";sbatch --chdir="$ROOT" --output="$ROOT/logs/m3/slurm-%j.out" --error="$ROOT/logs/m3/slurm-%j.err" --export=ALL,M3_ROOT="$ROOT" "$ROOT/slurm/m3.slurm"
