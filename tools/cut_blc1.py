#!/usr/bin/env python3
"""Cuts the part of the blc1 observation that `the-search verify radio-blc1` reads out of the original files.

    tools/cut_blc1.py FOLDER [OUT]

FOLDER holds the original files, or is a web address that serves them; then only the cuts are fetched, with one
request for each file. Prints the SHA-256 of each cut, as pinned in cli/verify_blc1.blood. With OUT, also
writes the cuts there.

A cut is the file's header, unchanged, and then channels FIRST to FIRST + 2047 of every spectrum, in order. The
files hold 32-bit floats, 2^25 channels to a spectrum. Files that are not there are left out, and said to be.
"""
import hashlib
import pathlib
import sys
import urllib.request

# Band, and the first channel of the cut: 1024 channels below those of 712.002, 856.0023 and 982.0026 MHz, where blc1
# and its lookalikes are (Sheikh et al. 2021, arXiv:2111.06350, table 1 and figure 5).
BANDS = [("blc01", 2096652), ("blc02", 6291035), ("blc03", 5766826)]
WIDTH, CHANNELS = 2048, 2**25
# The first nine scans from 13:02:35 on, when the telescope first points at the target: name, spectra, bytes in the header.
SCANS = [
    ("ProxCen_S_2019-04-29T13:02:35", 107, 306), ("1421-490_S_2019-04-29T13:34:59", 18, 307),
    ("ProxCen_S_2019-04-29T13:47:46", 107, 306), ("1934-638_S_2019-04-29T14:21:18", 18, 307),
    ("J1644-4559_S_2019-04-29T14:34:27", 18, 309), ("ProxCen_S_2019-04-29T14:43:40", 107, 306),
    ("1421-490_S_2019-04-29T15:15:10", 18, 307), ("ProxCen_S_2019-04-29T15:21:41", 107, 306),
    ("1421-490_S_2019-04-29T15:53:15", 18, 307),
]


def pieces(first, spectra, header):
    """First byte and length of each piece of a cut."""
    rows = [(header + 4 * (row * CHANNELS + first), 4 * WIDTH) for row in range(spectra)]
    return [(0, header)] + rows


def from_web(url, want):
    """The pieces, from one answer in several parts (RFC 9110, section 14.6)."""
    ranges = ",".join(f"{at}-{at + n - 1}" for at, n in want)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={ranges}"}), timeout=60) as r:
        if r.status != 206:
            raise SystemExit(f"{url}: status {r.status}, not a part")
        body = r.read(sum(n + 1000 for _, n in want))
    out, at = [], 0
    for start, n in want:
        end = body.index(b"\r\n\r\n", at)
        if f"bytes {start}-{start + n - 1}/".encode() not in body[at:end]:
            raise SystemExit(f"{url}: sent another part than bytes {start} to {start + n - 1}")
        out.append(body[end + 4 : end + 4 + n])
        at = end + 4 + n
    return b"".join(out)


def from_disk(path, want):
    with open(path, "rb") as f:
        out = []
        for at, n in want:
            f.seek(at)
            out.append(f.read(n))
        return b"".join(out)


def main(folder, out=None):
    for name, spectra, header in SCANS:
        for band, first in BANDS:
            file = f"{band}_{name}.000.fil"
            want = pieces(first, spectra, header)
            if folder.startswith("http"):
                cut = from_web(f"{folder}/{band}/PKSUWL/{file}", want)
            else:
                # A colon is not allowed in every file name.
                path = next((p for p in (pathlib.Path(folder, n) for n in (file, file.replace(":", "-"))) if p.exists()), None)
                if path is None:
                    print("not there" + " " * 55, file)
                    continue
                cut = from_disk(path, want)
            if len(cut) != sum(n for _, n in want):
                raise SystemExit(f"{file}: ends too early")
            print(hashlib.sha256(cut).hexdigest(), file, flush=True)
            if out:
                pathlib.Path(out).mkdir(parents=True, exist_ok=True)
                pathlib.Path(out, file.replace(":", "-")).write_bytes(cut)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
