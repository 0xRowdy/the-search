"""Are broad and thin signals followed from scan to scan (docs/adr/0005)? Adds SIMULATED signals to cuts of real scans, in the
scans of the target only, and counts how many the program follows through all of them and does not hear elsewhere.

    pip install numpy
    python3 -I broad_signals.py put CUTS OUT LOW HIGH SNR SEED     240 signals between two frequencies in MHz
    the-search radio --json --simulated OUT/scan0.fil CUTS/scan1.fil OUT/scan2.fil CUTS/scan3.fil OUT/scan4.fil CUTS/scan5.fil > OUT/report.json
    python3 -I broad_signals.py count NAME OUT...     reads OUT/NAME.json

Widths are 0 (a thin tone) to 1500 Hz. Half of the signals drift by less than 0.16 Hz/s, the others by up to 3.9. There are four kinds:
  solid   noise that fills the band evenly, as a carrier with fast data does
  bell    noise that is strongest in the middle. The width is that at half its height
  comb    six thin lines, evenly spaced
  hop     one thin line that is somewhere else in the band in each spectrum
SNR is that of one channel in the brightest part of the band, summed over a scan, if it did not drift."""
import json, os, re, struct, sys
import numpy as np

COUNT, WIDTHS, KINDS, PARTS = 240, [0, 10, 30, 100, 300, 600, 1000, 1500], ["solid", "bell", "comb", "hop"], 8


def field(b, name, kind): return struct.unpack_from("<" + kind, b, b.index(name.encode()) + len(name))[0]


def shape(kind, wide, rng):
    """The power in each channel of a band `wide` channels wide, and the channel the first of them has, from its middle."""
    if wide < 1: return np.ones(1), 0
    if kind == "bell":
        at = np.arange(-int(1.5 * wide) - 1, int(1.5 * wide) + 2)
        return np.exp(-4 * np.log(2) * (at / wide) ** 2), at[0]
    half = int(wide / 2)
    p = np.zeros(2 * half + 1)
    if kind == "solid": p[:] = 1
    if kind == "comb": p[np.round(np.linspace(0, 2 * half, 6)).astype(int)] = 1
    if kind == "hop": p[rng.integers(0, 2 * half + 1)] = 1
    return p, -half


def put(cuts, out, low, high, snr, seed):
    rng = np.random.default_rng(int(seed))
    hz = np.linspace(float(low) * 1e6, float(high) * 1e6, COUNT) + rng.uniform(-5e3, 5e3, COUNT)
    order = rng.permutation(COUNT)
    width = np.array(WIDTHS)[order % 8]
    kind = np.array(KINDS)[order // 8 % 4]
    fast = order // 32 % 2 == 1
    drift = np.where(fast, rng.uniform(0.16, 3.9, COUNT), rng.uniform(0, 0.16, COUNT)) * rng.choice([-1, 1], COUNT)
    os.makedirs(out, exist_ok=True)
    start = None
    for scan in (0, 2, 4):
        b = bytearray(open(f"{cuts}/scan{scan}.fil", "rb").read())
        n, tsamp = field(b, "nchans", "i"), field(b, "tsamp", "d")
        fch1, foff = field(b, "fch1", "d") * 1e6, field(b, "foff", "d") * 1e6
        start = start or field(b, "tstart", "d")
        since = (field(b, "tstart", "d") - start) * 86400
        x = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        rows, looks = len(x), tsamp * abs(foff)  # each sample is the mean of so many: noise scatters by 1 / sqrt(looks) of itself
        for f, d, w, k in zip(hz, drift, width, kind):
            at = int((f - fch1) / foff)
            noise = np.median(x[:, at - 3000:at + 3000])
            each = float(snr) / np.sqrt(rows) * noise / np.sqrt(looks)
            for row in range(rows):
                p, first = shape(k, w / abs(foff), rng)
                band = np.zeros(len(p) + 80)
                places = [(f + d * (since + (row + part / PARTS) * tsamp) - fch1) / foff + first for part in range(PARTS)]
                base = round(min(places))
                for c in places: band[round(c) - base:round(c) - base + len(p)] += each / PARTS * p
                if w and k in ("solid", "bell"):  # noise itself, and it beats against the noise that is there
                    band = band * rng.gamma(looks, 1 / looks, len(band)) + np.sqrt(2 * band * noise / looks) * rng.standard_normal(len(band))
                x[row, base:base + len(band)] += band.astype("f4")
        open(f"{out}/scan{scan}.fil", "wb").write(b)
    json.dump([float(snr), hz.tolist(), drift.tolist(), width.tolist(), kind.tolist()], open(f"{out}/signals.json", "w"))


def back(name, folder):
    """For each signal whether it came back, and how many tones not heard elsewhere are where nobody put one."""
    snr, hz, drift, width, kind = json.load(open(f"{folder}/signals.json"))
    found = []
    for d in json.load(open(f"{folder}/{name}.json"))["report"]["detections"]:
        off = next(c for c in d["checks"] if c["name"] == "off-source")
        if off["outcome"] == "Explained": continue
        mhz, rate = re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups()
        found.append((float(mhz) * 1e6, float(rate)))
    # A line may start and end anywhere in the band: 270 s a scan. A bell is wider than its width.
    mine = [[abs(f - x) < 40 + w and abs(d - r) < 0.1 + 2 * w / 270 for x, r in found] for f, d, w in zip(hz, drift, width)]
    lone = [f for i, f in enumerate(found) if not any(m[i] for m in mine)]
    return [(snr, w, k, abs(d) >= 0.16, any(m)) for w, k, d, m in zip(width, kind, drift, mine)], len(lone)


def count(name, folders):
    rows, lone = [], 0
    for folder in folders:
        r, n = back(name, folder)
        rows += r; lone += n
    say = lambda some: f"{sum(r[4] for r in some)}/{len(some)}"
    print(f"{name}: {say(rows)} came back; not heard elsewhere and not put in: {lone}")
    for fast in (False, True):
        for k in KINDS: print(f"  {'fast' if fast else 'slow'} {k:5}", "  ".join(f"{w} Hz {say([r for r in rows if r[1:4] == (w, k, fast)])}" for w in WIDTHS))


if __name__ == "__main__": put(*sys.argv[2:]) if sys.argv[1] == "put" else count(sys.argv[2], sys.argv[3:])
