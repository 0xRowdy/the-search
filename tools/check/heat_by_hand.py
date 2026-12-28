"""Four of the tests in docs/research/13-heat-stars-by-hand.md, for the stars that the heat search left open.

    python3 -I tools/check/heat_by_hand.py place  heat.json DIR    # where the heat is centred, and what lies there, a minute
    python3 -I tools/check/heat_by_hand.py radio  heat.json DIR    # LoTSS DR3 beside them, a minute
    python3 -I tools/check/heat_by_hand.py colour heat.json DIR    # is one of them two things? one picture
    python3 -I tools/check/heat_by_hand.py noise  DIR              # stars that noise at 22 um brings in, a minute

heat.json is in the release results-2. Every good answer is kept in DIR, so a second run asks nothing. An answer that is not what was
asked for stops the script. It shares no code with the program, but `noise` and `place` read its list of template stars.
"""
import array, csv, hashlib, json, math, re, subprocess, sys, urllib.parse
from pathlib import Path
from statistics import NormalDist, median

HERE = Path(__file__).resolve().parents[2]


def fetch(folder, name, url, sha256=None, starts=b"", **query):
    """The answer, kept in the folder only if it is what was asked for: an archive in trouble may send an empty page or an error."""
    path = folder / name
    good = lambda data: data.startswith(starts) and sha256 in (None, hashlib.sha256(data).hexdigest())
    if not path.exists():
        part = path.with_suffix(".part")
        full = url + ("?" + urllib.parse.urlencode(query) if query else "")
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "2", "--max-time", "120", "-o", part, full], check=True)
        if not good(part.read_bytes()):
            sys.exit(f"{name}: not the answer that was asked for, so nothing is concluded. It begins {part.read_bytes()[:100]!r}")
        part.rename(path)
    data = path.read_bytes()
    if not good(data):
        sys.exit(f"{path} is not the answer that was asked for. Delete it and run this again.")
    return data


RELEASE = "https://github.com/0xRowdy/the-search/releases/download/data-heat-1/"
GAIA_STARS = "f32970cbbd4f520e58eec983e6ec1b7a1636facb954f32cf4f41f5e5b21cbc9f"


def template_stars(text):
    """The search's 265 bare stars, from the recorded answer of Gaia's archive."""
    wanted = set(re.findall(r"\d{9,}", (HERE / "heat/templates.blood").read_text()))
    rows = [r for r in csv.DictReader(text.splitlines()) if r["source_id"] in wanted]
    assert len(rows) == 265
    return rows


def extra(r, likes, band=3):
    """Light above the star's own, in errors, and its share. Own: W1 and the usual colour of template stars within 0.3 mag in BP-RP."""
    red = lambda x: float(x["phot_bp_mean_mag"]) - float(x["phot_rp_mean_mag"])
    usual = median(float(t["w1mpro"]) - float(t[f"w{band}mpro"]) for t in likes if abs(red(t) - red(r)) < 0.3)
    own = 10 ** (-0.4 * (float(r["w1mpro"]) - usual - float(r[f"w{band}mpro"])))  # as a share of all the light
    return (1 - own) * 1.0857 / float(r[f"w{band}mpro_error"]), 1 - own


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
    text = fetch(folder, name, TAP, starts=b"ra,dec,e_ra,e_dec,peak_flux", REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="5000", QUERY=ask).decode()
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
            print(f"{name:20} LoTSS DR3 lists nothing within 10 arcmin, so it did not look there")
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


def centre(im, width, x, y, s):
    """Mean place of the light under a Gaussian window of `s` pixels that follows it (SExtractor's XWIN)."""
    height = len(im) // width
    for _ in range(300):
        total = mx = my = 0.0
        for j in range(max(0, int(y - 4 * s)), min(height, int(y + 4 * s) + 2)):
            for i in range(max(0, int(x - 4 * s)), min(width, int(x + 4 * s) + 2)):
                r2 = ((i - x) ** 2 + (j - y) ** 2) / s / s
                if r2 <= 16:
                    light = math.exp(-0.5 * r2) * im[j * width + i]
                    total, mx, my = total + light, mx + light * (i - x), my + light * (j - y)
        if total <= 0:
            return None
        x, y = x + 2 * mx / total, y + 2 * my / total
        if math.hypot(mx, my) < 1e-4 * total:
            return x, y


