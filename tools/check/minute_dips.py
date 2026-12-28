"""The main numbers of docs/research/17-stars-that-dim-for-minutes.md: three stars in Rubin's deep fields that dim for minutes.

    python3 -I tools/check/minute_dips.py stars  ANSWERS       # each star: faint exposures, period, chance, and the light of the two stars
    python3 -I tools/check/minute_dips.py alike  ANSWERS       # what looks like them in all 16 strips, and with the nights shuffled
    python3 -I tools/check/minute_dips.py plan   ANSWERS       # what a search for such stars would find
    python3 -I tools/check/minute_dips.py places ANSWERS DIR   # where on the camera's chips the stars were
    python3 -I tools/check/minute_dips.py older  ANSWERS DIR   # star 1 in the older pictures of DECam
    python3 -I tools/check/minute_dips.py spectra DIR          # the infrared spectra of Euclid beside those of known red dwarfs

Each takes less than a minute, but for the last three if they still have to ask. It needs numpy. ANSWERS is the folder in which the
search kept the answers of Fink (data/rubin-61402). `places` asks ALeRCE, `older` NOIRLab, and `spectra` ESA and the IRTF. A good
answer is kept in DIR, so a second run asks nothing. The SHA-256 of every answer is compared with that of the note. The light curves are made here and not by the program. From rubin_dips.py come only the places on the chips, the
fetching, and the magnitude that fills a pixel.
"""
import csv, hashlib, json, math, subprocess, sys, time, urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rubin_dips as hand

ONE, TWO, THREE = 313756673090519086, 313677516795543648, 170028497739186335
# Exposures in which the star lay at the edge of a chip or stood alone among normal ones a minute away. `places` shows where.
FAILED = {
    ONE: [2026022300070],
    TWO: [2026021800056, 2026021800098, 2026022600074, 2026110600538],
    THREE: [2026022400372, 2026022400466, 2026070500868],
}
# The chip as Fink gives it (r:detector), where too few alerts of the exposure lie on it to tell.
CHIP = {2026030500064: 150, 2026022400372: 48, 2026070500868: 131}
# For the period: an exposure is in eclipse if it lost more than the first number, and out of it if less than the second.
CUT = {
    ONE: dict(g=(0.6, 0.15), r=(0.6, 0.15), i=(0.4, 0.15), z=(0.25, 0.10)),
    THREE: dict(g=(0.6, 0.15), r=(0.6, 0.15), i=(0.4, 0.15), z=(0.28, 0.20)),
}
WIDEST = 20 / 1440  # no eclipse longer than this, in days
MINUTE = 1 / 1440
# The SHA-256 of the answers behind the note. For Fink's it is that of the sorted names of the 366 files, one on each line. The name
# of each file is its own SHA-256, and the search's file url-... beside it has the address.
SUMS = {
    "Fink": "d589511efd3551e8199ec3e1a05331e048a60be97289e84385840f7d58ea92ed",
    "minutes-0.json": "37ec07b48360ad6a41374da4f68eb98526db8750be174d4a87434b94e3eba1c4",
    "minutes-30.json": "49a2dcc0fd6cd1cb5e2414d7acbd229fc3424410192e5e9fb6686e97d80eb335",
    "decam-1.csv": "6cf6a91ce6d7eb9009d0e9cd3277ff017f76722c543cc16c47196f02678b2886",
}


def same(name, data, want=None):
    """Says so if an answer is not the one behind the note. An archive may put rows in another order, so this is no error."""
    if hashlib.sha256(data).hexdigest() != (want or SUMS[name]):
        print(f"NOTE: {name} is not the answer behind the note, so numbers may differ")


# ---- the light curves


def load(folder):
    """{star: {band: arrays}} from the raw rows of forced photometry, as docs/research/10 has it: the star's light in the reference
    image, one number for each band, plus the change on the difference image. Also how blurred each exposure was, and VSX's types."""
    rows, blur, known = defaultdict(dict), defaultdict(list), {}
    paths = sorted(p for p in Path(folder).glob("*") if len(p.name) == 64)
    for path in paths:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != path.name:
            sys.exit(f"{path} is damaged: its SHA-256 is not its name")
        answer = json.loads(data) if data[:1] == b"[" else []
        if answer and "r:scienceFlux" in answer[0]:
            for r in answer:
                rows[r["r:diaObjectId"]][r["r:visit"]] = (r["r:band"], *(r["r:" + f] for f in ("midpointMjdTai", "ra", "dec", "scienceFlux", "psfFlux", "psfFluxErr")), r["r:visit"])
        else:
            for r in answer:
                x, y = r.get("r:ixxPSF"), r.get("r:iyyPSF")
                if x and y and x > 0 and y > 0:
                    blur[r["r:visit"]].append(2.3548 * math.sqrt((x + y) / 2))
                if r.get("f:xm_vsx_Type") not in (None, "", "nan", "Unknown", "Fail"):
                    known[r["r:diaObjectId"]] = r["f:xm_vsx_Type"]
    if not {ONE, TWO, THREE} <= set(rows):
        sys.exit(f"{folder} does not hold the answers of Fink with the three stars. It should be the search's folder data/rubin-61402")
    same("Fink", "".join(p.name + "\n" for p in paths).encode())
    stars = {i: curve([x for x in r.values() if None not in x and x[1] < hand.LAST]) for i, r in rows.items()}
    return stars, {v: float(np.median(x)) for v, x in blur.items()}, known


def curve(rows):
    out = {}
    if not rows:
        return out
    bands, x = np.array([r[0] for r in rows]), np.array([r[1:7] for r in rows], float)
    visits = np.array([r[7] for r in rows], np.int64)
    order = np.argsort(x[:, 0])
    bands, x, visits = bands[order], x[order], visits[order]
    ra, dec = x[-1, 1], x[-1, 2]
    off = np.hypot(((x[:, 1] - ra + 180) % 360 - 180) * math.cos(math.radians(dec)), x[:, 2] - dec) * 3600
    for band in hand.BANDS:
        k = bands == band
        if not k.any() or 10 * (np.abs(x[k, 4]) < 0.1 * x[k, 5]).sum() > 3 * k.sum():
            continue  # no difference image yet
        k &= x[:, 4] != 0
        there = k & (off <= 0.2)
        if there.sum() < 3:
            continue
        light = np.median(x[there, 3] - x[there, 4])
        k &= off <= 0.48
        usual = np.median(light + x[k, 4])
        if usual > 0:
            out[band] = dict(mag=31.4 - 2.5 * math.log10(usual), t=x[k, 0], sun=x[k, 0] + to_sun(x[k, 0], ra, dec), change=(light + x[k, 4]) / usual - 1, error=x[k, 5] / usual, visit=visits[k], off=off[k], ra=ra, dec=dec)
    return out


def to_sun(t, ra, dec):
    """Days to add to a time on Earth so that it is the time at the Sun. The Sun's place is from the low-precision formula of the
    Astronomical Almanac (section C), good to 0.01 degree, so to a tenth of a second of light time. It counts from the equinox of the
    day, which moves by 50.3 arcsec a year, and the stars' places are for that of 2000."""
    n = np.asarray(t) - 51544.5
    g = np.radians(357.528 + 0.9856003 * n)
    lon = np.radians(280.460 + 0.9856474 * n + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g) - 3.825e-5 * n)
    far, tilt = 1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2 * g), np.radians(23.439 - 4e-7 * n)
    a, d = math.radians(ra), math.radians(dec)
    along = np.cos(lon) * math.cos(d) * math.cos(a) + np.cos(tilt) * np.sin(lon) * math.cos(d) * math.sin(a) + np.sin(tilt) * np.sin(lon) * math.sin(d)
    return -along * far * 499.004784 / 86400


# ---- periods


