#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
DEPS=${M0_DEPS_DIR:-$ROOT/.deps}; MT=${MOCKTURTLE_ROOT:-$DEPS/mockturtle}; ABC_DIR=$DEPS/abc
for x in git g++ cmake ninja python3 sha256sum; do command -v "$x" >/dev/null || { echo "missing tool: $x" >&2; exit 2; }; done
mkdir -p "$DEPS"
[[ -d $MT/.git ]] || git clone --recursive https://github.com/lsils/mockturtle.git "$MT"
git -C "$MT" fetch origin 25beb0e294e4613bb9fe62319b91d9f2ab764e88 && git -C "$MT" checkout 25beb0e294e4613bb9fe62319b91d9f2ab764e88 && git -C "$MT" submodule update --init --recursive
[[ -d $ABC_DIR/.git ]] || git clone https://github.com/berkeley-abc/abc.git "$ABC_DIR"
git -C "$ABC_DIR" fetch origin e76768b9d34f9dc67cb6608efecd55db271ff849 && git -C "$ABC_DIR" checkout e76768b9d34f9dc67cb6608efecd55db271ff849
make -C "$ABC_DIR" -j"${M0_JOBS:-4}"
export MOCKTURTLE_ROOT=$MT ABC_BIN=$ABC_DIR/abc M0_BUILD_DIR=${M0_BUILD_DIR:-$ROOT/build/m0}
cmake -S "$ROOT/src/m0" -B "$M0_BUILD_DIR" -G Ninja -DMOCKTURTLE_ROOT="$MT"
cmake --build "$M0_BUILD_DIR" -j"${M0_JOBS:-4}"
echo "bootstrap complete: MOCKTURTLE_ROOT=$MT ABC_BIN=$ABC_BIN"
