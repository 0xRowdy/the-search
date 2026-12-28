#!/usr/bin/env bash
# bliss at the pinned commit, C++ command-line tools with CUDA.
set -euo pipefail
. "$(dirname "$0")/../env.sh"
git -C "$BENCH/src/bliss" checkout -q 2b98afe960f13ee7e467aca499576d87ee7502f5
# bliss hard-codes CMAKE_CUDA_ARCHITECTURES=all, which does not compile with CUDA 12.9.1 (thrust's namespace macro is
# passed too many architectures). Build for the RTX 5090 (compute capability 12.0) only. No other source change.
git -C "$BENCH/src/bliss" checkout -q -- CMakeLists.txt
sed -i 's/set(CMAKE_CUDA_ARCHITECTURES all)/set(CMAKE_CUDA_ARCHITECTURES 120)/' "$BENCH/src/bliss/CMakeLists.txt"
in_container bash -c "cd $BENCH/src/bliss && cmake -S . -B build-bench -DCMAKE_BUILD_TYPE=Release && cmake --build build-bench -j 8"
in_container "$BENCH/src/bliss/build-bench/bliss/bliss_find_hits" --help || true
