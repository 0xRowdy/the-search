"""Makes the SIMULATED scans that the speed challenge is timed on.   make_scans.py <seed: 64 hex digits> <new folder>

A cadence of six, of the target and of other places in turn, 143 to 151 MB each. Everything in them follows from the seed.
They stand for a crowded real one, blc73_guppi_58832_16209_MESSIER031_0057 (NUMBERS.md says how alike they are): most lines are
combs of nearly still ones, 4 to 36 channels apart, inside stretches where a transmitter lifts the noise level.
The files do not say themselves that they are made up. SIMULATED.txt beside them does, and so does every report on them.

Channels are 16 times wider and everything takes 16 times less time than there, so a sample is a mean of 51 powers as in the
real scan, and a coarse channel has 65,536 channels and not 1,048,576. The search counts in channels and spectra, so to it a
drift, a density and an S/N are what they were.
"""
import hashlib, os, struct, sys
from concurrent.futures import ThreadPoolExecutor
from statistics import NormalDist

import numpy as np

COARSE, BLOCK = 1 << 16, 1024            # channels in a coarse channel, and in a block for which the search measures the noise
SIZES = 34, 35, 36                       # coarse channels in a scan
ROWS, SCANS = 16, 6                      # spectra in a scan, and scans: of the target at even places
MHZ = 187.5 / 64 / COARSE                # width of a channel: 187.5 / 64 MHz are 64k of them (Lebofsky et al. 2019, arXiv:1906.07391)
LOWEST = 1334.5, 1337.0                  # MHz, where the band ends. It holds a protected band, and 2 windows that the receiver does not hear
SECONDS = 18.253611008 / 16              # of one spectrum; 18.25 s in the real scan
MEAN_OF = round(SECONDS * MHZ * 1e6)     # powers averaged in one sample: 51
STARTS = np.array([0, 324, 651, 1001, 1360, 1710]) / 16     # of blc44_guppi_59103_03070 to _04780, in seconds
STEEPEST = 392 / 15                      # channels per spectrum: the steepest line the search tries
SAMPLED = range(2, 34, 4)                # the windows in which the search adds simulated tones of its own, so it searches them 8 times
TURNS = 8                                # ways to turn the band by 4 windows, so that sampled windows stay sampled: see sky()
WORK = 0.0181                            # lines nearby, squared, for each channel of a crowd with density 1
BAD = np.nan, np.inf, -np.inf, 3e25, -1e30       # what a damaged file may hold: no power at all, and larger than any receiver gives
ONE = 1 / np.sqrt(ROWS * MEAN_OF)        # power per spectrum, in units of the noise level, that gives a still tone S/N 1

# How much a plain Fourier transform leaks into a channel, summed up to a distance of x channels: sin(pi x)^2 / (pi x)^2.
# Whatever a machine may round in its own way (sines, logarithms, a product and a sum in one step) is rounded once more here and in
# sky(), so that a seed gives the same bytes on every machine.
REACH, FINE = 16, 256
FAR = REACH + 2
LEAKED = np.round(np.cumsum(np.sinc(np.arange(-FAR * FINE, FAR * FINE + 1) / FINE) ** 2) / FINE, 9)

# The noise: (mean of 51 powers) - 1 has a gamma distribution, here as Wilson and Hilferty's (1931) cube of a normal number. This is its
# value below which so many 65,536ths of all samples lie, up to 5 sigma on each side.
STEPS = 1 << 16
_k = 1 / (9 * MEAN_OF)
QUANTILE = np.array([(1 - _k + NormalDist().inv_cdf(min(max(i / STEPS, 3e-7), 1 - 3e-7)) * _k ** 0.5) ** 3 - 1 for i in range(STEPS + 1)]).round(7).astype(np.float32)
RISE = np.diff(QUANTILE)


def stream(seed, what):
    """Random numbers for one purpose. Whoever works out the state of the noise's stream learns nothing about the others."""
    return np.random.Generator(np.random.PCG64DXSM(int.from_bytes(hashlib.sha256(seed + what.encode()).digest(), "big")))


