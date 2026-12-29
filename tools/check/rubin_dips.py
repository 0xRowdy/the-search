"""The tests in docs/research/16-rubin-dips-by-hand.md, for the dips that the sky search found in Rubin's deep fields.

    python3 -I tools/check/rubin_dips.py chance REPORTS   # what chance alone gives in the 16 reports, a second
    python3 -I tools/check/rubin_dips.py dips   DIR       # the faint exposures of each star, and the periods, a minute
    python3 -I tools/check/rubin_dips.py older  DIR       # the same stars in ZTF and Pan-STARRS, half a minute
    python3 -I tools/check/rubin_dips.py bright ANSWERS   # how much light stars lose by how bright they are, a minute
    python3 -I tools/check/rubin_dips.py chips  ANSWERS DIR   # where on the camera's chips light is lost, three minutes
    python3 -I tools/check/rubin_dips.py failed ANSWERS DIR   # what the sky search leaves out as failed exposures, a minute after that

REPORTS is a folder with sky-1.json to sky-16.json, from the release results-3. ANSWERS is the folder in which that search kept
the answers of Fink (data/rubin-61402); `the-search sky` makes one for the day it runs. Every good answer is kept in DIR, so a
second run asks nothing. An answer that is not what was asked for stops the script. It shares no code with the program.
"""
import cmath, json, math, random, re, subprocess, sys, time, urllib.parse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median

BANDS = "ugrizy"
LAST = 61402.5  # the search saw nothing newer (MJD)
# Star: strip, the least loss that is listed, and the shortest and longest period to try, in days.
OPEN = {
    170028485864587376: (1, 0.02, None),
    313985345528004656: (5, 0.15, None),
    170032912155541564: (6, 0.08, None),
    313875416844075106: (6, 0.10, (0.2, 2.2)),
    313985345560510491: (8, 0.15, None),
    313888627065094216: (8, 0.07, (0.2, 2.2)),
    313875416100110385: (9, 0.05, None),
    313893021760356431: (11, 0.15, (0.2, 2.2)),
    170028488501755932: (12, 0.30, None),
    313893022817321009: (13, 0.06, (0.2, 2.2)),
    313831458469838911: (14, 0.15, (0.2, 2.2)),
}
# Star: strip, the least loss that is listed, and its period in VSX, in days, if it has one.
KNOWN = {
    170028488523776047: (1, 0.15, 0.204479),
    170028514128429096: (3, 0.15, 0.416334),
    313853517437599815: (7, 0.05, 1.32844),
    313985345018920985: (7, 0.05, 3.34249),
    313761042215206924: (11, 0.15, 0.300033),
    170028486629523616: (12, 0.30, None),
    170028485827362846: (13, 0.25, None),
}


def fetch(folder, name, url, good, **query):
    """The answer, kept in the folder only if it is what was asked for: a broker in trouble may send an empty page or an error."""
    path = Path(folder) / name
    if not path.exists():
        part = path.with_suffix(".part")
        full = url + "?" + urllib.parse.urlencode(query, safe=":,")
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "2", "--max-time", "120", "-o", part, full], check=True)
        if not good(json.loads(part.read_bytes())):
            sys.exit(f"{name}: not the answer that was asked for, so nothing is concluded. It begins {part.read_bytes()[:100]!r}")
        part.rename(path)
        time.sleep(2)
    return json.loads(path.read_bytes())


# ---- what chance gives


def poisson(k, mean):
    """The chance of k or more when `mean` are expected."""
    return 1 - sum(math.exp(-mean) * mean**n / math.factorial(n) for n in range(k))


def chance(folder):
    total, found, still, searched = [0.0] * 2, 0, 0, 0
    print("strip  searched  dips  open | nights shuffled: dips, open")
    for n in range(1, 17):
        file = json.loads((Path(folder) / f"sky-{n}.json").read_text())
        report, status = file["report"], file["statuses"]
        text = next(c["what"] for c in report["controls"] if "shuffled" in c["what"])
        both = [float(x) for x in re.search(r"that is (\d+\.\d+), of which no check explains (\d+\.\d+)", text).groups()]
        total = [a + b for a, b in zip(total, both)]
        searched, found, still = searched + report["targets"], found + len(status), still + status.count("Unvetted")
        print(f"{n:5} {report['targets']:9} {len(status):5} {status.count('Unvetted'):5} | {both[0]:.2f} {both[1]:.2f}")
    print(f"  all {searched:9} {found:5} {still:5} | {total[0]:.2f} {total[1]:.2f}")
    for what, k, mean in ("dips", found, total[0]), ("open dips", still, total[1]):
        print(f"{k} {what}: the chance of so many or more is {poisson(k, mean):.3f}")


# ---- the light curves


def apart(ra, dec, ra2, dec2):
    return math.hypot(((ra2 - ra + 180) % 360 - 180) * math.cos(math.radians(dec)), dec2 - dec) * 3600


