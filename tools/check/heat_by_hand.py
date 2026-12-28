"""Three of the tests in docs/research/13-heat-stars-by-hand.md, for the stars that the heat search left open.

    python3 -I tools/check/heat_by_hand.py radio  heat.json DIR    # LoTSS DR3 beside them, a minute
    python3 -I tools/check/heat_by_hand.py colour heat.json DIR    # is one of them two things? one picture
    python3 -I tools/check/heat_by_hand.py noise  DIR              # stars that noise at 22 um brings in, a minute

heat.json is in the release results-2. Everything fetched is kept in DIR, so a second run asks nothing. It shares no code with the
program, but `noise` reads its list of template stars, because it has to search as the program does.
"""
import array, csv, hashlib, json, math, re, subprocess, sys, urllib.parse
from pathlib import Path
from statistics import NormalDist, median

HERE = Path(__file__).resolve().parents[2]


def fetch(folder, name, url, sha256=None, **query):
    path = folder / name
    if not path.exists():
        part = path.with_suffix(".part")
        full = url + ("?" + urllib.parse.urlencode(query) if query else "")
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "2", "--max-time", "120", "-o", part, full], check=True)
        part.rename(path)
    data = path.read_bytes()
    assert sha256 in (None, hashlib.sha256(data).hexdigest()), f"{name} is not the file this was written for"
    return data


def open_stars(path):
    found = json.loads(Path(path).read_text())
    for d, status in zip(found["report"]["detections"], found["statuses"]):
        if status == "Unvetted":
            yield d["target"]["name"].split()[-1], d["target"]["ra"], d["target"]["dec"]


# Radio sources at 144 MHz. Shimwell et al. 2026 (arXiv:2602.15949), through ASTRON's own archive.
REACH, FIELD = 3.5, 600.0
# For G the source is known, an active galaxy (arXiv:2501.05152). Beside D Webb saw a galaxy (arXiv:2607.09460), but 2 arcsec from this source.
KNOWN = [("D of Hephaistos", 2660349163149053824), ("G of Hephaistos", 2644370304260053376)]


TAP = "https://vo.astron.nl/tap/sync"


def around(folder, name, places, reach):
    """What LoTSS DR3 lists within `reach` arcsec of any of the places."""
    where = " or ".join(f"1=contains(point('ICRS',ra,dec),circle('ICRS',{ra:.6f},{dec:.6f},{reach / 3600:.6f}))" for ra, dec in places)
    ask = "select ra,dec,e_ra,e_dec,peak_flux,e_peak_flux,total_flux from lotss_dr3.main_sources where " + where
    text = fetch(folder, name, TAP, REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="5000", QUERY=ask).decode()
    return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(text.splitlines())]


def offset(r, ra, dec):
    return ((r["ra"] - ra + 180) % 360 - 180) * math.cos(math.radians(dec)) * 3600, (r["dec"] - dec) * 3600


def radio(heat, folder):
    recorded = csv.DictReader(fetch(folder, "gaia-stars.csv", RELEASE + "gaia-stars.csv", GAIA_STARS).decode().splitlines())
    places = {int(r["source_id"]): (float(r["ra"]), float(r["dec"])) for r in recorded}
    expected = 0.0
    for name, ra, dec in [(n, *places[i]) for n, i in KNOWN] + list(open_stars(heat)):
        rows = []
        for r in around(folder, f"lotss-{name.replace(' ', '-')}.csv", [(ra, dec)], FIELD):
            east, north = offset(r, ra, dec)
            rows.append((math.hypot(east, north), east, north, r["peak_flux"], r["e_peak_flux"], r["total_flux"]))
        if not rows:
            print(f"{name:20} not covered")
            continue
        chance = len(rows) * (REACH / FIELD) ** 2
        expected += chance * (name not in dict(KNOWN))
        near = [f'{q:.1f}" ({e:+.1f} east, {n:+.1f} north), {p:.2f} +- {s:.2f} mJy a beam, {t:.1f} in all' for q, e, n, p, s, t in sorted(rows) if q < 10]
        print(f"{name:20} {len(rows):3} within 10 arcmin, so by chance {chance:.4f} within {REACH}\": {'; '.join(near) or 'nothing within 10 arcsec'}")
    print(f"By chance {expected:.3f} of the open stars have one within {REACH} arcsec.")
    # Does a source there mean anything? The stars whose heat WISE itself sees beside the star should have more of them than chance gives.
    found = json.loads(Path(heat).read_text())
    beside = []
    for d in found["report"]["detections"]:
        explained = {c["name"] for c in d["checks"] if c["outcome"] == "Explained"}
        if "heat beside the star" in explained and "nebula" not in explained and d["target"]["dec"] > -10:
            beside.append((d["target"]["ra"], d["target"]["dec"]))
    inner, outer, away = 20, 45, []
    for i in range(0, len(beside), 12):
        rows = around(folder, f"lotss-beside-{i}.csv", beside[i:i + 12], outer)
        away.append([math.hypot(*offset(r, *place)) for place in beside[i:i + 12] for r in rows])
    away = [q for part in away for q in part if q < outer]
    print(f"{len(beside)} stars north of -10 degrees have their heat beside them. LoTSS sources near them:", "; ".join(
        f'{sum(q < reach for q in away)} within {reach}", by chance {sum(q > inner for q in away) * reach**2 / (outer**2 - inner**2):.1f}' for reach in (REACH, 5, 10)))


