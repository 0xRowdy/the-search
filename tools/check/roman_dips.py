"""Finds again the dips that `the-search roman` reports, from the same bytes in data/. Shares no code with it: pyarrow
reads the files, a k-d tree joins them, and the chance of a dip is counted with exact fractions. Run as
  the-search roman 1018 --json > dips.json
  uv run --no-project --with pyarrow --with scipy python3 -I tools/check/roman_dips.py dips.json data ident.dat ecl.dat
The last two are optional: OGLE's pairs of stars that eclipse each other, from
https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/. With them it also holds each dip against OGLE's eclipse times."""
import io, json, re, sys, warnings
from fractions import Fraction
from math import comb, log
import numpy as np, pyarrow.parquet as pq
from scipy.ndimage import median_filter
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore", "All-NaN slice")  # a star without a point in a run
said, data = json.load(open(sys.argv[1])), sys.argv[2]
files = {}
for s in said["read"]:
    if m := re.fullmatch(r"(.*_cat\.parquet)#bytes=(\d+)-(\d+)", s["url"]): files.setdefault(m[1], []).append((int(m[2]), int(m[3]) + 1, s["sha256"]))

class Parts(io.RawIOBase):
    """A file of which only some parts are here."""
    def __init__(self, parts): self.at, self.end, self.parts = 0, max(p[1] for p in parts), [(a, open(f"{data}/{sha}", "rb").read()) for a, _, sha in parts]
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.at
    def seek(self, to, how=0): self.at = to + (0, self.at, self.end)[how]; return self.at
    def read(self, n=-1):
        n = self.end - self.at if n < 0 else n
        for a, b in self.parts:
            if a <= self.at and self.at + n <= a + len(b): self.at += n; return b[self.at - n - a:self.at - a]
        raise OSError("a part that the program did not read")

def spread(x, axis=-1): return 1.4826 * np.nanmedian(abs(x - np.nanmedian(x, axis, keepdims=True)), axis)

seen = []
for url, parts in files.items():
    f = pq.ParquetFile(Parts(parts)); t = f.read(columns=["ra_psf", "dec_psf", "psf_flux", "psf_flux_err"])
    note = f.metadata.metadata
    mid = [np.datetime64(note[f"roman.meta.exposure.{w}_time".encode()].decode(), "ms") - np.datetime64("1858-11-17", "ms") for w in ("start", "end")]
    ra, dec, flux, err = (t[c].to_numpy() for c in t.column_names); ok = (flux > 0) & (err > 0) & np.isfinite(ra + dec + flux + err)
    seen.append((sum(m / np.timedelta64(1, "D") for m in mid) / 2, ra[ok], dec[ok], flux[ok], err[ok]))
seen.sort(key=lambda s: s[0])
at = np.array([s[0] for s in seen]); ra0, dec0 = np.median(seen[0][1]), np.median(seen[0][2])
flat = lambda ra, dec: np.c_[(ra - ra0) * np.cos(np.radians(dec)), dec - dec0] * 3.6e6
stars = np.empty((0, 2))
for s in seen: stars = np.vstack([stars, (p := flat(s[1], s[2]))[~np.isfinite(cKDTree(stars).query(p, distance_upper_bound=50)[0])] if len(stars) else flat(s[1], s[2])])
flux, err, x, y = np.full((4, len(stars), len(at)), np.nan, np.float32)
for k, (_, ra, dec, f, e) in enumerate(seen):
    d, i = cKDTree(stars).query(p := flat(ra, dec), distance_upper_bound=50); o = np.argsort(-d); o = o[np.isfinite(d[o])]
    flux[i[o], k], err[i[o], k], x[i[o], k], y[i[o], k] = f[o], e[o], *(p[o] - stars[i[o]]).T
