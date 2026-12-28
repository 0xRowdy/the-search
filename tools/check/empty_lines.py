"""What S/N does a line with nothing on it get in the check `satellites overhead`? The tables under "What a line with nothing on it gets"
in docs/research/07-satellites-overhead.md. Shares no code with the program.

    pip install numpy
    python3 -I empty_lines.py                        SIMULATED noise and bursts
    python3 -I empty_lines.py CUTS                   random places in cuts of the real scans (gj447_cut.py; 171 174 is a band without bursts)
    python3 -I empty_lines.py CUTS MHZ,HZ/S ...      lines parallel to these tones, 60 Hz to 1 kHz beside them
    python3 -I empty_lines.py full                   SIMULATED bands that bursts fill: how far off is the level?
    python3 -I empty_lines.py tests                  the S/N that radio/overhead_tests.blood expects

Five ways to take the levels: `was`, the lowest tenth of the bins and the middle of the channels beside the line; `offset`, the same, each
less what it is off by if there is only noise; `mode`, where most bins lie; `alone`, the mean of the noise in the quietest tenth, in each spectrum by
itself; `now`, what the check does: the same, but at most 2% above the quietest spectrum of the scan. All S/N are those of a scan of 16
spectra. The first is held against 8, that of a narrow line against 3. The scatter is that of `now` in one spectrum, and should be 1."""
import struct, sys
from multiprocessing import Pool
import numpy as np

WIDTH, TSAMP, ROWS = 2.835503418452676, 17.986224128, 16
CHANNEL, FLAT, END = 1e6 / 24, 7500, 17500  # Iridium's, as in radio/overhead.blood
WAYS, STEEP = ("was", "offset", "mode", "alone", "now"), (1, 7, 27)
BIN = round(181 / WIDTH)
x = np.arange(-int(CHANNEL / 2 / BIN / WIDTH), int(CHANNEL / 2 / BIN / WIDTH) + 1) * BIN * WIDTH
burst = lambda hz: 0.5 * (1 + np.cos(np.pi * np.clip((abs(hz) - FLAT) / (END - FLAT), 0, 1)))
SHAPE = (burst(x) - burst(x).mean()) / ((burst(x) - burst(x).mean()) ** 2).sum()
HALF = len(SHAPE) // 2 + int(END / WIDTH) // BIN
SIZE = (2 * HALF + 1) * BIN


