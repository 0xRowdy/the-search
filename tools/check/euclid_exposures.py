"""The source 0.8 arcsec from heat star 8 in Euclid's nine single exposures, for docs/research/28-euclid-beside-two-heat-stars.md.

    python3 -I tools/check/euclid_exposures.py fetch DIR            # 273 MB in small pieces, one after the other, about 5 minutes
    python3 -I tools/check/euclid_exposures.py terms DIR            # how many terms the shape of a star needs, by stars left out
    python3 -I tools/check/euclid_exposures.py tests DIR 1 [TAG..]  # tests 1 to 4 with 1 term, about 15 seconds an exposure
    python3 -I tools/check/euclid_exposures.py sum   DIR 1          # all nine together

Needs numpy, scipy and astropy. Nothing is resampled: every fit is in the pixels of one exposure. What one exposure gives has a SHA-256 here.
The pictures are ESA Euclid/Euclid Consortium/NASA/DR1-2026, not for commercial use (CC BY-NC 3.0 IGO). It shares no code with the program.
"""
import csv, hashlib, math, pickle, subprocess, sys, time, warnings
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from astropy.io import fits
from astropy.wcs import WCS
from scipy.linalg import solveh_banded
from scipy.ndimage import convolve, map_coordinates, median_filter, shift
from scipy.signal import fftconvolve

warnings.filterwarnings("ignore")
EUCLID = "https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/VIS_QUAD/{}/EUC_VIS_SWL-DET-00{}-0000000__{}Z.fits"
# Visit, exposure and length (1: 561 s, 2: 90 s): when the file was made, first quadrant of star 8's detector, SHA-256 of all rows we read
EXPOSURES = {
    "2770-00-1": ("20250609T042726.371184", 140, "b03a001ffc16192c802a1875a5e44b6977881498cd488567996a84edf2df2f1d"),
    "2770-01-1": ("20250609T042733.667862", 140, "9b9087a30a907b1bb4a64c73f215a358937383f675e3ff5353b3ff5308e9cf62"),
    "2770-02-1": ("20250609T042723.982901", 140, "0b4518ab194c0f944afb24ae175ec741336f5af534fcae5512b9c4b904c753b9"),
    "2770-03-1": ("20250609T042730.493156", 140, "7cb3f06e117df50e92f18c285dc6e6d89463ca77a87ef9773470ee0da8b923f6"),
    "2828-00-1": ("20250609T083045.400994", 12, "6a6417c081d4e176b1b2c5ddd80012b9ff141e598cdfc2f056efc928054cfa3f"),
    "2827-03-1": ("20250609T080602.043494", 120, "ef5e6950f2ece3e73431b10d155d97078d8ce07ce464228c4565c2edf8a01043"),
    "2770-00-2": ("20250609T042727.128883", 140, "c586af721070a0ba3c5ae273af286b235a5f7374a0507aad2546ee19361bde73"),
    "2770-01-2": ("20250609T042806.686165", 140, "9d8ea93824ec57169474b7393b75292cc86d11138092e75b5fab2f227e0d509a"),
    "2828-00-2": ("20250609T083046.911829", 12, "0f326fb1ffdec11bed49759b4206ff0fa7128d0df85513f2a48aa67296df1a78"),
}
GAIA = ("https://irsa.ipac.caltech.edu/TAP/sync", "SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,astrometric_excess_noise "
        "FROM gaia_dr3_source WHERE CONTAINS(POINT('ICRS',ra,dec),BOX('ICRS',65.6,-57.48,0.48,0.48))=1")
STAR8, EPOCH = "4679238604089329152", 2024.565
# The layout of a file: a header, then for each of 144 quadrants light, error and flags of 2066 rows of 2048 pixels, each with a header
FIRST, HEADER, PLANE, ROW = 17280, 8640, 8640 + 16925760, 8192
BAD = sum(1 << k for k in (0, 1, 2, 3, 4, 8, 12))  # invalid, hot, cold, saturated, cosmic ray, column, saturated middle
GAIN, NOISE = 3.48, 3.3  # electrons in a unit of light, and noise of reading a pixel in electrons
HALF = 25  # a stamp is 51 pixels of 0.1 arcsec
Y, X = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
OUT = np.hypot(X, Y)
# The shape of a star: cubic splines on a grid of half a pixel, to 15 pixels from its middle
REACH = 15
MID = REACH * 2 + 4
GRID = 2 * MID + 1

