"""Cuts some pieces of 1,048,576 channels out of the six scans of GJ 447 in docs/research/07-satellites-overhead.md and writes them
as filterbank files, scan0.fil to scan5.fil. Asks the archive for those parts of the 15 GB files only, one after the other: 2 GB for
pieces 99 to 103, which are 1617.05 to 1631.92 MHz. The tones in question begin in piece 100, but the search counts its blocks of
noise from a little above what it reads. In the first piece of a cut nothing is there, so its blocks lie elsewhere than in the whole
files. The pieces are not the coarse channels of these files, which have 1,033,216 channels, so the receiver's spikes stay in (issue 71).

    pip install h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I gj447_cut.py OUTDIR [FIRST LAST]
    the-search radio OUTDIR/scan?.fil

Breakthrough Listen states no licence for its data, so do not pass the cuts on."""
import io, os, struct, sys, urllib.request
import h5py, hdf5plugin, numpy as np  # hdf5plugin reads the compression

HOLDING = "https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/spliced_blc0001020304050607_guppi_57532_%s.gpuspec.0000.h5"
SCANS = ["03272_GJ447_0009", "03613_HIP56677_0010", "03953_GJ447_0011", "04295_HIP56682_0012", "04637_GJ447_0013", "04976_HIP56691_0014"]
COARSE = BLOCK = 1 << 20


class Remote(io.RawIOBase):
    """A file on a web server. Short reads, which are the index, come from blocks that are kept."""
    def __init__(self, url):
        self.url, self.pos, self.kept = url, 0, {}
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
            self.size = int(r.headers["Content-Length"])

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos

    def seek(self, to, whence=0):
        self.pos = to + (0, self.pos, self.size)[whence]
        return self.pos

    def get(self, a, b):
        with urllib.request.urlopen(urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{b - 1}"}), timeout=300) as r:
            got = r.read()
            assert r.status == 206 and len(got) == b - a, (r.status, len(got))
        return got

    def readinto(self, buf):
        end = min(self.pos + len(buf), self.size)
        if len(buf) >= BLOCK:
            got = self.get(self.pos, end)
        else:
            for k in range(self.pos // BLOCK, (end - 1) // BLOCK + 1):
                if k not in self.kept: self.kept[k] = self.get(k * BLOCK, min((k + 1) * BLOCK, self.size))
            first = self.pos // BLOCK
            got = b"".join(self.kept[k] for k in range(first, (end - 1) // BLOCK + 1))[self.pos - first * BLOCK:end - first * BLOCK]
        buf[:len(got)] = got
        self.pos = end
        return len(got)


def text(s): return struct.pack("<i", len(s)) + s.encode()


def packed(x):
    """SIGPROC's digits: 12.5 degrees or hours are 123000.0."""
    whole = int(abs(x)); minutes = (abs(x) - whole) * 60
    return np.copysign(whole * 1e4 + int(minutes) * 100 + (minutes - int(minutes)) * 60, x)


def cut(url, path, first, last):
    file = h5py.File(Remote(url), "r", rdcc_nbytes=0)
    d = file["data"]
    a = {k: np.ravel(v)[0] for k, v in d.attrs.items()}
    name = a["source_name"]
    head = text("HEADER_START") + text("source_name") + text(name.decode() if isinstance(name, bytes) else str(name))
    for k, v in [("src_raj", packed(a["src_raj"])), ("src_dej", packed(a["src_dej"])), ("tstart", a["tstart"]), ("tsamp", a["tsamp"]),
                 ("fch1", a["fch1"] + a["foff"] * first * COARSE), ("foff", a["foff"])]:
        head += text(k) + struct.pack("<d", v)
    for k, v in [("telescope_id", a["telescope_id"]), ("nchans", (last + 1 - first) * COARSE), ("nbits", 32), ("nifs", 1)]:
        head += text(k) + struct.pack("<i", int(v))
    with open(path + ".part", "wb") as out:
        out.write(head + text("HEADER_END"))
        for row in range(d.shape[0]): out.write(d[row, 0, first * COARSE:(last + 1) * COARSE].astype("<f4").tobytes())
    os.rename(path + ".part", path)


if __name__ == "__main__":
    first, last = map(int, sys.argv[2:4]) if len(sys.argv) > 2 else (99, 103)
    for i, scan in enumerate(SCANS):
        path = f"{sys.argv[1]}/scan{i}.fil"
        if not os.path.exists(path): cut(HOLDING % scan, path, first, last)
        print(path, flush=True)
