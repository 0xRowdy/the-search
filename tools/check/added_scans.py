"""The S/N of faint tones in three scans added up, worked out without any of our code: by trying every straight or evenly bent line, one after the
other, and adding its samples one by one. For the tests of `add_up` (radio/together_tests.blood) and for docs/adr/0007.

    pip install numpy==2.4.0
    python3 -I tools/check/added_scans.py tests     the numbers in the tests, a minute
    python3 -I tools/check/added_scans.py bends     how many bent tones are lost if three bends are tried, and if seven are, a minute
    python3 -I tools/check/added_scans.py share     how many faint tones come back, a minute; for the test in radio/inject_tests.blood

`tests` makes the same SIMULATED scans as the tests, from the same numbers (SplitMix64 and Marsaglia's polar method, as in std.rand of Blood): noise of
1000 +- 30 in 8192 channels (or as many as it says) and 16 spectra, three times, with one tone or more. The noise of a channel is the median of the 1024 around it, and
1.4826 times their median distance from that. For each tone it prints the S/N of the loudest line near it, together and scan by
scan: any start, any drift in steps of 1/344 of a channel per spectrum, which are a quarter of the program's, as wide as one of the program's boxes.

`bends` puts one SIMULATED tone at a time into noise and asks whether a line passes as in `add_up`: S/N 8 in all three scans together, in each a quarter of
that in the loudest, and 5 without the loudest. Its drift is random, up to two channels per spectrum, and it bends some times as much as the turning Earth makes
it at most. Then it prints how much the motion of some planets bends a tone at most.

`share` records tones as a telescope does, a tone between two channels in both, and adds each scan up by the fast tree that searches use, which loses a little."""
import sys
import numpy as np

WIDE, ROWS, TSAMP, STARTS = 8192, 16, 18.253611, (0.0, 640.0, 1280.0)
LEVEL, SPREAD = 1000.0, 30.0
SPECTRUM = np.array([[s / TSAMP + t for t in range(ROWS)] for s in STARTS])  # when each spectrum begins, counted in spectra
# The turning Earth: spin^3 * radius / c (IERS Conventions 2010, tables 1.2 and 1.1), for 1420 MHz and channels of 2.7939677 Hz, per spectrum squared.
EARTH = 7.292115e-5**3 * 6378136.6 / 299792458 * 1.42e9 / 2.7939677 * TSAMP**2


def normals(seed, n):
    """The first n values of Rng.normal of std.rand.seeded(seed)."""
    k = np.arange(1, 4 * n + 1, dtype="u8")
    with np.errstate(over="ignore"):
        z = np.uint64(seed) + k * np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        z ^= z >> np.uint64(31)
    u, v = (2 * ((z >> np.uint64(11)).astype("f8") * 2.0**-53) - 1).reshape(-1, 2).T
    s = u * u + v * v
    ok = (s > 0) & (s < 1)
    return (u[ok] * np.sqrt(-2 * np.log(s[ok]) / s[ok]))[:n]


def place(tone, x): return tone["at"] + tone["drift"] * x + 0.5 * tone.get("bend", 0) * x * x


def path(tone, x): return np.floor(place(tone, x) + 0.5).astype(int)


def scans(tones, seed, wide=WIDE):
    """Tones are blocks of `wide` channels that rise from the one at `at`. Between two channels they are in both, as much as they are near to
    each. All of that together has S/N level[k] in the k-th scan."""
    out = []
    for k in range(3):
        p = LEVEL + SPREAD * normals(seed + k, ROWS * wide).reshape(ROWS, wide)
        for f in tones:
            for t, x in enumerate(place(f, SPECTRUM[k])):
                c, part, more = int(x), x - int(x), f["level"][k] * SPREAD / np.sqrt(ROWS * f["wide"])
                p[t, c:c + f["wide"]] += more * (1 - part)
                p[t, c + 1:c + 1 + f["wide"]] += more * part
        out.append(p)
    return out


def in_noise(p, lo, hi):
    """Channels lo..hi in units in which one sample has a spread of 1."""
    z = p.sum(0)
    out = np.empty((ROWS, hi - lo))
    for c in range(lo, hi):
        a = min(max(c - 512, 0), len(z) - 1024)
        near = z[a:a + 1024]
        m = np.median(near)
        out[:, c - lo] = (p[:, c] - m / ROWS) / (1.4826 * np.median(abs(near - m)) / np.sqrt(ROWS))
    return out


