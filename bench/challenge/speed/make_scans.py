"""Makes the SIMULATED cadence that the speed challenge is timed on.   make_scans.py <seed: 64 hex digits> <new folder>

Six scans, scan1.fil to scan6.fil, of the target and of other places in turn, 151 MB each. Everything in them follows from the seed.
They stand for a crowded real one, blc73_guppi_58832_16209_MESSIER031_0057 (README.md says how alike they are): most lines are
combs of nearly still ones, 4 to 36 channels apart, inside stretches where a transmitter lifts the noise level.

Channels are 16 times wider and everything takes 16 times less time than there, so a sample is a mean of 51 powers as in the
real scan, and a coarse channel has 65,536 channels and not 1,048,576. The search counts in channels and spectra, so to it a
drift, a density and an S/N are what they were.
"""
import hashlib, os, struct, sys
from concurrent.futures import ThreadPoolExecutor
from statistics import NormalDist

import numpy as np

COARSE, BLOCK = 1 << 16, 1024            # channels in a coarse channel, and in a block for which the search measures the noise
WINDOWS, ROWS, SCANS = 36, 16, 6         # coarse channels, spectra in a scan, scans: of the target at even places
N = WINDOWS * COARSE
MHZ = 187.5 / 64 / COARSE                # width of a channel: 187.5 / 64 MHz are 64k of them (Lebofsky et al. 2019, arXiv:1906.07391)
TOP = 1441.0                             # the band goes down to 1335.5 MHz, so it holds a protected band, and 2 windows the receiver is deaf in
SECONDS = 18.253611008 / 16              # of one spectrum; 18.25 s in the real scan
MEAN_OF = round(SECONDS * MHZ * 1e6)     # powers averaged in one sample: 51
STARTS = np.array([0, 324, 651, 1001, 1360, 1710]) / 16     # of blc44_guppi_59103_03070 to _04780, in seconds
STEEPEST = 392 / 15                      # channels per spectrum: the steepest line the search tries
SAMPLED = range(2, 34, 4)                # the windows in which the search adds simulated tones of its own, which takes 4 times as long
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
    ok = (chan >= 0) & (chan < N)
    np.add.at(power, chan[ok], share[ok].astype(np.float32))


