"""Are the tones at 1920 to 1930 MHz cordless phones? Looks at the spectra themselves, for docs/adr/0007. Shares no code with the program.

    pip install numpy h5py hdf5plugin
    python3 -I cordless_phones.py REPORT SCAN.h5...        the six S-band scans of GJ 699 of 2016-10-28
REPORT is from `the-search radio --json SCAN.h5...`; with all quiet tones of the sum and not the first 100 if LISTED (radio/survey.blood) is larger.

A phone of the DECT standard sends in one of 24 slots of a frame, again and again. So its spectrum is a comb with one line for each
1/frame. 47 CFR 15.323(e) allows frames of 20 ms, or of 10 ms divided by a whole number; DECT has 11,520 symbols at 1,152 a
millisecond, 10 ms (ETSI EN 300 175-2 V2.8.1, clause 4.2.1), so lines 100 Hz apart. Its carriers are 1881.792 MHz + c x 1.728 MHz (annex F.2)."""
import json, re, sys
import h5py, hdf5plugin
import numpy as np

CARRIERS = 1881.792 + 1.728 * np.arange(23, 28)   # those from 1920 to 1930 MHz
HALF = 1.152 / 2                                  # MHz to each side of a carrier: as wide as the symbol rate
LINE = 100.0                                      # Hz
STEP = 0.05                                       # MHz


def comb(path, line=LINE):
    """How much more alike the spectrum is to itself moved by 1 to 15 lines than by half a line more, in each 50 kHz: 0 without a comb, 1 for a perfect one."""
    with h5py.File(path) as h:
        d = h["data"]
        top, width = d.attrs["fch1"], d.attrs["foff"]
        first, last = int((1932 - top) / width), int((1918 - top) / width)
        s = d[:, 0, first:last].astype("f8").sum(0)
    hz, n = abs(width) * 1e6, int(STEP / abs(width))
    s = s[:len(s) // n * n].reshape(-1, n)
    mhz = top + width * (first + n * (np.arange(len(s)) + 0.5))
    z = s - np.median(s, 1, keepdims=True)
    z = np.clip(z / (1.4826 * np.median(abs(z), 1, keepdims=True)), -5, 5)
    z -= z.mean(1, keepdims=True)
    alike = np.fft.irfft(abs(np.fft.rfft(z, 2 * n, axis=1)) ** 2, axis=1)
    alike /= alike[:, :1]
    at = lambda shift: alike[:, np.rint(shift / hz).astype(int)].mean(1)
    k = np.arange(1, 16)
    return mhz, at(line * k) - at(line * (k + 0.5))


def agree(mhz, line):
    """How well the tones within 20 kHz of each other are whole numbers of lines apart: 1 if all are."""
    out = []
    for start in np.arange(1920, 1930, 0.02):
        near = mhz[(mhz >= start) & (mhz < start + 0.02)]
        if len(near) >= 4:
            out += [(len(near), abs(np.exp(2j * np.pi * near * 1e6 / line).mean()))]
    return np.array(out)


def beside(path, mhz=1928.5032, drift=-0.031, since=57689.90383, line=LINE):
    """The S/N, of one channel in the whole scan, where a tone of results-2 is, and the 60 places up to 30 lines to each side of it and those half-way."""
    with h5py.File(path) as h:
        d = h["data"]
        width, spectrum = d.attrs["foff"], d.attrs["tsamp"]
        start, reach = (d.attrs["tstart"] - since) * 86400, 5000
        s = np.zeros(2 * reach + 1)
        for i in range(d.shape[0]):
            at = int(round((mhz + drift * (start + (i + 0.5) * spectrum) / 1e6 - d.attrs["fch1"]) / width))
            s += d[i, 0, at - reach:at + reach + 1]
    s = (s - np.median(s)) / (1.4826 * np.median(abs(s - np.median(s))))
    look = lambda hz: [s[c - 1:c + 2].max() for c in np.rint(reach + np.atleast_1d(hz) / (width * 1e6)).astype(int)]
    k = np.concatenate([np.arange(-30, 0), np.arange(1, 31)])
    return look(0)[0], np.array(look(line * k)), np.array(look(line * (k + 0.5 * np.sign(k))))


report, *scans = sys.argv[1:]
print("strength of a comb with lines 100 Hz apart")
print("scan " + " ".join(f"{c:9.3f}" for c in CARRIERS) + "   half-way between two of them   1918-1919.8   the same with 130 Hz, at the carriers")
for i, path in enumerate(scans):
    mhz, c = comb(path)
    _, other = comb(path, 130.0)
    mean = lambda v, at, reach: v[abs(mhz - at) < reach].mean()
    print(f"{i + 1:4} " + " ".join(f"{mean(c, x, 0.3):9.2f}" for x in CARRIERS) + "   " + " ".join(f"{mean(c, x + 0.864, 0.1):6.2f}" for x in CARRIERS[:-1])
          + f"   {c[mhz < 1919.8].mean():11.2f}   " + " ".join(f"{mean(other, x, 0.3):5.2f}" for x in CARRIERS))

tones = [d["summary"] for d in json.load(open(report))["report"]["detections"] if d["summary"].startswith("Only in three")]
mhz = np.array([float(re.search(r"tone at (\S+) MHz", t).group(1)) for t in tones])
mhz = mhz[(mhz >= 1920) & (mhz < 1930)]
near = abs(mhz[:, None] - CARRIERS) < HALF
print(f"{len(mhz)} tones that only the sum shows and that are quiet elsewhere; {near.any(1).sum()} within {HALF} MHz of a carrier, "
      f"by chance {len(mhz) * 2 * HALF * len(CARRIERS) / 10:.0f}; for each carrier {near.sum(0).tolist()}")
for line in (LINE, 130.0):
    a = agree(mhz, line)
    print(f"{int(a[:, 0].sum())} of them in {len(a)} groups of 4 or more within 20 kHz; whole numbers of {line:.0f} Hz apart: median {np.median(a[:, 1]):.2f}, least {a[:, 1].min():.2f} "
          f"(1 is perfect, by chance about {np.median(0.886 / np.sqrt(a[:, 0])):.2f})")
print("the tone at 1928.503200 MHz of results-2 and results-3, along its drift")
for i, path in enumerate(scans):
    tone, on, between = beside(path)
    print(f"{i + 1:4} S/N {tone:.1f}; the 60 places 100, 200, ... 3000 Hz beside it: median {np.median(on):.1f}, {(on > 5).sum()} above 5, {(on >= tone).sum()} as loud or louder; half-way: {(between > 5).sum()} above 5")
