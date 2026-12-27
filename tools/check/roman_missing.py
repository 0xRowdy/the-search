"""Says again, from STScI's catalogues alone, why light curves of `the-search roman` have no point in an exposure.
Shares no code with it: pyarrow reads the files and every row is compared with every star. Run as
  the-search roman 1018 --exposures 12 --json | uv run --no-project --with pyarrow --with numpy python3 -I tools/check/roman_missing.py
or with places and a visit, to see what lies there: .. roman_missing.py VISIT RA DEC [RA DEC ..]. Exposures that cannot be
compared with the others ("not known") are not recognised here."""
import collections, json, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pyarrow.fs as fs, pyarrow.parquet as pq

COLS = ["ra", "dec", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "segment_flux"]
S3 = fs.S3FileSystem(anonymous=True, region="us-east-1")

def read(key):
    f = pq.ParquetFile(S3.open_input_file("stpubdata/" + key), pre_buffer=True)
    note = {k.decode(): v.decode() for k, v in f.metadata.metadata.items() if k.startswith(b"roman.meta.")}
    t = f.read(columns=COLS)
    mid = [np.datetime64(note[f"roman.meta.exposure.{w}_time"], "ms") - np.datetime64("1858-11-17", "ms") for w in ("start", "end")]
    corners = np.array(note["roman.meta.wcsinfo.s_region"].split()[2:], float).reshape(-1, 2)
    return sum(m / np.timedelta64(1, "D") for m in mid) / 2, corners, {c: t[c].to_numpy() for c in COLS}

def flat(ra, dec, ra0, dec0):
    """Tangent plane at the star, in mas."""
    a, d, d0 = np.radians((ra - ra0 + 180) % 360 - 180), np.radians(dec), np.radians(dec0)
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a)
    return np.array([np.cos(d) * np.sin(a) / c, (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a)) / c]) * np.degrees(1) * 3.6e6

def why(corners, t, ra, dec):
    with np.errstate(invalid="ignore"):
        fitted = np.isfinite(t["ra_psf"]) & np.isfinite(t["dec_psf"])
        light = t["psf_flux"] > 0
        good = fitted & light & np.isfinite(t["psf_flux"]) & np.isfinite(t["psf_flux_err"]) & (t["psf_flux_err"] > 0)
    middle = np.hypot(*flat(t["ra"], t["dec"], ra, dec)); fit = np.hypot(*flat(t["ra_psf"], t["dec_psf"], ra, dec))
    i = np.where(good, np.inf, middle).argmin(); j = np.where(good, fit, np.inf).argmin()
    if middle[i] <= 200 and not good[i]:
        what = "no fitted position" if not fitted[i] else "a fitted flux of zero or below" if t["psf_flux"][i] <= 0 else "no usable flux or error"
        return "seen, not measured: " + what, middle[i], i
    if fit[j] <= 200: return "measured off its place: less than 0.2 arcseconds away, probably the star itself", fit[j], j
    x, y = flat(corners[:, 0], corners[:, 1], ra, dec); u, v = np.roll(x, -1), np.roll(y, -1)
    side = (x * v - u * y) / np.hypot(u - x, v - y)
    if not (side.min() >= 500 or side.max() <= -500): return "not covered: outside the exposure or at its edge", abs(side).min(), None
    return "not listed", min(fit[j], middle.min()), None

if len(sys.argv) > 1:
    visit = sys.argv[1]
    _, corners, t = read(f"roman/public/{int(visit[:5])}/L4/r{visit}_0001_wfi01_f146_cat.parquet")
    for ra, dec in zip(map(float, sys.argv[2::2]), map(float, sys.argv[3::2])):
        what, mas, row = why(corners, t, ra, dec)
        print(f"{ra:.5f} {dec:.5f} {visit}: {what} ({mas:.0f} mas)", "" if row is None else {c: float(t[c][row]) for c in COLS})
else:
    said = json.load(sys.stdin)
    keys = sorted({s["url"].split("#")[0].split(".com/")[1] for s in said["read"] if "_cat.parquet" in s["url"]})
    with ThreadPoolExecutor(6) as pool: seen = list(pool.map(read, keys))
    agree, differ = collections.Counter(), 0
    for c in said["least_steady"] + said["most_steady"]:
        for at, theirs in zip(c["missing_mjd_utc"], c["missing_why"]):
            _, corners, t = min(seen, key=lambda s: abs(s[0] - at))
            mine = why(corners, t, c["ra"], c["dec"])[0]
            agree[mine] += mine == theirs
            if mine != theirs: differ += 1; print("differs:", c["ra"], c["dec"], at, theirs, "| here:", mine)
    print(len(seen), "catalogues;", dict(agree), "agree,", differ, "differ")
    sys.exit(differ > 0)
