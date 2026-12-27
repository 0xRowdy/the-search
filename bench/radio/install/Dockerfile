# Build and run environment for seticore, seticore2 and bliss. It follows seticore's own Dockerfile, with a
# CUDA release new enough for compute capability 12.0 (RTX 5090).
FROM nvidia/cuda:12.9.1-devel-ubuntu22.04@sha256:bd4e2680a261c212f1e2fea241606f71497dc67a417f73175d794ec8212b5ba8
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update -y && apt-get install -y --no-install-recommends \
      build-essential git pkg-config python3-pip python3-dev time \
      libboost-all-dev libhdf5-dev libfftw3-dev \
 && pip install --no-cache-dir meson==1.9.1 ninja==1.13.0 cmake==3.31.6 hdf5plugin==5.1.0 numpy==2.2.6 \
 && mkdir -p /usr/lib/x86_64-linux-gnu/hdf5/plugins /usr/local/hdf5/lib/plugin \
 && cp /usr/local/lib/python3.10/dist-packages/hdf5plugin/plugins/* /usr/lib/x86_64-linux-gnu/hdf5/plugins/ \
 && cp /usr/local/lib/python3.10/dist-packages/hdf5plugin/plugins/* /usr/local/hdf5/lib/plugin/
ENV HDF5_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/hdf5/plugins
