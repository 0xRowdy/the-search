"""Makes spectra.csv with TauREx 3.4.0, an independent program, to test air/model.blood against.

    uv run --no-project --python 3.11 --with taurex==3.4.0 python -I make_spectra.py KTABLES XSECS WORK > spectra.csv

KTABLES and XSECS hold ExoMolOP files named H2O.h5, CO2.h5 and CH4.h5: the k-tables that air/data/opacity/README.md lists, and
the R = 15,000 cross-sections in TauREx format from the same Zenodo records. WORK is a scratch folder.
"""
import math
import os
import subprocess
import sys

import numpy as np

K, G, U = 1.380649e-23, 6.6743e-11, 1.66053906660e-27
MASS = {"H2O": 18.010565, "CO2": 43.98983, "CH4": 16.0313}
SUN, EARTH = 6.957e8, 6.371e6
# star radius, planet radius (m), planet mass (kg), temperature (K)
K218 = (0.411 * SUN, 2.37 * EARTH, 8.92 * 5.972e24, 290.0)
L98 = (0.3155 * SUN, 1.33 * EARTH, 2.0 * 5.972e24, 550.0)
W39 = (0.939 * SUN, 1.27 * 7.1492e7, 0.281 * 1.898e27, 1050.0)
MIX_COOL = {"H2O": 1e-3, "CO2": 1e-2, "CH4": 1e-2}
MIX_HOT = {"H2O": 3e-3, "CO2": 1e-4, "CH4": 1e-6}
# name: planet, cloud top (bar), shares, with the made-up collision tables, k-tables ("k") or cross-sections ("x")
CASES = {
    "K218-H2O": (K218, 10.0, {"H2O": 1e-3}, False, "k"),
    "K218-pairs": (K218, 10.0, {"H2O": 1e-3}, True, "k"),
    "K218-mix": (K218, 10.0, MIX_COOL, False, "x"),
    "L98-CH4": (L98, 10.0, {"CH4": 1e-2}, False, "k"),
    "W39-H2O": (W39, 10.0, {"H2O": 3e-3}, False, "k"),
    "W39-mix": (W39, 10.0, MIX_HOT, False, "x"),
    "W39c-H2O": (W39, 1e-3, {"H2O": 3e-3}, False, "k"),
    "W39-H2O-x": (W39, 10.0, {"H2O": 3e-3}, False, "x"),
}


def made_up_pairs(work):
    """Bell curves in wavenumber, so nothing of HITRAN's needs to be passed on."""
    for pair, center, peak in (("H2-H2", 4200.0, 1e-44), ("H2-He", 6000.0, 3e-44)):
        with open(f"{work}/{pair}_2011.cia", "w") as f:
            for t in (200.0, 400.0, 800.0, 1500.0):
                waves = [20.0 + 5.0 * i for i in range(1997)]
                a = [max(peak * math.sqrt(t / 300) * math.exp(-(((w - center) / 800) ** 2)), 1e-60) for w in waves]
                f.write(f"{pair:>20}{waves[0]:10.3f}{waves[-1]:10.3f}{len(a):7d}{t:7.1f}{max(a):10.3E} -.999{'':28}6\n")
                f.writelines(f"{w:10.4f} {x:.6E}\n" for w, x in zip(waves, a))


def spectrum(name, ktables, xsecs, work):
    import astropy.units as unit
    from taurex.cache import CIACache, GlobalCache, OpacityCache
    from taurex.chemistry import ConstantGas, TaurexChemistry
    from taurex.cia.hitrancia import HitranCIA
    from taurex.contributions import AbsorptionContribution, CIAContribution, RayleighContribution, SimpleCloudsContribution
    from taurex.model import TransmissionModel
    from taurex.opacity.ktables.hdfktable import HDF5KTable
    from taurex.planet import Planet
    from taurex.stellar import BlackbodyStar
    from taurex.temperature import Isothermal

    class Absorption(AbsorptionContribution):
        # 3.4.0 hands k-tables a scratch array that lacks the share axis.
        def prepare(self, model, wngrid, _out=None):
            super().prepare(model, wngrid, _out=None)

    load = HDF5KTable._load_hdf_file

    def without_zeros(self, filename):
        load(self, filename)
        grid = np.maximum(self._xsec_grid, 1e-60)
        # The interpolation divides by the difference between two temperatures.
        self._xsec_grid = grid * (1 + 1e-12 * np.arange(grid.shape[1])[None, :, None, None])

    HDF5KTable._load_hdf_file = without_zeros

    (star, radius, mass, temp), cloud, shares, pairs, kind = CASES[name]
    GlobalCache()["xsec_interpolation"] = "exp"
    if kind == "k":
        GlobalCache()["opacity_method"] = "ktables"
        GlobalCache()["ktable_path"] = ktables
    else:
        OpacityCache().set_opacity_path(xsecs)
    fill = 1 - sum(shares.values())
    mu = sum(x * MASS[g] for g, x in shares.items()) + fill / 1.17 * (2.016 + 0.17 * 4.0026)
    # TauREx wants the radius at its lowest layer, 10 bar. The published one is taken to be at 0.01 bar.
    bottom = 1 / (1 / radius + K * temp / (mu * U * G * mass) * math.log(10 / 0.01))
    chemistry = TaurexChemistry(fill_gases=["H2", "He"], ratio=0.17)
    for g, x in shares.items():
        chemistry.addGas(ConstantGas(g, x))
    model = TransmissionModel(
        planet=Planet(planet_mass=mass * unit.kg, planet_radius=bottom * unit.m),
        star=BlackbodyStar(temperature=5000, radius=star * unit.m),
        temperature_profile=Isothermal(temp),
        chemistry=chemistry,
        atm_min_pressure=1e-3,
        atm_max_pressure=1e6,
        nlayers=150,
    )
    model.add_contribution(Absorption())
    model.add_contribution(RayleighContribution())
    if pairs:
        for pair in ("H2-H2", "H2-He"):
            CIACache().add_cia(HitranCIA(f"{work}/{pair}_2011.cia"))
        model.add_contribution(CIAContribution(cia_pairs=["H2-H2", "H2-He"]))
    if cloud < 10:
        model.add_contribution(SimpleCloudsContribution(clouds_pressure=cloud * 1e5))
    model.build()
    wn, depth, _, _ = model.model()
    edges = 200.05979270618224 * np.exp(1.425 + 0.01 * np.arange(249))  # those of air/data/opacity
    bins = [(wn > a) & (wn < b) for a, b in zip(edges[:-1], edges[1:])]
    return [1e6 * float(np.average(depth[s], weights=1 / wn[s])) for s in bins]


def main():
    ktables, xsecs, work = sys.argv[1:4]
    if len(sys.argv) > 4:
        # TauREx keeps its settings for the whole process, so each case has its own.
        np.savetxt(f"{work}/{sys.argv[4]}.txt", spectrum(sys.argv[4], ktables, xsecs, work))
        return
    made_up_pairs(work)
    runs = [subprocess.Popen([sys.executable, "-I", __file__, ktables, xsecs, work, n], stdout=subprocess.DEVNULL) for n in CASES]
    assert all(r.wait() == 0 for r in runs)
    got = {n: np.loadtxt(f"{work}/{n}.txt") for n in CASES}
    # Hot water differs by 72 ppm between TauREx's own two kinds of table. What the mixture adds does not.
    got["W39-mix"] += got["W39-H2O"] - got.pop("W39-H2O-x")
    print(",".join(got))
    for row in zip(*got.values()):
        print(",".join(f"{x:.2f}" for x in row))


if __name__ == "__main__":
    main()