def without(z, lo, k, crossing):
    """Scan k with nothing in the samples of a line that crosses, nor in those beside it that would gain S/N 1/4 or more by the leakage of a tone as loud,
    1 / (pi * distance)^2 of its power."""
    z, more = z.copy(), int(np.ceil(2 * crossing["level"][k]**0.5 / np.pi)) + 1
    for t, x in enumerate(place(crossing, SPECTRUM[k])):
        a, b = int(x) - more - lo, int(x) + crossing["wide"] + more + 1 - lo
        if b > 0: z[t, max(a, 0):b] = np.nan
    return z


def loudest(z, lo, tone, bends):
    """S/N, first channel, drift, bend, width, and S/N in each scan. Samples that are not a number are left out."""
    widths = sorted({b << k for k in range(8) for b in range(1, 6)})
    widths = [w for w in widths if tone["wide"] / 2 <= w <= 2 * tone["wide"] + 1]
    far = 3 + tone["wide"] // 2
    sums = [np.concatenate([np.zeros((ROWS, 1)), np.cumsum(np.nan_to_num(s), 1)], 1) for s in z]
    counts = [np.concatenate([np.zeros((ROWS, 1)), np.cumsum(~np.isnan(s), 1)], 1) for s in z]
    best = (0,)
    for w in widths:
        at = np.arange(tone["at"] - far, tone["at"] + far + 1)
        for j in range(-34 - 344 * tone["wide"] // 40, 35 + 344 * tone["wide"] // 40):
            for b in bends:
                d = round(tone["drift"] * 344 + j) / 344
                power, many = [], []
                for k in range(3):
                    x = SPECTRUM[k]
                    c = np.floor(at[:, None] + d * x + 0.5 * b * x * x + 0.5).astype(int) - lo
                    power.append((sums[k][np.arange(ROWS), c + w] - sums[k][np.arange(ROWS), c]).sum(1))
                    many.append((counts[k][np.arange(ROWS), c + w] - counts[k][np.arange(ROWS), c]).sum(1))
                each = [p / np.sqrt(np.maximum(n, 1)) for p, n in zip(power, many)]
                total = sum(power) / np.sqrt(np.maximum(sum(many), 1))
                i = int(np.argmax(total))
                if total[i] > best[0]: best = (total[i], at[i], d, b, w, [e[i] for e in each])
    return best


SCENES = {
    "three faint tones": (100, [dict(at=1000, drift=0.35, wide=1, level=(6, 6, 6)), dict(at=3000, drift=-2.6, wide=3, level=(6, 6, 6)), dict(at=5000, drift=0.5, wide=40, level=(6, 6, 6))]),
    "bent as by the Earth": (200, [dict(at=3000, drift=-0.4, bend=EARTH, wide=1, level=(10, 10, 10))]),
    "three times as much": (200, [dict(at=3000, drift=-0.4, bend=3 * EARTH, wide=1, level=(10, 10, 10))]),
    "crossed by a loud line": (100, [dict(at=1000, drift=0.35, wide=1, level=(7, 7, 7))]),
    "both ways across the edge of a strip": (1300, [dict(at=4080, drift=1.4, wide=1, level=(20, 20, 20)), dict(at=4068, drift=-2.6, wide=3, level=(20, 20, 20))]),
    "broad and slow": (1400, [dict(at=2000, drift=0.2, wide=100, level=(20, 20, 20)), dict(at=5000, drift=-0.4, wide=60, level=(12, 12, 12))]),
    "broad, and moves by most of its width": (1470, [dict(at=2000, drift=0.62, wide=62, level=(20, 20, 20))]),
    "very broad, in 32768 channels": (1500, [dict(at=3000, drift=2, wide=250, level=(20, 20, 20))]),
    "two in one scene": (910, [dict(at=3000, drift=0.35, wide=1, level=(7, 7, 7)), dict(at=6000, drift=0.35, wide=1, level=(7, 7, 7))]),
}

# A louder line in the third scan crosses each of these tones there, in the ninth spectrum. With it the third scan has S/N enough.
LOUD = dict(drift=3.0, wide=2, level=(0, 0, 200))
CROSSED = (1270, [(dict(at=1000, drift=0.35, wide=1, level=(30, 30, 4)), dict(LOUD, at=793)), (dict(at=3000, drift=0.35, wide=1, level=(12, 12, 0)), dict(LOUD, at=2793))])


def tests():
    for name, (seed, tones) in SCENES.items():
        data = scans(tones, seed, 1 << 15 if "32768" in name else WIDE)
        for f in tones:
            ends = [path(f, SPECTRUM[k][t]) for k in range(3) for t in (0, -1)]
            lo, hi = min(ends) - 150 - 3 * f["wide"], max(ends) + 150 + 5 * f["wide"]
            z = [in_noise(p, lo, hi) for p in data]
            print(f"{name}: at {f['at']}, drift {f['drift']}, {f['wide']} wide")
            for what, bends in (("straight", [0]), ("bent by the Earth's bend at most", [0, -EARTH, EARTH]), ("bent as it is", [f.get("bend", 0)])):
                t, at, d, b, w, each = loudest(z, lo, f, bends)
                print(f"   loudest line, {what}: S/N {t:.2f} ({' '.join(f'{x:.2f}' for x in each)}), from {at} by {d:.3f} a spectrum, {w} wide")
    seed, pairs = CROSSED
    data = scans([f for pair in pairs for f in pair], seed)
    for f, loud in pairs:
        lo, hi = f["at"] - 150, f["at"] + 250
        z = [in_noise(p, lo, hi) for p in data]
        for what in ("with", "without"):
            if what == "without": z[2] = without(z[2], lo, 2, loud)
            t, *_, each = loudest(z, lo, f, [0])
            print(f"crossed in the third scan, at {f['at']}, {what} the samples of the louder line: S/N {t:.2f} ({' '.join(f'{x:.2f}' for x in each)})")


def passes(rng, times, snr, bends):
    """Whether one tone with this S/N in all three scans together, in random noise, passes with so many bends tried."""
    drift, bend = rng.uniform(-2, 2), times * EARTH * rng.choice([-1, 1])
    far, last = 260, SPECTRUM[2][-1]
    where = 300 + rng.random() + drift * SPECTRUM + 0.5 * bend * SPECTRUM**2
    low = int(where.min()) - 2 * far
    z = rng.normal(size=(3, ROWS, int(where.max()) + 2 * far - low))
    # In each spectrum the tone covers as many channels as it drifts through, in ten small steps, and lies between two channels in each.
    for k in range(3):
        for t in range(ROWS):
            for x in where[k][t] + drift * (np.arange(10) + 0.5) / 10 - low:
                c, part = int(x), x - int(x)
                z[k, t, c] += snr / 48**0.5 * (1 - part) / 10
                z[k, t, c + 1] += snr / 48**0.5 * part / 10
    sums = np.concatenate([np.zeros((3, ROWS, 1)), np.cumsum(z, 2)], 2)
    step = 16 * 0.67 / last**2
    start, widest = int(where[0][0]) - low, int(abs(drift)) + 2
    ok = {n: False for n in bends}
    for b in range(-(max(bends) // 2), max(bends) // 2 + 1):
        for j in range(-round(1.2 * max(abs(bend), step * abs(b)) * last / 2 * 86) - 4, round(1.2 * max(abs(bend), step * abs(b)) * last / 2 * 86) + 5):
            d = drift + j / 86
            for w in (widest - 1, widest):
                at = np.arange(start - 8 - w, start + 9)
                each = []
                for k in range(3):
                    c = np.floor(at[:, None] + d * SPECTRUM[k] + 0.5 * b * step * SPECTRUM[k]**2 + 0.5).astype(int)
                    each.append((sums[k][np.arange(ROWS), c + w] - sums[k][np.arange(ROWS), c]).sum(1) / np.sqrt(ROWS * w))
                each = np.array(each)
                most, least, total = each.max(0), each.min(0), each.sum(0)
                if ((total >= 8 * 3**0.5) & (least >= most / 4) & (total - most >= 5 * 2**0.5)).any():
                    for n in bends: ok[n] |= abs(b) <= n // 2
    return ok


# Period in days and distance in au: Agol et al. 2021 (arXiv:2010.01074), tables 5 and 6, and Faria et al. 2022 (arXiv:2202.05188), table 3 for Proxima b.
PLANETS = {"TRAPPIST-1 d": (4.049219, 0.02227), "TRAPPIST-1 e": (6.101013, 0.02925), "TRAPPIST-1 f": (9.207540, 0.03849), "TRAPPIST-1 g": (12.352446, 0.04683), "Proxima b": (11.1868, 0.04856)}


def bends(n=100):
    rng = np.random.default_rng(161)
    print("share found of", n, "SIMULATED tones, with 3 bends and with 7")
    for snr in (12, 16):
        for times in (0, 1, 2, 3, 5):
            got = [passes(rng, times, snr, (3, 7)) for _ in range(n)]
            print(f"   S/N {snr} in all, {times} times the Earth's bend: {sum(g[3] for g in got) / n:.2f} {sum(g[7] for g in got) / n:.2f}", flush=True)
    for name, (days, au) in PLANETS.items():
        print(f"   {name}: a bend of up to {(2 * np.pi / days / 86400)**3 * au * 1.495978707e11 / (7.292115e-5**3 * 6378136.6):.1f} times the Earth's")


def tree(rows):
    """Sums over 1, 2, 4 ... spectra (Taylor 1974): of a drift of D over 2h spectra D // 2 is in each half, and the second starts (D + 1) // 2 further."""
    a = [r[None, :] for r in rows]
    while len(a) > 1:
        a = [np.array([x[D // 2] + np.roll(y[D // 2], -((D + 1) // 2)) for D in range(2 * len(x))]) for x, y in zip(a[::2], a[1::2])]
    return a[0]


def recorded(rng, level, drift, mean=1000 / 30):
    """A tone as a telescope records it, whose power is S/N `level` in each scan if it all falls in one channel: noise of `mean` spreads in each spectrum, and in each channel
    the share sin(pi x)^2 / (pi x)^2 of the tone, which also adds to the scatter."""
    n, start = int(drift * SPECTRUM[2][-1]) + 120, 40 + rng.random()
    out = np.empty((3, ROWS, n))
    for k in range(3):
        for t in range(ROWS):
            where = start + drift * (SPECTRUM[k][t] + (np.arange(20) + 0.5) / 20)
            p = level / ROWS**0.5 * (np.sinc(np.arange(n)[None, :] - where[:, None])**2).mean(0)
            out[k, t] = p + rng.normal(size=n) * np.sqrt(1 + 2 * p / mean)
    return out


def found_in(z, drift):
    """Whether the tone passes, with today's tree in each scan, three bends, one or two channels wide, and in pairs of channels again."""
    last, step = SPECTRUM[2][-1], 16 * 0.67 / SPECTRUM[2][-1]**2
    for by in (1, 2):
        if by == 2: z, drift = (z[:, :, : z.shape[2] // 2 * 2].reshape(3, ROWS, -1, 2)).sum(3) / 2**0.5, drift / 2
        one = [tree(s) for s in z]
        for sums in (one, [(s + np.roll(s, -1, 1)) / 2**0.5 for s in one]):
            for j in range(86):
                if abs(j / 86 - drift) > 6 / 86: continue
                for e in (-1, 0, 1) if by == 1 else (0,):
                    each = []
                    for k in range(3):
                        x = SPECTRUM[k][0]
                        row = int(np.clip(np.floor((j / 86 + e * step * (x + 7.5)) * 15 + 0.5), 0, 15))
                        each.append(np.roll(sums[k][row], -int(np.floor(j / 86 * x + 0.5 * e * step * x * x + 0.5))) / ROWS**0.5)
                    each = np.array(each)[:, 40 // by - 4 : 40 // by + 5]
                    most, least, total = each.max(0), each.min(0), each.sum(0)
                    if ((total >= 8 * 3**0.5) & (least >= most / 4) & (total - most >= 5 * 2**0.5)).any(): return True
    return False


def share(n=1500):
    rng = np.random.default_rng(162)
    for level in (5, 6.5, 8):
        for lo, hi in ((0.5 / 15, 0.25), (0.25, 0.95)):
            drifts = rng.uniform(lo, hi, n)
            print(f"S/N {level} in each scan, {lo:.2f} to {hi:.2f} channels a spectrum: {np.mean([found_in(recorded(rng, level, d), d) for d in drifts]):.3f} of {n} found", flush=True)


if __name__ == "__main__":
    {"tests": tests, "bends": bends, "share": share}[sys.argv[1]](*map(int, sys.argv[2:]))