# Arcsec east and north of star 8: the second object, and where the third light is when it is fitted freely
SECOND, THIRD = (-.031, -.593), (.31, -.75)
BRIGHT = .0575  # the second object's light as a share of the star's
COLOUR = {"star": 2.97, "second": .5, "third": 1.5}  # BP-RP
RADII = (0, .1, .15, .2, .25, .3, .4)  # half of the light of a disc within, arcsec
ROUND = RADII.index(.25)


def ask(url, *more):
    return subprocess.run(["curl", "--disable", "-fsSL", "--retry", "2", "--max-time", "170", "-A", "curl", *more, url], check=True, capture_output=True).stdout


def fetch(folder):
    if not (folder / "gaia.csv").exists():
        (folder / "gaia.csv").write_bytes(ask(GAIA[0], "-G", "-d", "REQUEST=doQuery", "-d", "LANG=ADQL", "-d", "FORMAT=csv", "--data-urlencode", "QUERY=" + GAIA[1]))
    rows = list(csv.DictReader((folder / "gaia.csv").read_text().splitlines()))
    number = lambda k: np.array([float(r[k] or "nan") for r in rows])
    G, colour, years = number("phot_g_mean_mag"), number("phot_bp_mean_mag") - number("phot_rp_mean_mag"), (EPOCH - 2016) / 3.6e6
    dec = number("dec") + np.nan_to_num(number("pmdec")) * years
    ra = number("ra") + np.nan_to_num(number("pmra")) * years / np.cos(np.radians(dec))
    ours = [r["source_id"] for r in rows].index(STAR8)
    for tag, (made, detector, sha) in EXPOSURES.items():
        if (folder / f"{tag}.npz").exists():
            continue
        url, sums, kept = EUCLID.format(tag[:4], tag, made), hashlib.sha256(), []
        low, high = (16.4, 20.6) if tag.endswith("1") else (15.9, 19.6)
        for q in range(detector, detector + 4):
            at = FIRST + q * 3 * PLANE
            head = fits.Header.fromstring(ask(url, "-r", f"{at}-{at + HEADER - 1}").decode("latin1"))
            x, y = WCS(head).all_world2pix(np.c_[ra, dec], 0, quiet=True).T
            here = [i for i in np.where((x > 26) & (x < 2021) & (y > 26) & (y < 2039))[0] if i == ours or low < G[i] < high]
            groups = []  # stars whose rows touch are read together
            for i in sorted(here, key=lambda i: y[i]):
                a, b = max(0, round(y[i]) - HALF), min(2065, round(y[i]) + HALF)
                if groups and a <= groups[-1][1] + 12:
                    groups[-1][1] = b
                    groups[-1][2].append(i)
                else:
                    groups.append([a, b, [i]])
            for a, b, stars in groups:
                both = []
                for plane, kind in ((0, ">f4"), (2, ">i4")):
                    start = at + HEADER + plane * PLANE + a * ROW
                    raw = ask(url, "-r", f"{start}-{start + (b - a + 1) * ROW - 1}")
                    sums.update(raw)
                    both.append(np.pad(np.frombuffer(raw, kind).reshape(-1, 2048).astype(float if plane == 0 else "i8"), HALF, constant_values=np.nan if plane == 0 else 1))
                    time.sleep(.05)
                for i in stars:
                    r, c = round(y[i]) - a, round(x[i])
                    light, flags = (p[r:r + 2 * HALF + 1, c:c + 2 * HALF + 1] for p in both)
                    kept.append((i == ours, rows[i]["source_id"], head["QUADID"], x[i] - c, y[i] - round(y[i]), G[i], colour[i], light, flags))
        if sums.hexdigest() != sha:
            sys.exit(f"{tag} is not what we read on 2026-12-31, so nothing is concluded")
        names = ("ours", "id", "quadrant", "x", "y", "G", "colour", "light", "flags")
        turn = [[head["CD1_1"], head["CD1_2"]], [head["CD2_1"], head["CD2_2"]]]
        np.savez(folder / f"{tag}.npz", turn=np.array(turn) * 3600, **{n: np.array(v) for n, v in zip(names, zip(*kept))})
        print(tag, len(kept), "stamps", flush=True)


def value(shape, dx, dy):
    """The shape at so many pixels from its middle."""
    return map_coordinates(shape, [dy * 2 + MID, dx * 2 + MID], order=3, prefilter=False, mode="constant")


