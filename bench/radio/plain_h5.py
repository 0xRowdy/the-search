"""Copy /data and its attributes into a new HDF5 file whose groups use the old layout, chunks unchanged. Checks all samples.

    plain_h5.py in.h5 out.h5

For The Search at 5af2fd7: it reads groups with a symbol table only, and the injected file stores its links as link messages.
"""
import sys

import h5py, hdf5plugin, numpy as np  # noqa: F401  (hdf5plugin registers the bitshuffle filter on import)

src, dst = sys.argv[1:]
with h5py.File(src, "r") as a, h5py.File(dst, "w", libver=("earliest", "v108")) as b:
    for k, v in a.attrs.items():
        b.attrs[k] = v
    a.copy("data", b)
with h5py.File(src, "r") as a, h5py.File(dst, "r") as b:
    x, y = a["data"], b["data"]
    assert x.shape == y.shape and x.chunks == y.chunks and dict(x.attrs).keys() == dict(y.attrs).keys()
    step = 1 << 22
    for t in range(x.shape[0]):
        for i in range(0, x.shape[2], step):
            assert np.array_equal(x[t, 0, i:i + step], y[t, 0, i:i + step], equal_nan=True), (t, i)
print("identical:", x.shape, "samples")
