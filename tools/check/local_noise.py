"""The noise around a channel, worked out without any of our code: by sorting, for each channel anew. For docs/adr/0004 and the tests of
`local_noise`.

    pip install numpy==2.4.0 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/local_noise.py numbers              the values that radio/noise_tests.blood asks for
    python3 -I tools/check/local_noise.py lines SCAN.h5        lines of GPS near 1575.42 MHz, a few seconds. SCAN is the whole file, 15 GB, of
                                                               spliced_blc0001020304050607_guppi_57542_84369_GJ411_0003.gpuspec.0000.h5
    python3 -I tools/check/local_noise.py tones SCAN.h5 1545.065597/390 ...    any tones, each with its steps in a scan (docs/adr/0004)
    python3 -I tools/check/local_noise.py empty FOLDER edge    six SIMULATED scans with nothing in them but noise, 200 MB, for `the-search radio --simulated`

`lines` gives the S/N of lines of PRN 19 in that scan alone, once with the noise of blocks of 1024 channels that begin at every eighth place, and
once with the noise of the 1024 channels around each sample. Then it compares each line of the code with its twin on the other side of the
carrier. A code of ones and minus ones has the same power in both (IS-GPS-200N, 3.2.1.3), so their S/N should agree.

`tones` gives the S/N of a tone in one scan with blocks from 32 places and with the noise around each channel, and how many of the 1024 channels
around it are full: with 1.5 times the power of the quiet ones nearby, or more.

`empty` writes half a coarse channel: `edge` with the fall of the receiver at its end, `flat` without. For the counts above S/N 5 in docs/adr/0004,
`min_snr` in cli/main.blood was 5.0."""
import os, struct, sys
import numpy as np

WIDE, ROWS = 1024, 16
CARRIER, RATE = 1575.420057, -0.315  # MHz in the first spectrum and Hz/s: docs/research/11-tones-from-gps.md


def middle(v):
    """The median, and 1.4826 times the median distance from it."""
    m = np.median(v)
    return m, 1.4826 * np.median(abs(v - m))


