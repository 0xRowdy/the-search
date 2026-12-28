"""Says again, from STScI's files alone, why light curves of `the-search roman` have no point in an exposure. Shares no code
with it: pyarrow reads the catalogues, lz4 the segmentation maps, and every row is compared with every star. Run as
  the-search roman 1018 --exposures 12 --json | uv run --no-project --with pyarrow --with numpy --with lz4 python3 -I tools/check/roman_missing.py
or with places and a visit, to see what lies there: .. roman_missing.py VISIT RA DEC [RA DEC ..]. That reads one exposure, so
it does not say whether the row that has the pixel is a neighbour's. Exposures that cannot be compared with the others ("not
known") are not recognised here."""
import collections, functools, json, re, struct, sys
from concurrent.futures import ThreadPoolExecutor
import lz4.block, numpy as np, pyarrow.fs as fs, pyarrow.parquet as pq

COLS = ["ra", "dec", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "segment_flux", "label", "x_centroid", "y_centroid"]
S3 = fs.S3FileSystem(anonymous=True, region="us-east-1")

def read(key):
    f = pq.ParquetFile(S3.open_input_file("stpubdata/" + key), pre_buffer=True)
    note = {k.decode(): v.decode() for k, v in f.metadata.metadata.items() if k.startswith(b"roman.meta.")}
    t = f.read(columns=COLS)
    mid = [np.datetime64(note[f"roman.meta.exposure.{w}_time"], "ms") - np.datetime64("1858-11-17", "ms") for w in ("start", "end")]
    corners = np.array(note["roman.meta.wcsinfo.s_region"].split()[2:], float).reshape(-1, 2)
    t = {c: t[c].to_numpy() for c in COLS} | {"key": key}
    with np.errstate(invalid="ignore"):
        t["fitted"] = np.isfinite(t["ra_psf"]) & np.isfinite(t["dec_psf"])
        t["good"] = t["fitted"] & (t["psf_flux"] > 0) & np.isfinite(t["psf_flux"]) & np.isfinite(t["psf_flux_err"]) & (t["psf_flux_err"] > 0)
    return sum(m / np.timedelta64(1, "D") for m in mid) / 2, corners, t

@functools.cache
def labels(key):
    """The whole segmentation map: which row of the catalogue has each pixel, 0 for none."""
    f = S3.open_input_file("stpubdata/" + key.replace("_cat.parquet", "_segm.asdf"))
    head = f.read_at(16_000, 0); at = head.index(b"\xd3BLK")
    for _ in range(int(re.search(rb"\n  data: !core/ndarray-1.1.0\n    source: (\d)\n    datatype: uint32\n", head)[1])):
        at += 54 + struct.unpack(">Q", f.read_at(8, at + 14))[0]
    packed, whole = f.read_at(struct.unpack(">Q", f.read_at(8, at + 22))[0], at + 54), b""
    while packed:
        n = 4 + struct.unpack(">I", packed[:4])[0]
        whole += lz4.block.decompress(packed[4:n]); packed = packed[n:]
    return np.frombuffer(whole, "<u4").reshape(4088, 4088)

def flat(ra, dec, ra0, dec0):
    """Tangent plane at the star, in mas."""
    a, d, d0 = np.radians((ra - ra0 + 180) % 360 - 180), np.radians(dec), np.radians(dec0)
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a)
    return np.array([np.cos(d) * np.sin(a) / c, (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a)) / c]) * np.degrees(1) * 3.6e6

def measured(t, ra, dec, mas=50):
    """Whether a source is measured this near to a place."""
    return bool((np.hypot(*flat(t["ra_psf"], t["dec_psf"], ra, dec))[t["good"]] <= mas).any())

def why(corners, t, ra, dec, others):
    at = flat(t["ra"], t["dec"], ra, dec); middle = np.hypot(*at); fit = np.hypot(*flat(t["ra_psf"], t["dec_psf"], ra, dec))
    i = np.where(t["good"], np.inf, middle).argmin(); j = np.where(t["good"], fit, np.inf).argmin()
    if middle[i] <= 200 and not t["good"][i]:
        what = "no fitted position" if not t["fitted"][i] else "a fitted flux of zero or below" if t["psf_flux"][i] <= 0 else "no usable flux or error"
        return "seen, not measured: " + what, middle[i], i
    if fit[j] <= 200: return "measured off its place: less than 0.2 arcseconds away, probably the star itself", fit[j], j
    x, y = flat(corners[:, 0], corners[:, 1], ra, dec); u, v = np.roll(x, -1), np.roll(y, -1)
    side = (x * v - u * y) / np.hypot(u - x, v - y)
    if not (side.min() >= 500 or side.max() <= -500): return "not covered: outside the exposure or at its edge", abs(side).min(), None
    # The star's pixel, from the twelve nearest rows.
    k = np.argsort(middle)[:12]; A = np.stack([np.ones(12), *at[:, k] / 1e3], 1)
    across, up = (int(np.floor(np.linalg.lstsq(A, t[c][k].astype(float), rcond=None)[0][0] + 0.5)) for c in ("x_centroid", "y_centroid"))
    label = labels(t["key"])[up, across]
    if label == 0: return "not listed, and the pixel it falls on was given to no row", min(fit[j], middle.min()), None
    r = int(np.nonzero(t["label"] == label)[0][0]); place = t["ra_psf"][r], t["dec_psf"][r]
    if t["good"][r] and any(measured(o, ra, dec) and measured(o, *place) for o in others): return "not listed: the pixel it falls on was given to a neighbour's row", fit[r], r
    return "not known: the pixel it falls on was given to a row that may be a neighbour's or its own", fit[r], r

if len(sys.argv) > 1:
    visit = sys.argv[1]
    _, corners, t = read(f"roman/public/{int(visit[:5])}/L4/r{visit}_0001_wfi01_f146_cat.parquet")
    for ra, dec in zip(map(float, sys.argv[2::2]), map(float, sys.argv[3::2])):
        what, mas, row = why(corners, t, ra, dec, [])
        print(f"{ra:.5f} {dec:.5f} {visit}: {what} ({mas:.0f} mas)", "" if row is None else {c: float(t[c][row]) for c in COLS})
else:
    said = json.load(sys.stdin)
    keys = sorted({s["url"].split("#")[0].split(".com/")[1] for s in said["read"] if "_cat.parquet" in s["url"]})
    with ThreadPoolExecutor(6) as pool: seen = list(pool.map(read, keys))
    agree, differ = collections.Counter(), 0
    for c in said["least_steady"] + said["most_steady"]:
        for at, theirs in zip(c["missing_mjd_utc"], c["missing_why"]):
            _, corners, t = min(seen, key=lambda s: abs(s[0] - at))
            mine = why(corners, t, c["ra"], c["dec"], [o for _, _, o in seen])[0]
            agree[mine] += mine == theirs
            if mine != theirs: differ += 1; print("differs:", c["ra"], c["dec"], at, theirs, "| here:", mine)
    print(len(seen), "catalogues;", dict(agree), "agree,", differ, "differ")
    sys.exit(differ > 0)