def add_lines(power, at, moves, strength):
    """Adds to one spectrum lines that are at channel `at` when it begins and move `moves` channels while it lasts."""
    lo, by = np.where(moves < 0, at + moves, at), np.maximum(np.abs(moves), 0.05)
    wide = int(np.ceil(by.max())) + 2 * REACH + 1
    chan = np.floor(lo).astype(np.int64)[:, None] - REACH + np.arange(wide)
    x = chan - lo[:, None]
    def sums(d):
        d = np.clip((d + FAR) * FINE, 0, 2 * FAR * FINE - 1)
        i = d.astype(np.int64)
        return LEAKED[i] + (d - i) * (LEAKED[i + 1] - LEAKED[i])
    share = (sums(x) - sums(x - by[:, None])) / by[:, None] * strength[:, None]
    ok = (chan >= 0) & (chan < len(power))
    np.add.at(power, chan[ok], share[ok].astype(np.float32))


def sky(seed, turn):
    """How many coarse channels there are, and everything that is not noise: lines, and stretches of band whose level is lifted."""
    r = stream(seed, "sky")
    windows = int(r.choice(SIZES))
    width = windows * COARSE
    on = np.arange(SCANS) % 2 == 0
    lines = []                           # (channel when the first scan starts, channels per spectrum, S/N in each scan, the one spectrum it is in or None)
    lifted = []                          # (from, to, channels until the level is reached, by how much, gain in each spectrum of each scan)
    snr = lambda n, lo, hi: np.exp(r.uniform(np.log(lo), np.log(hi), n))
    each = lambda s, who: s[:, None] * who
    # Which windows are crowded changes with the seed. How crowded does not, or a program would be faster with some seeds than with others.
    # Without a turn, window 22 takes longest by far, as it is crowded and searched 8 times. All else that takes long comes before it, so at the
    # end the other threads wait for it, about as they do for the real scan. Each turn moves the first 32 windows on by 4, in a ring: then
    # it comes earlier or later, another one may be last, and how long threads wait depends on the turn and not on the seed.
    ring = lambda ws: [(w + 4 * turn) % 32 if w < 32 else w for w in ws]
    crowded = [int(w) for w in r.permutation(22) if w not in SAMPLED][:8] + [22, 2, 6]
    quiet = [int(w) for w in r.permutation(windows) if w not in SAMPLED and w not in crowded]
    crowds = zip(ring(crowded), (20, 20, 20, 24, 30, 30, 30, 30, 10, 12, 30), (0.7, 0.5, 0.4, 0.3, 0.12, 0.12, 0.05, 0.05, 0.4, 0.2, 0.03))
    for k, (w, blocks, dense) in enumerate(crowds):
        # Carriers side by side, each some blocks wide and with a comb of its own. They are the same ones for every seed, in another order.
        c = stream(b"", f"crowd {k}")
        wide = []
        while sum(wide) < blocks:
            wide.append(min(int(c.integers(2, 9)), blocks - sum(wide)))
        # The search compares a line with those near it, so its work grows with the square of their number.
        apart = c.choice([4.47, 8.95, 13.4, 35.8], len(wide)) / np.sqrt(c.uniform(0.7, 1.4, len(wide)))
        apart *= np.sqrt(np.sum(wide / apart ** 2) / (blocks * dense * WORK))
        carriers = [(n, gap, int(c.integers(1, n + 1)) * BLOCK // 2, c.uniform(0.02, 3), c.normal(1, 0.12, (SCANS, ROWS)),
                     np.exp(c.normal(np.log(60), 1.1, int(n * BLOCK / gap * 1.03) + 2))) for n, gap in zip(wide, apart)]
        a = (w * 64 + int(r.integers(0, 64 - blocks))) * BLOCK
        for j in r.permutation(len(wide)):
            n, gap, soft, by, gains, s = carriers[j]
            z = a + n * BLOCK
            at = np.arange(a + 40.0, z - 40, (gap * r.uniform(0.98, 1.02)).round(6)) + r.normal(0, 0.05)
            s = r.permutation(s)[:len(at)]
            lines.append((at, r.normal(0, 0.01, len(at)), each(s, np.exp(r.normal(0, 0.15, (len(at), SCANS)))), None))
            lifted.append((a, z, soft, by, gains))
            a = z
        # How far apart two lines may be to be compared follows from the steepest line in the window. The real scan's windows are 16
        # times wider and hold a steep one each, so each crowd gets some.
        at, v = w * COARSE + r.uniform(1000, COARSE - 1000, 4), np.array([1, -1, 1, -1]) * r.uniform(0.97, 0.999, 4) * STEEPEST
        lines.append((at, v, each(snr(4, 30, 60) * np.sqrt(1 + np.abs(v)), on | True), None))
    # Bursts: all of their channels in one spectrum, 11 blocks wide, as the satellite phones at 1616 to 1626 MHz send.
    for w in ring(quiet[:3] + [10]):
        for b in r.permutation(42):
            scan, row, a = int(b) % SCANS, int(r.integers(ROWS)), w * COARSE + int(r.integers(0, 52)) * BLOCK
            at = np.sort(r.uniform(a, a + 11 * BLOCK, 1500))
            s = np.zeros((len(at), SCANS)); s[:, scan] = r.exponential(6, len(at))
            lines.append((at, np.zeros(len(at)), s, row))
    # Single tones, anywhere and at any drift: always there, only on the target, only elsewhere, or in one scan. The last are the
    # weakest and the most: a search that leaves out what is unlikely to hold anything loses some of them.
    for n, lo, hi, who in ((3, 1000, 5000, on | True), (120, 9, 300, on | True), (120, 9, 60, on), (60, 9, 60, ~on), (1200, 8, 16, None)):
        who = np.eye(SCANS)[r.integers(SCANS, size=n)] if who is None else who
        moves = r.uniform(-1, 1, n) * np.where(r.random(n) < 0.5, 2, STEEPEST)
        # A line that crosses several channels while one spectrum is taken needs more power for the same S/N.
        lines.append((r.uniform(3000, width - 3000, n), moves, each(snr(n, lo, hi) * np.sqrt(1 + np.abs(moves)), who), None))
    # Families: a tone heard only on the target, and copies of it that are there all the time.
    for _ in range(6):
        at, v = r.uniform(3000, width - 3000, 4), r.uniform(1, 8) * r.choice([-1, 1])
        lines.append((at, np.full(4, v), np.where(np.arange(4)[:, None] == 0, on, True) * snr(4, 20, 60)[:, None], None))
    # Humps narrower than a block, as of a transmitter that sends speech.
    c = stream(b"", "humps")
    for w in ring(quiet[3:9] + [14, 18]):
        for _ in range(3):
            a = w * COARSE + int(r.integers(2000, 60000))
            lifted.append((a, a + int(c.integers(30, 250)), 10, c.uniform(8, 60) * ONE, c.normal(1, 0.05, (SCANS, ROWS))))
    lines = [(at.round(6), moves.round(9), s.round(6), only) for at, moves, s, only in lines]
    return windows, lines, [(a, z, soft, round(by, 9), gains.round(9)) for a, z, soft, by, gains in lifted]


