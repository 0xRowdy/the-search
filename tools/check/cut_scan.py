"""Cuts a stretch of the band out of a scan, without changing a stored byte, into a new HDF5 file that the program reads. For the section "Can a radio job be a
piece of the band?" in docs/research/20-volunteer-pilot.md.

    pip install numpy==2.5.5 h5py==3.16.0
    python3 -I cut_scan.py SCAN.h5 OUT.h5 FIRST LAST

FIRST and LAST are stored chunks, counted from 0 at the top of the band: 1,048,576 channels each. That is 2.97 MHz in a file of Green Bank with channels of 2.84 Hz,
and 2.93 MHz with channels of 2.79 Hz. Prints how many bytes were copied, in how many ranges of the file they lie, and the start of their SHA-256, joined. Those ranges are what one would ask an archive for."""
import hashlib, sys
import h5py, numpy as np

WIDE = 1 << 20

src, dst, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
with h5py.File(src, "r") as f, open(src, "rb") as raw, h5py.File(dst, "x", libver="earliest") as g:
    d = f["data"]
    rows, _, channels = d.shape
    assert d.chunks == (1, 1, WIDE), "stored in other chunks"
    assert 0 <= first <= last and first * WIDE < channels, "no such chunks"
    width = min(channels, (last + 1) * WIDE) - first * WIDE
    for k, v in f.attrs.items(): g.attrs[k] = v
    shape = h5py.h5s.create_simple((rows, 1, width))
    out = h5py.Dataset(h5py.h5d.create(g.id, b"data", h5py.h5t.py_create(d.dtype), shape, d.id.get_create_plist()))
    for k, v in d.attrs.items(): out.attrs[k] = v
    out.attrs["fch1"] = np.float64(d.attrs["fch1"] + first * WIDE * d.attrs["foff"])
    out.attrs["nchans"] = np.int64(width)
    digest, total, ranges = hashlib.sha256(), 0, []
    for row in range(rows):
        for c in range(first, min(last, (channels - 1) // WIDE) + 1):
            chunk = d.id.get_chunk_info_by_coord((row, 0, c * WIDE))
            raw.seek(chunk.byte_offset)
            b = raw.read(chunk.size)
            digest.update(b)
            total += chunk.size
            out.id.write_direct_chunk((row, 0, (c - first) * WIDE), b, filter_mask=chunk.filter_mask)
            if ranges and ranges[-1][1] == chunk.byte_offset: ranges[-1][1] += chunk.size
            else: ranges.append([chunk.byte_offset, chunk.byte_offset + chunk.size])
print(f"{total} bytes in {len(ranges)} ranges, {width} channels, SHA-256 {digest.hexdigest()[:16]}...")
