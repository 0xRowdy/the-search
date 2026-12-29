"""Is a tone the echo of something louder, one coarse channel away? Looks into the scans themselves, for issue 201. Shares no code with the program.

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I echoes.py loud|listed|open|wrong STAR FOLDER [REPORT]

STAR is gj447, gj406 or gj411, FOLDER holds the six scans of its search, REPORT is its radio-STAR.json of the release results-4 (for loud and listed).

Green Bank's recorder cuts its band into coarse channels of 187.5 / 64 MHz and samples each just often enough, "critically" (MacMahon et al. 2018,
arXiv:1707.06024, section 2.2). Its filter is not sharp at the border, so what lies just beyond one edge of a channel is folded in at the other edge: moved
by exactly one coarse channel, not mirrored. Just above a border it comes back one channel lower, just below a border one channel higher.

  loud    the echo of each listed tone within 0.6 MHz of a border against the tone itself, against what the filter lets through, and at the mirrored places
  listed  how much of each listed tone an echo makes up, in the first scan
  open    the same for each open tone, in each scan of the star, with the same at places 20 to 350 kHz beside the source for what chance gives
  wrong   how often a rule that calls tones echoes would do so to tones that are none: SIMULATED ones, of which only the strength is made up"""
import glob, json, os, re, sys
import h5py, hdf5plugin, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slices import TONES, spread

MHZ = 187.5 / 64                       # of a coarse channel
SIDE = 512                             # channels to each side that a line is measured against
NEAR = 0.4                             # MHz from a border, beyond which the filter lets nothing through that we can see


def leak(mhz):
    """How much of its power a tone so far inside its own channel has in the next one. A filter of 12 taps with a Hamming window: chosen because it
    fits what `loud` measures. 8 or 16 taps do not, though the paper (section 5) says "8x overlapped". The example header in Lebofsky et al. 2019
    (arXiv:1906.07391) has PFB_OVER = 12, a hint and no proof. Near the loudest transmitters an echo is 0.27 to 4.5 times this strong (review of #204)."""
    t = (np.arange(12 * 64) + 0.5) / 64 - 6
    h = np.sinc(t) * (0.54 + 0.46 * np.cos(2 * np.pi * t / 12))
    gain = lambda x: abs((h * np.exp(-2j * np.pi * x * t)).sum()) ** 2
    return gain(0.5 + mhz / MHZ) / gain(0.5 - mhz / MHZ)


class Scan:
    def __init__(self, path):
        self.d = h5py.File(path, "r", rdcc_nbytes=300 << 20, rdcc_nslots=10007)["data"]    # keeps the pieces last read
        self.top, self.width, self.step = self.d.attrs["fch1"], self.d.attrs["foff"], self.d.attrs["tsamp"]
        self.coarse = round(MHZ / -self.width)                    # channels in a coarse channel: 1033216 in L band, 1048576 in S band
        if abs(self.coarse * -self.width - MHZ) > -self.width / 1000 or self.d.shape[2] % self.coarse:
            sys.exit(f"{path} does not hold whole coarse channels of {MHZ} MHz, so where their borders are is not known")

    def channel(self, mhz): return round((mhz - self.top) / self.width)

    def source(self, d):
        """The channels to where an echo at `d` MHz above a border comes from. Frequencies fall with the channels."""
        return -self.coarse if d > 0 else self.coarse

    def border(self, mhz):
        """How far above the nearest border, in MHz; below it is negative. The channels begin at the top of the file."""
        x = (self.top - mhz) / MHZ
        return (round(x) - x) * MHZ

    def line(self, first, steps, half=0, beside=(0,)):
        """The power of a line in each spectrum, beyond what lies to both sides of it, and its scatter; for each of the places `beside` it. `half` widens it."""
        n = self.d.shape[0]
        wide = abs(steps) // (n - 1) + 1 + 2 * half
        room = SIDE + 2 * wide + max(map(abs, beside)) + 2
        a, z = min(first, first + steps) - room, max(first, first + steps) + room
        if a < 0 or z > self.d.shape[2]: return None
        x = self.d[:, 0, a:z].astype(float)
        out = []
        for b in beside:
            power, noise = [], []
            for r in range(n):
                at = round(first + b - a + steps * r / (n - 1) - (wide - 1) / 2)
                s = np.cumsum(np.r_[0, x[r, at - SIDE - wide:at + 2 * wide + SIDE]])
                mean = (s[wide:] - s[:-wide]) / wide             # mean[k]: channels at - SIDE - wide + k and the wide - 1 after it
                rest = np.r_[mean[:SIDE], mean[SIDE + 2 * wide:]]
                power.append(mean[SIDE + wide] - np.median(rest))
                noise.append(spread(rest))
            out.append((np.array(power), np.array(noise)))
        return out


