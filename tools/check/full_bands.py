"""How often does the check of docs/research/07-satellites-overhead.md explain a line with nothing on it by mistake, because bursts fill the band
and it takes them for noise? The tables under "Where bursts fill the band". Uses the copy of the check in narrow_lines.py, which shares no
code with the program and leaves out the 40 wrong times.

    pip install numpy sgp4==2.27 skyfield==1.55
    python3 -I full_bands.py CUTS FAR LIST...     CUTS of gj447_cut.py, FAR its piece 105 (1611 to 1614 MHz), LIST as in narrow_lines.py
    FIRST=1 SEED=78 LINES=500 ...                 the scans of the other places, other lines, or fewer of them (1000 of each kind)

1. Empty lines at random places, held against a second reference that the check does not use: the response at that place in all six scans, with the
   gain of each spectrum measured in FAR. A line is explained by mistake if by the reference S/N 8 or more, or 3 in a narrow line, is left of it in some
   scan. SIMULATED lines are added to the numbers of the same places, not to the files.
2. SIMULATED bursts put into real, quiet band (1627.7 to 1631.4 MHz), where the true level is known.
3. Lines in the same band with nothing put in: their S/N, which should be 0. At the edges of the receiver's coarse channels, a tenth on each side, it is not."""
import os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
cuts, far = sys.argv[1:3]
del sys.argv[2]
import narrow_lines as check
from narrow_lines import S, GAIN, FIRST, ROWS, BIN, HALF, WIDTH, FLAT, END

SEED, LINES, SIZE, JOBS = int(os.environ.get("SEED", 77)), int(os.environ.get("LINES", 1000)), (2 * HALF + 1) * BIN, int(os.environ.get("JOBS", 4))
# Tones in our reports on these stars and in the note, MHz. No line lies within 5 kHz of one.
KNOWN = 1e6 * np.array([1626.465704, 1626.434102, 1626.433892, 1623.798266, 1619.361118, 1623.849070, 1623.848787, 1622.455775, 1622.553741, 1621.696801, 1620.937629, 1620.811392,
                        1620.810720, 1619.118325, 1620.852848, 1622.911023, 1624.668732, 1623.229413, 1623.040504, 1622.140830, 1621.950023, 1618.121365, 1624.918523, 1624.757849,
                        1622.359841, 1618.718133])
SIX = [check.scan(f"{cuts}/scan{i}.fil") for i in range(6)]
OURS = [FIRST, FIRST + 2, FIRST + 4]