def curve(rows):
    """Light of one star as docs/research/10 has it: {band: (usual AB magnitude, [(MJD, visit, change, error, arcsec from the newest place)])}.

    The change is that from the usual light, so -0.1 is 10% fainter."""
    newest = max(rows, key=lambda r: r[1])
    out = {}
    for band in BANDS:
        mine = [r for r in rows if r[0] == band]
        # Where Rubin has no difference image yet, the change is about nothing at all.
        if not mine or 10 * sum(abs(r[5]) < 0.1 * r[6] for r in mine) > 3 * len(mine):
            continue
        mine = [(r, apart(newest[2], newest[3], r[2], r[3])) for r in mine if r[5] != 0]
        there = [r[4] - r[5] for r, off in mine if off <= 0.2]
        if len(there) < 3:
            continue
        light = median(there)
        points = [(r[1], r[7], light + r[5], r[6], off) for r, off in mine if off <= 0.48]
        usual = median(p[2] for p in points)
        if usual > 0:
            points = sorted((t, v, f / usual - 1, e / usual, off) for t, v, f, e, off in points)
            out[band] = (31.4 - 2.5 * math.log10(usual), points)
    return out


FIELDS = ["band", "midpointMjdTai", "ra", "dec", "scienceFlux", "psfFlux", "psfFluxErr", "visit"]


def forced(rows, into):
    for r in rows:
        x = [r.get("r:" + f) for f in FIELDS]
        if None not in x and x[1] < LAST:
            into[r["r:diaObjectId"]][x[7]] = x


FINK = "https://api.lsst.fink-portal.org/api/v1/"


def rubin(folder):
    """Forced photometry and alerts of the 18 stars, from Fink."""
    ids = [*OPEN, *KNOWN]
    names = ",".join(map(str, ids))
    complete = lambda a: isinstance(a, list) and {r["r:diaObjectId"] for r in a} == set(ids)
    columns = ",".join("r:" + f for f in ["diaObjectId", *FIELDS])
    rows = fetch(folder, "fp.json", FINK + "fp", complete, **{"diaObjectId": names, "columns": columns, "output-format": "json"})
    columns = "r:diaObjectId,r:visit,r:midpointMjdTai,r:pixelFlags_saturated"
    alerts = fetch(folder, "sources.json", FINK + "sources", complete, **{"diaObjectId": names, "columns": columns, "output-format": "json"})
    stars, sent = defaultdict(dict), {(r["r:diaObjectId"], r["r:visit"]) for r in alerts}
    forced(rows, stars)
    return {i: curve(list(stars[i].values())) for i in ids}, sent


def together(light):
    """Exposures of one band within 15 minutes as one, for the period search. Without the failed ones, that lose over 70%."""
    out = []
    for _, points in light.values():
        level = sorted(p[2] for p in points)[int(0.6 * len(points))]
        group = []
        for t, _, c, e, _ in points + [(9e9, 0, 0, 1, 0)]:
            if group and t - group[0][0] > 0.01:
                w = sum(1 / s**2 for _, _, s in group)
                y = sum(v / s**2 for _, v, s in group) / w
                out.append((sum(g[0] for g in group) / len(group), y, 1 / (1 / w + 0.015**2)))
                group = []
            y = (1 + c) / (1 + level)
            if t < 9e9 and 0.3 < y < 1.3 and e < 0.1:
                group.append((t, y, e))
    return out


def left_over(points, period, bins=25):
    """How much of the scatter is left when the light at each phase is taken out (Stellingwerf 1978, ApJ 224, 953). 1 is all of it."""
    n, s, whole = [0.0] * bins, [0.0] * bins, 0.0
    rate = bins / period
    for t, y, w in points:
        k = int(t * rate) % bins
        n[k] += w
        s[k] += w * y
        whole += w * y * y
    mean = sum(s) / sum(n)
    return (whole - sum(b * b / a for a, b in zip(n, s) if a)) / (whole - mean * mean * sum(n))


def periods(points, shortest, longest, bins=25):
    start = min(p[0] for p in points)
    points = [(t - start, y, w) for t, y, w in points]
    span = max(p[0] for p in points)
    step, f, tried = 0.35 / (bins * span), 1 / longest, []
    while f < 1 / shortest:
        tried.append((left_over(points, 1 / f, bins), 1 / f))
        f += step
    best = []
    for _, p in sorted(tried)[:60]:
        fine = min((left_over(points, 1 / (1 / p + k * step / 8), bins), 1 / (1 / p + k * step / 8)) for k in range(-8, 9))
        if all(abs(fine[1] / q - 1) > 1e-3 for _, q in best):
            best.append(fine)
    return sorted(best)[:4], median(x for x, _ in tried), len(tried)


