"""Makes the *.k16 files in this folder from published opacity tables.

    uv run --no-project --with h5py --with numpy python -I make_tables.py INPUT... OUT_DIR

INPUT is a k-table named after its gas, such as CO2.h5, lupu_0.5_15_R10000.db for DMS and DMDS, or
opacities_photochem_0.1_250.0_R15000_v2.db for C2H6, N2O, O3 and OCS.

README.md in this folder lists the inputs with their digests and says what is changed.
"""
import io
import pathlib
import sqlite3
import sys

import numpy as np

PRESSURES = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0]  # bar
TEMPERATURES = [200, 300, 400, 600, 800, 1100, 1500]  # K
MERGE = 10  # neighbouring R = 1000 bins become one of R = 100
LN_LOW, LN_STEP = -105.0, 0.0012  # code 0 is exp(-105) cm2 per molecule, below the tables' own floor

# Bin edges of every ExoMolOP R = 1000 table, cm-1.
EDGES = 200.05979270618224 * np.exp(0.001 * np.arange(5116))
FIRST = 1425  # 12.02 um
BINS = 248  # down to 1.007 um
OUT_EDGES = EDGES[FIRST : FIRST + BINS * MERGE + 1 : MERGE]

# Eight shares of each bin, sorted by opacity: Gauss-Legendre widths, four up to 0.9 and four above.
half = np.polynomial.legendre.leggauss(4)[1] / 2
SHARES = np.concatenate([half * 0.9, half * 0.1])


def reshare(ln_k, weights):
    """Sorts samples of ln k and averages them over the eight shares. Last axis: samples, all with `weights`."""
    order = np.argsort(ln_k, axis=-1)
    ln_k = np.take_along_axis(ln_k, order, -1)
    w = weights[order]
    end = np.cumsum(w, -1)
    start = end - w
    edges = np.concatenate([[0], np.cumsum(SHARES)])
    edges[-1] = 1.0 + 1e-9
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        part = np.clip(np.minimum(end, b) - np.maximum(start, a), 0, None)
        out.append((part * ln_k).sum(-1) / part.sum(-1))
    return np.stack(out, -1)


def write(ln_k, path):
    """ln_k: (pressure, temperature, bin, share), written as little-endian 16-bit codes."""
    assert ln_k.shape == (len(PRESSURES), len(TEMPERATURES), BINS, 8)
    code = np.round((np.maximum(ln_k, LN_LOW) - LN_LOW) / LN_STEP)
    assert code.max() < 65536
    path.write_bytes(code.astype("<u2").tobytes())


def from_ktable(path):
    import h5py

    with h5py.File(path, "r") as f:
        assert np.allclose(f["bin_edges"][()], EDGES, rtol=1e-9)
        p, t = f["p"][()], f["t"][()]
        ip = [int(np.argmin(abs(np.log(p / x)))) for x in PRESSURES]
        it = [int(np.argmin(abs(t - x))) for x in TEMPERATURES]
        assert np.allclose(p[ip], PRESSURES, rtol=1e-3) and np.allclose(t[it], TEMPERATURES)
        k = f["kcoeff"][:, :, FIRST : FIRST + BINS * MERGE, :][ip][:, it]
        weights = np.tile(f["weights"][()], MERGE) / MERGE
    k = k.reshape(len(ip), len(it), BINS, -1)
    return reshare(np.log(np.maximum(k, 1e-45)), weights)


def read(blob):
    return np.load(io.BytesIO(blob), allow_pickle=False)


def from_database(path, formula, pressures=PRESSURES, temperatures=TEMPERATURES):
    """Points of a PICASO database, sorted within each bin."""
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    wave = read(db.execute("SELECT wavenumber_grid FROM header").fetchone()[0])
    query = """SELECT opacity FROM molecular WHERE molecule = ? AND abs(pressure / ? - 1) < 1e-6 AND abs(temperature - ?) < 0.01"""

    def table(p, t):
        ln_k = np.log(np.maximum(read(db.execute(query, (formula, p, t)).fetchone()[0]), 1e-45))
        bins = []
        for a, b in zip(OUT_EDGES[:-1], OUT_EDGES[1:]):
            inside = ln_k[(wave >= a) & (wave < b)]
            bins.append(reshare(inside, np.full(len(inside), 1 / len(inside))))
        return np.array(bins)

    return np.array([[table(p, t) for t in temperatures] for p in pressures])


def one_spectrum(path, formula):
    """DMS and DMDS: one laboratory spectrum, at 1 bar and near 300 K. The database repeats it for every pressure and
    temperature."""
    return np.broadcast_to(from_database(path, formula, [1.0], [300.0]), (len(PRESSURES), len(TEMPERATURES), BINS, 8))


def with_1500(path, formula):
    """This database has 1400 and 1600 K. 1500 K is halfway between them in ln k."""
    grid = from_database(path, formula, temperatures=[200, 300, 400, 600, 800, 1100, 1400, 1600])
    return np.concatenate([grid[:, :6], (grid[:, 6:7] + grid[:, 7:8]) / 2], axis=1)


def main():
    *inputs, out = map(pathlib.Path, sys.argv[1:])
    for path in inputs:
        if path.name.startswith("lupu"):
            write(one_spectrum(path, "C2H6S"), out / "DMS.k16")
            write(one_spectrum(path, "C2H6S2"), out / "DMDS.k16")
        elif path.suffix == ".db":
            for gas in ["C2H6", "N2O", "O3", "OCS"]:
                write(with_1500(path, gas), out / f"{gas}.k16")
        else:
            write(from_ktable(path), out / f"{path.stem}.k16")


if __name__ == "__main__":
    main()