def far_gains():
    """As `gains`, but from the whole of FAR and for all six scans."""
    out = []
    for i in range(6):
        power = check.scan(f"{far}/scan{i}.fil")[0]
        out.append([[np.median(power[r, a:a + 16384]) for r in range(ROWS)] for a in range(SIZE, power.shape[1] - SIZE, power.shape[1] // 40)])
    out = np.array(out).transpose(1, 0, 2)
    return np.median(out / np.median(out, (1, 2))[:, None, None], 0)


FAR = far_gains()


def level_at(i, chan): return np.array([check.quiet(np.array(SIX[i][0][r, chan - SIZE // 2:chan - SIZE // 2 + SIZE]).astype(float).reshape(-1, BIN))[0] for r in range(ROWS)])


def lines(a):
    """For some empty lines, in each scan and spectrum: what `look` says, with the level by itself; that by the check; and that by the reference."""
    part, fast = a
    rng, out = np.random.default_rng([SEED, part, fast]), []
    while len(out) < 25:
        hz = rng.uniform(1617.9e6, 1626.4e6)
        if abs(KNOWN - hz).min() < 5e3: continue
        drift = rng.choice([-1, 1]) * (rng.uniform(0.16, 4.1) if fast else rng.uniform(0.01, 0.16))
        at = [round((hz + drift * (s[4] - S[0][4]) * 86400 - s[1]) / s[2]) for s in SIX]
        v = np.array([check.look(k, at[i], round(drift * (ROWS - 1) * S[k][3] / S[k][2])) for k, i in enumerate(OURS)], float)
        level, told = check.response(v[..., 4])
        seen = np.sort(np.concatenate([(v[OURS.index(i), :, 4] if i in OURS else level_at(i, at[i])) / FAR[i] for i in range(6)]))
        # The middle of those that lie close to the third lowest of the 96.
        truth = np.median(seen[seen <= 1.012 * seen[2]]) * FAR[OURS]
        out.append(np.concatenate([v, level[..., None], truth[..., None], np.full((3, ROWS, 1), told), np.full((3, ROWS, 1), hz)], 2))
    return np.array(out)


def left(v, level, more=0):
    """S/N left in all and in a narrow line, that in the satellites' bursts, and the spectra left. Lines, scans."""
    theirs, line, near, wider, own, scatter, n = np.moveaxis(v[..., :7], -1, 0)
    line, clear, out = line + more, own / scatter * np.sqrt(n), theirs == 0
    root = np.sqrt(np.maximum(out.sum(-1), 1))
    strays = np.maximum(near / level, 1) ** 2 * (1 + n / 18) / clear ** 2 + np.maximum(near / level - 1, 0) ** 2
    burst = ((line - near) / level / strays * ~out).sum(-1) / np.sqrt(np.maximum((~out / strays).sum(-1), 1e-30))
    return ((line / level - 1) * clear * out).sum(-1) / root, ((line / wider - 1) * clear * out).sum(-1) / root, burst, out.sum(-1)


def explained(s, found, step4=True):
    above, beside, burst, n = s
    return ((n < ROWS) & (above < 8) & (beside < 3) & (found * np.sqrt(n / ROWS) - beside >= 3) & ((burst < 3) | (not step4))).all(1)


def filled(a):
    """`many` SIMULATED bursts in each spectrum, on average, more in some scans than in others, anywhere in quiet band: the check's level over the true one, that of
    each spectrum by itself, and whether it can be told."""
    many, part = a
    rng, hz, out = np.random.default_rng([SEED, many, part]), (np.arange(SIZE) - SIZE / 2) * WIDTH, []
    for _ in range(5):
        f, busy = rng.uniform(1627.7e6, 1631.4e6), many * rng.gamma(3, 1 / 3, 3)
        own, true = np.zeros((3, ROWS)), np.zeros((3, ROWS))
        for k, (power, fch1, foff, *_) in enumerate(S):
            a = round((f - fch1) / foff) - SIZE // 2
            for r in range(ROWS):
                p, more = np.array(power[r, a:a + SIZE]).astype(float), np.zeros(SIZE)
                true[k, r] = check.quiet(p.reshape(-1, BIN))[0]
                for _ in range(rng.poisson(busy[k] * rng.gamma(2, 0.5))):
                    x = 0.5 * (1 + np.cos(np.pi * np.clip((abs(hz - rng.uniform(-60e3, 60e3)) - FLAT) / (END - FLAT), 0, 1)))
                    on = np.flatnonzero(x)
                    more[on] += np.exp(rng.uniform(np.log(0.02), np.log(3))) * x[on] * rng.gamma(4, 1 / 4, len(on))
                own[k, r] = check.quiet((p * (1 + more)).reshape(-1, BIN))[0]
        level, told = check.response(own)
        true = (true / GAIN).mean() * GAIN
        out.append([(level / true).mean(), np.median(own / true), told])
    return np.array(out)


def nothing(a):
    """Lines over 1, 7 and 27 channels in quiet band: whether at the edge of a coarse channel, and their S/N in each scan."""
    rng, out = np.random.default_rng([SEED, a]), []
    for _ in range(4):
        f = rng.uniform(1627.7e6, 1631.4e6)
        p = np.array([[np.array(s[0][r, (c := round((f - s[1]) / s[2]) - SIZE // 2):c + SIZE]).astype(float) for r in range(ROWS)] for s in S])
        own = np.array([[check.quiet(x.reshape(-1, BIN)) for x in scan] for scan in p])
        level, clear = check.response(own[..., 0])[0], own[..., 0] / own[..., 1]
        for m in range(SIZE // 4, 3 * SIZE // 4, 40):
            # Green Bank's coarse channels are 187.5 / 64 MHz wide, and the first of the whole file begins at 1926.26953125 MHz.
            edge = abs((1926.26953125 - (f + (m - SIZE // 2) * S[0][2]) / 1e6) / (187.5 / 64) % 1 - 0.5) > 0.4
            out.append([[edge] * 3] + [((p[:, :, m - n // 2:m - n // 2 + n].mean(2) / level - 1) * clear).sum(1) * np.sqrt(n / ROWS) for n in (1, 7, 27)])
    return np.array(out)


if __name__ == "__main__":
    print("The receiver drifts within a scan by", " / ".join(f"{100 * (g.max() / g.min() - 1):.1f}%" for g in GAIN))
    with Pool(JOBS) as pool:
        for fast, name in enumerate(("up to 0.16 Hz/s", "0.16 to 4.1 Hz/s")):
            v = np.concatenate(pool.map(lines, [(part, fast) for part in range(LINES // 25)]))
            level, truth, told, hz = v[..., 7], v[..., 8], v[:, 0, 0, 9] == 1, v[:, 0, 0, 10]
            fair, alone = left(v, truth), explained(left(v, v[..., 4]), 10)
            right, ours = explained(fair, 10), explained(left(v, level), 10) & told
            wrong, most = ours & ~right, np.maximum(fair[0], fair[1] * 8 / 3).max(1)
            print(f"{name}: {len(v)} empty lines at {len(np.unique(hz // 76e3))} places. The reference explains {right.sum()}, the check {ours.sum()}, of these {(ours & right).sum()} rightly and {wrong.sum()} by"
                  f" mistake ({wrong.mean():.2%} of all lines) at {len(np.unique(hz[wrong] // 76e3))} places, with S/N left of {np.round(np.sort(most[wrong])[::-1][:3], 1)} at most. It cannot tell in {(~told).mean():.0%}."
                  f" Each spectrum by itself would explain {alone.sum()}, {(alone & ~right).sum()} by mistake. Level over the reference, median and 95%: {100 * (np.median((level / truth)[told]) - 1):+.1f}%,"
                  f" {100 * (np.percentile((level / truth)[told], 95) - 1):+.1f}%")
            noise, on = truth * v[..., 5] / v[..., 4], v[..., 0] == 1
            # Whether the bursts alone have S/N 10 in all three scans, so that the search finds them without any line.
            alike = (((v[..., 1] / level - 1) * v[..., 4] / v[..., 5] * np.sqrt(v[..., 6])).sum(-1) / np.sqrt(ROWS) >= 10).all(1)
            for snr in (6, 8, 10, 15, 30):
                steady = explained(left(v, level, snr * noise / np.sqrt(ROWS * v[..., 6])), snr) & told
                s = left(v, level, on * snr * noise * np.sqrt(ROWS / v[..., 6]) / np.maximum(on.sum(-1, keepdims=True), 1))
                print(f"   with a SIMULATED line of S/N {snr}: steady, {steady.sum()} explained; only during bursts, explained, of those without step 4: {(explained(s, snr) & told & ~alike).sum()} of {(explained(s, snr, False) & told & ~alike).sum()}, and"
                      f" {(explained(s, snr) & told & alike).sum()} of {(explained(s, snr, False) & told & alike).sum()} where the bursts alone have S/N 10 in all three scans", flush=True)
        for many in (0, 3, 10, 20, 40):
            v = np.concatenate(pool.map(filled, [(many, part) for part in range(12)]))
            off = 100 * (v[v[:, 2] == 1, 0] - 1)
            print(f"{many} SIMULATED bursts in a spectrum: the level is too high by {np.median(off) if len(off) else np.nan:.1f}% in the median, {off.min(initial=9):.1f} to {off.max(initial=-9):.1f}%, where it can be told, in"
                  f" {v[:, 2].mean():.0%} of {len(v)}; each spectrum by itself, {100 * (np.median(v[:, 1]) - 1):.1f}%", flush=True)
        v = np.concatenate(pool.map(nothing, range(24)))
        for at, name in ((0, "inner four fifths"), (1, "edges")):
            some = v[v[:, 0, 0] == at][:, 1:]
            for i, n in enumerate((1, 7, 27)): print(f"nothing put in, {n} channels, {name} of a coarse channel: S/N in the three scans {np.round(some[:, i].mean(0), 2)}, {len(some)} lines", flush=True)
