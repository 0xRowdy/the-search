"""How strong must a line be that is on only during satellites' bursts, so that they do not explain it? The table "How a line
fares" in docs/research/07-satellites-overhead.md. Puts SIMULATED lines into cuts of the real scans (gj447_cut.py) and judges
them by a copy of steps 1 to 4 of the check. The copy shares no code with the program, and leaves out the 40 wrong times.

    pip install numpy sgp4==2.27 skyfield==1.55
    python3 -I narrow_lines.py CUTS LIST...     LIST are the lists of Iridium's orbits that cli/orbits.blood names

S/N is that of all the power on the line in a scan, in the noise that each spectrum has: about a tenth of the power in one channel. The search follows one channel in each spectrum, so of a line that crosses several it sees less."""
import os, struct, sys
from multiprocessing import Pool
import numpy as np
from skyfield.api import EarthSatellite, load, wgs84

GBT = wgs84.latlon(38.433129, -79.839835, elevation_m=807.43)  # NRAO, GBT Proposer's Guide
CHANNEL, FLAT, END, ROWS, LEVELS = 1e6 / 24, 7500, 17500, 16, (8, 15, 30, 50, 100)
cuts, lists = sys.argv[1], sys.argv[2:]


def scan(path):
    b = np.memmap(path, np.uint8, "r")
    head = bytes(b[:1000])
    at = head.index(b"HEADER_END") + 10
    fch1, foff, tsamp, tstart = (struct.unpack_from("<d", head, head.index(k) + len(k))[0] for k in (b"fch1", b"foff", b"tsamp", b"tstart"))
    return np.memmap(path, "<f4", "r", at).reshape(ROWS, -1), fch1 * 1e6, foff * 1e6, tsamp, tstart


def overhead(tstart, tsamp):
    """For each spectrum, how much the frequencies of each satellite that is up are shifted, and by how much that changes."""
    ts = load.timescale(builtin=True)
    when = ts.tai_jd(ts.utc(2016, 5, 24).tai + tstart - 57532 + np.arange(2 * ROWS + 1) / 2 * tsamp / 86400)
    up = [[] for _ in range(ROWS)]
    for path in lists:
        rows = [r.rstrip() for r in open(path, encoding="ascii") if r.strip()]
        for name, a, b in zip(*[iter(rows)] * 3):
            sat = EarthSatellite(a, b, name, ts)
            if not name.startswith("IRIDIUM") or name.endswith("[-]") or abs(sat.epoch.tt - when[0].tt) > 20: continue
            seen = (sat - GBT).at(when)
            p, v = seen.position.km, seen.velocity.km_per_s
            shift = 1 - (p * v).sum(0) / np.sqrt((p * p).sum(0)) / 299792.458
            for r in range(ROWS):
                if seen.altaz()[0].degrees[2 * r + 1] > 0: up[r].append((shift[2 * r + 1], abs(shift[2 * r + 2] - shift[2 * r]) / 2))
    return up