def show(i, light, sent, cut):
    every = sorted((t, b, c) for b, (_, points) in light.items() for t, _, c, _, _ in points)
    print("   usually", ", ".join(f"{b} {m:.2f}" for b, (m, _) in light.items()), "(AB)")
    nights = defaultdict(list)
    for b, (_, points) in light.items():
        for t, v, c, e, off in points:
            nights[int(t - 0.5), b].append((t, v, c, e, off))
    lines = []
    for (_, b), points in sorted(nights.items(), key=lambda x: x[1][0][0]):
        low = [p for p in points if p[2] < -cut and p[2] < -5 * p[3]]
        if low:
            worst = min(low, key=lambda p: p[2])
            fine = [(abs(t - worst[0]) * 1440, x, c) for t, x, c in every if abs(c) < min(0.05, cut / 2) and abs(t - worst[0]) < 0.5]
            near = "; at its usual light %.0f minutes away in %s" % min(fine)[:2] if fine else ""
            some = " ".join(f"{100 * p[2]:+.1f}" for p in low[:4]) + (" ..." if len(low) > 4 else "")
            alerts = sum((i, p[1]) in sent for p in low)
            lines.append(f"   {worst[0]:.4f} {b}: {len(low)} of {len(points)} exposures faint, {some} %; alerts for {alerts} of them{near}")
    for x in lines[:30]:
        print(x)
    if len(lines) > 30:
        print(f"   ... and {len(lines) - 30} more nights and bands like that")


def dips(folder):
    stars, sent = rubin(folder)
    for i, (strip, cut, search) in OPEN.items():
        print(f"\nLSST {i}, strip {strip}, open")
        show(i, stars[i], sent, cut)
        if search:
            best, usual, tried = periods(together(stars[i]), *search)
            print(f"   {tried} periods from {search[0]} to {search[1]} days, share of the scatter left (a usual period leaves {usual:.2f}):", ", ".join(f"{p:.5f} d {x:.3f}" for x, p in best))
    for i, (strip, cut, period) in KNOWN.items():
        print(f"\nLSST {i}, strip {strip}, explained")
        show(i, stars[i], sent, cut)
        for b, whole in stars[i].items() if period else []:
            points = together({b: whole})
            if len(points) < 25:
                continue
            span, left = max(x[0] for x in points) - min(x[0] for x in points), []
            for p in period, 2 * period:
                left.append(min(left_over(points, p * (1 + 0.02 * k * p / span), 12) for k in range(-25, 26)))
            usual = median(left_over(points, period * (1.1 + 0.0137 * k), 12) for k in range(60))
            print(f"   {b}, {len(points)} moments, share of the scatter left at the period in VSX, {period} d: {left[0]:.2f}, at twice that {left[1]:.2f}; a usual period leaves {usual:.2f}")
    print("\nLSST 313875416844075106: how far apart are its eclipses?")
    every = [(t, c) for _, points in stars[313875416844075106].values() for t, _, c, _, _ in points if c > -0.7]
    turn = sum(cmath.exp(2j * math.pi * t / 0.51924) for t, c in every if c < -0.35)
    middle = cmath.phase(turn) / (2 * math.pi)
    halfway = sorted(c for t, c in every if abs((t / 0.51924 - middle) % 1 - 0.5) * 0.51924 < 0.012)
    print(f"   half a turn of 0.51924 d away: {len(halfway)} exposures, from {100 * halfway[0]:+.1f}% to {100 * halfway[-1]:+.1f}%")
    for odd in 0, 1:
        deep = {round(t / 0.51924 - middle): c for t, c in sorted(every, key=lambda x: -x[1]) if c < -0.3 and round(t / 0.51924 - middle) % 2 == odd}
        print(f"   {'odd' if odd else 'even'} turns:", ", ".join(f"MJD {(n + middle) * 0.51924:.2f} {100 * c:+.0f}%" for n, c in sorted(deep.items())))
    print("\nLSST 170028488501755932: every exposure from MJD 61343 to 61357")
    for t, b, c in sorted((t, b, c) for b, (_, points) in stars[170028488501755932].items() for t, _, c, _, _ in points if 61343 < t < 61358):
        print(f"   {t:.4f} {b} {100 * c:+.1f}%")


# ---- the years before Rubin

PANSTARRS = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.json"
ALERCE = "https://api.alerce.online/"
SNAD = "https://db.ztf.snad.space/api/v3/data/dr24/circle/full/json"
NORTH = {
    313985345528004656: (149.00661, 1.40582), 170032912155541564: (149.23686, 1.77348), 313875416844075106: (151.05948, 1.68338),
    313985345560510491: (150.15008, 2.17021), 313888627065094216: (151.37082, 2.21812), 313875416100110385: (148.72378, 2.55667),
    313893021760356431: (150.97956, 3.07981),
}


def older(folder):
    for i, (ra, dec) in NORTH.items():
        found = fetch(folder, f"ztf-{i}.json", SNAD, lambda a: isinstance(a, dict) and a, ra=ra, dec=dec, radius_arcsec=2)
        points = defaultdict(list)
        for x in found.values():
            if len(x["lc"]) >= 20:
                usual = median(p["mag"] for p in x["lc"])
                points[x["meta"]["filter"]] += [(p["mjd"], p["mag"] - usual, p["magerr"]) for p in x["lc"]]
        print(f"LSST {i} in ZTF DR24")
        for name, p in sorted(points.items()):
            m = sorted(x[1] for x in p)
            print(f"   {name}: {len(p)} good exposures over {(max(p)[0] - min(p)[0]) / 365.25:.1f} years, scatter {1.4826 * median(map(abs, m)):.3f} mag, usual error {median(x[2] for x in p):.3f}, faintest {m[-1]:+.2f}, over 0.12 fainter: {sum(x > 0.12 for x in m)}")
    fading(folder)