def listed(report):
    """Frequency at the start and drift of each tone that a report lists, and whether nothing explains it."""
    for d in json.load(open(report))["report"]["detections"]:
        m = re.search(r"tone at ([\d.]+) MHz drifting by (-?[\d.]+) Hz/s, S/N ([\d.]+)", d["summary"])
        if m: yield float(m[1]), float(m[2]), float(m[3]), all(c["outcome"] != "Explained" for c in d["checks"])


def total(line): return line[0].sum(), np.sqrt((line[1] ** 2).sum())


def loud(scans, report):
    s, rows = scans[0], []
    for mhz, drift, snr, _ in listed(report):
        d = s.border(mhz)
        if not 0.005 < abs(d) < 0.6: continue
        c, steps = s.channel(mhz), round(drift * s.step * 15 / s.width / 1e6)
        own, bad = total(s.line(c, steps, 12)[0])
        if own < 50 * bad: continue
        border = c - round(d / s.width)
        middle = border + s.source(d) // 2
        at = {"echo": c - s.source(d), "mirrored at the border": 2 * border - c, "mirrored in the middle": 2 * middle - c}
        got = {k: s.line(v, steps if k == "echo" else -steps, 12) for k, v in at.items()}
        back = s.line(c + s.source(d), steps, 12)                     # where it would come from if it were an echo itself
        if back is None or any(v is None for v in got.values()): continue
        if leak(abs(d)) * total(back[0])[0] > own / 2: continue     # it is one, and an echo has none of its own
        got = {k: total(v[0]) for k, v in got.items()}
        rows.append((d, mhz, snr, leak(abs(d)), {k: (p / own, e / own) for k, (p, e) in got.items()}))
    for d, mhz, snr, q, got in sorted(rows, key=lambda r: abs(r[0])):
        print(f"{mhz:.6f} MHz, {1000 * d:+6.1f} kHz, S/N {snr:8.0f} | the filter {q:.5f} | " + " | ".join(f"{k} {p:.5f} +- {e:.5f}" for k, (p, e) in got.items()))
    seen = [got["echo"][0] / q for *_, q, got in rows if q > 10 * got["echo"][1]]
    print(f"echo over what the filter lets through, for the {len(seen)} tones where that is 10 times its error or more: median {np.median(seen):.2f}, {min(seen):.2f} to {max(seen):.2f}")
    for k in list(got)[1:]:
        m = [got[k][0] / q for *_, q, got in rows if q > 10 * got[k][1]]
        print(f"{k}, over the same: for {len(m)} tones, median {np.median(m):.2f}, {min(m):.2f} to {max(m):.2f}")


def listed_echoes(scans, report):
    s, near, n = scans[0], 0, 0
    for mhz, drift, snr, is_open in listed(report):
        n += 1
        d = s.border(mhz)
        if abs(d) > NEAR: continue
        near += 1
        c, steps = s.channel(mhz), round(drift * s.step * 15 / s.width / 1e6)
        there = s.line(c + s.source(d), steps, 12)
        if there is None: continue
        (own, bad), (src, _) = total(s.line(c, steps, 12)[0]), total(there[0])
        part = leak(abs(d)) * src / own
        if own > 5 * bad and part > 0.1: print(f"{mhz:.6f} MHz, S/N {snr:.0f}, {1000 * d:+.0f} kHz from a border: {src / own:.1f} times as strong at {mhz + (MHZ if d > 0 else -MHZ):.6f} MHz, makes {100 * part:.0f}% of it{' OPEN' if is_open else ''}")
    print(f"{n} tones listed, {near} within {NEAR} MHz of a border")