def from_middle(t, period, middle):
    """Days from the nearest middle of an eclipse."""
    return (((t - middle) / period + 0.5) % 1 - 0.5) * period


def scan(inside, outside, shortest=0.055, longest=2.0, step=2e-6):
    """Every period for which all exposures in eclipse fall within 20 minutes, and none that is out of eclipse falls between them:
    (period, minutes that they span, shortest and longest period of that group)."""
    first, one_each = inside[0], inside[np.r_[True, np.diff(inside) > 0.02]]
    rate = np.exp(np.log(1 / longest) + step * np.arange(int(math.log(longest / shortest) / step)))
    for t in one_each[::-1]:
        turn = (t - first) * rate
        rate = rate[np.abs(turn - np.rint(turn)) < WIDEST * rate]
    turn = (inside[None] - first) * rate[:, None]
    turn -= np.rint(turn)
    low, high = (turn.min(1), turn.max(1)) if len(rate) else (rate, rate)
    k = (high - low) / rate < WIDEST
    rate, low, high = rate[k], low[k], high[k]
    between = (((outside[None] - first) * rate[:, None] - low[:, None]) % 1 < (high - low)[:, None]).sum(1)
    groups = []
    for p, wide in sorted((1 / f, (b - a) / f / MINUTE) for f, a, b, n in zip(rate, low, high, between) if n == 0):
        if groups and p / groups[-1][-1][0] - 1 < 2e-5:
            groups[-1].append((p, wide))
        else:
            groups.append([(p, wide)])
    return [(*min(g, key=lambda x: x[1]), g[0][0], g[-1][0]) for g in groups]


def shuffled(inside, outside, rng):
    """The same with each night given the date of another one, and kept whole."""
    every = np.r_[inside, outside]
    night = np.floor(every - 0.5)
    names, where = np.unique(night, return_inverse=True)
    moved = every - night + rng.permutation(names)[where]
    return np.sort(moved[: len(inside)]), np.sort(moved[len(inside) :])


def wave(light, periods, cut, skip):
    """How much of the scatter outside the eclipses is left when each band gets a wave with that period and its overtone. Measurements
    beside the star's place get a level of their own."""
    left, whole = np.zeros(len(periods)), 0.0
    for band, d in light.items():
        ok = (d["change"] > -cut[band]) & (d["change"] < 0.4) & ~np.isin(d["visit"], skip)
        beside = d["off"][ok] > 0.2
        levels = [x.astype(float) for x in (~beside, beside) if x.sum() > 5]
        keep = sum(levels) > 0
        t, y, q = d["sun"][ok][keep], d["change"][ok][keep], np.linalg.qr(np.stack([x[keep] for x in levels], 1))[0]
        y = y - q @ (q.T @ y)
        whole += y @ y
        for a in range(0, len(periods), 1000):
            w = 2 * math.pi * (t - 61200) / periods[a : a + 1000, None]
            m = np.stack([np.cos(w), np.sin(w), np.cos(2 * w), np.sin(2 * w)], 1)
            m -= (m @ q) @ q.T
            both = m @ y
            left[a : a + 1000] += y @ y - (both * np.linalg.solve(m @ m.transpose(0, 2, 1), both[..., None])[..., 0]).sum(1)
    return left / whole


def best_shape(light, period, middle, before, inside, beside, skip, widths, dp, dt):
    """The period, time, width and slope of an eclipse with a flat floor and straight sides that fit best, and the range of each:
    where the squares add up to less than 1 + 4 / (n - 4) times the least."""
    t, y = [], []
    for band, d in light.items():
        near = (np.abs(from_middle(d["sun"], period, middle)) < 14 * MINUTE) & ~np.isin(d["visit"], skip)
        lost = d["change"] / np.where(d["off"] > 0.2, beside, 1.0)
        t.append(d["sun"][near])
        y.append(np.clip((before[band] + lost[near] - inside[band]) / (before[band] - inside[band]), 0, 1))
    t, y, tried = np.concatenate(t), np.concatenate(y), []
    for p in period + np.arange(-40, 41) * dp:
        for m in middle + np.arange(-30, 31) * dt:
            away = np.abs(from_middle(t, p, m)) / MINUTE
            for width in widths:
                for slope in (0.5, 0.8, 1.2, 1.6, 2.0, 2.6):
                    r = np.clip((away - (width - slope) / 2) / slope, 0, 1) - y
                    tried.append((r @ r, p, m, width, slope))
    tried = np.array(tried)
    best = tried[tried[:, 0].argmin()]
    ok = tried[tried[:, 0] <= best[0] * (1 + 4 / (len(y) - 4))]
    return best[1:], ok[:, 1:].min(0), ok[:, 1:].max(0)


# ---- the light of each of the two stars

# White dwarfs with a hydrogen surface and log g = 8: temperature, absolute g, then FUV-g, NUV-g, g-r, r-i, i-z (GALEX and SDSS, AB).
# https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_DA of 2026-05-01 (Bedard et al. 2020, ApJ 901, 93, and others).
WHITE = """9000 12.60 5.08 1.18 0.00 -0.09 -0.15;9500 12.39 4.41 1.03 -0.03 -0.12 -0.17;10000 12.19 3.81 0.91 -0.06 -0.14 -0.19
11000 11.86 2.41 0.69 -0.12 -0.18 -0.23;12000 11.63 1.35 0.50 -0.17 -0.21 -0.25;13000 11.48 0.58 0.34 -0.21 -0.24 -0.27
15000 11.18 0.00 0.08 -0.27 -0.27 -0.28;16000 11.05 -0.19 -0.03 -0.30 -0.28 -0.29;17000 10.93 -0.35 -0.14 -0.32 -0.29 -0.30
20000 10.60 -0.76 -0.41 -0.37 -0.31 -0.31"""
# Red dwarfs: absolute g, r, i, z (SDSS). Kraus & Hillenbrand 2007, AJ 134, 2340 (arXiv:0708.2719), Table 5.
RED = {"M2": (11.36, 9.76, 8.73, 8.15), "M3": (12.37, 10.77, 9.44, 8.74), "M4": (13.55, 11.99, 10.48, 9.64), "M5": (15.22, 13.67, 11.76, 10.71), "M6": (16.56, 14.99, 12.98, 11.88)}
# GALEX's FUV and NUV (GR5, VizieR II/335) and Gaia DR3's parallax with its error, in thousandths of an arcsec.
OTHER = {ONE: (18.80, 19.16, 1.406, 0.259), TWO: (19.18, 19.47, 1.747, 0.157), THREE: (None, 21.05, 2.573, 0.355)}


def mag(share, whole):
    return whole - 2.5 * math.log10(share)


def split(light, period, middle, floor, edge, skip, cut):
    """For each band: the light just before the eclipse, how much of it goes, and how much stays, as shares of the usual light. Outside
    the eclipse the light is a wave with one overtone, so the level before it is that of the wave at the middle of the eclipse."""
    out = {}
    for band, d in light.items():
        away = np.abs(from_middle(d["sun"], period, middle)) / MINUTE
        deep = away < floor
        ok = (deep | ((away > edge) & (d["change"] > -cut) & (d["change"] < 0.4))) & ~np.isin(d["visit"], skip) & (d["off"] < 0.2)
        if not (deep & ok).any():
            continue
        w, y = 2 * math.pi * (d["sun"][ok] - middle) / period, 1 + d["change"][ok]
        m = np.column_stack([np.ones(ok.sum()), deep[ok], np.cos(w), np.sin(w), np.cos(2 * w), np.sin(2 * w)])
        s = np.linalg.lstsq(m, y, rcond=None)[0]
        spread = np.sqrt(((y - m @ s) ** 2).sum() / max(1, len(y) - 6))
        cover = np.linalg.pinv(m.T @ m) * spread**2
        level = np.array([1, 0, 1, 0, 1, 0])
        stays = level + np.array([0, 1, 0, 0, 0, 0])
        out[band] = (level @ s, -s[1], math.sqrt(cover[1, 1]), stays @ s, math.sqrt(stays @ cover @ stays), int((deep & ok).sum()), np.hypot(s[2], s[3]), np.hypot(s[4], s[5]), s[4], math.sqrt(cover[4, 4]))
    return out