def fading(folder):
    """Star 2 has been fainter in ZTF since 2024. Is it the star, or ZTF?"""
    ra, dec = NORTH[313985345528004656]
    filled = lambda a: isinstance(a, dict) and a
    field = fetch(folder, "ztf-field.json", SNAD, filled, ra=ra, dec=dec, radius_arcsec=59)
    columns = "[raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,rMeanPSFMagStd]"
    old = fetch(folder, "panstarrs.json", PANSTARRS, lambda a: a.get("data"), ra=ra, dec=dec, radius=0.12, columns=columns, pagesize=2000, **{"nDetections.gte": 20, "rMeanPSFMag.lt": 18.5})
    old = [dict(zip([c["name"] for c in old["info"]], row)) for row in old["data"]]
    print("ZTF within an arcminute of 313985345528004656: the middle after MJD 60560 against that from 59450 to 60400, and what is left of Pan-STARRS' magnitude")
    for x in sorted(field.values(), key=lambda x: (x["meta"]["filter"], len(x["lc"]))):
        at, band = x["meta"]["coord"], x["meta"]["filter"][1]
        before, after = ([p["mag"] for p in x["lc"] if a < p["mjd"] < b] for a, b in ((59450, 60400), (60560, 1e9)))
        if band == "i" or len(before) < 20 or len(after) < 10 or median(before) > 18.5:
            continue
        same = min(old, key=lambda o: apart(at["ra"], at["dec"], o["raMean"], o["decMean"]))
        colour = same["gMeanPSFMag"] - same["rMeanPSFMag"]
        print(f"   {band} {median(before):.2f}, {apart(ra, dec, at['ra'], at['dec']):.0f} arcsec away, g - r {colour:.2f}: {median(after) - median(before):+.3f} ({len(before)} and {len(after)} exposures);"
              f" ZTF minus Pan-STARRS {median(before) - same[band + 'MeanPSFMag']:+.3f} before, {median(after) - same[band + 'MeanPSFMag']:+.3f} after")
        if apart(ra, dec, at["ra"], at["dec"]) < 2:
            print("      from MJD 60400 to 60640:", " ".join(f"{p['mjd']:.0f} {p['mag'] - median(before):+.2f}" for p in x["lc"] if 60400 < p["mjd"] < 60640))
            late = [(p["mjd"], p["mag"] - median(before)) for p in x["lc"] if p["mag"] - median(before) > 0.12]
            print(f"      over 0.12 fainter: {sum(t < 60391 for t, _ in late)} of {sum(p['mjd'] < 60391 for p in x['lc'])} before MJD 60391, {sum(t >= 60391 for t, _ in late)} of {sum(p['mjd'] >= 60391 for p in x['lc'])} after")
    like = sorted((o["rMeanPSFMagStd"], apart(ra, dec, o["raMean"], o["decMean"]) < 1) for o in old if 15 < o["rMeanPSFMag"] < 17)
    print(f"   Pan-STARRS' scatter in r of the {len(like)} stars of 15 to 17 there:", " ".join(f"{x:.3f}{' (this star)' if own else ''}" for x, own in like))
    alerts = fetch(folder, "ztf-alerts.json", ALERCE + "ztf/v1/objects/ZTF20aagwybg/lightcurve", lambda a: a.get("detections"))["detections"]
    print("   ZTF's alerts of ZTF20aagwybg by half years, the star's magnitude, and the reference images they were compared with")
    for band, fid in ("g", 1), ("r", 2):
        half = defaultdict(list)
        for a in alerts:
            if a["fid"] == fid and (a.get("magpsf_corr") or 99) < 30:
                half[int((a["mjd"] - 58849) / 182.625)].append(a)
        print(f"      {band}:", " ".join(f"{2020 + k / 2:.1f} {median(a['magpsf_corr'] for a in v):.2f} ({len(v)})" for k, v in sorted(half.items())), "| images", sorted({a["rfid"] for v in half.values() for a in v if a.get("rfid")}))


# ---- bright stars


def kept(folder):
    """The answers that the search kept: {star: {visit: row}}, how blurred each exposure was, and the flag of each alert."""
    stars, blur, alerts = defaultdict(dict), defaultdict(list), {}
    for path in sorted(Path(folder).iterdir()):
        if not path.is_file():
            continue
        data = path.read_bytes()
        rows = json.loads(data) if data[:1] == b"[" else []
        if rows and "r:diaObjectId" in rows[0]:
            if "r:scienceFlux" in rows[0]:
                forced(rows, stars)
                continue
            for r in rows:
                alerts[r["r:diaObjectId"], r["r:visit"]] = r.get("r:pixelFlags_saturated")
                x, y = r.get("r:ixxPSF"), r.get("r:iyyPSF")
                if x and y and x > 0 and y > 0:
                    blur[r["r:visit"]].append(2.3548 * math.sqrt((x + y) / 2))
    return stars, {v: median(x) for v, x in blur.items()}, alerts


