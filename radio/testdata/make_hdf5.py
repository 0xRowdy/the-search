"""Writes the SYNTHETIC HDF5 filterbank files that radio/hdf5_tests.blood reads. No telescope made them.

    uv run --with h5py==3.14.0 --with hdf5plugin==5.1.0 --with numpy==2.3.1 \
        python radio/testdata/make_hdf5.py radio/testdata

It prints the SHA-256 of the samples as h5py reads them back. The tests expect those digests, so the
expected values come from the HDF5 and bitshuffle C libraries and not from our reader.
"""
import hashlib
import sys

import h5py
import hdf5plugin
import numpy as np

out = sys.argv[1]
rng = np.random.default_rng(20261226)

HEADER = {
    "az_start": 0.0, "data_type": 1, "fch1": 8421.386717353016, "foff": -2.7939677238464355e-06,
    "machine_id": 20, "nbits": 32, "nifs": 1, "src_dej": 12.183, "src_raj": 17.5,
    "telescope_id": 6, "tsamp": 18.253611008, "tstart": 57650.78209490741, "za_start": 0.0,
}


def report(path, *ranges):
    with h5py.File(path) as f:
        d = f["data"][:]
        assert d.dtype == "<f4"
        print(path, d.shape, "chunks stored:", f["data"].id.get_num_chunks())
        for a, b in ranges:
            print(f"  channels {a}..{b}: {hashlib.sha256(d[:, :, a:b].tobytes()).hexdigest()}")
        print("  [3, 0, 2049] =", d[min(3, len(d) - 1), 0, min(2049, d.shape[2] - 1)])


# As blimpy writes them: bitshuffle + LZ4, 8-byte integers, variable-length strings, a second dataset.
# 80 chunks need a two-level B-tree, and the last chunk of each row runs past the last channel.
rows, width, chunk = 8, 9 * 2048 + 1000, 2048
data = rng.integers(0, 4, (rows, 1, width)).astype("<f4")
for t, c in ((0, 0), (3, 1), (7, 9)):  # Full-precision noise, so that every bit plane is used.
    part = data[t, 0, c * chunk:(c + 1) * chunk]
    part[:] = rng.chisquare(4, part.shape) * 1e9
path = f"{out}/synthetic_bitshuffle.h5"
with h5py.File(path, "w", libver="earliest") as f:
    f.attrs["CLASS"], f.attrs["VERSION"] = "FILTERBANK", "1.0"
    d = f.create_dataset("data", data=data, chunks=(1, 1, chunk), **hdf5plugin.Bitshuffle(nelems=0, cname="lz4"))
    f.create_dataset("mask", data=np.zeros((rows, 1, 4), "u1"))
    d.attrs["DIMENSION_LABELS"] = np.array(["time", "feed_id", "frequency"], dtype=h5py.string_dtype())
    for k, v in (HEADER | {"nchans": width, "rawdatafile": "none", "source_name": "SYNTHETIC-A"}).items():
        d.attrs[k] = v
report(path, (0, width), (2048, 6144), (1000, 5001), (width - 1, width))

# As rawspec writes them: 4-byte integers, fixed-length strings, an endless time axis. Unfiltered here.
rows, width, chunk = 3, 700, 256
data = rng.chisquare(4, (rows, 1, width)).astype("<f4")
path = f"{out}/synthetic_unfiltered.h5"
with h5py.File(path, "w", libver="earliest") as f:
    d = f.create_dataset("data", data=data, chunks=(1, 1, chunk), maxshape=(None, 1, width))
    for k, v in (HEADER | {"nchans": width, "foff": 2.7939677238464355e-06}).items():
        d.attrs[k] = np.int32(v) if isinstance(v, int) else v
    d.attrs["source_name"] = np.bytes_("SYNTHETIC-B")
report(path, (0, width), (255, 513))