def two_stars(i, light, parts):
    blue, red = {}, {}
    for band, (level, goes, e1, stays, e2, n, once, twice, *_) in parts.items():
        blue[band], red[band] = (mag(goes, light[band]["mag"]), 1.086 * e1 / goes), (mag(max(stays, 1e-3), light[band]["mag"]), 1.086 * e2 / max(stays, 1e-3))
        print(f"   {band}: {n} at the floor; {100 * goes / level:.1f}% of the light goes; the star that is hidden has {blue[band][0]:.2f} ± {blue[band][1]:.2f}, the other {red[band][0]:.2f} ± {red[band][1]:.2f};"
              f" outside, a wave of {100 * once:.1f}% once a turn and {100 * twice:.1f}% twice")
    compare(i, blue, red)


def compare(i, blue, red):
    far, near, parallax, error = OTHER[i]
    away = 5 * math.log10(1000 / parallax) - 5
    colours = lambda x, pairs: {a + "-" + b: x[a][0] - x[b][0] for a, b in pairs if a in x and b in x}
    seen = {"FUV-g": far - blue["g"][0] if far else None, "NUV-g": near - blue["g"][0], **colours(blue, ("gr", "ri", "iz"))}
    print("   hidden star:", ", ".join(f"{k} {v:.2f}" for k, v in seen.items() if v is not None), f"; absolute g {blue['g'][0] - away:.1f} ({1000 / parallax:.0f} parsecs, {1000 / (parallax + error):.0f} to {1000 / (parallax - error):.0f})")
    fits = []
    for line in WHITE.replace("\n", ";").split(";"):
        t, m, *c = map(float, line.split())
        model = dict(zip(("FUV-g", "NUV-g", "g-r", "r-i", "i-z"), c))
        error_of = {"g-r": "gr", "r-i": "ri", "i-z": "iz"}
        spread = lambda k: 0.2 if k not in error_of else math.sqrt(0.05**2 + sum(blue[b][1] ** 2 for b in error_of[k]))
        fits.append((sum(((v - model[k]) / spread(k)) ** 2 for k, v in seen.items() if v is not None), t, m, model))
    _, t, m, model = min(fits, key=lambda x: x[0])
    print(f"   nearest white dwarf (log g 8): {t:.0f} K,", ", ".join(f"{k} {model[k]:.2f}" for k, v in seen.items() if v is not None), f"; absolute g {m:.1f}")
    print("   other star:", ", ".join(f"{k} {v:.2f}" for k, v in colours(red, ("ri", "iz")).items()), ", ".join(f"absolute {b} {red[b][0] - away:.1f}" for b in "riz" if b in red))
    print("   red dwarfs:", "; ".join(f"{k} r-i {r - j:.2f}, i-z {j - z:.2f}, absolute i {j:.1f}, z {z:.1f}" for k, (_, r, j, z) in RED.items()))


def pulled(q, fill, darker, limb, n=24):
    """Half the height of the wave twice a turn of a star that its companion pulls out of shape, as a share of its own light when it
    stands in front. q: its mass over the other one's. fill: its size, as a share of the size from which it loses gas. Its light goes as
    gravity to the power `darker`, and falls by `limb` toward its rim. The orbit is seen from 85 degrees."""
    pot = lambda x, y, z: q / np.sqrt(x * x + y * y + z * z) + 1 / np.sqrt((x - 1) ** 2 + y * y + z * z) + (1 + q) / 2 * ((x - 1 / (1 + q)) ** 2 + y * y)
    line = np.linspace(0.05, 0.95, 90001)
    neck = line[pot(line, 0, 0).argmin()]
    up, round_ = np.meshgrid((np.arange(n) + 0.5) * math.pi / n, (np.arange(2 * n) + 0.5) * math.pi / n, indexing="ij")
    a, b, c, w = np.sin(up) * np.cos(round_), np.sin(up) * np.sin(round_), np.cos(up), np.sin(up)

    def surface(level):
        low, high = np.full(a.shape, 1e-3), np.full(a.shape, neck)
        for _ in range(40):
            mid = (low + high) / 2
            inside = pot(mid * a, mid * b, mid * c) > level
            low, high = np.where(inside, mid, low), np.where(inside, high, mid)
        return low

    size = lambda r: ((r**3 * w).sum() / w.sum()) ** (1 / 3)
    low, high = pot(neck, 0, 0), 20 * pot(neck, 0, 0)
    r = surface(low)
    want = fill * size(r)
    for _ in range(30 if fill < 1 else 0):
        r = surface((low + high) / 2)
        low, high = ((low + high) / 2, high) if size(r) > want else (low, (low + high) / 2)
    x, y, z = r * a, r * b, r * c
    far = ((x - 1) ** 2 + y * y + z * z) ** 1.5
    pull = np.array([-q * x / r**3 - (x - 1) / far + (1 + q) * (x - 1 / (1 + q)), -q * y / r**3 - y / far + (1 + q) * y, -q * z / r**3 - z / far])
    g = np.sqrt((pull**2).sum(0))
    out = -pull / g
    bright = g**darker * r * r * w / (out[0] * a + out[1] * b + out[2] * c)
    turn, tilt = 2 * math.pi * np.arange(40) / 40, math.radians(85)
    seen = []
    for p in turn:
        mu = -out[0] * math.sin(tilt) * math.cos(p) + out[1] * math.sin(tilt) * math.sin(p) + out[2] * math.cos(tilt)
        seen.append(np.where(mu > 0, bright * mu * (1 - limb + limb * mu), 0).sum())
    return -2 * (np.cos(2 * turn) @ seen) / 40 / seen[0]


def list_faint(light, skip, cut):
    every = sorted((t, b, c, int(v)) for b, d in light.items() for t, c, v in zip(d["t"], d["change"], d["visit"]))
    group = []
    for t, b, c, v in every + [(9e9, "", 0, 0)]:
        if group and t - group[-1][0] > 0.02:
            if any(x[2] < -cut for x in group):
                print(f"   {group[0][0]:.4f}:", " ".join(f"{x[1]}{100 * x[2]:+.0f}{'(failed)' if x[3] in skip else ''}" for x in group if x[2] < -cut))
            group = []
        group.append((t, b, c, v))


