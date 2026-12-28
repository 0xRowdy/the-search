# shellcheck shell=bash
# Source this first. Keeps every cache, toolchain and environment under one directory.
export BENCH=${BENCH:-$HOME/dev/bench-seti}
export UV_CACHE_DIR=$BENCH/cache/uv UV_PYTHON_INSTALL_DIR=$BENCH/cache/python
export RUSTUP_HOME=$BENCH/cache/rustup CARGO_HOME=$BENCH/cache/cargo
export CUPY_CACHE_DIR=$BENCH/cache/cupy CUDA_CACHE_PATH=$BENCH/cache/nv NUMBA_CACHE_DIR=$BENCH/cache/numba
export XDG_CACHE_HOME=$BENCH/cache/xdg MPLCONFIGDIR=$BENCH/cache/mpl TMPDIR=$BENCH/tmp
export PATH=$CARGO_HOME/bin:$PATH
mkdir -p "$BENCH"/{data,envs,src,out,logs,tmp,cache/nv}
# CuPy 13 does not look inside the NVIDIA wheels by itself. Used for turboSETI only.
_nv=$BENCH/envs/turboseti/lib/python3.11/site-packages/nvidia
export TURBOSETI_CUDA=$_nv/cuda_nvrtc/lib:$_nv/cuda_runtime/lib
IMAGE=bench-seti-cuda:12.9
# There is no NVIDIA container runtime on the host, so the devices and the driver libraries are passed by hand.
in_container() {
  docker run --rm --user "$(id -u):$(id -g)" --ulimit core=0 \
    --device /dev/nvidia0 --device /dev/nvidiactl --device /dev/nvidia-uvm --device /dev/nvidia-uvm-tools \
    -v /usr/lib/libcuda.so.1:/usr/lib/x86_64-linux-gnu/libcuda.so.1:ro \
    -v /usr/lib/libnvidia-ptxjitcompiler.so.1:/usr/lib/x86_64-linux-gnu/libnvidia-ptxjitcompiler.so.1:ro \
    -v /usr/lib/libnvidia-ml.so.1:/usr/lib/x86_64-linux-gnu/libnvidia-ml.so.1:ro \
    -v /usr/bin/nvidia-smi:/usr/bin/nvidia-smi:ro \
    -v "$BENCH:$BENCH" -w "$BENCH" -e HOME="$BENCH/tmp" -e CUDA_CACHE_PATH -e CUDA_CACHE_MAXSIZE=4294967296 \
    -e BENCH "$IMAGE" "$@"
}
