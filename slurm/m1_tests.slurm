#!/usr/bin/env bash
#SBATCH --job-name=gradient-m1-tests
#SBATCH --time=00:05:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G

set -Eeuo pipefail
: "${M1_ROOT:?submit with M1_ROOT set to the repository checkout}"
: "${M1_PYTHON:=/home/share/process/anaconda3/bin/python3}"

cd "$M1_ROOT"
mkdir -p logs/m1/tests
"$M1_PYTHON" -m unittest discover -s tests/m1 -p 'test_*.py' \
  >logs/m1/tests/final_unit.stdout.log \
  2>logs/m1/tests/final_unit.stderr.log