def stars(folder):
    light, blur, _ = load(folder)
    rng = np.random.default_rng(17)
    setup = {
        ONE: (dict(g=0.12, r=0.12, i=0.12, z=0.10), dict(g=0.966, r=0.925, i=0.915, z=0.937), dict(g=0.0, r=0.143, i=0.445, z=0.674), 1.0, np.arange(12.4, 14.7, 0.2), 1e-7, 5e-5, (5.2, 7.7)),
        THREE: (dict(g=0.12, r=0.12, i=0.20, z=0.22), dict(g=0.97, r=1.0, i=0.97, z=0.95), dict(g=0.0, r=0.163, i=0.525, z=0.67), 0.68, np.arange(7.6, 10.5, 0.2), 5e-8, 1e-4, (3.5, 5.2)),
    }
    for i, (cut, before, inside, beside, widths, dp, dt, (floor, edge)) in setup.items():
        mine, skip = light[i], FAILED[i]
        print(f"\nLSST {i}:", ", ".join(f"{b} {d['mag']:.2f} ({len(d['t'])})" for b, d in mine.items()))
        list_faint(mine, skip, 0.22)
        get = lambda side: np.sort(np.concatenate([d["sun"][(d["change"] < -CUT[i][b][0] if side else d["change"] > -CUT[i][b][1]) & ~np.isin(d["visit"], skip)] for b, d in mine.items()]))
        dark, normal = get(True), get(False)
        found = scan(dark, normal)
        print(f"   {len(dark)} exposures in eclipse, {len(normal)} out of it. Periods from 0.055 to 2 days that fit:", "; ".join("%.6f d (%.6f to %.6f)" % (p, a, b) for p, _, a, b in found))
        rounds = [len(scan(*shuffled(dark, normal, rng))) for _ in range(400)]
        print(f"   nights shuffled: some period fits in {sum(n > 0 for n in rounds)} of {len(rounds)} rounds")
        single = [t for t, b, v in ((t, b, v) for b, d in mine.items() for t, v in zip(d["sun"], d["visit"])) if v == 2026110400040] if i == THREE else []
        if single:
            fewer = dark[np.abs(dark - single[0]) > 1e-6]
            rounds = [len(scan(*shuffled(fewer, normal, rng))) for _ in range(200)]
            print("   without the one in g on MJD 61349.08:", "; ".join("%.6f d" % x[0] for x in scan(fewer, normal)), f"; shuffled, some period fits in {sum(n > 0 for n in rounds)} of {len(rounds)}")
        period = found[0][0]
        own = wave(mine, period * (1 + np.arange(-6, 7) * 4e-6), cut, skip).min()
        # Every period from 0.055 to 2 days, so close together that the overtone moves by less than a quarter of a turn in 312 days.
        grid = 1 / np.arange(0.5, 1 / 0.055, 1 / (8.0 * 312))
        left = wave(mine, grid, cut, skip)
        others = np.min([np.abs(grid / (period * k) - 1) for k in (0.5, 1, 2)], 0) > 0.005  # neighbours, half and twice are no other periods
        print(f"   the light outside the eclipses: a wave with that period leaves {own:.3f} of the scatter; of {len(grid)} periods without a gap the best is {grid[left.argmin()]:.5f} d,"
              f" the best that is not its half or twice {grid[others][left[others].argmin()]:.5f} d with {left[others].min():.4f}, a usual one leaves {np.median(left):.2f}")
        if i == THREE:
            shares = [math.exp(-(0.48**2) / (4 * (blur[v] / 2.3548) ** 2)) for v in mine["g"]["visit"] if v in blur and 2026022400450 <= v <= 2026022400460]
            print(f"   on MJD 61096 it was measured 0.48 arcsec beside its place, where {100 * np.median(shares):.0f}% of a change is seen")
        middle = dark[0] + np.median(from_middle(dark, period, dark[0]))
        middle += round((dark.mean() - middle) / period) * period
        best, low, high = best_shape(mine, period, middle, before, inside, beside, skip, widths, dp, dt)
        print("   best eclipse: period %.7f d (%.7f to %.7f), middle at the Sun MJD %.5f (%.5f to %.5f), %.1f min wide (%.1f to %.1f), sides of %.1f min" % (*(x for k in range(3) for x in (best[k], low[k], high[k])), best[3]))
        white, red = 0.6, 0.23 if i == ONE else 0.16  # masses in Suns: a usual white dwarf, and an M4 and an M5 dwarf
        wide = (((white + red) * (best[0] / 365.25) ** 2) ** (1 / 3)) * 215.03  # radii of the Sun
        share = lambda minutes: math.sin(math.pi * minutes * MINUTE / best[0])
        q = (red / white) ** (1 / 3)
        lobe = 0.49 * q**2 / (0.6 * q**2 + math.log(1 + q))  # Eggleton 1983, ApJ 268, 368, Eq. 2
        print(f"   the two are {wide:.2f} radii of the Sun apart; to last so long, the radius of the star in front is at least {wide * share(best[2]):.2f} ({wide * share(low[2]):.2f} to {wide * share(high[2]):.2f}); from {wide * lobe:.2f} it loses gas to the other")
        parts = split(mine, best[0], best[1], floor, edge, skip, 0.3)
        two_stars(i, mine, parts)
        if i == THREE:
            # Light goes as temperature to the power 10.6 in i and 6.5 in z: M4 against M5 in RED, with the radii and temperatures of
            # Pecaut & Mamajek (0.274 and 0.196 Suns, 3210 and 3060 K). Temperature goes as gravity to the power 0.08 in stars that boil
            # all through (Lucy 1967, ZA 65, 89), and at most 0.25 (von Zeipel 1924). The rim's darkening of 0.6 and 0.5 is assumed.
            for b, power, limb in ("i", 10.6, 0.6), ("z", 6.5, 0.5):
                stays, e2, wave2, error = parts[b][3], parts[b][4], parts[b][8], parts[b][9]
                print(f"   {b}: the wave twice a turn is {-100 * wave2 / stays:.1f} ± {100 * math.hypot(error, wave2 * e2 / stays) / stays:.1f}% of the red star's light, faintest at the eclipse. A star pulled out of shape gives, if it fills",
                      "; ".join(f"{100 * f:.0f}% of the size from which it loses gas, {100 * pulled(red / white, f, 0.08 * power, limb):.1f}% (at most {100 * pulled(red / white, f, 0.25 * power, limb):.1f}%)" for f in (1, 0.95, 0.9, 0.8)))
            for b, d in mine.items():
                away = from_middle(d["sun"], best[0], best[1]) / MINUTE
                print(f"   {b}, minutes from the middle:", " ".join(f"{away[k]:+.1f}:{100 * d['change'][k]:+.0f}%" for k in np.argsort(away) if abs(away[k]) < 6))
    star_two(light[TWO], light)


# ---- star 2, of which only two eclipses were seen


def hidden(s):
    """The share of a disc that a straight edge hides which is s radii past its middle."""
    s = np.clip(s, -1, 1)
    return 0.5 + (s * np.sqrt(1 - s * s) + np.arcsin(s)) / math.pi


