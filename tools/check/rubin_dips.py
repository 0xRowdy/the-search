"""The tests in docs/research/16-rubin-dips-by-hand.md, for the dips that the sky search found in Rubin's deep fields.

    python3 -I tools/check/rubin_dips.py chance REPORTS   # what chance alone gives in the 16 reports, a second
    python3 -I tools/check/rubin_dips.py dips   DIR       # the faint exposures of each star, and the periods, a minute
    python3 -I tools/check/rubin_dips.py older  DIR       # the same stars in ZTF, half a minute
    python3 -I tools/check/rubin_dips.py bright ANSWERS   # how much light stars lose by how bright they are, a minute

REPORTS is a folder with sky-1.json to sky-16.json, from the release results-3. ANSWERS is the folder in which that search kept
the answers of Fink (data/rubin-61402); `the-search sky` makes one for the day it runs. Every good answer is kept in DIR, so a
second run asks nothing. An answer that is not what was asked for stops the script. It shares no code with the program.
"""
import json, math, re, subprocess, sys, time, urllib.parse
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
    total, found, still, searched = [0.0] * 4, 0, 0, 0
    print("strip  searched  dips  open | nights shuffled: dips, open | the same without the stars that had a dip")
    for n in range(1, 17):
        file = json.loads((Path(folder) / f"sky-{n}.json").read_text())
        report, status = file["report"], file["statuses"]
        text = next(c["what"] for c in report["controls"] if "shuffled" in c["what"])
        both = [float(x) for x in re.search(r"that is (\d+\.\d+), of which no check explains (\d+\.\d+)", text).groups()]
        rest = re.search(r"and (\d+\.\d+) and (\d+\.\d+) without the", text)
        both += [float(x) for x in rest.groups()] if rest else both
        total = [a + b for a, b in zip(total, both)]
        searched, found, still = searched + report["targets"], found + len(status), still + status.count("Unvetted")
        print(f"{n:5} {report['targets']:9} {len(status):5} {status.count('Unvetted'):5} | {both[0]:.2f} {both[1]:.2f} | {both[2]:.2f} {both[3]:.2f}")
    print(f"  all {searched:9} {found:5} {still:5} | {total[0]:.2f} {total[1]:.2f} | {total[2]:.2f} {total[3]:.2f}")
    for what, k, means in ("dips", found, (total[0], total[2])), ("open dips", still, (total[1], total[3])):
        print(f"{k} {what}: the chance of so many or more is {poisson(k, means[0]):.3f}, and {poisson(k, means[1]):.4f} without those stars")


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
    return sorted(best)[:4], median(x for x, _ in tried)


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
            best, usual = periods(together(stars[i]), *search)
            print(f"   periods from {search[0]} to {search[1]} days, share of the scatter left (a usual period leaves {usual:.2f}):", ", ".join(f"{p:.5f} d {x:.3f}" for x, p in best))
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
    print("\nLSST 313875416100110385: the place at which Rubin measures it moved")
    for b, (_, points) in stars[313875416100110385].items():
        old = [p for p in points if p[0] > 61350 and p[4] > 0.05]
        new = [p for p in points if p[4] < 0.05]
        if len(old) > 4 and len(new) > 4:
            print(f"   {b}: until {old[-1][0]:.4f} {median(p[4] for p in old):.3f} arcsec from where it is now, middle {100 * median(p[2] for p in old):+.1f}% ({len(old)});"
                  f" from {new[0][0]:.4f} at the new place, {100 * median(p[2] for p in new):+.1f}% ({len(new)})")


# ---- the years before Rubin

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
        if i == 313985345528004656:
            # 12 steps, for the dip lasts longer than an eighth of a turn. By hand all periods from 0.2 days up were tried.
            flux = [(t, 10 ** (-0.4 * d), 1 / ((0.92 * e) ** 2 + 0.015**2)) for p in points.values() for t, d, e in p]
            best, usual = periods(flux, 0.9, 2.1, 12)
            print(f"   share of the scatter left (a usual period leaves {usual:.2f}):", ", ".join(f"{p:.5f} d {x:.3f}" for x, p in best))
            for name, p in sorted(points.items()):
                phase = defaultdict(list)
                for t, d, _ in p:
                    phase[int(t / best[0][1] % 1 * 20)].append(d)
                print(f"   {name}, magnitudes fainter in 20 steps of {best[0][1]:.5f} d:", " ".join(f"{median(phase[k]):+.2f}" if len(phase[k]) > 2 else "?" for k in range(20)))


# ---- bright stars


def bright(folder):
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
    blur = {v: median(x) for v, x in blur.items()}
    by_light, by_blur, exposure, curves = defaultdict(list), defaultdict(list), defaultdict(list), {}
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


# The exposures that make the dips, for the stars whose dips are not eclipses.
SHOW = {
    170028485864587376: [61371.267, 61375.162], 313985345528004656: [61172.003, 61178.003, 61179.995], 170032912155541564: [61151.028, 61172.003, 61178.98],
    313985345560510491: [61172.003, 61178.005, 61178.98], 170028488501755932: [61343.1412, 61353.2555],
    170028514128429096: [61172.003, 61178.003, 61179.995], 170028485827362846: [61352.3326, 61356.225, 61375.163],
}

if __name__ == "__main__":
    todo = {"chance": chance, "dips": dips, "older": older, "bright": bright}
    if len(sys.argv) != 3 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    todo[sys.argv[1]](sys.argv[2])
