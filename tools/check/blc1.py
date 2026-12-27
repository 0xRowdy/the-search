"""blc1 and two of its lookalikes, scan by scan, by brute force: an independent check of `the-search verify radio-blc1`.

    tools/cut_blc1.py http://blpd2.ssl.berkeley.edu/PKSUWL CUTS
    python3 tools/check/blc1.py CUTS

Reads the cuts, adds up the spectra along every straight line from -0.08 to 0.08 Hz/s, and prints where the
strongest line starts, near where the paper (arXiv:2111.06350) has each tone. S/N is in robust standard deviations
of the same sum over the whole cut. Needs numpy; shares no code with the program.
"""
import pathlib
import sys

import numpy as np

WIDTH, HZ, SECONDS = 2048, 128e6 / 2**25, 16.777216
# Band, MHz of its first channel, first channel of the cut, and where blc1 or its lookalike is when the first scan starts:
# 982.00241 MHz less 900 s at 0.0312 Hz/s (table 1), and 126.000305 and 144.000351 MHz below (figure 5b).
TONES = [("blc01", 704.0, 2096652, 712.001726), ("blc02", 832.0, 6291035, 856.002077), ("blc03", 960.0, 5766826, 982.002382)]


def strongest(power, mhz_0, near):
    x = power / np.median(power, axis=1, keepdims=True)
    mean = x.mean(0)
    spread = 1.4826 * np.median(np.abs(mean - np.median(mean)))
    x = (x - np.median(mean)) / spread / len(x)
    best = (0, 0, 0)
    for rate in np.arange(-0.08, 0.0801, 0.002):
        line = sum(np.roll(row, -round(rate * t * SECONDS / HZ)) for t, row in enumerate(x))
        # The tones move up by at most 270 Hz in the 139 minutes from the first scan to the last.
        at = mhz_0 + np.arange(WIDTH) * HZ / 1e6
        line[(at < near - 40e-6) | (at > near + 310e-6)] = -99
        k = int(line.argmax())
        best = max(best, (line[k], at[k], rate))
    return best


def main(folder):
    for band, start, first, near in TONES:
        print(band)
        files = sorted(pathlib.Path(folder).glob(f"{band}_*.fil"), key=lambda p: p.name.split("_2019")[1])
        for path in files:
            raw = path.read_bytes()
            rows = len(raw) // (4 * WIDTH)
            power = np.frombuffer(raw[len(raw) - rows * 4 * WIDTH :], "<f4").reshape(rows, WIDTH).astype(float)
            snr, at, rate = strongest(power, start + first * HZ / 1e6, near)
            print(f"  {path.name[6:-8]:32} {'ON ' if 'ProxCen' in path.name else 'off'} {at:.6f} MHz {rate:+.3f} Hz/s S/N {snr:.1f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