def star_two(light, every):
    print(f"\nLSST {TWO}:", ", ".join(f"{b} {d['mag']:.2f} ({len(d['t'])})" for b, d in light.items()))
    list_faint(light, FAILED[TWO], 0.05)
    g = light["g"]
    ok = ~np.isin(g["visit"], FAILED[TWO])
    t, y = g["sun"][ok], 1 + g["change"][ok]
    # The time between the two is read off the way out, at a loss of 71%, which both show.
    out = (t > 61091.0745) & (t < 61091.078)
    at = np.interp(1 - 0.71, y[out], t[out])
    late = t[(t > 61096.0749) & (t < 61096.0755)][0]
    apart, middle, floor = late - at, 61096.07296, 0.145
    third = light["i"]["sun"][light["i"]["visit"] == 2026122600136][0]  # 23% faint in i, alone on its night
    print(f"   the two eclipses are {apart:.5f} days apart; the exposure in i comes {(third - middle) / apart:.4f} times that after the second")
    spread = lambda d: 148.26 * np.median(np.abs(d["change"] - np.median(d["change"])))
    alike = [spread(c["g"]) for i, c in every.items() if i != TWO and "g" in c and abs(c["g"]["mag"] - light["g"]["mag"]) < 0.25]
    print(f"   in g it scatters by {spread(light['g']):.1f}%, and {len(alike)} stars within 0.25 magnitudes of it by {np.median(alike):.1f}%, the middle one. The survey states an error of {100 * np.median(light['g']['error']):.1f}%")
    near = np.minimum(np.abs(t - middle), np.abs(t - middle + apart)) < 0.012
    t, y = t[near], y[near]
    big, sun, radius = 6.674e-11, 1.989e30, 6.957e8
    parts = np.linspace(-15, 15, 5) / 86400  # an exposure lasts 30 seconds
    SURE = 3e-4  # days, how well the time between the two eclipses is known at worst
    for turns in range(1, 40):
        clear = []
        for period in (third + np.arange(-5, 5.1, 0.25) * MINUTE - middle) / (61 * turns):  # that exposure is at most 5 minutes from a middle
            if abs(period * turns - apart) > SURE:
                continue
            wrong = 0
            for band, share in dict(g=0.86, r=0.62, i=0.28, z=0.14).items():  # a quarter of the loss expected in each band would show
                d = light[band]
                wrong += ((np.abs(from_middle(d["sun"], period, middle)) < 3.5 * MINUTE) & (d["change"] > -share / 4)).sum()
            clear += [period] if not wrong else []
        if not clear:
            continue
        period, tries = float(np.median(clear)), []
        for white in (0.011, 0.013, 0.016, 0.020):
            for red in (0.25, 0.28, 0.31, 0.34, 0.37, 0.40):
                for mass in (0.75, 0.9, 1.05):
                    wide = (big * mass * sun * (period * 86400) ** 2 / 4 / math.pi**2) ** (1 / 3) / radius
                    for chord in np.linspace(0, 1, 26):
                        low = red * math.sqrt(1 - chord**2)
                        for m in middle + np.array([-3e-4, 0, 3e-4]):
                            for p in period + np.array([-2e-4, 0, 2e-4]) / turns:
                                angle = 2 * math.pi * (t[:, None] + parts - m) / p
                                far = np.hypot(wide * np.sin(angle), low * np.cos(angle))
                                r = 1 - (1 - floor) * hidden((red - far) / white).mean(1) - y
                                tries.append((math.sqrt(np.mean(r * r)), white, red, low / red))
        waves = []  # the wave of a red star that is stretched, faint at the eclipses
        for band in "riz":
            d = light[band]
            k = np.abs(d["change"]) < 0.06
            w = 2 * math.pi * (d["sun"][k] - middle) / period
            m = np.column_stack([np.ones(k.sum()), np.cos(2 * w), np.sin(2 * w), np.cos(w), np.sin(w)])
            waves.append(-100 * np.linalg.lstsq(m, d["change"][k], rcond=None)[0][1])
        wide = (big * 0.9 * sun * (period * 86400) ** 2 / 4 / math.pi**2) ** (1 / 3) / radius
        misfit, white, red, low = min(tries)
        print(f"   {turns:2} turns, {min(clear):.5f} to {max(clear):.5f} d: best shape is off by {100 * misfit:.1f}% of the light (white dwarf {white} and red dwarf {red} of the Sun's radius, passing at {low:.2f});"
              f" wave twice a turn in r, i, z {' '.join('%+.1f%%' % x for x in waves)}, expected about {100 * 1.4 * 2 * (0.3 / wide) ** 3:.1f}%;"
              f" any other moment fits the exposure in i as well in at most {100 * 2 * (5 * MINUTE + 61 * SURE) / period:.0f} of 100 cases")
    rows = [tuple(map(float, x.split())) for x in WHITE.replace("\n", ";").split(";")]
    blue = mag(1 - floor, light["g"]["mag"])
    row = min(rows, key=lambda x: (OTHER[TWO][0] - blue - x[2]) ** 2 + (OTHER[TWO][1] - blue - x[3]) ** 2)
    away = 5 * math.log10(1000 / OTHER[TWO][2]) - 5
    hot = dict(g=blue, r=blue - row[4], i=blue - row[4] - row[5], z=blue - row[4] - row[5] - row[6])
    print(f"   hidden star: g {blue:.2f}, absolute {blue - away:.1f}; GALEX fits a white dwarf of {row[0]:.0f} K (absolute g {row[1]:.1f}). With its colours the other star is", end=" ")
    rest = {b: -2.5 * math.log10(10 ** (-0.4 * light[b]["mag"]) - (10 ** (-0.4 * hot[b]))) for b in "griz"}
    print(", ".join(f"{b} {m:.2f}" for b, m in rest.items()), f"; r-i {rest['r'] - rest['i']:.2f}, i-z {rest['i'] - rest['z']:.2f}, absolute i {rest['i'] - away:.1f}")
    print("   so an eclipse should take", ", ".join(f"{100 * 10 ** (-0.4 * (hot[b] - light[b]['mag'])):.0f}% in {b}" for b in "griz"))


# ---- all 16 strips


def bright_limit():
    """Half a magnitude fainter than the star that fills a pixel in images of 0.7 arcsec."""
    return {b: hand.limit(b, 0.7) + 0.5 for b in hand.BANDS}


def series(light, only_faint):
    """(star, band, time, loss, block, night) for each star and band. A block ends where more than 15 minutes pass."""
    full, out = bright_limit(), []
    for i, bands in light.items():
        for b, d in bands.items():
            k = d["error"] < 0.1
            if k.sum() < 3 or only_faint and d["mag"] < full[b]:
                continue
            t = d["t"][k]
            out.append((i, b, t, d["change"][k], d["error"][k], np.cumsum(np.r_[0, np.diff(t) > 15 * MINUTE]), np.floor(t - 0.5)))
    return out


def runs(curves, cut, need, short, rng=None):
    """Stars that lose more than `cut` in `need` or more exposures of one band in a row. `short`: normal light (a loss under 10%) within an
    hour before or after. With `rng` the exposures of each night are put in another order."""
    found = defaultdict(list)
    for i, b, t, x, e, block, night in curves:
        low = (x < -cut) & (x < -5 * e)
        if low.sum() < need:
            continue
        if rng is not None:
            order = np.arange(len(t))
            for u in np.unique(night[low]):
                k = np.nonzero(night == u)[0]
                order[k] = rng.permutation(k)
            x, low = x[order], low[order]
        k = np.nonzero(low)[0]
        for r in np.split(k, np.nonzero((np.diff(k) > 1) | (np.diff(block[k]) > 0))[0] + 1):
            a, z = r[0], r[-1]
            back = ((x[:a] > -0.1) & (t[a] - t[:a] < 1 / 24)).any() or ((x[z + 1 :] > -0.1) & (t[z + 1 :] - t[z] < 1 / 24)).any()
            if len(r) >= need and (back or not short):
                found[i].append((b, t[a], len(r), x[r]))
    return found