def pixels(raw):
    """Header and numbers of a FITS picture."""
    end = next(i for i in range(0, len(raw), 80) if raw[i:i + 80].strip() == b"END")
    cards = {raw[i:i + 8].decode().strip(): raw[i + 10:i + 80].decode().split("/")[0].strip(" '") for i in range(0, end, 80)}
    start, a = (end // 2880 + 1) * 2880, array.array("f")
    a.frombytes(raw[start:start + 4 * math.prod(int(cards[f"NAXIS{k + 1}"]) for k in range(int(cards["NAXIS"])))])
    if sys.byteorder == "little":
        a.byteswap()  # FITS is big-endian
    return cards, a


def colour(heat, folder):
    ra, dec = next((r, d) for s, r, d in open_stars(heat) if s == TWO)
    raw = fetch(folder, f"ls-dr11-{TWO}.fits", "https://www.legacysurvey.org/viewer/fits-cutout", starts=b"SIMPLE",
                ra=f"{ra:.6f}", dec=f"{dec:.6f}", layer="ls-dr11", pixscale=SCALE, size=SIZE, bands="griz")
    _, all_bands = pixels(raw)
    n, bands = SIZE * SIZE, {}
    for k, b in enumerate("griz"):
        a = all_bands[n * k:n * (k + 1)]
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
            p, q = (centre(im, SIZE, i, j, 1.2 / 2.3548 / SCALE) for im in (z, bands[b]))
            if p and q and math.hypot(p[0] - q[0], p[1] - q[1]) * SCALE < 0.5 and bands[b][j * SIZE + i] > 15 * noise[b]:
                shift = (-(q[0] - p[0]) * SCALE, (q[1] - p[1]) * SCALE)
                if math.hypot(i - half, j - half) < 6:
                    own = shift
                else:
                    others.append(shift)
        mid = [median(o[k] for o in others) for k in (0, 1)]
        spread = [1.4826 * median(abs(o[k] - mid[k]) for o in others) for k in (0, 1)]
        print(f"  {b}: {own[0]:+.3f} {own[1]:+.3f}; {len(others)} others {mid[0]:+.3f} {mid[1]:+.3f}, scatter {spread[0]:.3f} {spread[1]:.3f}")


# Where the 12 and 22 micrometre light is centred, and whether that fits the star or what lies near it.
ARCHIVE = "https://gea.esac.esa.int/tap-server/tap/sync"
BEAM = {3: 6.5, 4: 12.0}
LS, LOTSS, PS1, CATWISE = "Legacy Surveys DR11", "LoTSS DR3", "Pan-STARRS DR2", "CatWISE2020"
# Right ascension, declination and the error of the place on each axis, arcsec
NEAR = {
    "3162645863294782592": [("galaxy, " + LS, 113.931878, 13.055135, 0.1), ("point, " + LS, 113.931513, 13.054391, 0.1),
                            ("radio, " + LOTSS, 113.932537, 13.055161, 0.2)],
    "1371107973547799168": [("red object, by hand", 235.849263, 34.159560, 0.3)],
    "388496769931215104": [("extended, " + PS1, 8.172290, 44.339792, 0.2), ("source, " + CATWISE, 8.169283, 44.339578, 0.3),
                           ("source, " + CATWISE, 8.171679, 44.340291, 0.3)],
    "1150288006756417792": [("red source, " + CATWISE, 116.338831, 85.437558, 0.3)],
    "2956570141274256512": [("galaxy, " + LS, 78.443308, -25.187801, 0.1)],
    "6913401804588339456": [("point, " + LS, 310.918533, -5.939548, 0.1)],
    "4679238604089329152": [("second object, by hand", 65.602531, -57.480194, 0.1)],
    "326460090507878656": [("radio, " + LOTSS, 33.248018, 34.926913, 0.3)],
    "3842760462966350080": [("arc, by hand in Hyper Suprime-Cam", 136.834224, -0.483401, 1.0), ("Herschel, H-ATLAS DR1", 136.834562, -0.483486, 1.4)],
    "932266120962123136": [("galaxy, " + LS, 119.740648, 45.382241, 0.1), ("galaxy, " + LS, 119.739885, 45.379847, 0.1)],
    "2146092735729226112": [("radio, " + LOTSS, 282.737239, 52.505482, 1.2), ("doubtful, " + LS, 282.737413, 52.505030, 0.1)],
    "1473407875425581312": [("galaxy, " + LS, 201.868244, 35.411581, 0.1), ("radio, " + LOTSS, 201.868178, 35.411721, 0.1)],
    "3790857776059211392": [("blue point, " + LS, 169.493693, -1.811487, 0.1), ("galaxy, " + LS, 169.492263, -1.811550, 0.1),
                            ("galaxy, " + LS, 169.494158, -1.811793, 0.1)],
}


def pull(own, other, apart, s):
    """Where a window of `s` arcsec settles between a star and a second point `apart` arcsec from it."""
    under = lambda r: math.exp(-0.25 * (r / s) ** 2)
    other, at = other / under(apart), 0.0  # AllWISE gives only the light that falls under the star's own shape
    for _ in range(300):
        a, b = own * under(at), other * under(apart - at)
        at = apart * b / (a + b)
    return at


def moved_since(r):
    """How far the star was from its place of 2016.0 when WISE looked, arcsec east and north."""
    years = (float(r["w3mjd_mean"]) - 57388.5) / 365.25
    return float(r["pmra"]) * years / 1000, float(r["pmdec"]) * years / 1000


def shift(raw, r, ra, dec, b, likes):
    """Where a WISE picture shows the light: arcsec east and north of the star, the error of that, the extra light in errors and as a share, and S/N."""
    beam, moved = BEAM[b], moved_since(r)
    cards, im = pixels(raw)
    width, scale = int(cards["NAXIS1"]), float(cards["CDELT2"]) * 3600
    d, d0 = math.radians(dec + moved[1] / 3600), math.radians(float(cards["CRVAL2"]))
    a = math.radians(ra + moved[0] / 3600 / math.cos(math.radians(dec)) - float(cards["CRVAL1"]))
    x = float(cards["CRPIX1"]) - 1 + math.degrees(math.cos(d) * math.sin(a)) / float(cards["CDELT1"])
    y = float(cards["CRPIX2"]) - 1 + math.degrees(math.sin(d) * math.cos(d0) - math.cos(d) * math.sin(d0) * math.cos(a)) / float(cards["CDELT2"])
    sky = median(v for i, v in enumerate(im) if math.hypot(i % width - x, i // width - y) * scale > 2 * beam)
    at = centre([v - sky for v in im], width, x, y, beam / 2.3548 / scale)
    snr = 1.0857 / float(r[f"w{b}mpro_error"])
    # The program's own error of a centre (heat/checks.blood), set by 180 ordinary stars
    return ((x - at[0]) * scale, (at[1] - y) * scale, math.hypot(0.45, 1.6 * beam / 2.3548 / snr), *extra(r, likes, b), snr)


def place(heat, folder):
    found = json.loads(Path(heat).read_text())
    pictures = {}
    for d, status in zip(found["report"]["detections"], found["statuses"]):
        if status == "Unvetted":
            pictures[d["target"]["name"].split()[-1]] = {b: next(q for q in d["sources"] if f"-w{b}-int-" in q["url"]) for b in BEAM}
    ask = ("select g.source_id,g.pmra,g.pmdec,g.phot_bp_mean_mag,g.phot_rp_mean_mag,w.w1mpro,w.w3mpro,w.w3mpro_error,w.w4mpro,w.w4mpro_error,w.w3mjd_mean "
           "from gaiadr3.gaia_source as g join gaiadr3.allwise_best_neighbour as n on n.source_id=g.source_id "
           "join gaiadr1.allwise_original_valid as w on w.allwise_oid=n.allwise_oid where g.source_id in (" + ",".join(pictures) + ")")
    text = fetch(folder, "gaia-open.csv", ARCHIVE, starts=b"source_id,pmra", REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=ask).decode()
    rows = {r["source_id"]: r for r in csv.DictReader(text.splitlines())}
    likes = template_stars(fetch(folder, "gaia-stars.csv", RELEASE + "gaia-stars.csv", GAIA_STARS).decode())
    print("Shifts are arcsec east and north of the star's place when WISE looked. chi2 is for 2 numbers in each band.")
    for number, (name, ra, dec) in enumerate(open_stars(heat), 1):
        r, seen, squeeze = rows[name], {}, math.cos(math.radians(dec))
        moved = moved_since(r)
        for b in BEAM:
            source = pictures[name][b]
            seen[b] = shift(fetch(folder, f"wise-{name}-w{b}.fits", source["url"], source["sha256"], b"SIMPLE"), r, ra, dec, b, likes)

        def misfit(east, north, error):
            out, apart = [], math.hypot(east, north)
            for b, (e, n, own, _, share, _) in seen.items():
                f = pull(1 - share, share, apart, BEAM[b] / 2.3548) / apart if apart else 0.0
                out.append(((e - f * east) ** 2 + (n - f * north) ** 2) / (own**2 + (f * error) ** 2))
            return f"{out[0]:.1f} + {out[1]:.1f} = {sum(out):.1f}"

        print(f"{number:2} {name}: at 12 um {seen[3][3]:.1f} errors extra, {seen[3][4]:.0%} of the light; S/N at 22 um {seen[4][5]:.1f}; "
              + "; ".join(f"W{b} {q[0]:+.1f} {q[1]:+.1f} ({q[2]:.1f})" for b, q in seen.items()))
        print(f"     chi2 at the star {misfit(0, 0, 0)}")
        for what, ra1, dec1, error in NEAR.get(name, []):
            east, north = (ra1 - ra) * squeeze * 3600 - moved[0], (dec1 - dec) * 3600 - moved[1]
            print(f"     chi2 at {east:+.1f} {north:+.1f}, {what}: {misfit(east, north, error)}")


# Noise at 22 micrometres.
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
    absolute = lambda r, bands: [float(r[b]) - 5 * math.log10(float(r["r_med_geo"]) / 10) for b in bands]
    likes = template_stars(text)
    templates = [(absolute(r, MAGS), float(r["lum_flame"])) for r in likes]
    curves = {}
    for b in WISE:
        lines = fetch(folder, f"RSR-W{b}.txt", f"{IRSA}data/WISE/docs/release/All-Sky/expsup/figures/RSR-W{b}.EE.txt").decode().splitlines()
        curves[b] = [tuple(map(float, l.split()[:2])) for l in lines if l.strip() and l.lstrip()[0] != "#"]
    warm = [[glow(curves[b], b, t) for b in WISE] for t in KELVINS]

    z, errors, zeros = [], [], []
    for k, (ra, dec) in enumerate(FIELDS):
        table = fetch(folder, f"noise-{k}.tbl", IRSA + "cgi-bin/Gator/nph-query", starts=b"\\", catalog="allwise_p3as_psd", spatial="cone", radius=3600,
                      objstr=f"{ra:.4f} {dec:+.4f}", outfmt=1, selcols="ra,dec,w4mpro,w4sigmpro,w4flux,w4sigflux", constraints=LIKE).decode()
        lines = [l for l in table.splitlines() if not l.startswith("\\")]
        bars = [i for i, c in enumerate(lines[0]) if c == "|"]
        names = [c.strip() for c in lines[0].strip("| \n").split("|")]
        rows = 0
        for l in lines:
            if l.startswith("|"):
                continue
            r = {n: l[a + 1:b + 1].strip() for n, a, b in zip(names, bars, bars[1:])}
            rows += 1
            flux, error = float(r["w4flux"]), float(r["w4sigflux"])
            z.append(flux / error)
            errors.append(error)
            if r["w4sigmpro"] != "null":
                zeros.append(float(r["w4mpro"]) + 2.5 * math.log10(flux))
        if not rows:
            sys.exit(f"noise-{k}.tbl has no stars, which cannot be. Delete it and run this again.")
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
    levels = [errors[int(q * len(errors))] for q in (0.1, 0.3, 0.5, 0.7, 0.9)]
    # What noise lifts over the cut, in steps of its chance that get finer towards the rare, strong cases
    edges = [1 - i / 20 for i in range(20)] + [0.05 / 2**i for i in range(1, 12)] + [0.0]
    found, lifted = [[0.0, 0.0, 0.0] for _ in trials], [[] for _ in trials]
    for r in stars:
        m, away = absolute(r, MAGS[:9]), 5 * math.log10(float(r["r_med_geo"]) / 10)
        own = 10 ** (-0.4 * (float(r["w1mpro"]) - 0.35 - zero))  # W1-W4 of a bare red dwarf is about 0.35
        spikes = []
        for t, (_, width, middle) in enumerate(trials):
            for error in levels:
                a = own / error + middle
                share = 1 - normal.cdf((CUT - a) / width)
                for q0, q1 in zip(edges[1:], edges) if a < 3 else ():
                    snr = a + width * normal.inv_cdf(1 - share * (q0 + q1) / 2)
                    spikes.append((t, snr, share * (q1 - q0) / len(levels), zero - 2.5 * math.log10(snr * error) - away))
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
            lifted[t].append((extra(r, likes)[0], share))
    for (label, *_), (low, middle, high), stars in zip(trials, found, lifted):
        print(f"With {label}: {low + middle + high:.1f} stars in the whole search, by S/N in W4: {low:.1f} from 3.5, {middle:.1f} from 4, {high:.2f} from 4.5")
        total = sum(w for _, w in stars)
        print("  their extra light at 12 um:", ", ".join(f"{sum(w for e, w in stars if e >= n) / total:.0%} have {n} errors or more" for n in (2, 3, 4, 5)))
    print("That is before H-alpha, dust and the other checks.")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    if what not in ("place", "radio", "colour", "noise") or len(rest) != (1 if what == "noise" else 2):
        sys.exit(__doc__)
    folder = Path(rest[-1])
    folder.mkdir(parents=True, exist_ok=True)
    noise(folder) if what == "noise" else globals()[what](rest[0], folder)