def limit(band, width, full=102000):
    """The magnitude that fills the middle pixel, for a star overhead under a dark sky: `SaturationStacker` in Rubin's own rubin_sim
    (rubin_sim/maf/stackers/general_stackers.py at 173a90b), with zero points and sky from https://smtn-002.lsst.io and the
    exposure times of https://survey-strategy.lsst.io/baseline/changes.html, plan v5.0. A pixel is full at 102,000 electrons
    in one kind of chip and at 117,000 to 129,000 in the other (arXiv:2606.31806, Table 2). The stacker itself assumes 150,000."""
    zero = dict(u=26.52, g=28.51, r=28.36, i=28.17, z=27.78, y=26.82)[band]
    sky = dict(u=23.05, g=22.25, r=21.2, i=20.46, z=19.61, y=18.6)[band]
    seconds = 38 if band == "u" else 30
    left = full / seconds - 10 ** (0.4 * (zero - sky)) * 0.2**2
    return zero - 2.5 * math.log10(left * 2 * math.pi * (width / 2.354 / 0.2) ** 2)


def moved(rows, blur):
    """Star 7: how much of its step comes from the place at which it is measured? Its own motion is that in Gaia DR3 (3846845977592299264).
    The brightness is the light in one reference image plus a difference, both measured at that place, with Gaussian images."""
    ra, dec, across, up = GAIA_7
    shift = lambda r: ((r[2] - ra) * math.cos(math.radians(dec)) * 3600, (r[3] - dec) * 3600)
    star = lambda t: (across * (t - 57389) / 365250, up * (t - 57389) / 365250)
    seen = lambda at, t, width: math.exp(-(math.dist(at, star(t)) ** 2) / (4 * (width / 2.3548) ** 2))
    newest = shift(max(rows.values(), key=lambda r: r[1]))
    light, groups = curve(list(rows.values())), defaultdict(list)
    for b in "gr":
        for t, v, c, _, off in light[b][1]:
            if t > 61350 and v in blur:
                at = shift(rows[v])
                groups[b, off < 0.05].append((c, seen(at, t, blur[v]) - seen(at, 61024, blur[v]), blur[v]))
    print("LSST 313875416100110385 since MJD 61350: seen, and what its own motion predicts if the reference image is of MJD 61024")
    for b in "gr":
        (old, was), (new, now) = ([median(x[k] for x in groups[b, where]) for k in (0, 1)] for where in (False, True))
        print(f"   {b}: {100 * old:+.1f}% at the old place and {100 * new:+.1f}% at the new one, a step of {100 * (new - old):+.1f}%; predicted {100 * (now - was):+.1f}%")
        soft = [x for x in groups[b, True] if x[2] > 1.8]
        if len(soft) > 4:
            print(f"      in {len(soft)} images blurred to over 1.8 arcsec {100 * median(x[0] for x in soft):+.1f}%, predicted {100 * median(x[1] for x in soft):+.1f}%")


