"""What a bright line puts into the channels beside it, without any of our code. For docs/adr/0004 and the tests of tones close together.

    pip install numpy==2.4.0 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/close_tones.py numbers                              SIMULATED: the values that radio/search_tests.blood asks for
    python3 -I tools/check/close_tones.py skirts LEAST FROM TO SCAN.h5 ...     the skirts of the lines above S/N LEAST between two frequencies, MHz

`numbers` makes the voltage of two steady waves in noise, takes plain Fourier transforms of it as a telescope does, and gives the S/N of each channel.

`skirts` takes every line that is the brightest within 200 channels, and adds up the power beside it along the same drift. It prints that power in
units of 1/10000 of the line's, and over 1 / (pi d)^2: the most of a tone's power that a plain Fourier transform gives to a channel d channels away."""
import sys
import numpy as np

ROWS, FAR, ALONE, STEEPEST = 16, 44, 200, 60


def numbers():
    """Two waves with S/N 3000 and 100, 20 channels apart: 256 channels, 51 transforms in each of 16 spectra, as in 18.25 s of 2.79 Hz."""
    rng, n, many = np.random.default_rng(172), 256, 51 * ROWS
    t = np.arange(n * many).reshape(many, n)
    each = lambda snr: np.sqrt(snr / np.sqrt(many) / n)  # the noise has power 1 in a voltage sample and n in a channel; its mean over `many` has a spread of n / sqrt(many)
    noise = (rng.normal(size=t.shape) + 1j * rng.normal(size=t.shape)) / np.sqrt(2)
    wave = each(3000) * np.exp(2j * np.pi * 100.3 * t / n) + each(100) * np.exp(2j * np.pi * (120.1 * t / n + 0.2))
    snr = ((abs(np.fft.fft(noise + wave)) ** 2).mean(0) / n - 1) * np.sqrt(many)
    print("S/N from 12 channels below the bright tone to 32 above it:\n" + ", ".join(f"{v:.0f}" for v in snr[88:133]))


def skirts(least, lo, hi, paths):
    import h5py, hdf5plugin  # noqa: F401
    found = []
    for p in paths:
        with h5py.File(p, "r") as f:
            d = f["data"]; a, b = sorted(round((x - d.attrs["fch1"]) / d.attrs["foff"]) for x in (lo, hi))
            x = d[:ROWS, 0, a:a + (b - a) // 1024 * 1024].astype("f8")
        blocks = x.sum(0).reshape(-1, 1024)
        mid = np.median(blocks, 1)
        spread = 1.4826 * np.median(abs(blocks - mid[:, None]), 1)
        u = (x - np.repeat(mid, 1024) / ROWS) / np.repeat(np.where(spread > 0, spread, np.inf), 1024)
        moves = {s: np.round(s * np.arange(ROWS) / (ROWS - 1)).astype(int) for s in range(-STEEPEST, STEEPEST + 1)}
        best, step = np.full(u.shape[1], -np.inf), np.zeros(u.shape[1], int)
        for s, by in moves.items():
            total = sum(np.roll(u[r], -by[r]) for r in range(ROWS))
            step = np.where(total > best, s, step); best = np.maximum(best, total)
        taken = np.zeros(len(best), bool)
        for c in np.argsort(-best):
            if best[c] < least: break
            if taken[c]: continue
            taken[max(c - ALONE, 0):c + ALONE] = True
            path = c + moves[step[c]]
            if path.min() < ALONE or path.max() >= len(best) - ALONE: continue
            found.append(sum(u[r, path[r] - FAR:path[r] + FAR + 1] for r in range(ROWS)) / best[c])
    v = np.array(found); d = np.arange(1, FAR + 1)
    print(f"{len(v)} lines. Channels away; the middle line and nine of ten, below and above; the same over 1 / (pi d)^2")
    for i in d:
        q = [np.percentile(v[:, FAR + k * i], z) for z in (50, 90) for k in (-1, 1)]
        print(f"{i:3}  " + " ".join(f"{1e4 * x:8.2f}" for x in q) + "   " + " ".join(f"{x * (np.pi * i) ** 2:6.2f}" for x in q))


if len(sys.argv) > 5 and sys.argv[1] == "skirts": skirts(*map(float, sys.argv[2:5]), sys.argv[5:])
elif sys.argv[1:] == ["numbers"]: numbers()
else: sys.exit(__doc__)