# One star whose place depends on the colour.
TWO, SCALE, SIZE = "4679238604089329152", 0.262, 512


def centre(im, x, y, fwhm=1.2):
    """Mean place of the light under a Gaussian window that follows it (SExtractor's XWIN)."""
    s = fwhm / 2.3548 / SCALE
    for _ in range(200):
        total = mx = my = 0.0
        for j in range(max(0, int(y - 4 * s)), min(SIZE, int(y + 4 * s) + 2)):
            for i in range(max(0, int(x - 4 * s)), min(SIZE, int(x + 4 * s) + 2)):
                light = math.exp(-0.5 * ((i - x) ** 2 + (j - y) ** 2) / s / s) * im[j * SIZE + i]
                total, mx, my = total + light, mx + light * (i - x), my + light * (j - y)
        if total <= 0:
            return None
        x, y = x + 2 * mx / total, y + 2 * my / total
        if math.hypot(mx, my) < 1e-4 * total:
            return x, y


def colour(heat, folder):
    ra, dec = next((r, d) for s, r, d in open_stars(heat) if s == TWO)
    raw = fetch(folder, f"ls-dr11-{TWO}.fits", "https://www.legacysurvey.org/viewer/fits-cutout",
                ra=f"{ra:.6f}", dec=f"{dec:.6f}", layer="ls-dr11", pixscale=SCALE, size=SIZE, bands="griz")
    end = next(i for i in range(0, len(raw), 80) if raw[i:i + 80].strip() == b"END")
    start, n = (end // 2880 + 1) * 2880, SIZE * SIZE
    bands = {}
    for k, b in enumerate("griz"):
        a = array.array("f", raw[start + 4 * n * k:start + 4 * n * (k + 1)])
        a.byteswap()  # FITS is big-endian, and this is meant for a little-endian machine
        sky = median(a)
        bands[b] = [v - sky for v in a]
    noise = {b: 1.4826 * median(abs(v) for v in im) for b, im in bands.items()}
    z, half, places = bands["z"], (SIZE - 1) / 2, []
    for j in range(30, SIZE - 30):
        for i in range(30, SIZE - 30):
            v = z[j * SIZE + i]
            if v > 60 * noise["z"] and v == max(z[q * SIZE + p] for q in range(j - 5, j + 6) for p in range(i - 5, i + 6)):
                places.append((i, j))
    print(f"{TWO}: place in g, r and i less that in z, arcsec east and north")
    for b in "gri":
        others, own = [], None
        for i, j in places:
            p, q = centre(z, i, j), centre(bands[b], i, j)
            if p and q and math.hypot(p[0] - q[0], p[1] - q[1]) * SCALE < 0.5 and bands[b][j * SIZE + i] > 15 * noise[b]:
                shift = (-(q[0] - p[0]) * SCALE, (q[1] - p[1]) * SCALE)
                if math.hypot(i - half, j - half) < 6:
                    own = shift
                else:
                    others.append(shift)
        mid = [median(o[k] for o in others) for k in (0, 1)]
        spread = [1.4826 * median(abs(o[k] - mid[k]) for o in others) for k in (0, 1)]
        print(f"  {b}: {own[0]:+.3f} {own[1]:+.3f}; {len(others)} others {mid[0]:+.3f} {mid[1]:+.3f}, scatter {spread[0]:.3f} {spread[1]:.3f}")


# Noise at 22 micrometres.
RELEASE = "https://github.com/0xRowdy/the-search/releases/download/data-heat-1/"
GAIA_STARS = "f32970cbbd4f520e58eec983e6ec1b7a1636facb954f32cf4f41f5e5b21cbc9f"
RANDOM = {1: "95dd58d4a252a137ac2f685bbb7fba4a6721a74da264fb253415886b6971171f", 2: "7e127564431fe1cb26f4c4559ca7eb906b55bde73818d8c34fb58bfe28c3ade0"}
IRSA = "https://irsa.ipac.caltech.edu/"
# Where the noise is measured: 12 places away from the Milky Way's plane, one degree around each.
FIELDS = [(30, -20), (60, -40), (150, 20), (170, 40), (200, 10), (210, 50), (230, 30), (330, -30), (345, 5), (10, 25), (140, -5), (190, -20)]
# Red dwarfs as bright as the open stars, by their colours; galaxies come along, so only what is below zero is taken for noise.
LIKE = ("w1mpro>11.9 and w1mpro<14.8 and ext_flg=0 and cc_flags='0000' and w1mpro-w2mpro>0.05 and w1mpro-w2mpro<0.35 "
        "and j_m_2mass-h_m_2mass<0.72 and h_m_2mass-k_m_2mass>0.15")
MAGS = "phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag j_m h_m ks_m w1mpro w2mpro w3mpro w4mpro".split()
# Jy at magnitude 0 and isophotal wavelength (Wright et al. 2010)
WISE = {1: (306.682, 3.3526), 2: (170.663, 4.6028), 3: (29.045, 11.5608), 4: (8.284, 22.0883)}
# The first grid of Hephaistos II, and how close a model must come, in magnitudes over ten bands
KELVINS, COVERS, CLOSE = [100 + 12.5 * i for i in range(49)], [0.1 + 0.05 * i for i in range(17)], 0.2
STARS, SAMPLE = 4_930_568, 5443  # within 300 pc, and how many of them the random sample holds (docs/research/05)
CUT = 3.5


def glow(curve, band, kelvin):
    """What a blackbody of one solar luminosity gives in a WISE band at 10 pc, magnitude 0 being 1."""
    h, c, k, sigma = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8
    zero, middle = WISE[band]
    top = bottom = 0.0
    for (u0, r0), (u1, r1) in zip(curve, curve[1:]):
        for um, r in ((u0, r0), (u1, r1)):
            x = um * 1e-6
            planck = 2 * h * c * c / x**5 / math.expm1(min(700, h * c / (x * k * kelvin)))
            top += (u1 - u0) / 2 * r * 3.828e26 * planck / (4 * sigma * kelvin**4 * 3.0856775814913673e17**2)
            bottom += (u1 - u0) / 2 * r * zero * 1e-26 * (um / middle) ** 2 * c / x**2
    return top / bottom


def noise(folder):
    text = fetch(folder, "gaia-stars.csv", RELEASE + "gaia-stars.csv", GAIA_STARS).decode()
    wanted = set(re.findall(r"\d{9,}", (HERE / "heat/templates.blood").read_text()))
    absolute = lambda r, bands: [float(r[b]) - 5 * math.log10(float(r["r_med_geo"]) / 10) for b in bands]
    templates = [(absolute(r, MAGS), float(r["lum_flame"])) for r in csv.DictReader(text.splitlines()) if r["source_id"] in wanted]
    assert len(templates) == 265
    curves = {}
    for b in WISE:
        lines = fetch(folder, f"RSR-W{b}.txt", f"{IRSA}data/WISE/docs/release/All-Sky/expsup/figures/RSR-W{b}.EE.txt").decode().splitlines()
        curves[b] = [tuple(map(float, l.split()[:2])) for l in lines if l.strip() and l.lstrip()[0] != "#"]
    warm = [[glow(curves[b], b, t) for b in WISE] for t in KELVINS]

    z, errors, zeros = [], [], []
    for k, (ra, dec) in enumerate(FIELDS):
        table = fetch(folder, f"noise-{k}.tbl", IRSA + "cgi-bin/Gator/nph-query", catalog="allwise_p3as_psd", spatial="cone", radius=3600,
                      objstr=f"{ra:.4f} {dec:+.4f}", outfmt=1, selcols="ra,dec,w4mpro,w4sigmpro,w4flux,w4sigflux", constraints=LIKE).decode()
        lines = [l for l in table.splitlines() if not l.startswith("\\")]
        bars = [i for i, c in enumerate(lines[0]) if c == "|"]
        names = [c.strip() for c in lines[0].strip("| \n").split("|")]
        for l in lines:
            if l.startswith("|"):
                continue
            r = {n: l[a + 1:b + 1].strip() for n, a, b in zip(names, bars, bars[1:])}
            flux, error = float(r["w4flux"]), float(r["w4sigflux"])
            z.append(flux / error)
            errors.append(error)
            if r["w4sigmpro"] != "null":
                zeros.append(float(r["w4mpro"]) + 2.5 * math.log10(flux))
    errors, zero, normal = sorted(errors), median(zeros), NormalDist()
    print(f"W4 at {len(z)} stars, in errors: middle {median(z):+.2f};", ", ".join(
        f"{sum(v < -c for v in z)} below -{c} where the catalogue's errors say {len(z) * normal.cdf(-c):.0f}" for c in (2, 2.5, 3)))
    # The same tail as one Gaussian around the middle value, from the share below -2
    narrow = (2 + median(z)) / -normal.inv_cdf(sum(v < -2 for v in z) / len(z))

    stars = []
    for k, sha in RANDOM.items():
        for r in csv.DictReader(fetch(folder, f"gaia-random-{k}.csv", RELEASE + f"gaia-random-{k}.csv", sha).decode().splitlines()):
            if not all(r[b] for b in MAGS[:9] + ["r_med_geo", "w3mpro_error", "ruwe", "classprob_dsc_combmod_star"]):
                continue
            if (float(r["r_med_geo"]) <= 300 and r["cc_flags"] == "0000" and r["ext_flag"] == "0" and float(r["ruwe"]) <= 1.4
                    and float(r["classprob_dsc_combmod_star"]) >= 0.9 and float(r["w3mpro_error"]) <= 1.0857 / CUT):
                stars.append(r)
    print(f"{len(stars)} of {SAMPLE} random stars pass every other cut that was tried, with S/N {CUT} in W3")
    trials = [("the catalogue's errors", 1.0, 0.0), (f"errors {narrow:.2f} times those, as measured", narrow, median(z))]
    levels, steps = [errors[int(q * len(errors))] for q in (0.1, 0.3, 0.5, 0.7, 0.9)], [(i + 0.5) / 25 for i in range(25)]
    found = [[0.0, 0.0, 0.0] for _ in trials]
    for r in stars:
        m, away = absolute(r, MAGS[:9]), 5 * math.log10(float(r["r_med_geo"]) / 10)
        own = 10 ** (-0.4 * (float(r["w1mpro"]) - 0.35 - zero))  # W1-W4 of a bare red dwarf is about 0.35
        spikes = []
        for t, (_, width, middle) in enumerate(trials):
            for error in levels:
                a = own / error + middle
                share = 1 - normal.cdf((CUT - a) / width)
                for q in steps if a < 3 else ():
                    snr = a + width * normal.inv_cdf(1 - share * q)
                    spikes.append((t, snr, share / len(levels) / len(steps), zero - 2.5 * math.log10(snr * error) - away))
        if not spikes:
            continue
        # For each magnitude in W4: the least the other nine bands leave, over all models
        passed, most = set(), 10 * CLOSE**2
        for mags, light in templates:
            apart = [a - b for a, b in zip(mags[:6], m[:6])]
            one, two = sum(apart), sum(v * v for v in apart)
            for cover in COVERS:
                shade = -2.5 * math.log10(1 - cover)
                six = two + 2 * shade * one + 6 * shade**2
                if six > most:
                    continue
                bare = [(1 - cover) * 10 ** (-0.4 * v) for v in mags[6:]]
                for row in warm:
                    left = [-2.5 * math.log10(s + cover * light * g) for s, g in zip(bare, row)]
                    nine = six + sum((a - b) ** 2 for a, b in zip(left[:3], m[6:]))
                    if nine <= most:
                        passed.update(k for k, s in enumerate(spikes) if nine + (left[3] - s[3]) ** 2 <= most)
        for k in passed:
            t, snr, share, _ = spikes[k]
            found[t][min(2, int((snr - CUT) / 0.5))] += share * STARS / SAMPLE
    for (label, *_), (low, middle, high) in zip(trials, found):
        print(f"With {label}: {low + middle + high:.1f} stars in the whole search, by S/N in W4: {low:.1f} from 3.5, {middle:.1f} from 4, {high:.2f} from 4.5")
    print("That is before H-alpha, dust and the other checks.")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    if what not in ("radio", "colour", "noise") or len(rest) != (1 if what == "noise" else 2):
        sys.exit(__doc__)
    folder = Path(rest[-1])
    folder.mkdir(parents=True, exist_ok=True)
    noise(folder) if what == "noise" else globals()[what](rest[0], folder)