def bright(folder):
    stars, blur, alerts = kept(folder)
    print("A pixel is full from, in images 0.7 and 1.0 arcsec wide")
    for full in 102000, 120000, 150000:
        print(f"   {full} electrons:", ", ".join(f"{b} {limit(b, 0.7, full):.2f} {limit(b, 1.0, full):.2f}" for b in BANDS))
    by_light, by_blur, exposure, curves, sharp = defaultdict(list), defaultdict(list), defaultdict(list), {}, defaultdict(list)
    moved(stars[313875416100110385], blur)
    for i in list(stars):
        light = curve(list(stars.pop(i).values()))
        if i in OPEN or i in KNOWN:
            curves[i] = light
        for b, (m, points) in light.items():
            for t, v, c, e, _ in points:
                if e > 0.05:
                    continue
                by_light[b, math.floor(2 * m) / 2].append((c, alerts.get((i, v), "none")))
                exposure[v].append((m, c, i))
                if v in blur and b in "riz":
                    top = 16.0 if b == "z" else 16.5
                    group = "bright" if m < top else "faint" if m > top + 1.5 else None
                    if group:
                        by_blur[b, group, min(1.2, max(0.7, math.floor(10 * blur[v]) / 10))].append(c)
                    if group == "bright" and blur[v] < 0.8:
                        sharp[b, i].append(c)
    print("Share of the exposures that lose more than 10%, and more than 50%, by usual brightness")
    for (b, m), x in sorted(by_light.items(), key=lambda k: (BANDS.index(k[0][0]), k[0][1])):
        if b in "griz" and len(x) >= 1000 and m < 19:
            said = [s for _, s in x if s not in ("none", None)]
            print(f"   {b} {m:.1f} to {m + 0.5:.1f}: {100 * sum(c < -0.1 for c, _ in x) / len(x):5.1f}% {100 * sum(c < -0.5 for c, _ in x) / len(x):5.2f}% of {len(x)};"
                  f" {len(said)} of them sent an alert, {sum(map(bool, said))} flagged as saturated")
    every = [c for (b, m), x in by_light.items() if m >= 18 for c, _ in x]
    print(f"   all bands, fainter than 18: over 50% lost in {100 * sum(c < -0.5 for c in every) / len(every):.2f}% of {len(every)}")
    print("Share that loses more than 10%, by how blurred the images were (width at half height, arcsec)")
    for b in "riz":
        for group in "bright", "faint":
            print(f"   {b}, {group}:", ", ".join(f"{s:.1f}{'+' if s == 1.2 else ''} {100 * sum(c < -0.1 for c in x) / len(x):.0f}%" for (q, g, s), x in sorted(by_blur.items()) if (q, g) == (b, group)))
    for b in "riz":
        lost = [min(c) < -0.1 for (q, _), c in sharp.items() if q == b and len(c) >= 5]
        print(f"   {b}, bright, with five or more exposures sharper than 0.8 arcsec: {len(lost)} stars, {len(lost) - sum(lost)} of them never lost 10%")
    print("Stars about as bright (within half a magnitude) in the same exposure, for the faint exposures of these stars")
    for i, (_, cut, _) in {**OPEN, **KNOWN}.items():
        lines = []
        for b, (m, points) in curves.get(i, {}).items():
            for t, v, c, e, _ in points:
                if c < -cut and c < -5 * e:
                    like = [x for n, x, j in exposure[v] if j != i and abs(n - m) < 0.5]
                    weak = [x for n, x, j in exposure[v] if m + 2 < n < m + 4]
                    if weak:
                        lines.append((t, b, m, c, blur.get(v), len(like), sum(x <= -cut for x in like), len(weak), sum(x <= -cut for x in weak)))
        own = []
        for b, (_, points) in curves.get(i, {}).items():
            seen = [(blur[v], c < -0.08) for _, v, c, _, _ in points if v in blur and b in "riz"]
            if any(low for _, low in seen):
                sharp, soft = [low for s, low in seen if s < 0.9], [low for s, low in seen if s >= 0.9]
                own.append(f"{b} {sum(sharp)} of {len(sharp)} and {sum(soft)} of {len(soft)}")
        n = [sum(x[k] for x in lines) for k in (5, 6, 7, 8)]
        if i in SHOW and own:
            print(f"   LSST {i} itself lost over 8% in images sharper than 0.9 arcsec, and in the others:", ", ".join(own))
        if i in SHOW and lines:
            print(f"   LSST {i}, {len(lines)} exposures over {100 * cut:.0f}% faint: so were {n[1]} of {n[0]} like it, and {n[3]} of {n[2]} that are 2 to 4 magnitudes fainter")
        for t, b, m, c, s, n, k, n2, k2 in sorted(lines):
            if any(abs(t - u) < 0.02 for u in SHOW.get(i, [])):
                print(f"      {t:.4f} {b} {m:.1f} {100 * c:+.0f}%, images {s or 0:.2f} arcsec: {k} of {n} like it, {k2} of {n2} fainter ones")


# ---- where on a chip


def flat(ra, dec, ra0, dec0):
    """A place in the sky on the plane that touches it at (ra0, dec0), in arcseconds."""
    a, d, d0 = math.radians(ra - ra0), math.radians(dec), math.radians(dec0)
    deep = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a)
    return complex(math.cos(d) * math.sin(a), math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a)) / deep * 206264.806


def determinant(m):
    return sum(m[0][k] * (m[1][k - 2] * m[2][k - 1] - m[1][k - 1] * m[2][k - 2]) for k in range(3))


def places(rows):
    """For each exposure and chip, the straight map from the sky to the chip that fits the alerts there, at least three: z = a + b w + c w*."""
    chips = defaultdict(list)
    for visit, chip, ra, dec, x, y in rows:
        chips[visit, chip].append((ra, dec, complex(x, y)))
    out = defaultdict(dict)
    for (visit, chip), alerts in chips.items():
        ra0, dec0, _ = alerts[0]
        points = [((1, w, w.conjugate()), z) for ra, dec, z in alerts for w in [flat(ra, dec, ra0, dec0) / 100]]
        normal = [[sum(f[i].conjugate() * f[j] for f, _ in points) for j in range(3)] for i in range(3)]
        right = [sum(f[i].conjugate() * z for f, z in points) for i in range(3)]
        whole = determinant(normal)
        if len(points) < 3 or abs(whole) <= 1e-3 * normal[0][0].real * normal[1][1].real ** 2:
            continue  # too few, or nearly on one line
        fit = [determinant([[right[i] if j == k else normal[i][j] for j in range(3)] for i in range(3)]) / whole for k in range(3)]
        if max(abs(sum(a * b for a, b in zip(fit, f)) - z) for f, z in points) < 1:
            out[visit][chip] = (fit, ra0, dec0, len(points))
    return out


def on_chip(place, ra, dec):
    (a, b, c), ra0, dec0, _ = place
    w = flat(ra, dec, ra0, dec0) / 100
    return a + b * w + c * w.conjugate()


def edge(chip, z):
    """Pixels to the nearest edge. The two kinds of chip differ in size (https://rtn-115.lsst.io), and only the larger ones send alerts from x
    over 4061."""
    wide, high = (4096, 4004) if 36 <= chip <= 71 or 81 <= chip <= 161 else (4072, 4000)
    return min(z.real, z.imag, wide - 1 - z.real, high - 1 - z.imag)