def gains(scans):
    """The gain of every spectrum: its level from 1627.6 to 1631.5 MHz over the median of all of them, in each of nine places, and of these the median."""
    out = []
    for power, fch1, foff, _, _ in scans:
        a, z = sorted(min(max(int((mhz * 1e6 - fch1) / foff), 0), power.shape[1]) for mhz in (1627.6, 1631.5))
        size = min((z - a) // 9, 16384)
        out.append([[np.median(power[r, at:at + size]) for r in range(ROWS)] for at in (a + k * (z - a) // 9 for k in range(9))])
    out = np.array(out)
    return np.median(out / np.median(out, (0, 2))[None, :, None], 1)


FIRST = int(os.environ.get("FIRST", 0))  # 1 for the scans of the other places
S = [scan(f"{cuts}/scan{i}.fil") for i in range(FIRST, FIRST + 6, 2)]
GAIN = gains(S)
UP = [overhead(s[4], s[3]) for s in S]
WIDTH, TSAMP = abs(S[0][2]), S[0][3]
BIN = round(181 / WIDTH)
x = np.arange(-int(CHANNEL / 2 / BIN / WIDTH), int(CHANNEL / 2 / BIN / WIDTH) + 1) * BIN * WIDTH
SHAPE = 0.5 * (1 + np.cos(np.pi * np.clip((abs(x) - FLAT) / (END - FLAT), 0, 1)))
SHAPE = (SHAPE - SHAPE.mean()) / ((SHAPE - SHAPE.mean()) ** 2).sum()
REACH = int(END / WIDTH) // BIN
HALF = len(SHAPE) // 2 + REACH


def sides(power, a, z, near, far): return np.r_[power[a - far:a - near + 1], power[z + near:z + far + 1]].astype(float)


def quiet(bins):
    """The mean and the scatter of the noise. Every other channel says which bins are the quietest tenth, the others are measured."""
    kept = []
    for a, b in ((bins[:, 0::2], bins[:, 1::2]), (bins[:, 1::2], bins[:, 0::2])):
        means = a.mean(1)
        kept.append(b[means <= np.sort(means)[len(means) // 10]].ravel())
    kept = np.concatenate(kept)
    middle = np.median(kept)
    scatter = 1.4826 * np.median(abs(kept - middle))
    return middle + scatter ** 2 / 3 / middle, scatter  # the mean of a gamma distribution (Choi 1994)


def response(own):
    """The level of the noise around a line in every spectrum of the scans, from what each has by itself, and whether it can be told. Without the gain it is the
    same in all of them, and bursts only add to it. So those within 1% of the lowest are noise, and an eighth of the spectra, at least 4, have to be."""
    seen = own / GAIN
    alike = seen <= 1.01 * seen.min()
    return seen[alike].mean() * GAIN, alike.sum() >= max(-(-seen.size // 8), 4)


def look(k, chan, steps):
    """In each spectrum: whether the line is in a satellite's burst, the mean on it, right beside it, further out, the level of the noise by itself and how
    far it scatters, and the channels on the line."""
    power, fch1, foff, _, _ = S[k]
    out = []
    for r in range(ROWS):
        a = chan + int(np.sign(steps) * np.floor(abs(steps) * r / (ROWS - 1) + 0.5))
        wide = abs(steps) // (ROWS - 1)
        a, z = (a - wide, a) if steps < 0 else (a, a + wide)
        start = (a + z) // 2 - HALF * BIN - BIN // 2
        channels = power[r, start:start + (2 * HALF + 1) * BIN].astype(float).reshape(-1, BIN)
        bins = channels.mean(1)
        fit = np.correlate(np.log(bins), SHAPE, "valid")
        i = fit.argmax()
        hz = fch1 + foff * (start + (i + len(SHAPE) // 2) * BIN + BIN // 2)
        burst = fit[i] >= 0.1 and 0 < i < len(fit) - 1
        off = lambda shift: abs((hz / shift - 1616e6) / CHANNEL % 1 - 0.5) * CHANNEL
        theirs = burst and any(off(shift) <= 1000 + hz * swing for shift, swing in UP[k][r])
        near, wider = sides(power[r], a, z, 6, 14).mean(), sides(power[r], a, z, 21, 21 + int(940 / WIDTH)).mean()
        out.append((theirs, power[r, a:z + 1].astype(float).mean(), near, wider, *quiet(channels), z - a + 1))
    return out


def looks_at(hz, drift):
    """The same in all three scans, with the level that all of them agree on, and whether it can be told. The line begins at `hz` and drifts by `drift` Hz/s."""
    looks = []
    for k, (_, fch1, foff, tsamp, tstart) in enumerate(S):
        looks.append(look(k, round((hz + drift * (tstart - S[0][4]) * 86400 - fch1) / foff), round(drift * (ROWS - 1) * tsamp / foff)))
    level, told = response(np.array([[o[4] for o in scan] for scan in looks]))
    return [[(*o[:4], l, o[5] / o[4] * l, o[6]) for o, l in zip(scan, levels)] for scan, levels in zip(looks, level)], told


def explained(looks, told, on, snr):
    """Without step 4 and with it."""
    before, after = told, True
    for spectra, lit in zip(looks, on):
        above = beside = num = den = left = 0
        for r, (theirs, line, near, wider, level, scatter, n) in enumerate(spectra):
            clear = level / scatter * np.sqrt(n)
            if not theirs:
                left += 1
                above, beside = above + (line / level - 1) * clear, beside + (line / wider - 1) * clear
                continue
            if r in lit: line = line + snr * scatter * np.sqrt(ROWS / n) / len(lit)
            strays = max(near / level, 1) ** 2 * (1 + n / 18) / clear ** 2 + max(near / level - 1, 0) ** 2
            num, den = num + (line - near) / level / strays, den + 1 / strays
        root = np.sqrt(max(left, 1))
        before &= above / root < 8 and beside / root < 3 and snr * np.sqrt(left / ROWS) - beside / root >= 3
        after &= num / np.sqrt(den) < 3
    return before, before and after


def some(seed, places=60):
    rng, out = np.random.default_rng(seed), []
    while len(out) < places:
        fast, hz = rng.random() < 0.5, rng.uniform(1617.9e6, 1626.4e6)
        drift = rng.choice([-1, 1]) * (rng.uniform(0.16, 3.9) if fast else rng.uniform(0.01, 0.16))
        looks, told = looks_at(hz, drift)
        on = [[r for r in range(ROWS) if spectra[r][0]] for spectra in looks]
        if not all(on): continue
        if rng.random() < 0.5: on = [rng.choice(o, min(len(o), rng.integers(1, 4)), replace=False) for o in on]
        out.append([fast, *(explained(looks, told, on, snr) for snr in LEVELS)])
    return out


if __name__ == "__main__":
    with Pool(4) as pool: found = sum(pool.map(some, range(12)), [])
    print(len(found), "places. Still explained, of those that are without step 4:")
    for i, snr in enumerate(LEVELS):
        for fast in (False, True):
            both = [f[1 + i] for f in found if f[0] == fast]
            print(f"S/N {snr}, {'0.16 to 3.9' if fast else 'up to 0.16'} Hz/s: {sum(b for _, b in both)} of {sum(a for a, _ in both)}")
