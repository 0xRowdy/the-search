"""Counts what the DESI Legacy Surveys list beside ordinary stars, and splits WISE's light between a star and what
lies beside it. docs/research/05-reproducing-hephaistos.md quotes both.

    uv run --no-project --with numpy --with astropy python -I tools/heat_check/neighbours.py random DIR
    uv run --no-project --with numpy --with astropy python -I tools/heat_check/neighbours.py split DIR ID RA DEC ...

`random` takes 450 of the search's random stars within 300 pc, with G from 14.5 to 19.5 and more than 25 degrees from
the Milky Way's plane. It asks one question about each, one at a time: about 40 MB in ten minutes. Answers are kept
in DIR, so a second run asks nothing.

`split` is for stars given by Gaia DR3 id and place. The surveys fit WISE's pictures with a point at every place they
list. The errors in their table are those of one source alone. Here they include that sources in one beam share the
light: the fits' covariance is worked out from the places, for a Gaussian beam.
"""
import csv
import hashlib
import math
import random
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits

warnings.filterwarnings("ignore")
RECORDED = "https://github.com/0xRowdy/the-search/releases/download/data-heat-1/gaia-random-%d.csv"
SHA256 = {
    1: "95dd58d4a252a137ac2f685bbb7fba4a6721a74da264fb253415886b6971171f",
    2: "7e127564431fe1cb26f4c4559ca7eb906b55bde73818d8c34fb58bfe28c3ade0",
}
# Widths of WISE's beams in W3 and W4, arcseconds (Wright et al. 2010).
SIGMA = {3: 6.5 / 2.3548, 4: 12.0 / 2.3548}
# Bits of `maskbits`: everything is a point here, or the star is too bright in z.
POINTS, TOO_BRIGHT = 2 + 4096 + 8192, 16 + 128


def fetch(url, path):
    if not path.exists():
        part = path.with_suffix(".part")
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "3", "--max-time", "120", "-o", part, url], check=True)
        part.rename(path)
    return path


def around(folder, star, ra, dec):
    """What the surveys list within 15 arcseconds or so: the star's own row and the others, each with its distance."""
    up = 15 / 3600
    across = up / math.cos(math.radians(dec))
    box = f"ralo={ra - across:.6f}&rahi={ra + across:.6f}&declo={dec - up:.6f}&dechi={dec + up:.6f}"
    path = fetch(f"https://www.legacysurvey.org/viewer/ls-dr11/cat.fits?{box}", folder / f"ls-dr11_{star}.fits")
    if path.read_bytes()[:6] != b"SIMPLE":
        return None, []
    rows = [r for r in fits.getdata(path, 1) if r["brick_primary"] and r["type"] != "DUP"]
    own = [r for r in rows if r["ref_id"] == int(star)]
    if not own or own[0]["maskbits"] & POINTS or not own[0]["flux_ivar_z"] > 0:
        return None, []
    s, out = own[0], []
    for r in rows:
        east = (r["ra"] - s["ra"]) * math.cos(math.radians(dec)) * 3600
        north = (r["dec"] - s["dec"]) * 3600
        if r["ref_id"] != int(star):
            out.append((math.hypot(east, north), east, north, r))
    return s, sorted(out, key=lambda o: o[0])


def from_plane(ra, dec):
    a, d, pole = math.radians(ra - 192.85948), math.radians(dec), math.radians(27.12825)
    return abs(math.degrees(math.asin(math.sin(d) * math.sin(pole) + math.cos(d) * math.cos(pole) * math.cos(a))))


def count_random(folder):
    stars = []
    for k in (1, 2):
        path = fetch(RECORDED % k, folder / f"gaia-random-{k}.csv")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA256[k]
        for r in csv.DictReader(path.open()):
            if r["phot_g_mean_mag"] and 14.5 < float(r["phot_g_mean_mag"]) < 19.5:
                ra, dec = float(r["ra"]), float(r["dec"])
                if from_plane(ra, dec) > 25:
                    stars.append((r["source_id"], ra, dec))
    random.seed(7)
    random.shuffle(stars)
    seen = []
    for star in stars[:450]:
        s, others = around(folder, *star)
        if s is not None:
            bright = [q for q, _, _, r in others if r["type"] != "PSF" and r["flux_z"] > 10 ** (0.4 * 1.5)]
            seen.append((bool(s["maskbits"] & TOO_BRIGHT), bright))
    print(f"{len(seen)} of 450 random stars have usable pictures. Something extended, brighter than 21 in z, lies")
    for name, some in (("beside all", seen), ("beside those saturated in z", [x for x in seen if x[0]]), ("beside the others", [x for x in seen if not x[0]])):
        n = [sum(any(lo <= q < hi for q in b) for _, b in some) for lo, hi in ((0, 1), (1, 3))]
        print(f"  {name}: under 1 arcsecond from {n[0]} of {len(some)}, 1 to 3 arcseconds from {n[1]}")


def split(folder, star, ra, dec):
    s, others = around(folder, star, float(ra), float(dec))
    if s is None:
        return print(star, "has no usable pictures")
    print(star, "saturated in z" if s["maskbits"] & TOO_BRIGHT else "")
    for q, east, north, r in others:
        if q < 7:
            print(f"  {q:.2f} +- {3600 * r['ra_ivar'] ** -0.5:.2f} arcseconds away ({east:+.2f} east, {north:+.2f} north): {r['type']}, z {r['flux_z']:.2f} +- {r['flux_ivar_z'] ** -0.5:.2f} nanomaggies")
    for band, sigma in SIGMA.items():
        rows = [(0, 0, 0, s)] + [o for o in others if o[3][f"flux_ivar_w{band}"] > 0 and o[0] < 13]
        at = np.array([(e, n) for _, e, n, _ in rows])
        flux = np.array([r[f"flux_w{band}"] for *_, r in rows])
        weight = np.array([r[f"flux_ivar_w{band}"] for *_, r in rows])
        shared = np.exp(-((at[:, None] - at[None]) ** 2).sum(-1) / (4 * sigma**2))
        error = np.linalg.inv(shared * np.sqrt(np.outer(weight, weight)))
        near = shared[0].copy()
        near[0] = 0
        print(f"  W{band}: {flux[0]:.0f} +- {error[0, 0] ** 0.5:.0f} at the star, {near @ flux:.0f} +- {(near @ error @ near) ** 0.5:.0f} from the others under its beam")


if __name__ == "__main__":
    what, folder, *rest = sys.argv[1:]
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if what == "random":
        count_random(folder)
    for i in range(0, len(rest), 3):
        split(folder, *rest[i : i + 3])