def by_neighbours(fits, visit, chip, ra, dec):
    """The place on a chip with too few alerts, from the other chips of that exposure and how they lie to it in other exposures."""
    found = []
    for other, place in fits[visit].items():
        z = on_chip(place, ra, dec)
        if abs(z - 2000 * (1 + 1j)) > 13000:
            continue
        for v, around in fits.items():
            if v != visit and chip in around and other in around:
                (a, b, c), ra0, dec0, _ = around[other]
                w = (b.conjugate() * (z - a) - c * (z - a).conjugate()) / (abs(b) ** 2 - abs(c) ** 2)
                (a, b, c), ra1, dec1, _ = around[chip]
                w += flat(ra0, dec0, ra1, dec1) / 100
                found.append(a + b * w + c * w.conjugate())
    return complex(median(z.real for z in found), median(z.imag for z in found))


def drawn(folder, count):
    """150 exposures by lot, the maps of their chips and of those in FAILED, and the least distance of an alert from an edge."""
    # The question goes to ALeRCE, which hands out no more than 200,000 rows, and some exposures have 5,000 of them.
    some = random.Random(129).sample(sorted(v for v, n in count.items() if n >= 50), 150)
    groups = [sorted({v for i, visits in FAILED.items() for v in visits}), *(some[k : k + 30] for k in range(0, 150, 30))]
    fits, nearest = {}, 9e9
    for n, visits in enumerate(groups):
        query = "SELECT l.visit, l.detector, d.ra, d.dec, l.x, l.y FROM alerce_tap.lsst_detection AS l JOIN alerce_tap.detection AS d"
        query += f" ON d.oid = l.oid AND d.measurement_id = l.measurement_id AND d.sid = l.sid WHERE l.visit IN ({', '.join(map(str, visits))})"
        whole = lambda a: 1000 < len(a["data"]) < 200000
        rows = fetch(folder, f"alerts-{n}.json", TAP, whole, REQUEST="doQuery", LANG="ADQL", FORMAT="json", MAXREC=200000, QUERY=query)["data"]
        fits.update(places(rows))
        nearest = min([nearest] + [edge(r[1], complex(*r[4:])) for r in rows])
    return some, fits, nearest


def spot(fits, visit, ra, dec):
    """How far from the edge of its chip a star was, the chip and the place on it. None if it was on none, or nobody knows."""
    on = [(edge(d, z), d, z) for d, p in fits.get(visit, {}).items() if abs(dec - p[2]) < 0.4 for z in [on_chip(p, ra, dec)]]
    best = max(on, key=lambda x: x[0], default=(-99, 0, 0))
    return best if best[0] >= -12 else None