def around(z, c, span=WIDE):
    """The noise of the `span` channels around channel c, or of the nearest that many at the end of the data."""
    a = min(max(c - span // 2, 0), max(len(z) - span, 0))
    return middle(z[a:a + span])


def numbers():
    z = np.array([1000 + (i * i * 31 + 17 * i) % 997 + i for i in range(3000)], "f8")
    for c in (0, 511, 513, 1500, 2487, 2999): print(f"channel {c}: middle {around(z, c)[0]:.1f}, spread {around(z, c)[1]:.4f}")
    # Lines that stand still in every other channel from 2060 to 2498, and a tone that moves 12 channels below them.
    x = np.array([[1000 + (c * c * 31 + t * t * 977 + c * t * 13) % 997 / 10 for c in range(4096)] for t in range(ROWS)], "f8")
    x[:, 2060:2500:2] += 500
    path = [2000 + int(np.floor(12 * t / 15 + 0.5)) for t in range(ROWS)]
    for t, c in enumerate(path): x[t, c] += 100
    z = x.sum(0)
    print("S/N of the tone beside the lines", round(sum((x[t, c] - (n := around(z, c))[0] / ROWS) / n[1] for t, c in enumerate(path)), 3),
          "| with blocks from channel 0", round(sum((x[t, c] - (n := middle(z[c // WIDE * WIDE:][:WIDE]))[0] / ROWS) / n[1] for t, c in enumerate(path)), 3))


def lines(path):
    import h5py, hdf5plugin
    first, last = 117 << 20, 119 << 20
    with h5py.File(path, "r") as f:
        fch1, foff, tsamp = (float(f["data"].attrs[k]) for k in ("fch1", "foff", "tsamp"))
        x = f["data"][:, 0, first:last].astype("f8")
    z, kept = x.sum(0), {}

    def noise(a):
        if a not in kept: kept[a] = middle(z[a:a + WIDE])
        return kept[a]

    def track(mhz):
        """The channels with the most power on any straight line near where the line should be."""
        at, best = (mhz - fch1) / foff - first, (0, None)
        for c in range(round(at) - 6, round(at) + 7):
            for d in np.arange(-2, 2.1, 0.5):
                k = np.round(c + np.arange(ROWS) * (RATE * tsamp / (foff * 1e6) * 15 + d) / 15).astype(int)
                best = max(best, (x[np.arange(ROWS), k].sum(), tuple(k)))
        return best[1]

    def snr(k, start): return sum((x[t, c] - (n := noise(start(c)))[0] / ROWS) / n[1] for t, c in enumerate(k))

    def blocks(by): return lambda c: (c - by) // WIDE * WIDE + by

    own = lambda c: c - WIDE // 2
    print("MHz          blocks from every place: least, median, most | whole file | cut | around each channel")
    for mhz in (1575.631057, 1575.650057, 1575.436056, 1575.563058, 1575.816056):
        k = track(mhz)
        every = [snr(k, blocks(by)) for by in range(0, WIDE, 8)]
        # The search of the whole file began to read 4423 channels before a window.
        print(f"{mhz:.6f} {min(every):8.1f} {np.median(every):8.1f} {max(every):8.1f} | {snr(k, blocks(-4423)):8.1f} | {snr(k, blocks(0)):8.1f} | {snr(k, own):8.1f}")
    ways = {"blocks of 1024 channels, 32 places": [blocks(by) for by in range(0, WIDE, 32)], "around each channel": [own]}
    ratios = {name: [] for name in ways}
    for n in range(40, 700):
        up, down = track(CARRIER + n / 1000), track(CARRIER - n / 1000)
        if min(snr(up, own), snr(down, own)) < 25: continue
        for name, starts in ways.items(): ratios[name].append([np.log(snr(up, s) / snr(down, s)) for s in starts])
    for name, r in ratios.items():
        off = np.exp(abs(np.array(r) - np.median(r, 0)))
        print(f"{name}: S/N of twins differs by a factor of {np.median(off):.2f} in the middle case and up to {np.quantile(off, .9):.2f} in nine of ten, {len(r)} pairs")


def tones(path, which):
    import h5py, hdf5plugin
    with h5py.File(path, "r") as f:
        fch1, foff = (float(f["data"].attrs[k]) for k in ("fch1", "foff"))
        for name in which:
            mhz, steps = float(name.split("/")[0]), int(name.split("/")[1])
            c = round((mhz - fch1) / foff)
            first = max(c - 65536, 0)
            x = f["data"][:, 0, first:first + 131072].astype("f8")
            z, kept = x.sum(0), {}
            track = c - first + np.round(steps * np.arange(ROWS) / 15).astype(int)
            side = 1 if steps >= 0 else -1
            on = [(t, track[t] + side * w) for t in range(ROWS) for w in range(abs(steps) // 15 + 1)]

            def snr(start):
                total = 0
                for t, k in on:
                    a = start(k)
                    if a not in kept: kept[a] = middle(z[a:a + WIDE])
                    total += (x[t, k] - kept[a][0] / ROWS) / kept[a][1]
                return total / (len(on) / ROWS) ** 0.5

            every = [snr(lambda k: (k - by) // WIDE * WIDE + by) for by in range(0, WIDE, 32)]
            full = np.mean(z[c - first - WIDE // 2:c - first + WIDE // 2] > 1.5 * np.percentile(z, 5))
            print(f"{name}: {full:.0%} full, blocks {min(every):.1f}, {np.median(every):.1f}, {max(every):.1f}, around each channel {snr(lambda k: k - WIDE // 2):.1f}")


def empty(folder, kind):
    os.makedirs(folder)
    n, rng = 1 << 19, np.random.default_rng({"edge": 1, "flat": 11}[kind])
    # From 5% to the full level, over some 40,000 of the 1,048,576 channels.
    gain = 0.05 + 0.95 / (1 + np.exp(-(np.arange(n) - 30000) / 9000.0)) if kind == "edge" else np.ones(n)
    def text(s): return struct.pack("<i", len(s)) + s.encode()
    for i in range(6):
        head = text("HEADER_START") + text("source_name") + text("TARGET" if i % 2 == 0 else f"OTHER{i}")
        for k, v in [("tstart", 59000 + i * 320.0 / 86400), ("tsamp", 18.253611), ("fch1", 1430.0), ("foff", -2.7939677e-6)]: head += text(k) + struct.pack("<d", v)
        for k, v in [("nchans", n), ("nbits", 32)]: head += text(k) + struct.pack("<i", v)
        # 51 spectra of 2.79 Hz fit into 18.25 seconds, in two polarisations.
        with open(f"{folder}/scan{i}.fil", "wb") as f: f.write(head + text("HEADER_END") + (rng.gamma(102, 1 / 102, (ROWS, n)) * gain * 1e9).astype("<f4").tobytes())


if __name__ == "__main__":
    if sys.argv[1:] == ["numbers"]: numbers()
    elif sys.argv[1:2] == ["lines"] and len(sys.argv) == 3: lines(sys.argv[2])
    elif sys.argv[1:2] == ["tones"] and len(sys.argv) > 3: tones(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["empty"] and len(sys.argv) == 4 and sys.argv[3] in ("edge", "flat"): empty(sys.argv[2], sys.argv[3])
    else: sys.exit(__doc__)
