"""Prints the numbers heat/fit_tests.blood expects, worked out with numpy and the full filter curves.

    uv run --no-project --with numpy==2.3.1 python -I heat/testdata/reference_fit.py CURVES

CURVES is a directory with the filter curves:
    RSR-W1.EE.txt to RSR-W4.EE.txt  https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec4_4h.html
    2MASS.J.dat, .H.dat, .Ks.dat    https://svo2.cab.inta-csic.es/theory/fps/ (2MASS/2MASS.J and so on)
"""
import sys

import numpy as np

PLANCK, LIGHT, BOLTZMANN, STEFAN = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8
SUN, TEN_PC = 3.828e26, 3.0856775814913673e17
# WISE: Jy at magnitude 0 for a source falling as nu^-2, and isophotal wavelength (Wright et al. 2010).
WISE = {"W1": (306.682, 3.3526), "W2": (170.663, 4.6028), "W3": (29.045, 11.5608), "W4": (8.284, 22.0883)}
# 2MASS: W cm^-2 um^-1 at magnitude 0 (Cohen et al. 2003).
TWOMASS = {"J": 3.129e-13, "H": 1.133e-13, "Ks": 4.283e-14}


def swarm_magnitude(band, kelvin):
    """Absolute magnitude of a blackbody of one solar luminosity."""
    um, response = CURVES[band]
    x = um * 1e-6
    with np.errstate(over="ignore"):
        planck = 2 * PLANCK * LIGHT**2 / x**5 / np.expm1(np.minimum(PLANCK * LIGHT / (x * BOLTZMANN * kelvin), 700))
    flux = SUN * planck / (4 * STEFAN * kelvin**4 * TEN_PC**2)
    if band in TWOMASS:
        zero = np.full_like(um, TWOMASS[band] * 1e10)
    else:
        jansky, isophotal = WISE[band]
        zero = jansky * 1e-26 * (um / isophotal) ** 2 * LIGHT / x**2
    return -2.5 * np.log10(np.trapezoid(flux * response, um) / np.trapezoid(zero * response, um))


def load(name, scale):
    table = np.loadtxt(f"{sys.argv[1]}/{name}")
    return table[:, 0] * scale, table[:, 1]


CURVES = {band: load(f"RSR-{band}.EE.txt", 1.0) for band in WISE}
CURVES |= {band: load(f"2MASS.{band}.dat", 1e-4) for band in TWOMASS}

TEMPLATES = np.array([
    [4.67, 4.99, 4.18, 3.67, 3.32, 3.27, 3.26, 3.28, 3.26, 3.27],
    [10.2, 11.4, 9.1, 7.7, 7.1, 6.85, 6.7, 6.55, 6.45, 6.35],
])
LUMINOSITY = [1.0, 0.02]
STARS = {
    "warm": [4.95, 5.2, 4.45, 3.9, 3.6, 3.5, 3.45, 3.1, -1.55, -3.4],
    "dwarf": [10.6, 11.9, 9.5, 8.2, 7.5, 7.3, 7.15, 7.0, 3.6, 0.2],
    "faint": [10.35, 11.5, 9.2, 7.8, 7.2, 6.95, 6.8, 6.6, 5.1, 2.9],
}
GRIDS = {
    "coarse": (np.linspace(100, 700, 49), np.linspace(0.1, 0.9, 17)),
    "fine": (np.linspace(10, 400, 391), np.linspace(1e-4, 0.4, 60)),
}

for grid, (kelvins, covers) in GRIDS.items():
    # No swarm shows in G, BP and RP.
    glow = np.array([[1e9] * 3 + [swarm_magnitude(b, t) for b in [*TWOMASS, *WISE]] for t in kelvins])
    models = []
    for template, luminosity in zip(TEMPLATES, LUMINOSITY):
        star = 10 ** (-0.4 * template) * (1 - covers)[:, None, None]
        swarm = 10 ** (-0.4 * glow) * luminosity * covers[:, None, None]
        models.append(-2.5 * np.log10(star + swarm))
    models = np.array(models)  # template, cover, temperature, band
    for name, star in STARS.items():
        rmse = np.sqrt(((models - np.array(star)) ** 2).mean(axis=-1))
        best = np.unravel_index(rmse.argmin(), rmse.shape)
        _, c, t = np.where(rmse <= 0.2)
        print(f"{grid} {name}: rmse {rmse.min():.5f} template {best[0]} T {kelvins[best[2]]:.2f} cover {covers[best[1]]:.5f}", end="")
        if len(t):
            print(f"; {len(t)} models, T {kelvins[t].mean():.3f} +- {kelvins[t].std():.3f}, cover {covers[c].mean():.5f} +- {covers[c].std():.5f}", end="")
        print()