def sky(seed):
    """Everything that is not noise: lines, and stretches of band whose level is lifted."""
    r = stream(seed, "sky")
    lines = []                           # (channel when the first scan starts, channels per spectrum, S/N in each scan, the one spectrum it is in or None)
    lifted = []                          # (from, to, channels until the level is reached, by how much, gain in each spectrum of each scan)
    snr = lambda n, lo, hi: np.exp(r.uniform(np.log(lo), np.log(hi), n))
    each = lambda s, who: s[:, None] * who
    # Which windows are crowded changes with the seed. How many of those with simulated tones are does not, or some seeds would take far longer.
    quiet_s, quiet_u = list(r.permutation(SAMPLED)), list(r.permutation([w for w in range(WINDOWS) if w not in SAMPLED]))
    crowds = [(quiet_u.pop(), *x) for x in ((20, 0.7), (20, 0.5), (20, 0.4), (24, 0.3), (30, 0.12), (30, 0.12), (30, 0.05), (30, 0.05))]
    crowds += [(quiet_s.pop(), *x) for x in ((10, 0.4), (12, 0.2), (30, 0.03))]
    for w, blocks, dense in crowds:
        b = w * 64 + r.integers(0, 64 - blocks)
        end = b + blocks
        while b < end:                   # carriers side by side, each some blocks wide, with a comb of its own
            n = min(int(r.integers(2, 9)), end - b)
            a, z = b * BLOCK, (b + n) * BLOCK
            apart = r.choice([4.47, 8.95, 13.4, 35.8]) / min(1, dense * r.uniform(0.7, 1.4)) ** 0.5
            at = np.arange(a + 40.0, z - 40, apart) + r.normal(0, 0.05)
            s = np.exp(r.normal(np.log(60), 1.1, len(at)))
            lines.append((at, r.normal(0, 0.01, len(at)), each(s, np.exp(r.normal(0, 0.15, (len(at), SCANS)))), None))
            lifted.append((a, z, int(r.integers(1, n + 1)) * BLOCK // 2, r.uniform(0.02, 3), r.normal(1, 0.12, (SCANS, ROWS))))
            b += n
    # Bursts: all of their channels in one spectrum, 11 blocks wide, as the satellite phones at 1616 to 1626 MHz send.
    for w in quiet_u[:3] + quiet_s[:1]:
        for _ in range(40):
            scan, row, a = int(r.integers(SCANS)), int(r.integers(ROWS)), w * COARSE + int(r.integers(0, 52)) * BLOCK
            at = np.sort(r.uniform(a, a + 11 * BLOCK, 1500))
            s = np.zeros((len(at), SCANS)); s[:, scan] = r.exponential(6, len(at))
            lines.append((at, np.zeros(len(at)), s, row))
    on = np.arange(SCANS) % 2 == 0
    # Single tones, anywhere and at any drift: always there, only on the target, only elsewhere, or in one scan. The last are the
    # weakest and the most: a search that leaves out what is unlikely to hold anything loses some of them.
    for n, lo, hi, who in ((3, 1000, 5000, on | True), (120, 9, 300, on | True), (120, 9, 60, on), (60, 9, 60, ~on), (1200, 8, 16, None)):
        who = np.eye(SCANS)[r.integers(SCANS, size=n)] if who is None else who
        moves = r.uniform(-1, 1, n) * np.where(r.random(n) < 0.5, 2, STEEPEST)
        # A line that crosses several channels while one spectrum is taken needs more power for the same S/N.
        lines.append((r.uniform(3000, N - 3000, n), moves, each(snr(n, lo, hi) * np.sqrt(1 + np.abs(moves)), who), None))
    # Families: a tone heard only on the target, and copies of it that are there all the time.
    for _ in range(6):
        at, v = r.uniform(3000, N - 3000, 4), r.uniform(1, 8) * r.choice([-1, 1])
        lines.append((at, np.full(4, v), np.where(np.arange(4)[:, None] == 0, on, True) * snr(4, 20, 60)[:, None], None))
    # Humps narrower than a block, as of a transmitter that sends speech.
    for w in quiet_u[3:9] + quiet_s[1:3]:
        for _ in range(3):
            a = w * COARSE + int(r.integers(2000, 60000))
            lifted.append((a, a + int(r.integers(30, 250)), 10, r.uniform(8, 60) * ONE, r.normal(1, 0.05, (SCANS, ROWS))))
    lines = [(at.round(6), moves.round(9), s.round(6), only) for at, moves, s, only in lines]
    return lines, [(a, z, soft, round(by, 9), gains.round(9)) for a, z, soft, by, gains in lifted]


def scan(seed, i, folder, lines, lifted):
    """Writes one scan."""
    r = stream(seed, f"noise {i}")
    level = stream(seed, "receiver").uniform(0.8, 1.25, WINDOWS).round(6).repeat(COARSE).astype(np.float32)       # steps where coarse channels meet
    edge = np.minimum(np.arange(COARSE), np.arange(COARSE)[::-1])
    level *= np.tile(1 - 0.08 * np.clip(1 - edge / (4 * BLOCK), 0, 1), WINDOWS).astype(np.float32)       # falls off at their edges
    gone = [(int(r.integers(WINDOWS * 64)), int(r.integers(1, 9))) for _ in range(r.integers(12))]         # blocks that lose their first spectra
    path = os.path.join(folder, f"scan{i + 1}.fil")
    with open(path, "wb") as f:
        f.write(header(i))
        for row in range(ROWS):
            power, gain = np.zeros(N, np.float32), np.ones(N, np.float32)
            for a, z, soft, by, gains in lifted:
                x = np.arange(z - a)
                gain[a:z] += (by * gains[i, row] * np.minimum(1, np.minimum(x, x[::-1]) / soft)).astype(np.float32)
            for at, v, s, only in lines:
                there = s[:, i] > 0
                if (only is None or only == row) and there.any():
                    t = STARTS[i] / SECONDS + row
                    add_lines(power, at[there] + v[there] * t, v[there], s[there, i] * ONE * (1 if only is None else 4))
            u = r.integers(1 << 32, size=N, dtype=np.uint32)
            z = QUANTILE[u >> 16] + RISE[u >> 16] * ((u & 0xffff).astype(np.float32) / np.float32(STEPS))
            power /= gain
            x = level * gain * (1 + power + z * np.sqrt(1 + 2 * power))                   # a wave added to the noise's waves beats with them
            x[COARSE // 2::COARSE] *= 30                                                  # the receiver's own spike in the middle
            for b, n in gone:
                if row < n:
                    x[b * BLOCK + 100:b * BLOCK + 900] = 0
            f.write(np.maximum(x, 0).astype("<f4").tobytes())
    return path


def header(i):
    word = lambda s: struct.pack("<i", len(s)) + s.encode()
    out = word("HEADER_START") + word("source_name") + word("MADE-UP-" + "ABACAD"[i])
    for k, v in (("telescope_id", 6), ("nchans", N), ("nbits", 32), ("nifs", 1), ("data_type", 1)):
        out += word(k) + struct.pack("<i", v)
    for k, v in (("tstart", 59103.0 + STARTS[i] / 86400), ("tsamp", SECONDS), ("fch1", TOP), ("foff", -MHZ)):
        out += word(k) + struct.pack("<d", v)
    return out + word("HEADER_END")


def make(seed, folder, threads=2):
    """Makes the six scans of a 32-byte seed, and gives their paths."""
    assert len(seed) == 32
    os.makedirs(folder)
    lines, lifted = sky(seed)
    with ThreadPoolExecutor(threads) as pool:
        return list(pool.map(lambda i: scan(seed, i, folder, lines, lifted), range(SCANS)))


if __name__ == "__main__":
    print("\n".join(make(bytes.fromhex(sys.argv[1]), sys.argv[2], os.cpu_count())))