def alike(folder):
    light, _, known = load(folder)
    rng, names = np.random.default_rng(18), {ONE: "1", TWO: "2", THREE: "3"}
    print(f"{len(light)} stars, {sum(len(d['t']) for c in light.values() for d in c.values())} measurements")
    for only_faint in False, True:
        curves = series(light, only_faint)
        print("\nOnly bands in which no pixel can be full" if only_faint else "\nAll bands")
        for cut, need, short in ((0.5, 3, False), (0.5, 3, True), (0.5, 4, True), (0.3, 3, True), (0.3, 4, True), (0.2, 4, True)):
            found = runs(curves, cut, need, short)
            mixed = [runs(curves, cut, need, short, rng) for _ in range(25)]
            print(f"   {need} or more in a row over {100 * cut:.0f}%{', normal within an hour' if short else ''}: {len(found)} stars, {sum(i not in known for i in found)} of them not in VSX;"
                  f" nights shuffled {np.mean([len(m) for m in mixed]):.1f}, without the three {np.mean([len(set(m) - set(names)) for m in mixed]):.1f}, and without VSX's {np.mean([len(set(m) - set(names) - set(known)) for m in mixed]):.1f}")
            if len(found) < 12 and need == 3 or only_faint and cut == 0.3 and need == 3:
                for i, r in found.items():
                    b, t, n, x = max(r, key=lambda q: q[2])
                    print(f"      {i} {'(star ' + names[i] + ')' if i in names else ''} {known.get(i, 'not in VSX')}, {b} {light[i][b]['mag']:.1f}, MJD {t:.3f}, {n} in a row: {' '.join(f'{100 * y:.0f}' for y in x[:9])}")
    print("\nThe rule of the plan: rows over all bands together in which no pixel can be full")
    together = defaultdict(list)
    for i, b, t, x, e, *_ in series(light, True):
        together[i].append(np.stack([t, x, e]))
    curves = []
    for i, x in together.items():
        t, x, e = (x := np.concatenate(x, 1))[:, np.argsort(x[0])]
        curves.append((i, "all", t, x, e, np.cumsum(np.r_[0, np.diff(t) > 15 * MINUTE]), np.floor(t - 0.5)))
    for need in 3, 4:
        found, mixed = runs(curves, 0.5, need, True), [runs(curves, 0.5, need, True, rng) for _ in range(100)]
        print(f"   {need} or more in a row over 50%, normal within an hour: {len(found)} stars, {', '.join(names.get(i) and 'star ' + names[i] or f'{i} {known.get(i, chr(63))}' for i in found)};"
              f" nights shuffled {np.mean([len(m) for m in mixed]):.2f}, without the three and VSX's {np.mean([len(set(m) - set(names) - set(known)) for m in mixed]):.2f}")
    print("\nStars with the colours of a white dwarf and a red dwarf together (g-r < 0.4, r-i > 0.2, i-z > 0.25)")
    for i, c in light.items():
        m = {b: c[b]["mag"] for b in "griz" if b in c}
        if len(m) == 4 and m["g"] - m["r"] < 0.4 and m["r"] - m["i"] > 0.2 and m["i"] - m["z"] > 0.25:
            print(f"   {i} {'(star ' + names[i] + ')' if i in names else ''}", ", ".join(f"{b} {x:.1f}" for b, x in m.items()), "; scatter", ", ".join(f"{b} {100 * 1.4826 * np.median(np.abs(c[b]['change'])):.1f}%" for b in "griz"))
    share = []
    for i, b, t, x, *_ in series(light, True):
        share.append((i, (x < -0.5).sum(), len(x)))
    both = defaultdict(lambda: [0, 0])
    for i, k, n in share:
        both[i][0] += k
        both[i][1] += n
    rate = sorted(((k / n, k, n, i) for i, (k, n) in both.items() if n >= 100), reverse=True)
    print(f"\nShare of its exposures in which a star loses over half: middle {100 * np.median([r[0] for r in rate]):.2f}%, 99 in 100 under {100 * np.quantile([r[0] for r in rate], 0.99):.1f}%; most:", "; ".join(f"{i} {k} of {n}" for _, k, n, i in rate[:3]))


# ---- what a search would find


def chance(n, faint, row):
    """How many rows of `row` faint exposures to expect if the order of n exposures meant nothing (note 14)."""
    return (n - row + 1) * math.exp(math.lgamma(faint + 1) + math.lgamma(n - row + 1) - math.lgamma(n + 1) - math.lgamma(faint - row + 1))


def plan(folder):
    light, _, _ = load(folder)
    full, all_ = bright_limit(), []
    for i, c in light.items():
        x = np.concatenate([np.stack([d["t"], d["change"], d["error"]], 1) for b, d in c.items() if d["mag"] > full[b]] or [np.empty((0, 3))])
        x = x[x[:, 2] < 0.1]
        if len(x) >= 30:
            all_.append((i, x[np.argsort(x[:, 0])]))
    sizes = [len(x) for _, x in all_]
    gaps = [np.diff(x[:, 0]) for _, x in all_]
    print(f"{len(all_)} stars with 30 or more exposures in bands where no pixel can be full, {np.median(sizes):.0f} for a usual star.")
    joined = np.concatenate(gaps) / MINUTE
    print("   the next exposure of the star comes within", ", ".join(f"{m} min {100 * (joined < m).mean():.0f}%" for m in (1, 2, 5, 15)))
    print(f"   a usual star is watched without a pause of over 5 minutes for {24 * np.median([g[g < 5 * MINUTE].sum() for g in gaps]):.1f} hours in all")
    rng = np.random.default_rng(19)
    some = [all_[k][1][:, 0] for k in rng.choice(len(all_), 1000, replace=False)]

    def seen(t, dark):
        """How many exposures in a row are dark, at most, with one that is not within an hour before or after."""
        k, most = np.nonzero(dark)[0], 0
        for r in np.split(k, np.nonzero((np.diff(k) > 1) | (np.diff(t[k]) > 15 * MINUTE))[0] + 1) if len(k) else []:
            a, z = r[0], r[-1]
            if (a > 0 and t[a] - t[a - 1] < 1 / 24) or (z + 1 < len(t) and t[z + 1] - t[z] < 1 / 24):
                most = max(most, len(r))
        return most

    kinds = {"once, at any time": None, "once, on its longest night": 0, "every 1.5 to 6 h": (1.5 / 24, 0.25), "every 6 to 24 h": (0.25, 1.0), "every 1 to 5 days": (1.0, 5.0)}
    print("   share of 1000 stars in which 3 / 4 exposures in a row, in any bands, fall into a loss of so many minutes")
    for minutes in (3, 5, 10, 15, 30, 60):
        line = []
        for name, kind in kinds.items():
            hit = np.zeros(2)
            for t in some:
                if kind in (None, 0):
                    night = np.floor(t - 0.5)
                    names, count = np.unique(night, return_counts=True)
                    own = t[night == names[count.argmax()]] if kind == 0 else t
                    start = rng.uniform(own[0] - minutes * MINUTE, own[-1])
                    dark = (t >= start) & (t < start + minutes * MINUTE)
                else:
                    period = math.exp(rng.uniform(*map(math.log, kind)))
                    dark = (t - rng.uniform(0, period)) % period < minutes * MINUTE
                n = seen(t, dark)
                hit += [n >= 3, n >= 4]
            line.append(f"{name} {hit[0] / 10:.1f} / {hit[1] / 10:.1f}%")
        print(f"   {minutes:2} min:", "; ".join(line))
    print("   rows of faint exposures to expect in all stars if the order meant nothing, 321 exposures each:", ", ".join(f"{r} of {f} faint {len(all_) * chance(321, f, r):.2g}" for r, f in ((3, 3), (3, 5), (4, 4), (4, 6), (5, 7))))
    for name, i in (("1", ONE), ("2", TWO), ("3", THREE)):
        x = dict(all_)[i]
        for what, cut in ("over 30%", 0.3), ("over 20%", 0.2):
            low = (x[:, 1] < -cut) & (x[:, 1] < -5 * x[:, 2])
            row, most = 0, 0
            for k in low:
                row = row + 1 if k else 0
                most = max(most, row)
            print(f"   star {name}, {what}: {most} in a row of {low.sum()} faint among {len(x)}: {len(all_) * chance(len(x), int(low.sum()), most):.1g} expected in all stars")


# ---- where on the chips