def spline(t):
    a = abs(t)
    return np.where(a < 1, 2 / 3 - a * a + a ** 3 / 2, np.where(a < 2, (2 - a) ** 3 / 6, 0))


def smeared(shape, radius):
    """SIMULATED: a round exponential disc with half of its light within the radius (arcsec), as the camera would show it."""
    if not radius:
        return shape
    h = math.ceil(5 * radius / .05)
    g = np.arange(-h * 5 - 2, h * 5 + 3) / 100
    d = np.exp(-1.678 * np.hypot(g[None], g[:, None]) / radius).reshape(2 * h + 1, 5, 2 * h + 1, 5).sum((1, 3))
    return fftconvolve(np.pad(shape, h), d / d.sum(), "same")[h:-h, h:-h]


class Exposure:
    """One exposure: stamps of Gaia's stars on star 8's detector, and the shape of a star made from them."""

    def __init__(self, folder, tag):
        if not (folder / f"{tag}.npz").exists():
            sys.exit(f"{tag} is missing. Run fetch first.")
        d = np.load(folder / f"{tag}.npz")
        self.tag, self.turn, self.id, self.quadrant, self.G, self.colour, self.light = tag, d["turn"], d["id"], d["quadrant"], d["G"], d["colour"], d["light"]
        self.n, self.us, self.long, self.sub = len(self.G), int(np.where(d["ours"])[0][0]), tag.endswith("1"), np.c_[d["x"], d["y"]]
        self.range = (18.2, 20.6) if self.long else (16.3, 19.6)  # not saturated, and bright
        self.zero = 24.51642 + 2.5 * math.log10(560.52) if self.long else 24.52632 + 2.5 * math.log10(89.52)
        self.bad = ((d["flags"] & BAD) > 0) | ~np.isfinite(self.light)
        a = self.pixels(SECOND)
        for i in range(self.n):  # cosmic rays without a flag: far above all neighbours, and not the middle of a star
            s, star = np.where(np.isfinite(self.light[i]), self.light[i], 0), OUT < 3.5
            if i == self.us:
                star |= np.hypot(X - a[0], Y - a[1]) < 3
            near = median_filter(s, footprint=np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]]))
            hit = (s - near > 10 * np.sqrt(np.maximum(near, 1) / GAIN + 1)) & (s > 4 * np.maximum(near, 3)) & ~self.bad[i] & ~star
            self.bad[i] |= (convolve(hit.astype(int), np.ones((3, 3), int)) > 0) & ~star
        self.tint = np.clip(np.nan_to_num(self.colour, nan=1.5), .3, 3.2) - 1.5
        self.whole = np.array([not b[HALF - 1:HALF + 2, HALF - 1:HALF + 2].any() for b in self.bad]) & np.isfinite(self.colour)

    def pixels(self, place):
        return np.linalg.solve(self.turn, place)

    def sky(self, step):
        return self.turn @ step

    def magnitude(self, light):
        return self.zero - 2.5 * np.log10(np.maximum(light, 1e-3))

    def start(self):
        self.mask, self.fit, first = self.bad.copy(), np.zeros((self.n, 4)), []
        for i in range(self.n):
            sky = np.median(self.light[i][(OUT > 19) & ~self.bad[i]])
            c = np.where(self.bad[i] | (OUT >= 4), 0, self.light[i] - sky)
            self.fit[i] = (1.1 * c.sum(), *self.sub[i], sky)
            if self.whole[i] and c.sum() > 0 and self.G[i] < 20:
                first.append(((c * X).sum() / c.sum() - self.sub[i][0], (c * Y).sum() / c.sum() - self.sub[i][1]))
        self.off = np.median(first, 0)
        self.fit[:, 1:3] += self.off

    def shape(self, grid, colour):
        return grid[0] + (colour - 1.5) * grid[1] if len(grid) > 1 else grid[0]

    def train(self, ids, terms, rounds, grid=None, clean=True):
        """Least squares for the grid. Light, place and sky of each star are fitted again in every round. The third term is the place along the rows."""
        n = GRID * GRID
        far = np.hypot(*np.mgrid[-MID:MID + 1, -MID:MID + 1]) / 2
        size = np.maximum(np.interp(far, [0, 1, 2, 4, 8, 17], [.25, .1, .02, .003, 4e-4, 4e-5]), 1e-6).ravel()
        smooth = sp.csr_matrix((n * terms, n * terms))
        for p in range(terms):
            pick = sp.csr_matrix((np.ones(n), (np.arange(n), np.arange(n) * terms + p)), shape=(n, n * terms))
            for step in (1, GRID):
                bend = sp.diags([1., -2., 1.], [0, step, 2 * step], shape=(n - 2 * step, n), format="csr")
                w = sp.diags((1 / (size[step:n - step] * (1 if p == 0 else .15))) ** 2 * 1e-3 * len(ids))
                smooth = smooth + pick.T @ bend.T @ w @ bend @ pick
            smooth = smooth + pick.T @ sp.diags(1e-7 * len(ids) / size ** 2) @ pick
        for turn in range(rounds):
            a, b = smooth, np.zeros(n * terms)
            for i in ids:
                light, x, y, sky = self.fit[i]
                m = ~self.mask[i] & (np.hypot(X - x, Y - y) < REACH)
                dx, dy, v = X[m] - x, Y[m] - y, (self.light[i][m] - sky) / light
                model = np.maximum(v if grid is None else value(self.shape(grid, self.tint[i] + 1.5), dx, dy), 0)
                var = (np.maximum(model * light + sky, 1) / GAIN + (NOISE / GAIN) ** 2) / light ** 2 + (.01 * model) ** 2
                w = 1 / var if grid is None else (abs(v - model) < 8 * np.sqrt(var + (.03 * model) ** 2)) / var
                gx, gy = dx * 2 + MID, dy * 2 + MID
                ix, iy, by, where, what = np.floor(gx).astype(int), np.floor(gy).astype(int), (1, self.tint[i], self.sub[i][0])[:terms], [], []
                for r in range(-1, 3):
                    for c in range(-1, 3):
                        part = spline(gx - ix - r) * spline(gy - iy - c)
                        for p in range(terms):
                            where.append(((iy + c) * GRID + ix + r) * terms + p)
                            what.append(part * by[p])
                k = len(what)
                j = sp.csr_matrix((np.array(what).T.ravel(), np.array(where).T.ravel(), np.arange(0, v.size * k + 1, k)), shape=(v.size, n * terms))
                jw = j.T.multiply(w).tocsr()
                a, b = a + jw @ j, b + jw @ v
            a = sp.triu(a).tocoo()
            wide = int((a.col - a.row).max())
            band = np.zeros((wide + 1, n * terms))
            np.add.at(band, (wide + a.row - a.col, a.col), a.data)
            z = solveh_banded(band, b, overwrite_ab=True, check_finite=False)
            grid = np.array([z[p::terms].reshape(GRID, GRID) for p in range(terms)])
            grid = grid / (grid[0].sum() / 4)
            for i in ids:
                self.fit_star(i, grid)
            if clean and turn == 2:  # things beside a star do not count for its shape
                for i in ids:
                    left, var = self.left(i, grid)
                    var = var + (.03 * self.fit[i][0] * self.model(i, grid)) ** 2
                    z = convolve(np.where(self.mask[i], 0, left), np.ones((3, 3))) / np.sqrt(convolve(var, np.ones((3, 3))))
                    self.mask[i] |= convolve(((z > 6) & (OUT > 3.5) & (OUT < 14.5)).astype(int), np.ones((5, 5), int)) > 0
        return grid

    def learn(self, terms):
        """The shape from single stars. What is not a point by its own fit is thrown out."""
        self.start()
        low, high = self.range
        ids = np.array([i for i in range(self.n) if self.whole[i] and i != self.us and low < self.G[i] < high and self.bad[i][OUT < 12].mean() < .25])
        grid = self.train(ids, terms, 3, clean=False)
        for _ in range(2):
            rest = np.array([self.rest(i, grid) for i in ids])
            ids = ids[rest < max(.03, 3 * np.median(rest))]
            self.start()
            grid = self.train(ids, terms, 5)
        self.ids, self.grid, self.clean, self.best = ids, grid, self.mask.copy(), self.fit.copy()

    def without(self, drop, terms, rounds=2):
        """The shape again without these stars."""
        self.fit, self.mask = self.best.copy(), self.clean.copy()
        return self.train([i for i in self.ids if i not in drop], terms, rounds, self.grid if len(self.grid) == terms else None, clean=False)

    def model(self, i, grid):
        return value(self.shape(grid, self.tint[i] + 1.5), X - self.fit[i][1], Y - self.fit[i][2])

    def left(self, i, grid):
        model = self.fit[i][0] * self.model(i, grid) + self.fit[i][3]
        return self.light[i] - model, np.maximum(model, 1) / GAIN + (NOISE / GAIN) ** 2

    def rest(self, i, grid):
        """The part of its light that the fit misplaces within 5 pixels."""
        near = ~self.bad[i] & (np.hypot(X - self.fit[i][1], Y - self.fit[i][2]) < 5)
        return abs(self.left(i, grid)[0][near]).sum() / self.fit[i][0]

    def fit_star(self, i, grid, mask=None):
        p, shape, free = self.fit[i].copy(), self.shape(grid, self.tint[i] + 1.5), ~(self.mask[i] if mask is None else mask)
        for _ in range(4):
            m = free & (np.hypot(X - p[1], Y - p[2]) < REACH)
            x, y = X[m] - p[1], Y[m] - p[2]
            v = value(shape, x, y)
            dx, dy = ((value(shape, x - u, y - w) - value(shape, x + u, y + w)) / .1 for u, w in ((.05, 0), (0, .05)))
            model = p[0] * v + p[3]
            left, w = self.light[i][m] - model, 1 / (np.maximum(model, 1) / GAIN + (NOISE / GAIN) ** 2 + (.01 * p[0] * v) ** 2)
            w = w * (abs(left) < 8 * np.sqrt(1 / w + (.04 * p[0] * v) ** 2))
            a = np.c_[v, p[0] * dx, p[0] * dy, np.ones(v.size)]
            step = np.linalg.pinv((a.T * w) @ a) @ ((a.T * w) @ left)
            step[1:3] = np.clip(step[1:3], -.3, .3)
            p += step
        self.fit[i] = p


