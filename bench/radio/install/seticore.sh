#!/usr/bin/env bash
# seticore or seticore2 at the pinned commit:  seticore.sh seticore|seticore2
set -euo pipefail
. "$(dirname "$0")/../env.sh"
name=$1
declare -A commit=([seticore]=2e6781827ca78d9c1f3238fb101f956882df0c46 [seticore2]=4d6b7fcd0dc608d9299db8a9931dbddce616709a)
git -C "$BENCH/src/$name" checkout -q "${commit[$name]}"
git -C "$BENCH/src/$name" submodule update --init --recursive
in_container bash -c "cd $BENCH/src/$name && meson setup build-bench -Dwerror=false && meson compile -C build-bench $name:executable"
in_container "$BENCH/src/$name/build-bench/$name" --help || true