everywhere, light_of = stars, flux
enough = np.isfinite(flux).sum(1) >= max(10, (2 * len(at) + 4) // 5); stars, flux, err, x, y = (a[enough] for a in (stars, flux, err, x, y))
usual = np.nanmedian(flux, 1); good = np.nanmedian(err, 1) < 0.01 * usual
level = np.nanmedian(flux[good] / usual[good, None], 0); flux /= level; light_of = light_of / level
steady = np.hypot(spread(x), spread(y)) / 2 ** 0.5 <= 15; stars, flux = stars[steady], flux[steady]
usual = np.nanmedian(flux, 1); own = spread(flux) / usual; order = np.argsort(usual); typical = np.empty(len(own)); typical[order] = median_filter(own[order], 101, mode="nearest")

runs = np.split(np.arange(len(at)), np.flatnonzero(np.diff(at) > 0.25) + 1)
measured = np.array([np.isfinite(flux[:, r]).sum(1) for r in runs])
# A run is searched for a star if some row could pass, whatever the number of faint points: no more than half are.
best = [min((Fraction((n - f + 1), comb(n, f)) for f in range(1, (n + 1) // 2)), default=1) for n in range(measured.max() + 1)]
need = next(n for n in range(1, len(best)) if any(best[m] * int((measured >= n).sum()) * 100 <= 1 for m in range(n + 1)))
places = int((measured >= need).sum())
found = {}
for k, r in enumerate(runs):
    light = flux[:, r]; mid = np.nanmedian(light, 1); limit = mid - 3 * np.maximum(typical * mid, spread(light))
    for i in np.flatnonzero(((light <= limit[:, None]).sum(1) >= 3) & (measured[k] >= need)):
        there = np.flatnonzero(np.isfinite(light[i])); faint = light[i, there] <= limit[i]
        row, last = max(((len(m[0]), m.end() - 1) for m in re.finditer("1+", "".join("01"[int(b)] for b in faint))), key=lambda m: m[0])
        n, f = len(there), int(faint.sum()); expected = Fraction((n - row + 1) * comb(n - row, f - row), comb(n, f))
        p = min(1, float(expected)); inside = there[last - row + 1:last + 1]
        if p * places <= 0.01 and (i not in found or p < found[i][0]): found[i] = (p, row, at[r[inside[0]]], at[r[inside[-1]]], 1 - np.nanmedian(light[i, inside]) / mid[i], k)
theirs = said["report"]["detections"]; tree = cKDTree(flat(*np.array([(d["target"]["ra"], d["target"]["dec"]) for d in theirs]).T))
same, worst, only = set(), 0, []
for i, (p, row, a, b, depth, _) in found.items():
    d, k = tree.query(stars[i])
    if d > 50: only.append((stars[i].round(), log(p), row)); continue
    t = theirs[k]; m = re.search(r"faint in (\d+) exposures in a row, for ([\d.]+) hours around MJD ([\d.]+); (\d+)% of", t["summary"])
    if int(m[1]) == row and abs(float(m[3]) - (a + b) / 2) < 6e-4 and abs(float(m[2]) - 24 * (b - a)) < 0.06 and abs(float(m[4]) - 100 * depth) < 1: same.add(k); worst = max(worst, abs(log(p) - t["ln_p_local"]))
print(f"{len(at)} exposures, {(measured >= need).any(0).sum()} stars searched (the program: {said['report']['targets']}) in {places} places ({theirs[0]['trials']:.0f}) with {need} measurements or more; {len(found)} dips here, {len(theirs)} there, {len(same)} the same; ln p differs by {worst:.4f} at most")
print("only here:", only); print("not the same there:", [(d["target"]["name"], round(d["ln_p_local"], 1)) for k, d in enumerate(theirs) if k not in same])
for k, r in enumerate(runs): print(f"run from MJD {at[r[0]]:.2f}, {24 * (at[r[-1]] - at[r[0]]):.0f} hours, {len(r)} exposures: {(measured[k] >= need).sum()} stars searched, {sum(f[5] == k for f in found.values())} dips")
known = np.array([any(c["name"] == "known variable star" and "Explained" in str(c["outcome"]) for c in d["checks"]) for d in theirs])
mag = lambda f: 31.4 - 2.5 * np.log10(f); all_mag = mag(usual[(measured >= need).any(0)]); dip_mag = mag(usual[cKDTree(stars).query(tree.data)[1]])
for a, b in ((17, 19), (19, 20), (20, 21), (21, 22), (22, 23)): print(f"AB {a} to {b}: {((all_mag >= a) & (all_mag < b)).sum()} stars, {(o := (dip_mag >= a) & (dip_mag < b)).sum()} dips, {(o & known).sum()} at a star that OGLE lists")

# How often some neighbour changes enough to explain a dip, in three errors of its medians and in three times the scatter of
# one exposure: beside the stars that dim, and beside six other stars as bright at the same times, which is chance.
all_at, rng = cKDTree(everywhere), np.random.default_rng(3)
def beside(star, inside, r, lost):
    near = light_of[[j for j in all_at.query_ball_point(stars[star], 4000) if np.hypot(*(everywhere[j] - stars[star])) > 1]]
    near = near[(np.isfinite(near) & np.isfinite(flux[star])).any(1)][:, r]; then, rest = near[:, inside], near[:, ~inside]
    n, m = np.isfinite(then).sum(1), np.isfinite(rest).sum(1); ok = (n >= 3) & (m >= 3); then, rest, n, m = then[ok], rest[ok], n[ok], m[ok]
    change, noise = np.nanmedian(rest, 1) - np.nanmedian(then, 1), 3 * spread(rest); fits = (change >= lost) | (change <= -lost / 2)
    return [(fits & (abs(change) >= limit)).any() for limit in (noise * 1.2533 * np.sqrt(1 / n + 1 / m), noise)]
here, chance = [], []
for i, (_, _, a, b, _, k) in found.items():
    r = runs[k]; inside = (at[r] >= a) & (at[r] <= b); lost = np.nanmedian(flux[i, r][~inside]) - np.nanmedian(flux[i, r][inside])
    here.append(beside(i, inside, r, lost)); chance += [beside(j, inside, r, lost) for j in rng.choice(np.flatnonzero(abs(usual / usual[i] - 1) < 0.1), 6)]
print("a neighbour changed enough by three errors of its medians, and by three times its scatter: beside", np.sum(here, 0), "dips; beside other stars", (np.mean(chance, 0) * len(here)).round(1))

if len(sys.argv) > 4:
    times = {w[0]: (float(w[3]), float(w[4])) for w in map(str.split, open(sys.argv[4])) if len(w) > 4 and w[3] != "-" and w[4] != "-"}
    angle = lambda t: (-1 if t[0] == "-" else 1) * sum(abs(float(x)) / 60 ** i for i, x in enumerate(t.split(":")))
    pairs = [(w[0], 15 * angle(w[2]), angle(w[3])) for w in map(str.split, open(sys.argv[3])) if w[0] in times]
    d, near = tree.query(flat(*np.array([p[1:] for p in pairs]).T)); found_at = cKDTree(stars[list(found)]); hits, chance, other = 0, [], []
    for i in np.flatnonzero(d < 500):
        off, k = found_at.query(flat(theirs[near[i]]["target"]["ra"], theirs[near[i]]["target"]["dec"])[0])
        if off > 50: continue
        (days, epoch), (_, _, a, b, _, _) = times[pairs[i][0]], list(found.values())[k]
        # An eclipse is due at every half period, and 2% of the period before the dip or after it still counts.
        phase, half = 2 * ((a + b) / 2 + 2400000.5 - epoch) / days, (b - a) / days + 0.04
        if abs(phase - round(phase)) <= half: hits += 1
        else: other.append(pairs[i][0])
        chance.append(min(1, 2 * half))
    print(f"{len(chance)} dips at a pair of stars that OGLE lists, {hits} at a predicted eclipse; with random times {sum(chance):.1f} on average. Not at one: {other}")
sys.exit(len(same) < 0.95 * max(len(found), len(theirs)))