def joint(light, mask, shapes, start, held=(), rounds=9, weights=None):
    """Star, second object and, if there is a third shape, a third light, fitted together from 2 to 14 pixels. Start: light and place of each."""
    p, k = np.array(start, float), len(start)
    far = ~mask & (OUT > 17)
    sky = np.median(light[far]) if far.sum() > 30 else 27.
    m = ~mask & (np.hypot(X - p[0][1], Y - p[0][2]) < 14) & (np.hypot(X - p[0][1], Y - p[0][2]) >= 2)
    x, y, d = X[m], Y[m], light[m]
    free = [(j, a) for j in range(k) for a in (1, 2) if j not in held]
    error = lambda total, one, two: 1 / (np.maximum(total, 1) / GAIN + (NOISE / GAIN) ** 2 + (.015 * one) ** 2 + (.015 * two) ** 2)
    for _ in range(rounds):
        parts = [value(s, x - q[1], y - q[2]) for s, q in zip(shapes, p)]
        model = sum(q[0] * v for q, v in zip(p, parts)) + sky
        w = error(model, p[0][0] * parts[0], p[1][0] * parts[1]) if weights is None else weights[m]
        columns = [*parts, np.ones(x.size)]
        for j, a in free:
            e = (.04, 0) if a == 1 else (0, .04)
            columns.append(max(p[j][0], 1) * (value(shapes[j], x - p[j][1] - e[0], y - p[j][2] - e[1]) - value(shapes[j], x - p[j][1] + e[0], y - p[j][2] + e[1])) / .08)
        a = np.array(columns).T
        z = np.linalg.pinv((a.T * w) @ a) @ ((a.T * w) @ (d - model))
        p[:, 0] += z[:k]
        sky += z[k]
        for (j, a), step in zip(free, z[k + 1:]):
            p[j][a] += np.clip(step, -.25, .25)
    drawn = [q[0] * value(s, X - q[1], Y - q[2]) for s, q in zip(shapes, p)]
    if weights is None:  # the same weights for every fit that is compared with this one
        weights = error(np.maximum(drawn[0] + drawn[1] + sky, np.nan_to_num(light)), drawn[0], drawn[1])
    return dict(p=p, left=light - drawn[0] - drawn[1] - sky, weights=weights, chi2=float(((light - sum(drawn) - sky)[m] ** 2 * weights[m]).sum()), pixels=int(m.sum()))


