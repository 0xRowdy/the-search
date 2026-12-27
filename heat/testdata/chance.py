"""Prints the numbers heat/chance_tests.blood expects, worked out with numpy.

    uv run --no-project --with numpy==2.3.1 python -I heat/testdata/chance.py

A star of W1, W3 and W4 11.70, 11.45 and 11.35 gets a source of `stray` magnitudes at a random place within 6.5
arcseconds. A share exp(-r^2 / 4 sigma^2) of it falls under the star's point-spread function. Printed is how
often the W1 light stays within 0.5 arcseconds of the star, and that in W3 and W4 within three errors. Whether a
swarm model fits the pair is left out, so the chosen cases are ones where one does.
"""
import numpy as np

STAR = np.array([11.70, 11.45, 11.35])
SIGMA = np.array([6.1, 6.5, 12.0]) / 2.3548


def share(stray, snr, n=4_000_000):
    stray = np.array(stray)
    rng = np.random.default_rng(1)
    r = 6.5 * np.sqrt(rng.random(n))[:, None]
    ratio = 10 ** (0.4 * (STAR - stray))
    falls = ratio * np.exp(-((r / SIGMA) ** 2) / 4)
    centre = r * falls / (1 + falls)
    error = np.hypot(0.45, 1.6 * SIGMA[1:] / (snr * (1 + falls) / ratio)[:, 1:])
    noise = error * rng.standard_normal((2, n, 2))
    seen = np.hypot(centre[:, 1:] + noise[0], noise[1]) > 3 * error
    return np.mean((centre[:, 0] <= 0.5) & ~seen.any(axis=1))


for name, stray, snr in [
    ("sharp", [20.0, 7.33, 4.83], 1e6),
    ("S/N 6, bright in W1", [12.7, 7.33, 4.83], 6),
]:
    print(f"{name}: {share(stray, snr):.4f}")
