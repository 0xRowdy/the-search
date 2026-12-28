"""Finds the bytes that `the-search verify satellites` reads of the three scans of Lalande 21185 (GJ 411), and their SHA-256, as pinned in
cli/verify_gps.blood. Reads whole files that are already here, 15 GB each:

    pip install h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/cut_gj411.py SCAN.h5...

A spectrum is stored in chunks of 1,048,576 channels, and those in blocks of 2048, each packed by itself: its length (4 bytes, the highest first),
then LZ4. The cut is blocks 412 to 503 of chunk 119 of each spectrum: 188,416 channels, 1570.061 down to 1569.527 MHz."""
import hashlib, struct, sys
import h5py, hdf5plugin

CHUNK, FIRST, LAST = 119, 412, 503

for path in sys.argv[1:]:
    with h5py.File(path, "r") as f, open(path, "rb") as raw:
        data, joined = f["data"].id, hashlib.sha256()
        print(path, "header at", {k: v.item() if hasattr(v, "item") else v for k, v in f["data"].attrs.items() if k in ("tstart", "tsamp", "fch1", "foff", "src_raj", "src_dej")})
        for row in range(f["data"].shape[0]):
            c = data.get_chunk_info_by_coord((row, 0, CHUNK << 20))
            raw.seek(c.byte_offset)
            chunk = raw.read(c.size)
            assert struct.unpack_from(">QI", chunk) == (4 << 20, 8192)
            ends = [12]
            for _ in range(LAST + 1): ends.append(ends[-1] + 4 + struct.unpack_from(">I", chunk, ends[-1])[0])
            cut = chunk[ends[FIRST]:ends[LAST + 1]]
            joined.update(cut)
            print(f"        ({c.byte_offset + ends[FIRST]:_}, {len(cut):_}),")
        print("   ", joined.hexdigest())