def third_at(e, light, mask, shapes, two):
    """A third light of a fixed shape at a fixed place from the star: its share of the second object's light and of the star's, and the gain in chi-square."""
    p, b = two["p"], e.pixels(THIRD)
    for _ in range(2):
        start = [*p[:2], (p[1][0] * .2 if len(p) < 3 else p[2][0], *(p[0][1:3] + b))]
        three = joint(light, mask, shapes, start, held=(2,), rounds=5, weights=two["weights"])
        p = three["p"]
    return (p[2][0] / p[1][0], p[2][0] / p[0][0], two["chi2"] - three["chi2"]), three


def third_free(e, light, mask, shapes, discs, two):
    """For each size: gain in chi-square, share of the second's light and of the star's, place of the third light and of the second from the star."""
    p, out = two["p"], []
    for radius in RADII:
        three = joint(light, mask, (*shapes, discs[radius]), [*p, (p[1][0] * .2, *(p[0][1:3] + e.pixels(THIRD)))], weights=two["weights"])
        q = three["p"]
        out.append((two["chi2"] - three["chi2"], q[2][0] / q[1][0], q[2][0] / q[0][0], *e.sky(q[2][1:3] - q[0][1:3]), *e.sky(q[1][1:3] - q[0][1:3])))
    return np.array(out)


