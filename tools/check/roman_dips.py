"""Finds again the dips that `the-search roman` reports, from the same bytes in data/. Shares no code with it: pyarrow
reads the files, a k-d tree joins them, and the chance of a dip is counted with exact fractions. Run as
  the-search roman 1018 --json > dips.json
  uv run --no-project --with pyarrow --with scipy python3 -I tools/check/roman_dips.py dips.json data ident.dat ecl.dat rrlyr.dat
The last three are optional, from https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/: ecl/ident.dat and ecl/ecl.dat, OGLE's pairs of
stars that eclipse each other, and rrlyr/ident.dat, its RR Lyrae stars. With them it also holds each dip against OGLE's eclipse
times, and measures how far the light of a star that varies is shared."""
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

inside = [(at[r := runs[f[5]]] >= f[2]) & (at[r] <= f[3]) for f in found.values()]
gone = np.array([[(np.isnan(flux[i, runs[f[5]]]) & w).sum(), w.sum(), np.isnan(flux[i, runs[f[5]]][~w]).sum(), (~w).sum()] for (i, f), w in zip(found.items(), inside)])
print(f"{(gone[:, 0] > 0).sum()} dips in which the star is not measured each time: {gone[:, 0].sum()} of {gone[:, 1].sum()} exposures inside the dips, {gone[:, 2].sum()} of {gone[:, 3].sum()} outside")

# Whether a neighbour changes enough to explain a dip and by three times the scatter of one exposure, or may have within three
# errors of its medians. Beside the stars that dim, and beside 12 other stars as bright at the same times, which is chance.
all_at, rng = cKDTree(everywhere), np.random.default_rng(3)
def near(place, seen_in, far): return [j for j in all_at.query_ball_point(place, far) if np.hypot(*(everywhere[j] - place)) > 1 and (np.isfinite(light_of[j]) & seen_in).any()]
def beside(star, w, r, lost, far):
    may = False
    for j in near(stars[star], np.isfinite(flux[star]), far):
        then, rest = (x[np.isfinite(x)] for x in (light_of[j, r][w], light_of[j, r][~w])); usually = np.nanmedian(light_of[j])
        if min(len(then), len(rest)) >= 3:
            change, noise = np.median(rest) - np.median(then), 3 * spread(rest); error = noise * 1.2533 * np.sqrt(1 / len(then) + 1 / len(rest))
            if abs(change) >= noise and (change >= lost or change <= -lost / 2): return "changed"
            may |= change + error >= lost or change - error <= -lost / 2
        else: may |= np.median(rest) >= lost if len(rest) >= 3 else (np.median(then) if len(then) >= 3 else usually) >= lost / 2
    return "may have" if may else "cannot have"
for far in (4000, 2000, 1000, 500):
    here, chance = [], []
    for (i, f), w in zip(found.items(), inside):
        r = runs[f[5]]; lost = np.nanmedian(flux[i, r][~w]) - np.nanmedian(flux[i, r][w]); here.append(beside(i, w, r, lost, far))
        chance += [beside(j, w, r, lost, far) == "changed" for j in rng.choice(np.flatnonzero(abs(usual / usual[i] - 1) < 0.1), 12)]
    print(f"a neighbour within {far / 1000} arcsec changed enough for {here.count('changed')} dips, by chance for {np.mean(chance) * len(here):.1f}; it cannot have for {here.count('cannot have')}, may have for {here.count('may have')}")

angle = lambda t: (-1 if t[0] == "-" else 1) * sum(abs(float(x)) / 60 ** i for i, x in enumerate(t.split(":")))
places_in = lambda path: [(w[0], 15 * angle(w[2]), angle(w[3])) for w in map(str.split, open(path))]
if len(sys.argv) > 5:
    # What share of a known variable star's change shows in the steady stars around it, and in those around four other stars.
    listed = flat(*np.array([p[1:] for p in places_in(sys.argv[3]) + places_in(sys.argv[5])]).T); d, i = cKDTree(stars).query(listed, distance_upper_bound=500)
    varies, edges = cKDTree(listed).query(everywhere)[0] < 500, np.array([0, 0.5, 0.75, 1, 1.5, 2, 3, 4]); shares = {}
    for star in np.unique(i[np.isfinite(d)]):
        for r in runs:
            if np.isfinite(v := flux[star, r]).sum() < 20 or spread(v) < 5 * typical[star] * usual[star]: continue
            for k, c in enumerate([star, *rng.choice(np.flatnonzero(abs(usual / usual[star] - 1) < 0.1), 4)]):
                for j in near(stars[c], np.isfinite(flux[c]), 4000):
                    if varies[j] or (ok := np.isfinite(v + light_of[j, r])).sum() < 15: continue
                    a, b = v[ok] - v[ok].mean(), light_of[j, r][ok] - light_of[j, r][ok].mean(); share = a @ b / (a @ a)
                    shares.setdefault((np.searchsorted(edges, np.hypot(*(everywhere[j] - stars[c])) / 1000), k > 0), []).append((share, ((b - share * a) ** 2).sum() / (ok.sum() - 2) / (a @ a) + 1e-4))
    for (m, other), x in sorted(shares.items()):
        x, w = np.array(x)[:, 0], 1 / np.array(x)[:, 1]; mean = w @ x / w.sum()
        print(f"{edges[m - 1]} to {edges[m]} arcsec from {'other stars' if other else 'variable stars'}: {100 * mean:.2f}% of the change, give or take {100 * np.sqrt((w ** 2 @ (x - mean) ** 2)) / w.sum():.2f}, in {len(x)} light curves")
if len(sys.argv) > 4:
    times = {w[0]: (float(w[3]), float(w[4])) for w in map(str.split, open(sys.argv[4])) if len(w) > 4 and w[3] != "-" and w[4] != "-"}
    pairs = [p for p in places_in(sys.argv[3]) if p[0] in times]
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