def places(answers, folder):
    light, _, _ = load(answers)
    want = sorted({int(v) for i in FAILED for d in light[i].values() for v, c in zip(d["visit"], d["change"]) if c < -0.22 and d["mag"] > 0})
    query = "SELECT l.visit, l.detector, d.ra, d.dec, l.x, l.y FROM alerce_tap.lsst_detection AS l JOIN alerce_tap.detection AS d"
    query += " ON d.oid = l.oid AND d.measurement_id = l.measurement_id AND d.sid = l.sid WHERE l.visit IN ({})"
    query += " AND d.ra BETWEEN 62.2 AND 63.8 AND (d.dec BETWEEN -47.3 AND -46.5 OR d.dec BETWEEN -48.9 AND -48.3)"  # all of an exposure is 5,000 rows
    seen, spots = {}, {ONE: (62.64799, -46.77290), TWO: (63.31832, -47.00188), THREE: (62.92880, -48.58745)}
    for n in range(0, len(want), 30):
        rows = hand.fetch(folder, f"minutes-{n}.json", hand.TAP, lambda a: 100 < len(a["data"]) < 200000, REQUEST="doQuery", LANG="ADQL", FORMAT="json", MAXREC=200000, QUERY=query.format(", ".join(map(str, want[n : n + 30]))))["data"]
        same(f"minutes-{n}.json", (Path(folder) / f"minutes-{n}.json").read_bytes())
        seen.update(hand.places(rows))
    where = {i: (d["ra"], d["dec"]) for i, c in light.items() for d in c.values()}
    for i, (ra, dec) in spots.items():
        print(f"LSST {i}: exposures over 22% faint")
        chips, edges, eclipsed = Counter(), [], set()
        for t, b, c, v in sorted((t, b, c, int(v)) for b, d in light[i].items() for t, c, v in zip(d["t"], d["change"], d["visit"]) if c < -0.22):
            on = {d: hand.on_chip(p, ra, dec) for d, p in seen.get(v, {}).items() if abs(p[2] - dec) < 0.4}
            if not on:
                print(f"   {t:.4f} {b} {100 * c:+.0f}%: no alerts near it")
                continue
            chip = CHIP.get(v) or max(on, key=lambda d: hand.edge(d, on[d]))
            z = on[chip] if chip in on else hand.by_neighbours(seen, v, chip, ra, dec)
            far = hand.edge(chip, z)
            if v in FAILED[i] or far < 10:
                print(f"   {t:.4f} {b} {100 * c:+.0f}%, {'taken for a failure' if v in FAILED[i] else 'NOT taken for a failure'}: chip {chip}, x {z.real:.0f}, y {z.imag:.0f}, {far:.1f} pixels from an edge")
            else:
                chips[chip] += 1
                eclipsed.add(v)
                edges.append((far, hand.dead(chip, z)))
        near = [d for j, c in light.items() if j != i for b, d in c.items() if d["mag"] > bright_limit()[b] and math.hypot((where[j][0] - ra) * math.cos(math.radians(dec)), where[j][1] - dec) < 0.35]
        others = [x for d in near for v, x, e in zip(d["visit"], d["change"], d["error"]) if int(v) in eclipsed and e < 0.1]
        print(f"   in the same exposures, stars within 0.35 degrees: {sum(x < -0.2 for x in others)} of {len(others)} lost over 20%")
        print(f"   the other {len(edges)}: on {len(chips)} chips, {min(edges)[0]:.0f} pixels or more from an edge, {sum(d for _, d in edges)} on a dead amplifier")


# ---- older pictures


def older(answers, folder):
    """Star 1 in NOIRLab's catalogue of single measurements from DECam (NSC DR2, Nidever et al. 2021, AJ 161, 192)."""
    path = Path(folder) / "decam-1.csv"
    if not path.exists():
        query = "SELECT m.objectid,m.mjd,m.filter,m.mag_auto,m.magerr_auto,m.exposure,m.fwhm FROM nsc_dr2.meas AS m WHERE m.objectid='169544_4142'"
        url = "https://datalab.noirlab.edu/tap/sync?" + urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
        data = subprocess.run(["curl", "--disable", "-fsSL", "--max-time", "300", url], check=True, capture_output=True).stdout
        if not data.startswith(b"objectid,mjd"):
            sys.exit(f"not the answer that was asked for: {data[:200]!r}")
        path.write_bytes(data)
    same("decam-1.csv", path.read_bytes())
    late = (45 + 37) / 86400  # half of the exposure, and from UTC, which DECam uses, to TAI, which Rubin uses
    rows = [(float(r["mjd"]) + late, r["filter"], float(r["mag_auto"]), r["exposure"]) for r in csv.DictReader(path.open())]
    if not rows:
        sys.exit(f"{path} holds no exposure. Delete it to ask again")
    usual = {b: np.median([m for _, f, m, _ in rows if f == b]) for b in {r[1] for r in rows}}
    print(f"{len(rows)} exposures of DECam from MJD {min(rows)[0]:.0f} to {max(rows)[0]:.0f}. The times are the starts in UTC. Half of 90 seconds is added, and 37 for TAI.")
    faint = [r for r in sorted(rows) if r[2] - usual[r[1]] > 0.3]
    for t, b, m, name in faint:
        print(f"   {t:.5f} {b}: {m - usual[b]:+.2f} mag, {100 * (1 - 10 ** (-0.4 * (m - usual[b]))):.0f}% lost ({name})")
    period, middle, low, high = 0.1368377, 61114.41881, 0.1368357, 0.1368380  # from `stars`
    first = faint[0][0] + to_sun(faint[0][0], 62.64799, -46.7729) + 6.7 * MINUTE  # it is half way down, so the middle comes half a width later
    print(f"   turns until the eclipses in Rubin's data: {(middle - first) / high:.2f} to {(middle - first) / low:.2f}")
    for turns in range(math.ceil((middle - first) / high), math.floor((middle - first) / low) + 1):
        p = (middle - first) / turns
        rest = sorted((abs(from_middle(t + to_sun(t, 62.64799, -46.7729), p, middle)) / MINUTE, b) for t, b, m, _ in rows if m - usual[b] < 0.3)
        print(f"   {turns} turns: {p:.8f} d, give or take {1.5 * MINUTE / turns:.0e}; the nearest normal exposure is {rest[0][0]:.0f} minutes from the middle of an eclipse")


# ---- spectra

# Euclid's combined spectra, 1.21 to 1.89 micrometres: star, release, source_id, SHA-256. Found by place in ESA's archive, in the tables
# q1.spectra_source, dr1.spectra_source_deep and dr1.spectra_source_wide.
EUCLID = """1 dr1 -626479903467729571 924536c6e35e29d58d9e04dd3451abd2a19e47f739a0bac7b65321a3303b80af
1 q1 -626479906467729577 2659bd9b7e79c9505163224091d379ad5fc0b298237672610740fc1431924ca5
2 dr1 -633183042470018826 186d00ccd43c35b9093697a4581a422c72182a3c44676d61b8d1be7c207d91f5
2 dr1 -633183058470018809 8254d159804e3d7b2fc0052b404c9bf3497773f01dc4a4e54d7f92f5ac01caaf
2 q1 -633183044470018857 3f2be763b09c8de8c66eaaafc2a15a0688b4a80f79311f81e4a36f53fe59d264
3 dr1 -629288042485874443 1c7d3a5a5fc60ceebb75e322950115007baf93adb2c41f605a4298564ae3a0ea
3 dr1 -629288082485874423 1f2364a0f9d8ea88650e4478107b9162cd68df663ccd882e170f4d0216b48863
3 q1 -629288092485874476 636bea65d653f03c267dfde0c42b6db9c98c91a3afe829738a8f1fec09bc4964"""
# Known dwarfs from the IRTF Spectral Library (Rayner et al. 2009, ApJS 185, 289), and the SHA-256 of each.
KNOWN = """M0V_HD19305 74d774f373117932f8b5add62d6e1d01516b1865004c3e3239a441546c2d400c
M2V_Gl806 e1eb8cbe38b8031f785400a461e3d4a8d5564d79daf40f05777e467ade9f617c
M3V_Gl388 0c01a2ad23ee0a631ac1b3b9f4c2ba219a638b0d27003c012d3d86c6841c7151
M3.5V_Gl273 82e5135b7d535ad8f7b570223316023a0d62f9751280e8916d9ef2a72acb4015
M4V_Gl213 5b93655e387d950181aa902f12bd642a82f8c4e825599cec3cb1fa10d5c55cb9
M4V_Gl299 2f4183e25bd16ec7bbca187e46d12359c6d657b51d699059cb6ed18720651d62
M4.5V_Gl268AB f18dc97d3ba49b0edef24f78d438a4446c6cf233ba78ffd41585a46718c6df4a
M5V_Gl51 81e4d00fcaf543c8f6a8291584d948db7824f36064e3e98aa059267e48183c53
M5V_Gl866ABC efb25e9b36811e5b679d09e1b4f7b15c4b114d2b9845cfa1a57e34b3e9023d05
M6V_Gl406 be2c4a731e02cf93033948d298d5a10efcc568f27b1ae974409332a4572cb1f9
M6.5V_GJ1111 d5cd21bbbe4224cf10e59ee69cad2b149e28ba9998e63b88cd0a2a55de139986
M7V_Gl644C fa5c93d3ba61cb4ec7a316c3e3d5ce94987cb6522e658cd03970e4cb3cd0da8b"""