def sides(e, three, mask):
    """What is left without the third light 0.3 to 0.55 arcsec from the second object, a pixel, as a share of its light: towards the source, across, opposite, across."""
    p, b = three["p"], e.pixels(np.subtract(THIRD, SECOND))
    dx, dy = X - p[1][1], Y - p[1][2]
    quarter = (((np.arctan2(dy, dx) - np.arctan2(b[1], b[0]) + np.pi / 4) % (2 * np.pi)) // (np.pi / 2)).astype(int)
    ring = (np.hypot(dx, dy) >= 3) & (np.hypot(dx, dy) < 5.5) & ~mask
    return [three["left"][ring & (quarter == k)].mean() / p[1][0] if (ring & (quarter == k)).sum() > 3 else np.nan for k in range(4)]


def test(folder, tag, terms):
    e, rng = Exposure(folder, tag), np.random.default_rng(7)
    e.learn(terms)
    us, a, b = e.us, e.pixels(SECOND), e.pixels(THIRD)
    discs_of = lambda grid: {r: smeared(e.shape(grid, COLOUR["third"]), r) for r in RADII}
    # ours
    discs, shapes, middle = discs_of(e.grid), (e.shape(e.grid, COLOUR["star"]), e.shape(e.grid, COLOUR["second"])), e.sub[us] + e.off
    light = 10 ** (-.4 * (16.97 - e.zero))
    two = joint(e.light[us], e.bad[us], shapes, [(light, *middle), (light * BRIGHT, *(middle + a))], rounds=12)
    fixed, three = third_at(e, e.light[us], e.bad[us], (*shapes, discs[.25]), two)
    out = dict(tag=tag, quadrant=str(e.quadrant[us]), stars=len(e.ids), fixed=fixed, free=third_free(e, e.light[us], e.bad[us], shapes, discs, two), sides=sides(e, three, e.bad[us]),
               star=e.magnitude(three["p"][0][0]), second=e.magnitude(three["p"][1][0]), pairs=[], others=[])
    # other stars: in the long exposures they lose the pixels that are saturated in ours
    lost = e.bad[us] & (np.hypot(X - middle[0], Y - middle[1]) < 7) & e.long
    lose = lambda i: np.roll(lost, tuple((np.round(e.best[i][1:3]) - np.round(middle)).astype(int)[::-1]), (0, 1))
    whole = [i for i in range(e.n) if i != us and np.isfinite(e.colour[i]) and not e.bad[i][HALF - 2:HALF + 3, HALF - 2:HALF + 3].any()]
    for i in whole:
        if i not in e.ids:
            e.fit_star(i, e.grid, e.bad[i])
            e.best[i] = e.fit[i]
    red, blue = [i for i in whole if e.colour[i] > 2 and e.best[i][0] > 0], [i for i in whole if e.colour[i] < 1]
    for kind, seconds in (("blue", blue), ("red", red)):
        choice = [(i, j) for i in red for j in seconds if i != j and BRIGHT * e.best[i][0] <= 1.3 * e.best[j][0]]
        rng.shuffle(choice)
        used, chosen = {}, []
        for i, j in choice:
            if used.get(("star", i), 0) < 3 and used.get(("second", j), 0) < 3 and len(chosen) < 8:
                chosen.append((i, j))
                used["star", i], used["second", j] = used.get(("star", i), 0) + 1, used.get(("second", j), 0) + 1
        for i, j in chosen:  # a SIMULATED pair: star j made faint and laid beside star i, by whole pixels
            grid, star, other = e.without({i, j}, terms), e.best[i], e.best[j]
            discs, faint = discs_of(grid), BRIGHT * star[0] / other[0]
            move = np.round(a - (other[1:3] - star[1:3])).astype(int)[::-1]
            laid = shift(np.nan_to_num(e.light[j] - other[3]), move, order=0)
            pair = e.light[i] + faint * laid + rng.normal(size=laid.shape) * np.sqrt(np.maximum(laid, 0) * max(faint - faint ** 2, 0) / GAIN)
            mask = e.bad[i] | (shift(e.bad[j].astype(int), move, order=0) > 0) | lose(i)
            shapes = e.shape(grid, min(e.colour[i], 3.2)), e.shape(grid, COLOUR["second"] if kind == "blue" else min(e.colour[j], 3.2))
            start = [star[:3], (star[0] * BRIGHT, *(star[1:3] + a))]
            two = joint(pair, mask, shapes, start)
            fixed, three = third_at(e, pair, mask, (*shapes, discs[.25]), two)
            hidden = []
            for radius, share in ((0, .08), (0, .27), (.25, .27)):  # SIMULATED third lights
                step = rng.uniform(-.6, .6, 2)
                x, y = star[1:3] + b + step
                more = share * BRIGHT * star[0] * value(discs[radius], X - x, Y - y)
                more = pair + more + rng.normal(size=more.shape) * np.sqrt(np.maximum(more, 0) / GAIN)
                hidden.append((radius, share, e.sky(b + step), third_free(e, more, mask, shapes, discs, joint(more, mask, shapes, start))))
            out["pairs"].append(dict(kind=kind, ids=(e.id[i], e.id[j]), fixed=fixed, sides=sides(e, three, mask), hidden=hidden))
    for i in whole:
        if e.G[i] < (20.2 if e.long else 19):
            grid = e.without({i}, terms) if i in e.ids else e.grid
            p = e.best[i][:3]
            for _ in range(2):
                q = joint(e.light[i], e.bad[i] | lose(i), (e.shape(grid, e.tint[i] + 1.5), smeared(e.shape(grid, COLOUR["third"]), .25)), [p, (p[0] * .005, *(p[1:3] + b))], held=(1,), rounds=6)["p"]
                p = q[0]
            out["others"].append((e.id[i], q[1][0] / q[0][0]))
    return out


def terms(folder):
    """Each star is predicted by a shape made without it."""
    print("left-out stars: median chi-square a pixel, and of their light 4 to 11 pixels out the part that is wrong in a pixel")
    for tag in EXPOSURES:
        e, line = Exposure(folder, tag), []
        e.learn(2)
        ids = np.random.default_rng(1).permutation(e.ids)
        for n in (1, 2, 3):
            chi2, wrong = [], []
            for fold in range(3):
                grid = e.without(set(ids[fold::3]), n, 3)
                for i in ids[fold::3]:
                    e.fit_star(i, grid)
                    left, var = e.left(i, grid)
                    m = ~e.clean[i] & (np.hypot(X - e.fit[i][1], Y - e.fit[i][2]) < 14)
                    chi2.append((left ** 2 / (var + (.01 * e.fit[i][0] * e.model(i, grid)) ** 2))[m].mean())
                    m &= (OUT > 4) & (OUT < 11)
                    wrong.append(math.sqrt(max((left ** 2 - var)[m].mean(), 0)) / e.fit[i][0])
            line.append(f"{n}: {np.median(chi2):.1f} {np.median(wrong):.1e}")
        print(tag, len(ids), "stars ", "   ".join(line), flush=True)


def tests(folder, terms, *tags):
    for tag in tags or EXPOSURES:
        o = test(folder, tag, int(terms))
        pickle.dump(o, open(folder / f"tests-{terms}-{tag}.pkl", "wb"))
        print(f"{tag} quadrant {o['quadrant']}: shape from {o['stars']} stars. Star {o['star']:.2f}, second object {o['second']:.2f}. Third light {o['fixed'][0]:.3f} of the second's, {o['fixed'][1]:.4f} of the star's", flush=True)


def best_size(free):
    k = int(np.clip(free[:, 0].argmax(), 1, len(RADII) - 2))
    if free[:, 0].argmax() == 0 and free[1, 0] <= free[0, 0]:
        return 0.
    x, c = RADII[k - 1:k + 2], np.polyfit(RADII[k - 1:k + 2], free[k - 1:k + 2, 0], 2)
    return float(np.clip(-c[1] / 2 / c[0], x[0], x[2])) if c[0] < 0 else RADII[int(free[:, 0].argmax())]


def together(folder, terms):
    all_ = [pickle.load(open(folder / f"tests-{terms}-{tag}.pkl", "rb")) for tag in EXPOSURES]
    spread = lambda v: 1.4826 * np.median(abs(v - np.median(v, 0)), 0)
    gain = lambda free: free[:, 0].max() - free[0, 0]  # of the best disc over a point
    pairs = [p for o in all_ for p in o["pairs"]]
    print("exposure, quadrant: third light as a share of the second's and of the star's | most in a pair, most in another star | as a 0.25 arcsec disc at | half of its light within | disc better than point by")
    for o in all_:
        at = o["free"][ROUND]
        print(f"  {o['tag']} {o['quadrant']}: {o['fixed'][0]:.3f} {o['fixed'][1]:.4f} | {max(p['fixed'][0] for p in o['pairs']):.3f} of {len(o['pairs'])}, {max(v for _, v in o['others']):.4f} of {len(o['others'])} | "
              f"{at[3]:+.3f} {at[4]:+.3f} | {best_size(o['free']):.2f} | {gain(o['free']):.0f}, SIMULATED points at most {max(gain(h[3]) for p in o['pairs'] for h in p['hidden'] if h[0] == 0):.0f}")
    for name, v in (("share of the second's light", [o["fixed"][0] for o in all_]), ("share of the star's light", [o["fixed"][1] for o in all_]), ("half of the light within", [best_size(o["free"]) for o in all_]),
                    ("east", [o["free"][ROUND][3] for o in all_]), ("north", [o["free"][ROUND][4] for o in all_]), ("east, as a point", [o["free"][0][3] for o in all_]), ("north, as a point", [o["free"][0][4] for o in all_]),
                    ("second object, east", [o["free"][ROUND][5] for o in all_]), ("second object, north", [o["free"][ROUND][6] for o in all_])):
        print(f"  {name}: {np.mean(v):.4f}, scatter {np.std(v, ddof=1):.4f}")
    for kind in ("blue", "red"):
        v = np.array([p["fixed"][0] for p in pairs if p["kind"] == kind])
        print(f"test 1: {len(v)} SIMULATED pairs with a {kind} second star ({len({p['ids'][1] for p in pairs if p['kind'] == kind})} stars): mean share {v.mean():.3f}, scatter {spread(v):.3f}, most {v.max():.3f}")
    print("  around the second object, towards the source, across, opposite, across:", np.nanmedian([o["sides"] for o in all_], 0).round(4), "pairs", np.nanmedian([p["sides"] for p in pairs], 0).round(4))
    v = np.array([v for o in all_ for _, v in o["others"]])
    most = {n for o in all_ for n, x in o["others"] if x >= min(o["fixed"][1] for o in all_)}
    print(f"test 2: {len(v)} times one of {len({n for o in all_ for n, _ in o['others']})} other stars: median {np.median(v):.4f} of its light, scatter {spread(v):.4f}; as much as ours: {', '.join(sorted(map(str, most)))}")
    for radius, share in ((0, .08), (0, .27), (.25, .27)):
        h = [h for p in pairs for h in p["hidden"] if h[:2] == (radius, share)]
        size, k = np.array([best_size(x[3]) for x in h]), RADII.index(radius)
        got, off = np.array([x[3][k, 1] / share for x in h]), np.array([x[3][k, 3:5] - x[2] for x in h])
        print(f"test 4: {len(h)} SIMULATED {'discs' if radius else 'points'} with {share} of the second's light: half of it within {np.median(size):.2f}, 95% below {np.percentile(size, 95):.2f}, 99% below {np.percentile(size, 99):.2f}; "
              f"light found {np.median(got):.2f} ± {spread(got):.2f} of what was put in, place to {spread(off).max():.3f} arcsec")


if __name__ == "__main__":
    what, folder, *rest = sys.argv[1:]
    {"fetch": fetch, "terms": terms, "tests": tests, "sum": together}[what](Path(folder), *rest)
