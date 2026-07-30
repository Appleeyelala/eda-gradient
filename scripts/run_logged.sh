#!/usr/bin/env bash
set -uo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 LOG_PREFIX COMMAND [ARG...]" >&2
  exit 2
fi

prefix=$1
shift
mkdir -p "$(dirname "$prefix")"
printf '%q ' "$@" > "${prefix}.command.txt"
printf '\n' >> "${prefix}.command.txt"
start=$(date --iso-8601=seconds)
set +e
/usr/bin/time -v -o "${prefix}.time.txt" "$@" >"${prefix}.stdout.log" 2>"${prefix}.stderr.log"
rc=$?
set -e
end=$(date --iso-8601=seconds)
printf '{"start":"%s","end":"%s","exit_code":%d}\n' "$start" "$end" "$rc" > "${prefix}.status.json"
exit "$rc"
