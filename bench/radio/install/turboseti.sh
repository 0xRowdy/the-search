#!/usr/bin/env bash
# turboSETI 2.3.2 from PyPI. One environment serves the CPU (numba) and GPU (CuPy) runs.
set -euo pipefail
. "$(dirname "$0")/../env.sh"
uv venv --clear --python 3.11 "$BENCH/envs/turboseti"
uv pip install --python "$BENCH/envs/turboseti" "turbo_seti==2.3.2" "blimpy==2.1.4" "numpy<2" "setuptools<81" "cupy-cuda12x==13.6.0" \
  "nvidia-cuda-nvrtc-cu12==12.9.86" "nvidia-cuda-runtime-cu12==12.9.79"
uv pip freeze --python "$BENCH/envs/turboseti" > "$BENCH/out/versions-turboseti.txt"
export LD_LIBRARY_PATH=$TURBOSETI_CUDA
"$BENCH/envs/turboseti/bin/python" -c "import cupy as c; print(c.__version__, c.cuda.runtime.getDeviceProperties(0)['name'], float((c.arange(10.)**2).sum()))"
"$BENCH/envs/turboseti/bin/turboSETI" --help | head -5
