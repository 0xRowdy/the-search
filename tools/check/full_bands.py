"""How often does the check of docs/research/07-satellites-overhead.md explain a line with nothing on it by mistake, because bursts fill the band
and it takes them for noise? The tables under "Where bursts fill the band". Uses the copy of the check in narrow_lines.py, which shares no
code with the program and leaves out the 40 wrong times.

    pip install numpy sgp4==2.27 skyfield==1.55
    python3 -I full_bands.py CUTS LIST...     CUTS of gj447_cut.py, LIST as in narrow_lines.py
    SEED=78 LINES=1500 ...                    other places, or fewer of them (3000 of each kind)

Two levels are compared, the check's and a second reference: the receiver's response at that place, from all three scans of the target, times the gain
of each spectrum, measured from 1627.6 to 1631.5 MHz, where hardly any bursts are. A line is explained by mistake if by the second one S/N 8 or
more, or 3 in a narrow line, is left of it in some scan. SIMULATED lines are added to the numbers of the same places, not to the files."""
import os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrow_lines as check
from narrow_lines import S, ROWS, BIN, HALF

SEED, LINES, SIZE = int(os.environ.get("SEED", 77)), int(os.environ.get("LINES", 3000)), (2 * HALF + 1) * BIN
# The tones of the note. No line lies within 5 kHz of one.
KNOWN = 1e6 * np.array([1626.465704, 1626.434102, 1626.433892, 1623.798266, 1619.361118, 1623.849070, 1623.848787, 1622.455775, 1622.553741, 1621.696801,
                        1620.937629, 1620.811392, 1620.810720, 1619.118325, 1620.852848, 1622.911023, 1624.668732])
# Green Bank's coarse channels are 187.5 / 64 MHz wide, and the first of the whole file begins at 1926.26953125 MHz. At their edges the response slopes.
inner = lambda hz: abs((1926.26953125 - hz / 1e6) / (187.5 / 64) % 1 - 0.5) < 0.4


def levels(a):
    k, c = a
    return [check.quiet(np.array(S[k][0][r, c:c + SIZE]).astype(float).reshape(-1, BIN))[0] for r in range(ROWS)]


def reference(pool):
    """Places in Hz, the response there, and the gain of each spectrum."""
    places = np.arange(0, S[0][0].shape[1] - SIZE, SIZE)
    hz = S[0][1] + S[0][2] * (places + SIZE / 2)
    places, hz = places[inner(hz)], hz[inner(hz)]
    v = np.array(pool.map(levels, [(k, c) for k in range(3) for c in places], chunksize=16)).reshape(3, -1, ROWS)
    above = (hz > 1627.6e6) & (hz < 1631.5e6)
    gain = np.median(v[:, above] / np.median(v[0, above], 1)[None, :, None], 1)
    # The seven quietest of the 48 spectra but for the first two.
    return hz[::-1], np.sort((v / gain[:, None]).transpose(1, 0, 2).reshape(len(hz), -1), 1)[::-1, 2:9].mean(1), gain


def lines(a):
    """For some empty lines, in each scan and spectrum: what `look` says, with the level of that spectrum alone and by the reference; and what can be told."""
    seed, fast = a
    rng, out = np.random.default_rng([SEED, seed, fast]), []
    while len(out) < 50:
        hz = rng.uniform(1617.9e6, 1626.4e6)
        if not inner(hz) or abs(KNOWN - hz).min() < 5e3: continue
        drift = rng.choice([-1, 1]) * (rng.uniform(0.16, 4.1) if fast else rng.uniform(0.01, 0.16))
        scans = []
        for k, (_, fch1, foff, tsamp, tstart) in enumerate(S):
            chan, steps = round((hz + drift * (tstart - S[0][4]) * 86400 - fch1) / foff), round(drift * (ROWS - 1) * tsamp / foff)
            spectra, told = check.look(k, chan, steps)
            v = np.array(spectra, float)
            truth = np.interp(fch1 + foff * (chan + steps / 2), *REFERENCE[:2]) * REFERENCE[2][k]
            scans.append(np.c_[v, truth, np.full(ROWS, told)])
        out.append(scans)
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
    return (n < ROWS) & (above < 8) & (beside < 3) & (found * np.sqrt(n / ROWS) - beside >= 3) & ((burst < 3) | (not step4))


if __name__ == "__main__":
    with Pool(4) as pool: REFERENCE = reference(pool)
    with Pool(4) as pool: both = [np.concatenate(pool.map(lines, [(s, fast) for s in range(LINES // 50)])) for fast in (0, 1)]
    for name, v in zip(("up to 0.16 Hz/s", "0.16 to 4.1 Hz/s"), both):
        level, truth, told = v[..., 4], v[..., 7], v[..., 0, 8] == 1
        fair = left(v, truth)
        right, ours = explained(fair, 10).all(1), (explained(left(v, level), 10) & told).all(1)
        wrong = ours & ~right
        most = np.sort(fair[0].max(1)[wrong])[::-1]
        print(f"{name}: {len(v)} empty lines. The reference explains {right.sum()}, the check {ours.sum()}, of these {(ours & right).sum()} rightly and {wrong.sum()} by mistake"
              f" ({wrong.mean():.2%} of all lines), with S/N left of at most {np.round(most[:3], 1)}. In {(~told).any(1).mean():.0%} of the lines the level cannot be told in some scan")
        high = np.median(level / truth, -1)[np.arange(len(v)), fair[0].argmax(1)][wrong] - 1
        print(f"   in the scan with the most left, the level of those by mistake is {high.min(initial=9):+.1%} to {high.max(initial=-9):+.1%} above the reference")
        noise = truth * v[..., 5] / v[..., 4]
        for snr in (6, 8, 10, 15, 30):
            steady = explained(left(v, level, snr * noise / np.sqrt(ROWS * v[..., 6])), snr) & told
            on = v[..., 0] == 1
            s = left(v, level, on * snr * noise * np.sqrt(ROWS / v[..., 6]) / np.maximum(on.sum(-1, keepdims=True), 1))
            print(f"   with a SIMULATED line of S/N {snr}: steady, {steady.all(1).sum()} explained; only during bursts, {(explained(s, snr) & told).all(1).sum()} explained of {(explained(s, snr, False) & told).all(1).sum()} without step 4", flush=True)
