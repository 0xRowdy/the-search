#!/usr/bin/env bash
# hyperseti at the pinned commit, dependencies from its own uv.lock.
set -euo pipefail
. "$(dirname "$0")/../env.sh"
cd "$BENCH/src/hyperseti"
git checkout -q 2967099c22854bccce44452440932a9ce941226e
UV_PROJECT_ENVIRONMENT=$BENCH/envs/hyperseti uv sync --frozen --no-default-groups --extra cuda13  # uses the host CUDA 13.5 libraries in /opt/cuda
uv pip freeze --python "$BENCH/envs/hyperseti" > "$BENCH/out/versions-hyperseti.txt"
"$BENCH/envs/hyperseti/bin/python" -c "import cupy as c; print(c.__version__, float((c.arange(10.)**2).sum()))"
"$BENCH/envs/hyperseti/bin/findET" --help
