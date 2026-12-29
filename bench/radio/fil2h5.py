"""Convert a .fil scan to the bitshuffle+LZ4 .h5 layout Breakthrough Listen publishes, with blimpy, and check it.

    fil2h5.py in.fil out.h5
"""
import sys
import h5py, hdf5plugin, numpy as np  # noqa: F401  (hdf5plugin registers the bitshuffle filter on import)
from blimpy import Waterfall
from blimpy.io import sigproc

src, dst = sys.argv[1:]
Waterfall(src, max_load=16).write_to_hdf5(dst)  # with load_data=False blimpy 2.1.4 writes an empty dataset here
hdr = sigproc.len_header(src)
with h5py.File(dst) as f:
    d = f["data"]
    raw = np.memmap(src, "<f4", "r", hdr).reshape(d.shape)
    n = 1 << 22
    same = all(np.array_equal(raw[:, :, i:i + n], d[:, :, i:i + n]) for i in range(0, d.shape[2], n))
    print(dst, d.shape, "chunks", d.chunks, "filters", d.id.get_create_plist().get_filter(0)[:3], "identical samples:", same)
    print({k: v for k, v in d.attrs.items() if k != "DIMENSION_LABELS"})
sys.exit(not same)
