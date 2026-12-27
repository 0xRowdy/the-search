"""Prints the numbers heat/chance_tests.blood expects, worked out with numpy.

    uv run --no-project --with numpy==2.3.1 python -I heat/testdata/chance.py

A star of W1, W3 and W4 11.70, 11.45 and 11.35 gets a source of `stray` magnitudes at a random place within 6.5
arcseconds. One point fitted to the two sits where it takes up the most light: where the sum of
flux * exp(-distance^2 / 4 sigma^2) has its first peak, going from the star to the source. Printed is how often no
shift shows in W3 and W4, and how often one shows while W3 stays within 6.5 arcseconds, among all pairs. Pairs whose
W1 peak, with the star's own distance from Gaia's place added in a random direction, is more than 5.361 errors from
it are left out: the square root of -2 ln(1 - 0.9999994267). So are pairs with S/N below 3.5 in W3 or W4 (Hephaistos
II, section 4.1). Whether a swarm model fits the pair is not looked at, so the chosen cases are ones where one does.
"""
import numpy as np

STAR = np.array([11.70, 11.45, 11.35])
SIGMA = np.array([6.1, 6.5, 12.0]) / 2.3548
MATCHED = np.sqrt(-2 * np.log(1 - 0.9999994267))
R = np.linspace(0.001, 6.5, 400)


def peak(ratio, sigma):
    """Arcseconds from the star to the first peak, for each distance in R."""
    out = []
    for r in R:
        c = np.linspace(0, r, 20_001)
        light = np.exp(-(c**2) / (4 * sigma**2)) + ratio * np.exp(-((r - c) ** 2) / (4 * sigma**2))
        falls = np.flatnonzero(np.diff(light) < 0)
        out.append(c[falls[0]] if len(falls) else r)
    return np.array(out)


def share(stray, snr3, snr4, apart, error, n=2_000_000):
    rng = np.random.default_rng(1)
    r = 6.5 * np.sqrt(rng.random(n))
    ratio = 10 ** (0.4 * (STAR - np.array(stray)))
    w1, w3, w4 = [np.interp(r, R, peak(q, s)) for q, s in zip(ratio, SIGMA)]
    turn = 2 * np.pi * rng.random(n)
    near = np.hypot(w1 + apart * np.cos(turn), apart * np.sin(turn)) <= MATCHED * error
    seen, first = np.zeros(n, bool), None
    for centre, q, s, snr in ((w3, ratio[1], SIGMA[1], snr3), (w4, ratio[2], SIGMA[2], snr4)):
        signal = snr * (1 / q + np.exp(-(r**2) / (4 * s**2)))
        near &= signal >= 3.5
        e = np.hypot(0.45, 1.6 * s / signal)
        off = np.hypot(centre + e * rng.standard_normal(n), e * rng.standard_normal(n))
        first = off if first is None else first
        seen |= off > 3 * e
    return np.mean(near & ~seen), np.mean(near & seen & (first < 6.5))


for name, *case in [
    ("sharp", [20.0, 7.33, 4.83], 1e6, 1e6, 0.0, 0.05),
    ("S/N 6", [20.0, 7.33, 4.83], 6, 6, 0.0, 0.05),
    ("S/N 6, bright in W1", [13.9, 7.33, 4.83], 6, 6, 0.0, 0.05),
    ("the same, 0.2 off already", [13.9, 7.33, 4.83], 6, 6, 0.2, 0.05),
    ("sharp in W3 only", [20.0, 7.33, 4.83], 1e6, 6, 0.0, 0.05),
]:
    print(f"{name}: {share(*case)[0]:.4f} hidden, {share(*case)[1]:.4f} beside")
print(f"equal light 5 arcseconds apart, in W3: {np.interp(5.0, R, peak(1.0, SIGMA[1])):.3f}")
print(f"a fifth of the light 3 arcseconds away, in W1: {np.interp(3.0, R, peak(0.2, SIGMA[0])):.3f}")

# What one search shows if chance gives `mean` stars on average, good to `error`: made-up searches, counted.
rng = np.random.default_rng(1)
for mean, error, found in ((20.5, 2.7, 30), (3.0, 1.5, 6)):
    seen = rng.poisson(rng.gamma((mean / error) ** 2, error**2 / mean, 10_000_000))
    lo, hi = np.quantile(seen, [0.025, 0.975])
    print(f"{mean} +- {error}: 95% of searches show {lo:.0f} to {hi:.0f}, and {np.mean(seen >= found):.4f} of them {found} or more")
