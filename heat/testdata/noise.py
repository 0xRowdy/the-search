"""Prints the numbers heat/noise_tests.blood expects, worked out with numpy and the full filter curves.

    uv run --no-project --with numpy==2.3.1 python -I heat/testdata/noise.py CURVES

CURVES is a directory with RSR-W1.EE.txt to RSR-W4.EE.txt:
https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec4_4h.html

A red dwarf that is 3.3 errors too bright at 12 micrometres shows nothing at 22 but its own light and noise. How often does noise alone
make it look like a swarm? The program draws made-up noise. This adds up the bell curve over every flux at 22 micrometres that
some model takes, in steps of 0.001 of an error, so the two share no code and no method. The swarms that come close are too cold
to show in J, H and Ks, so those bands hold the star's light alone.
"""
import sys

import numpy as np

PLANCK, LIGHT, BOLTZMANN, STEFAN = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8
SUN, TEN_PC = 3.828e26, 3.0856775814913673e17
WISE = {1: (306.682, 3.3526), 2: (170.663, 4.6028), 3: (29.045, 11.5608), 4: (8.284, 22.0883)}
# The two templates of the tests, and what the red dwarf shows: G to W3. It is the second template 0.4 fainter, but at 12 um.
TEMPLATES = np.array([
    [4.67, 4.99, 4.18, 3.67, 3.32, 3.27, 3.26, 3.28, 3.26, 3.27],
    [10.2, 11.4, 9.1, 7.7, 7.1, 6.85, 6.7, 6.55, 6.45, 6.35],
])
LUMINOSITY = [1.0, 0.02]
STAR = np.array([10.6, 11.8, 9.5, 8.1, 7.5, 7.25, 7.1, 6.95, 5.0])
OWN = 6.75
# By how many errors it is too bright at 12 um: it is seen with S/N 4, and the template gives 6.85 there
EXTRA = 4 * (1 - 10 ** (-0.4 * (6.85 - 5.0)))
# Width and middle of the noise in the errors AllWISE lists: as the program takes it, one error wider, one error higher, and with one
# error more of a move for each error at 12 um
NOISE = [(0.92, 0.055 * EXTRA), (0.94, 0.055 * EXTRA), (0.92, 0.03 + 0.055 * EXTRA), (0.92, 0.075 * EXTRA)]
CUT, LISTED, CLOSE = 3.5, 2.0, 0.2
STEP = 0.001
flux = lambda m: 10 ** (-0.4 * np.asarray(m))
bell = lambda x, width, middle: np.exp(-0.5 * ((x - middle) / width) ** 2) / width / np.sqrt(2 * np.pi)


def glow(band, kelvin):
    """Light of a blackbody of one solar luminosity at 10 pc, magnitude 0 being 1."""
    table = np.loadtxt(f"{sys.argv[1]}/RSR-W{band}.EE.txt")
    um, response = table[:, 0], table[:, 1]
    x, (jansky, isophotal) = um * 1e-6, WISE[band]
    planck = 2 * PLANCK * LIGHT**2 / x**5 / np.expm1(np.minimum(PLANCK * LIGHT / (x * BOLTZMANN * kelvin), 700))
    light = SUN * planck / (4 * STEFAN * kelvin**4 * TEN_PC**2)
    zero = jansky * 1e-26 * (um / isophotal) ** 2 * LIGHT / x**2
    return np.trapezoid(light * response, um) / np.trapezoid(zero * response, um)


kelvins, covers = np.linspace(100, 700, 49), np.linspace(0.1, 0.9, 17)
warm = np.array([[glow(b, t) for b in WISE] for t in kelvins])
taken = []
for template, luminosity in zip(TEMPLATES, LUMINOSITY):
    for cover in covers:
        light = np.tile((1 - cover) * flux(template), (len(kelvins), 1))
        light[:, 6:] += cover * luminosity * warm
        models = -2.5 * np.log10(light)
        left = 10 * CLOSE**2 - ((models[:, :9] - STAR) ** 2).sum(axis=1)
        taken += [(m[9] - np.sqrt(q), m[9] + np.sqrt(q)) for m, q in zip(models, left) if q >= 0]
print(f"{len(taken)} models take the star with some light at 22 um, from magnitude {min(a for a, _ in taken):.3f} to {max(b for _, b in taken):.3f}")


def chance(error, width, middle):
    """How often a star with this error, as a flux, is lifted over the cut and taken by a model."""
    snr = np.arange(CUT + STEP / 2, 15, STEP)
    mag = -2.5 * np.log10(snr * error)
    fits = np.zeros(len(snr), bool)
    for a, b in taken:
        fits |= (mag >= a) & (mag <= b)
    return (bell(snr, width, middle + flux(OWN) / error) * fits).sum() * STEP


def unlisted(limit, width, middle):
    """The same if WISE gave only a limit, two errors above what it saw or above nothing: which error that was has to be guessed
    from how often noise does what."""
    first = np.arange(-8, 8, 0.02) + 0.01
    total = weight = 0.0
    for n in first:
        error = (limit - flux(OWN)) / (2 + n) if n > -2 else np.inf
        if flux(OWN) / error + n <= 0:
            error = limit / 2
        elif flux(OWN) / error + n >= LISTED:
            continue
        w = bell(n, *NOISE[0])
        total, weight = total + w * chance(error, width, middle), weight + w
    return total / weight


for mag in (0.3, 1.3, 1.7):
    print(f"listed at {mag} with S/N 2.5:", " ".join(f"{chance(flux(mag) / 2.5, *n):.4e}" for n in NOISE))
for mag in (0.3, 1.3):
    print(f"no brighter than {mag}:", " ".join(f"{unlisted(flux(mag), *n):.4e}" for n in NOISE))
snr = np.arange(CUT + STEP / 2, 15, STEP)
print(f"noise beside 3 errors too much at 12 um is over the cut {(bell(snr, 0.92, 3 * 0.055)).sum() * STEP:.4e} of the time")