def spread(v): return 1.4826 * np.median(abs(v - np.median(v)))
def tenth(v): return np.sort(v)[len(v) // 10]
def sides(p, a, z, near, far): return np.r_[p[a - far:a - near + 1], p[z + near:z + far + 1]]


def mode(v):
    v = np.sort(v)
    while len(v) > 3:
        h = (len(v) + 1) // 2
        i = np.argmin(v[h - 1:] - v[:len(v) - h + 1])
        v = v[i:i + h]
    return v.mean()


def alone(p):
    """The mean and the scatter of the noise in one spectrum, by itself."""
    bins = p.reshape(-1, BIN)
    even, odd = bins[:, 0::2], bins[:, 1::2]
    kept = np.r_[odd[even.mean(1) <= tenth(even.mean(1))].ravel(), even[odd.mean(1) <= tenth(odd.mean(1))].ravel()]
    return np.median(kept) + spread(kept) ** 2 / 3 / np.median(kept), spread(kept)


def capped(own):
    """The levels of the spectra of one scan, and whether enough of them agree."""
    alike = own <= 1.02 * own.min()
    return np.where(alike, own, own.min()), alike.sum() >= max(len(own) // 4, 4)


def look(spectra, n):
    """For the n channels in the middle of each spectrum of a scan: S/N above the quiet band and above what is beside, each way; in a burst or not."""
    spectra = [p.astype(float) for p in spectra]
    noise = [alone(p) for p in spectra]
    out = []
    for p, (own, s), level in zip(spectra, noise, capped(np.array([q for q, _ in noise]))[0]):
        a = SIZE // 2 - n // 2
        z = a + n - 1
        bins = p.reshape(-1, BIN)
        means, line, side = bins.mean(1), p[a:z + 1].mean(), sides(p, a, z, 21, 21 + int(940 / WIDTH))
        low, rough = tenth(means), spread(bins[means <= tenth(means)].ravel())
        up = 1 + (rough / low) ** 2 / 3
        ways = [(low, np.median(side), rough), (low + 1.2816 * rough / BIN ** 0.5, np.median(side) * up, rough),
                (mode(means), np.median(side) * up, rough), (own, side.mean(), s), (level, side.mean(), s / own * level)]
        fit = np.correlate(np.log(means), SHAPE, "valid")
        out.append(([[(line - q) / s * n ** 0.5, (line / f - 1) * q / s * n ** 0.5] for q, f, s in ways], fit.max() >= 0.1 and 0 < fit.argmax() < len(fit) - 1))
    return out


def stretch(rng, seconds):
    """The power in each channel of one stretch of random data, 1 on average."""
    t = np.zeros(SIZE, complex)
    m = round(SIZE * WIDTH * seconds)
    t[:m] = rng.normal(size=m) + 1j * rng.normal(size=m)
    return abs(np.fft.fft(t)) ** 2 / 2 / m


def simulated(a):
    n, full, seed = a
    rng, hz, out = np.random.default_rng([seed, n, int(full * 10)]), (np.arange(SIZE) - SIZE / 2) * WIDTH, []
    for _ in range(3):
        spectra, held = [], np.zeros((ROWS, SIZE), bool)
        for r in range(ROWS):
            samples = 2 * TSAMP * WIDTH
            p = rng.gamma(samples, 1 / samples, SIZE)
            first = 0 if full > 1 else rng.uniform(18600, CHANNEL - 18600)  # the line in the middle of a burst, or 1.1 kHz or more from any
            for c in [0] if full > 1 else first + CHANNEL * np.arange(-2, 2):
                if rng.random() >= full: continue
                many = rng.choice([1, 3, 9])
                power = np.exp(rng.uniform(np.log(0.1), np.log(10))) if full <= 1 else 0.5
                p += power * burst(hz - c) * sum(stretch(rng, rng.choice([0.00828, 0.02032])) for _ in range(many)) / many
                held[r] |= abs(hz - c) < END
            spectra.append(p)
        lines = np.array([[got for got, _ in look([np.roll(p, 40 * k) for p in spectra], n)] for k in range(-4, 5)])  # they share no channel
        out += [[held[r].mean(), *lines[:, r].mean(0).ravel(), *(lines[:, r, -1] ** 2).mean(0)] for r in range(ROWS)]
    return np.array(out)


def filled(a):
    """SIMULATED scans in which `many` bursts lie anywhere in each spectrum, on average: every level over the one put in, each way, and what can be told."""
    many, seed = a
    rng, hz, out = np.random.default_rng([seed, int(many)]), (np.arange(SIZE) - SIZE / 2) * WIDTH, []
    for _ in range(5):
        gain, own = 1 + np.cumsum(rng.normal(0, 0.003, ROWS)), []  # it drifts by about as much as the receiver does
        for r in range(ROWS):
            p = rng.gamma(102, 1 / 102, SIZE)
            for _ in range(rng.poisson(many * rng.gamma(2, 0.5))):
                x = burst(hz - rng.uniform(-60e3, 60e3))
                on = np.flatnonzero(x)
                p[on] += np.exp(rng.uniform(np.log(0.02), np.log(3))) * x[on] * rng.gamma(4, 1 / 4, len(on))
            own.append(alone(p)[0] * gain[r])
        level, told = capped(np.array(own))
        out.append([*(np.array(own) / gain), *(level / gain), told])
    return np.array(out)


def expected(name, n, level, scatter, line=0.0):
    """The S/N of n channels over noise of level 1, in spectra whose noise is `level` times as high, with a line of S/N `line` over ten channels. Drawn, 4000
    times."""
    rng, level = np.random.default_rng(76), np.array(level)
    p = level[:, None] * rng.normal(1, scatter, (4000, len(level), n))
    p[:, :, :10] += line * scatter / np.sqrt(10 * len(level))
    s = ((p.mean(2) - 1) / scatter * np.sqrt(n)).sum(1) / np.sqrt(len(level))
    print(f"{name}: S/N {s.mean():.1f} ± {s.std():.1f}")


def scan(path):
    b = np.memmap(path, np.uint8, "r")
    head = bytes(b[:1000])
    fch1, foff, tstart = (struct.unpack_from("<d", head, head.index(k) + len(k))[0] for k in (b"fch1", b"foff", b"tstart"))
    return np.memmap(path, "<f4", "r", head.index(b"HEADER_END") + 10).reshape(ROWS, -1), fch1, foff, tstart


def window(p, r, middle): return np.array(p[r, middle - SIZE // 2:middle - SIZE // 2 + SIZE])


def anywhere(a):
    n, seed = a
    rng, out = np.random.default_rng([seed, n]), []
    for _ in range(12):
        p, fch1, foff, _ = S[rng.integers(3)]
        c = rng.integers(SIZE, p.shape[1] - SIZE)
        # Green Bank's coarse channels are 187.5 / 64 MHz wide, and the first of the whole file begins at 1926.26953125 MHz.
        edge = abs((1926.26953125 - fch1 - c * foff) / (187.5 / 64) % 1 - 0.5) > 0.4
        out += [[lit, edge, *np.ravel(got), *np.square(got[-1])] for got, lit in look([window(p, r, c) for r in range(ROWS)], n)]
    return np.array(out)


def beside(seed):
    rng, out = np.random.default_rng(seed), []
    for _ in range(25):
        mhz, drift = TONES[rng.integers(len(TONES))]
        p, fch1, foff, tstart = S[rng.integers(3)]
        steps = drift * (ROWS - 1) * TSAMP / foff / 1e6
        first = (mhz + drift * (tstart - S[0][3]) * 0.0864 - fch1) / foff + rng.choice((-1, 1)) * rng.uniform(60, 1000) / WIDTH
        n = int(abs(steps)) // (ROWS - 1) + 1
        spectra = [window(p, r, round(first + steps * r / (ROWS - 1) + np.sign(steps) * (n - 1) / 2)) for r in range(ROWS)]
        out += [[lit, 0, *np.ravel(got), *np.square(got[-1])] for got, lit in look(spectra, n)]
    return np.array(out)


def told(name, v):
    m, e, scatter = 4 * v.mean(0), 4 * v.std(0) / len(v) ** 0.5, (v[:, 10:].mean(0) - v[:, 8:10].mean(0) ** 2) ** 0.5
    print(f"{name:52s}" + " | ".join("  ".join(f"{w} {m[2 * i + j]:6.2f}" for i, w in enumerate(WAYS)) + f" ± {e[8 + j]:.2f}, scatter {scatter[j]:4.2f}" for j in (0, 1)), flush=True)


MODE = sys.argv[1] if sys.argv[1:] in (["full"], ["tests"]) else ""
S = [scan(f"{sys.argv[1]}/scan{i}.fil") for i in (0, 2, 4)] if len(sys.argv) > 1 and not MODE else []
TONES = [tuple(map(float, t.split(","))) for t in sys.argv[2:]]
if __name__ == "__main__":
    if MODE == "tests":
        scatter = lambda polarisations: 1 / np.sqrt(polarisations * 10 * 2.835503418)
        rows = range(16)
        expected("no gap in 4 of the 13 spectra that are left, 1.6 times the noise", 11, [1.6 if r in (4, 5, 10, 11) else 1 for r in rows if r not in (2, 8, 14)], scatter(2))
        expected("12 or 13 of 16 lifted by 3%, on four channels", 4, [1.03] * 13 + [1] * 3, scatter(2))
        expected("a line of S/N 20, each spectrum against its own level", 11, [1] * 16, scatter(200), 20)
        expected("the same, every other spectrum lifted by 2.5%", 11, [1.025, 1] * 8, scatter(200), 20)
        sys.exit()
    if MODE == "full":
        with Pool(4) as pool:
            for many in (0, 3, 6, 10, 15, 25, 40):
                v = np.concatenate(pool.map(filled, [(many, s) for s in range(12)]))
                told = v[:, -1] == 1
                q = lambda x, at=(50, 95, 100): " / ".join(f"{100 * (np.percentile(x, k) - 1):.1f}" for k in at) if len(x) else "-"
                print(f"{many:3d} bursts in a spectrum. Too high by %, median / 95% / most: each spectrum by itself {q(v[:, :ROWS])}; now, mean of a scan {q(v[told, ROWS:-1].mean(1))};"
                      f" can be told in {told.mean():.0%} of {len(v)} scans", flush=True)
        sys.exit()
    print(f"{'':52s}above the quiet band{'':52s}   above what is beside it")
    with Pool(4) as pool:
        if TONES:
            v = np.concatenate(pool.map(beside, range(24)))
            for lit, name in ((0, "no burst found"), (1, "a burst found")): told(f"beside the tones, {name}, {int((v[:, 0] == lit).sum())}", v[v[:, 0] == lit][:, 2:])
        elif S:
            for n in STEEP:
                v = np.concatenate(pool.map(anywhere, [(n, s) for s in range(60)]))
                for edge, name in ((0, "inner four fifths"), (1, "outer fifth")): told(f"{n:2d} channels, {name} of a coarse channel", v[v[:, 1] == edge][:, 2:])
        else:
            for full in (0, 0.5, 1, 2):
                for n in STEEP:
                    v = np.concatenate(pool.map(simulated, [(n, full, s) for s in range(12)]))
                    told(f"{n:2d} channels, " + (f"{v[:, 0].mean():.0%} of the band in bursts" if full <= 1 else "in the middle of a faint burst"), v[:, 1:])