def chips(folder, answers):
    stars = kept(answers)[0]
    lost, count = {}, defaultdict(int)
    for i, rows in stars.items():
        for b, (_, points) in curve(list(rows.values())).items():
            for t, v, c, e, _ in points:
                if e < 0.1:
                    lost[i, v] = (c, b, t)
                    count[v] += 1
    some, fits, nearest = drawn(folder, count)
    print("Failed exposures, and where on the chip the star was")
    for i, visits in FAILED.items():
        for v in visits:
            ra, dec = stars[i][v][2:4]
            c, b, t = lost[i, v]
            on = {d: on_chip(p, ra, dec) for d, p in fits[v].items()}
            chip = DETECTOR.get(v) or max(on, key=lambda d: edge(d, on[d]))
            z = on[chip] if chip in on else by_neighbours(fits, v, chip, ra, dec)
            how = f"from {fits[v][chip][3]} alerts" if chip in on else "from the chips around it"
            print(f"   LSST {i} {t:.4f} {b} {100 * c:+.0f}%: chip {chip}, x {z.real:.0f}, y {z.imag:.0f}, {edge(chip, z):.1f} pixels from the edge{', on a dead amplifier' if dead(chip, z) else ''}, {how}")
    by_edge, on_dead, elsewhere, whole = defaultdict(list), [], [], []
    for (i, v), (c, b, t) in lost.items():
        if v not in some:
            continue
        where = spot(fits, v, *stars[i][v][2:4])
        if not where:
            continue
        far, chip, z = where
        whole.append(c < -0.5)
        by_edge[max(0, min(20, 2 * int(far // 2)))].append(c < -0.5)
        (on_dead if far >= 10 and dead(chip, z) else elsewhere if far >= 10 else []).append(c < -0.5)
    near = [x for k, v in by_edge.items() if k < 10 for x in v]
    share = lambda x: f"{sum(x)} of {len(x)} ({100 * sum(x) / len(x):.2f}%)"
    print(f"{len({v for v in some if v in fits})} exposures drawn by lot. Lost over half of the light: {share(whole)}")
    print(f"   the alert nearest to an edge is {nearest:.0f} pixels from it")
    print("   by pixels to the edge:", ", ".join(f"{k} to {k + 2}: {share(v)}" if k < 20 else f"more: {share(v)}" for k, v in sorted(by_edge.items())))
    print(f"   less than 10 pixels from an edge {share(near)}, on the four dead amplifiers {share(on_dead)}, elsewhere {share(elsewhere)};"
          f" the first two make {100 * (sum(near) + sum(on_dead)) / sum(whole):.0f}% of all")


def failed(folder, answers):
    """The rule of `Star.losses` in sky/star.blood, written apart from it. A loss is sure if a tenth of it is more than the error."""
    stars, count, deep, rows = kept(answers)[0], defaultdict(int), {}, []
    for i in stars:
        light = curve(list(stars[i].values()))
        every = sorted((t, -c, e) for _, points in light.values() for t, _, c, e, _ in points)
        when = [t for t, _, _ in every]
        for b, (_, points) in light.items():
            last = -1
            for t, v, c, e, _ in points:
                count[v] += e < 0.1
                if -c <= 0.5 or 5 * e > -c / 2:
                    last = -1
                    continue
                near = {m: every[bisect_left(when, t - m / 1440) : bisect_right(when, t + m / 1440)] for m in (5, 15, 60)}
                deep[i, v] = t, b, {m: any(lost < -c / 4 and 5 * err <= -c / 2 for _, lost, err in x) for m, x in near.items()}
                if t - last > 15 / 1440:
                    rows.append([])
                rows[-1].append((i, v))
                last = t
    gone = {m: {k for k, d in deep.items() if d[2][m]} for m in (5, 15, 60)}
    long = [r for r in rows if len(r) >= 3 and gone[15] & {*r}]
    out = gone[15] - {k for r in long for k in r}
    share = lambda x, of: f"{len(x)} of {len(of)} ({100 * len(x) / len(of):.1f}%)"
    print(f"Losses of over half of the light that are sure: {len(deep)}, in {len(rows)} rows in one band, {sum(len(r) >= 3 for r in rows)} of them three or longer")
    print("   less than a quarter as much was lost within", ", ".join(f"{m} minutes: {share(x, deep)}" for m, x in gone.items()))
    print(f"   left out as failed: {share(out, deep)}, in {len({i for i, _ in out})} stars")
    print("Stars with three or more in a row of which any would be left out")
    for i in sorted({r[0][0] for r in long}):
        own = [r for r in long if r[0][0] == i]
        print(f"   LSST {i}: kept", ", ".join(f"{len(r)} in {deep[r[0]][1]} from MJD {deep[r[0]][0]:.4f} to {deep[r[-1]][0]:.4f}" for r in own), f"and left out {sum(k[0] == i for k in out)} others")
    some, fits, _ = drawn(folder, count)
    where = defaultdict(list)
    for i, v in deep:
        if v in some and (place := spot(fits, v, *stars[i][v][2:4])):
            far, chip, z = place
            where["less than 10 pixels from an edge" if far < 10 else "on a dead amplifier" if dead(chip, z) else "elsewhere"].append((i, v))
    print("In the exposures drawn by lot, left out:", ", ".join(f"{k} {share(out & {*x}, x)}" for k, x in where.items()))


def dead(chip, z):
    """Four of the 16 parts of a chip that are read out by themselves, and that give next to no light."""
    left, top = DEAD.get(chip, (9e9, 0))
    return left <= z.real < left + 512 and top * 2002 <= z.imag < (top + 1) * 2002


# Star 7 in Gaia DR3: right ascension and declination in 2016.0, and its motion across and up in thousandths of an arcsec a year.
GAIA_7 = 148.7236323119532, 2.556900468471118, 56.470997, -86.596131
TAP = "https://tap.alerce.online/tap/sync"
# Chip: where the dead amplifier begins in x, and whether it is in the upper half. Found from the losses themselves.
DEAD = {22: (0, 0), 117: (0, 1), 178: (3563, 0), 186: (2036, 1)}
# Exposures of these stars that failed, by the number of the exposure.
FAILED = {
    170028488501755932: [2026102900255, 2026102900256, 2026110800385], 313985345560510491: [2026051100067],
    170032912155541564: [2026041100171, 2026051200126], 313761042215206924: [2026110400064, 2026021800111],
}
# The chip as Fink gives it in r:detector, where the place alone does not tell.
DETECTOR = {2026041100171: 16, 2026051200126: 45, 2026102900255: 94, 2026102900256: 94, 2026110800385: 117, 2026110400064: 185}

# The exposures that make the dips, for the stars whose dips are not eclipses.
SHOW = {
    170028485864587376: [61371.267, 61375.162], 313985345528004656: [61172.003, 61178.003, 61179.995], 170032912155541564: [61151.028, 61172.003, 61178.98],
    313985345560510491: [61172.003, 61178.005, 61178.98], 170028488501755932: [61343.1412, 61353.2555],
    170028514128429096: [61172.003, 61178.003, 61179.995], 170028485827362846: [61352.3326, 61356.225, 61375.163],
}

if __name__ == "__main__":
    todo = {"chance": chance, "dips": dips, "older": older, "bright": bright, "chips": chips, "failed": failed}
    if sys.argv[1:2] == [] or sys.argv[1] not in todo or len(sys.argv) != (4 if sys.argv[1] in ("chips", "failed") else 3):
        sys.exit(__doc__)
    todo[sys.argv[1]](*sys.argv[:1:-1])