def get(folder, name, url, want, read):
    """What `read` makes of a file. If DIR does not have the file it is asked for, and kept only if `read` can make something of it."""
    path = Path(folder) / name
    new = not path.exists()
    if new:
        data = subprocess.run(["curl", "--disable", "-fsSL", "--max-time", "100", url], check=True, capture_output=True).stdout
        time.sleep(1)
    else:
        data = path.read_bytes()
    try:
        made = read(data)
    except (ValueError, KeyError, IndexError) as why:
        sys.exit(f"{name}: the archive sent something else, which is not kept ({why})" if new else f"{path} is damaged. Delete it to ask again ({why})")
    if new:
        path.write_bytes(data)
    same(name, data, want)
    return made


def table(data):
    """The first table of a FITS file (standard 4.0, sections 4 and 7.3) and its header."""
    at = 0
    for _ in range(2):  # an empty first part, then the table
        head = {}
        while "END" not in head:
            if at + 2880 > len(data):
                raise ValueError("no FITS file, or cut off")
            for k in range(at, at + 2880, 80):
                card = data[k : k + 80].decode("ascii")
                head[card[:8].strip()] = card[10:].split("/")[0].strip(" '")
            at += 2880
    kind = {"E": ">f4", "D": ">f8", "J": ">i4", "K": ">i8", "I": ">i2", "B": "u1"}
    columns = [(head[f"TTYPE{k}"], kind[head[f"TFORM{k}"][-1]]) for k in range(1, int(head["TFIELDS"]) + 1)]
    if not {"WAVELENGTH", "SIGNAL", "VAR", "MASK"} <= {name for name, _ in columns}:
        raise ValueError("no spectrum in it")
    return np.frombuffer(data, np.dtype(columns), int(head["NAXIS2"]), at), head


def dwarf(data):
    """Wavelength in micrometres and light of a known dwarf, from the text of the IRTF library."""
    x = np.array([q.split()[:2] for q in data.decode().split("\n") if q.strip() and q[0] != "#"], float)
    x = x[(x[:, 1] > 0) & (x[:, 0] > 1.18) & (x[:, 0] < 1.82)]
    if not len(x) or x[0, 0] > 1.2 or x[-1, 0] < 1.8:
        raise ValueError("no spectrum from 1.2 to 1.8 micrometres, or cut off")
    return x


def dip(w, f):
    """How far the light at 1.40 to 1.46 micrometres, where water takes it, lies under a line from 1.31 to 1.54."""
    left, right, low = (f[(w >= a) & (w <= b)].mean() for a, b in ((12950, 13250), (15200, 15600), (14000, 14600)))
    return 100 * (1 - low / (left + (right - left) * 1200 / 2300))


def line(w, f, middle):
    """The width in Angstrom of a line there, less than 0 if it adds light."""
    side, core = (np.abs(w - middle) > 60) & (np.abs(w - middle) < 240), np.abs(w - middle) < 47
    return 13.4 * (1 - f / np.polyval(np.polyfit(w[side] - middle, f[side], 1), w - middle))[core].sum()


def spectra(folder):
    grid, known = np.arange(12100, 18000, 13.4), {}
    for name, want in (x.split() for x in KNOWN.split("\n")):
        x = get(folder, name + ".txt", f"http://irtfweb.ifa.hawaii.edu/~spex/IRTF_Spectral_Library/Data/{name}.txt", want, dwarf)
        blur = lambda at, x=x: (k := np.exp(-0.5 * ((x[:, 0] * 1e4 - at[:, None]) / 15) ** 2)) @ x[:, 1] / k.sum(1)
        known[name] = blur
        print(f"{name:14} water {dip(grid, blur(grid)):5.1f}%, hydrogen {line(grid, blur(grid), 12822):+.1f} Angstrom")
    # The white dwarf's light there: a black body with the temperature and the i of `stars`.
    hot = {"1": (20000, 20.16), "2": (16000, 19.95), "3": (10000, 20.72)}
    body = lambda w, t: w**-5.0 / (np.exp(1.43878e8 / w / t) - 1)
    for star, release, source, want in (x.split() for x in EUCLID.split("\n")):
        url = "https://eas.esac.esa.int/sas-dd/data?" + urllib.parse.urlencode(dict(ID=f"{release} {source}", SCHEMA=release, RETRIEVAL_TYPE="SPECTRA_RGS"))
        x, head = get(folder, f"{release}{source}.fits", url, want, table)
        w, f, var, mask = (x[k].astype(float) for k in ("WAVELENGTH", "SIGNAL", "VAR", "MASK"))
        ok = (var > 0) & (mask % 2 == 0) & (mask < 64) & (w > 12100) & (w < 18000)  # marked as not to be used, or without a true level
        w, f, error = w[ok], f[ok] * 1e-16, np.sqrt(var[ok]) * 1e-16
        t, i = hot[star]
        white = 10 ** (-0.4 * (i + 48.6)) * 2.998e18 / 7540**2 * body(w, t) / body(7540.0, t)
        off = {}
        for name, blur in known.items():  # the known dwarf times a straight line, plus the white dwarf
            m = np.stack([blur(w), blur(w) * (w - 15000)], 1)
            off[name] = 100 * np.sqrt(np.mean(((f - white - m @ np.linalg.lstsq(m / error[:, None], (f - white) / error, rcond=None)[0]) / f) ** 2))
        there, places = line(w, f, 12822), [line(w, f, x) for x in np.arange(12500, 17800, 97) if abs(x - 12822) > 150]
        print(f"star {star}, {release} {source}, {float(head['EXPTIME']):.0f} s, light over error {np.median(f / error):.0f}: white dwarf {100 * np.median((white / f)[w < 13200]):.0f}% of the light at 1.3 and {100 * np.median((white / f)[w > 16000]):.0f}% at 1.7 micrometres;"
              f" water {dip(w, f):.1f}%; hydrogen at 1.282: {there:+.1f} Angstrom, other places scatter by {np.std(places):.1f}")
        print("   off by", ", ".join(f"{k.split('_')[0]} {v:.1f}%" for k, v in off.items()))
    # https://www.cosmos.esa.int/web/euclid/q1-data-credits and .../dr1-data-credits
    print("Data from ESA Euclid/Euclid Consortium/NASA/Q1-2025 (https://doi.org/10.57780/esa-2853f3b) and ESA Euclid/Euclid Consortium/NASA/DR1-2026"
          " (https://doi.org/10.57780/esa-d079c51), under CC BY-NC 3.0 IGO: not for commercial use")


if __name__ == "__main__":
    todo = {"stars": (stars, 1), "alike": (alike, 1), "plan": (plan, 1), "places": (places, 2), "older": (older, 2), "spectra": (spectra, 1)}
    if sys.argv[1:2] == [] or sys.argv[1] not in todo or len(sys.argv) != 2 + todo[sys.argv[1]][1]:
        sys.exit(__doc__)
    for folder in sys.argv[2:]:
        if not Path(folder).is_dir():
            sys.exit(f"{folder} is no folder")
    todo[sys.argv[1]][0](*sys.argv[2:])