def scan(seed, i, path, windows, lines, lifted):
    """Writes one scan."""
    r = stream(seed, f"noise {i}")
    width, blocks = windows * COARSE, windows * COARSE // BLOCK
    level = stream(seed, "receiver").uniform(0.8, 1.25, windows).round(6).repeat(COARSE).astype(np.float32)       # steps where coarse channels meet
    edge = np.minimum(np.arange(COARSE), np.arange(COARSE)[::-1])
    level *= np.tile(1 - 0.08 * np.clip(1 - edge / (4 * BLOCK), 0, 1), windows).astype(np.float32)       # falls off at their edges
    gone = [(int(r.integers(blocks)), int(r.integers(1, 9))) for _ in range(r.integers(12))]              # blocks that lose their first spectra
    bad = [(int(r.integers(ROWS)), int(r.integers(width)), BAD[r.integers(len(BAD))]) for _ in range(r.integers(1, 4))]
    with open(path, "wb") as f:
        f.write(header(seed, i, windows))
        for row in range(ROWS):
            power, gain = np.zeros(width, np.float32), np.ones(width, np.float32)
            for a, z, soft, by, gains in lifted:
                x = np.arange(z - a)
                gain[a:z] += (by * gains[i, row] * np.minimum(1, np.minimum(x, x[::-1]) / soft)).astype(np.float32)
            for at, v, s, only in lines:
                there = s[:, i] > 0
                if (only is None or only == row) and there.any():
                    t = STARTS[i] / SECONDS + row
                    add_lines(power, at[there] + v[there] * t, v[there], s[there, i] * ONE * (1 if only is None else 4))
            u = r.integers(1 << 32, size=width, dtype=np.uint32)
            z = QUANTILE[u >> 16] + RISE[u >> 16] * ((u & 0xffff).astype(np.float32) / np.float32(STEPS))
            power /= gain
            x = level * gain * (1 + power + z * np.sqrt(1 + 2 * power))                   # a wave added to the noise's waves beats with them
            x[COARSE // 2::COARSE] *= 30                                                  # the receiver's own spike in the middle
            for b, n in gone:
                if row < n:
                    x[b * BLOCK + 100:b * BLOCK + 900] = 0
            x = np.maximum(x, 0).astype("<f4")
            for at, c, value in bad:
                if at == row:
                    x[c] = value
            f.write(x.tobytes())
    return path


def header(seed, i, windows):
    r = stream(seed, "header")
    # Names of nothing in the sky: no catalogue that we know begins with Q, X or Z and two such letters.
    names = ["".join([r.choice(list("QXZ")), *r.choice(list("BDFGHJKLNPRVW"), 2), str(r.integers(100, 100000))]) for _ in range(4)]
    day, lowest = 59000 + int(r.integers(400)) + round(r.random(), 5), round(r.uniform(*LOWEST), 6)
    word = lambda s: struct.pack("<i", len(s)) + s.encode()
    out = word("HEADER_START") + word("source_name") + word(names[(0, 1, 0, 2, 0, 3)[i]])
    for k, v in (("telescope_id", 6), ("nchans", windows * COARSE), ("nbits", 32), ("nifs", 1), ("data_type", 1)):
        out += word(k) + struct.pack("<i", v)
    for k, v in (("tstart", day + STARTS[i] / 86400), ("tsamp", SECONDS), ("fch1", lowest + (windows * COARSE - 1) * MHZ), ("foff", -MHZ)):
        out += word(k) + struct.pack("<d", v)
    return out + word("HEADER_END")


def make(seed, folder, threads=2, which=range(SCANS), turn=None):
    """Makes the scans of a 32-byte seed, or some of them, and gives their paths. The seed also gives the turn, unless one is asked for."""
    assert len(seed) == 32
    os.makedirs(folder)
    names = [f"{x:06x}.fil" for x in stream(seed, "names").choice(1 << 24, SCANS, replace=False)]
    what = sky(seed, seed[1] % TURNS if turn is None else turn)
    with ThreadPoolExecutor(threads) as pool:
        return list(pool.map(lambda i: scan(seed, i, os.path.join(folder, names[i]), *what), which))


if __name__ == "__main__":
    print("\n".join(make(bytes.fromhex(sys.argv[1]), sys.argv[2], os.cpu_count())))
    with open(os.path.join(sys.argv[2], "SIMULATED.txt"), "w") as f:
        f.write(f"SIMULATED: made by make_scans.py from the seed {sys.argv[1]}. Nothing here was received by a telescope.\n")