def alike(scan, r, a, b, half=1000):
    """How alike the fine structure is at two places of one spectrum: the correlation of the logarithms, less their mean over 41 channels."""
    def fine(c):
        x = np.log(scan.d[r, 0, c - half - 20:c + half + 21].astype(float))
        return x[20:-20] - np.convolve(x, np.ones(41) / 41, "valid")
    first = fine(a)
    return [np.corrcoef(first, fine(c))[0, 1] for c in b]


# The open tone that is not among Iridium's: MHz at the start of each scan along the drift of the report, and the channels it moves by in one.
STEADY = {"gj447": [[(1694.587128, 11), (1694.587049, 11), (1694.586970, 11)]]}


def open_tones(scans, star):
    rng = np.random.default_rng(201)
    for lines in TONES[star] + STEADY.get(star, []):
        d = scans[0].border(lines[0][0])
        print(f"{lines[0][0]:.6f} MHz, {1000 * d:+.0f} kHz from a border, the filter {leak(abs(d)):.2g}")
        if abs(d) > 0.6: print("  too far for an echo"); continue
        for k, (mhz, steps) in enumerate(lines):
            s = scans[2 * k]
            d = s.border(mhz)                                     # the tone drifts, the border does not
            c, there = s.channel(mhz), s.source(d)
            beside = np.r_[0, rng.integers(7000, 123000, 100), -rng.integers(7000, 123000, 100)]
            own, noise = s.line(c, steps)[0]
            src = np.array([p for p, _ in s.line(c + there, steps, 0, beside)])
            q, r = leak(abs(d)), int(np.argmax(own))
            part = q * src.sum(1) / own.sum()
            left = (own.sum() - q * src[0].sum()) / np.sqrt((noise ** 2).sum())
            at = c + round(steps * r / 15)
            same, *others = alike(s, r, at, at + there + beside)
            print(f"  scan {2 * k + 1}: S/N {own.sum() / np.sqrt((noise ** 2).sum()):6.1f}, an echo makes {100 * part[0]:6.1f}%, leaves S/N {left:6.1f}; half or more at {(part[1:] > 0.5).sum()} of 200 places beside"
                  f" | spectrum {r + 1} is alike {same:+.2f}, beside at most {max(others):.2f}")


def wrong(scans):
    """The rule: a tone is an echo if in one scan of the star 1.2 times what the filter lets through of its source takes its S/N below 8."""
    rng, s = np.random.default_rng(202), scans[0]
    borders = [m for m in s.top - MHZ * np.arange(2, 306) if 1101 < m < 1899 and not 1199 < m < 1341]
    for name, some, each in (("40 borders between 1100 and 1900 MHz", rng.choice(borders, 40, replace=False), 25), ("the 4 borders from 1615 to 1625 MHz", [m for m in borders if 1615 < m < 1625], 250)):
        said = {snr: [0, 0] for snr in (10, 20, 50, 100, 1000)}
        for m in some:
            for d, steps in zip(rng.uniform(-NEAR, NEAR, each), rng.integers(-391, 392, each)):
                c, q, got = s.channel(m + d), leak(abs(d)), []
                for scan in scans[::2]:
                    (own, noise), (src, _) = scan.line(c, steps)[0], scan.line(c + scan.source(d), steps)[0]
                    e = np.sqrt((noise ** 2).sum())
                    got.append((own.sum() / e, 1.2 * q * src.sum() / e))
                for snr in said:
                    if min(snr + o for o, _ in got) < 8: continue        # what is there already hides it
                    said[snr][0] += 1
                    said[snr][1] += min(snr + o - x for o, x in got) < 8
        print(f"{name}, SIMULATED tones within {NEAR} MHz: " + ", ".join(f"S/N {snr}: {b} of {a} called echoes" for snr, (a, b) in said.items()), flush=True)


if __name__ == "__main__":
    what, star, folder, *report = sys.argv[1:]
    paths = sorted(glob.glob(folder + "/*.h5"))
    assert len(paths) == 6, paths
    scans = [Scan(p) for p in paths]
    if what == "loud": loud(scans, *report)
    if what == "listed": listed_echoes(scans, *report)
    if what == "open": open_tones(scans, star)
    if what == "wrong": wrong(scans)
