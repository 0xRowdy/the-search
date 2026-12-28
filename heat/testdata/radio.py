"""Expected values for heat/radio_tests.blood: where a picture at 12 micrometres shows the light of a star and a source beside it.

    python3 heat/testdata/radio.py

The program has a formula for this. Here the picture itself is made, on a grid of 0.1 arcseconds, and its centre is searched for as
SExtractor does it (XWIN). What AllWISE lists for the star is the light under the star's own shape, so the source is as bright as makes
that come out at twice the star's own.
"""
import math

SIGMA, STEP = 6.5 / 2.3548, 0.1
GRID = [i * STEP for i in range(-250, 251)]


def shape(x, y, x0):
    return math.exp(-((x - x0) ** 2 + y**2) / 2 / SIGMA**2)


def centre(far, extra):
    """Star of brightness 1 at 0, source `far` arcseconds east that adds `extra` to the star's listed light."""
    listed = lambda x0: sum(shape(x, y, 0) * shape(x, y, x0) for x in GRID[::5] for y in GRID[::5])
    source = extra * listed(0) / listed(far)
    line = [sum(shape(x, y, 0) * math.exp(-y * y / 2 / SIGMA**2) + source * shape(x, y, far) * math.exp(-y * y / 2 / SIGMA**2) for y in GRID[::5]) for x in GRID]
    at = 0.0
    for _ in range(300):
        w = [math.exp(-((x - at) ** 2) / 2 / SIGMA**2) * v for x, v in zip(GRID, line)]
        at += 2 * sum(k * (x - at) for k, x in zip(w, GRID)) / sum(w)
    return at


error = math.hypot(0.45, 1.6 * 6.5 / 2.3548 / 10)  # S/N 10
for far in (2.0, 4.0, 8.0):
    at = centre(far, 1.0)
    own = 0.5  # error of the source's place on each axis
    print(f"source {far} east: centre {at:.4f} east; 3 errors to the side {3 * math.hypot(error, at / far * own):.4f}")
