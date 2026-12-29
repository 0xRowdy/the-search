#!/usr/bin/env bash
# turboSETI-rs at the pinned commit, CPU + GPU + HDF5 features, with a private Rust toolchain.
set -euo pipefail
. "$(dirname "$0")/../env.sh"
command -v "$CARGO_HOME/bin/cargo" >/dev/null || curl -fsS https://sh.rustup.rs | sh -s -- -y --no-modify-path --profile minimal --default-toolchain 1.95.0
cd "$BENCH/src/turboSETI-rs"
git checkout -q 8350b459bf787d58420243449097f13c2998fb4b
cargo build --release --locked --features "gpu hdf5"
{ rustc --version; cargo tree --locked --features "gpu hdf5" --depth 1; } > "$BENCH/out/versions-turboseti-rs.txt"
ls -l target/release/turboSETI-rs
