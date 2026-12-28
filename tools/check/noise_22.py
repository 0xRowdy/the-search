"""How strong AllWISE's noise at 22 micrometres is, and how many stars it alone brings through the cuts of the heat search.
docs/research/05-reproducing-hephaistos.md quotes both.

    uv run --no-project --with numpy==2.3.1 python -I tools/check/noise_22.py width DIR    # 20 small questions to IRSA, 90 seconds
    uv run --no-project --with numpy==2.3.1 python -I tools/check/noise_22.py stars DIR    # 104 more, about dust, 4 minutes

Answers are kept in DIR, so a second run asks nothing. It shares no code with the program, but reads its list of template stars.

`width` asks AllWISE for stars within a degree of 20 places. These are every second one of the 40 around which the search of results-2
looked for neighbours: random stars of the search where little dust glows. Faint galaxies shine at 22 micrometres too, but nothing that
shines has less than no light. So all is taken from what lies below the middle value, or from stars with nothing extra at 12 micrometres.

`stars` fits every swarm of the search's first grid to each of the search's 5,443 random stars, with its flux at 22 micrometres left open.
That gives all the fluxes there that some model takes. The bell curve is then added up over them: nothing is drawn, as the program does it.
"""
import csv, hashlib, math, re, subprocess, sys, time, urllib.parse
from pathlib import Path
from statistics import NormalDist, median

import numpy as np

HERE = Path(__file__).resolve().parents[2]
IRSA = "https://irsa.ipac.caltech.edu/"
RELEASE = "https://github.com/0xRowdy/the-search/releases/download/data-heat-1/"
SHA256 = {
    "gaia-stars.csv": "f32970cbbd4f520e58eec983e6ec1b7a1636facb954f32cf4f41f5e5b21cbc9f",
    "gaia-random-1.csv": "95dd58d4a252a137ac2f685bbb7fba4a6721a74da264fb253415886b6971171f",
    "gaia-random-2.csv": "7e127564431fe1cb26f4c4559ca7eb906b55bde73818d8c34fb58bfe28c3ade0",
}
PLACES = """137.1700 +27.7396,10.7570 +38.2360,153.4528 +72.4939,19.5796 -10.2809,86.8524 -61.6945,241.9458 +4.0530,74.5914 +4.4892,
317.8233 -23.4973,154.3817 +36.2293,54.2693 -36.2922,10.6328 +45.5244,243.9251 +54.5176,303.6062 -69.3035,330.0822 -35.9215,
202.6393 -32.7284,13.5307 -75.5920,311.0281 -2.1393,89.8742 -56.4062,270.7644 +46.1216,171.2634 +56.6856""".replace("\n", "").split(",")
# As bright as the stars that noise can lift (nine in ten of those have W1 from 11.1 to 13.4), with the colours of stars and not of galaxies
LIKE = "w1mpro>11 and w1mpro<14.5 and ext_flg=0 and cc_flags='0000' and j_m_2mass-k_m_2mass<0.85 and w1mpro-w2mpro<0.2"
MAGS = "phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag j_m h_m ks_m w1mpro w2mpro w3mpro w4mpro".split()
# Jy at magnitude 0 and isophotal wavelength (Wright et al. 2010)
WISE = {1: (306.682, 3.3526), 2: (170.663, 4.6028), 3: (29.045, 11.5608), 4: (8.284, 22.0883)}
# The cuts of Hephaistos II, and its first grid
CUT, CLOSE, KELVINS, COVERS = 3.5, 0.2, np.linspace(100, 700, 49), np.linspace(0.1, 0.9, 17)
# Width and middle of the noise, in the catalogue's errors, and how many errors it moves for each one that the star is too bright at 12
# micrometres: as the program takes it, its errors of the three, and other choices
NOISE = [("as the program takes it", 0.92, 0.0, 0.055), ("one error wider", 0.94, 0.0, 0.055), ("its middle one error higher", 0.92, 0.03, 0.055),
         ("its link one error stronger", 0.92, 0.0, 0.075), ("with no link", 0.92, 0.0, 0.0), ("with a link of 0.1", 0.92, 0.0, 0.1),
         ("as wide as most of the noise", 0.88, -0.02, 0.055), ("as its review measured it", 0.926, 0.087, 0.045), ("the catalogue's own errors", 1.0, 0.0, 0.0)]
# Above this much light at 100 micrometres, in MJy/sr, the search says that dust explains the heat
DUSTY = 4.2
# Gaia's rows for each random one (gaia_source has 1,811,709,771)
EACH = 1_811_709_771 / 2_000_000
SNR = 2.5 / math.log(10)
cdf = np.vectorize(NormalDist().cdf, otypes=[float])
flux = lambda m: 10 ** (-0.4 * np.asarray(m))


def fetch(folder, name, url, sha256=None, starts=b"", **query):
    """The answer, kept only if it is what was asked for."""
    path = folder / name
    if not path.exists():
        part = path.with_suffix(".part")
        full = url + ("?" + urllib.parse.urlencode(query) if query else "")
        subprocess.run(["curl", "--disable", "-fsSL", "--retry", "2", "--max-time", "120", "-o", part, full], check=True)
        time.sleep(1)
        part.rename(path)
    data = path.read_bytes()
    if not data.startswith(starts) or sha256 not in (None, hashlib.sha256(data).hexdigest()):
        sys.exit(f"{path} is not the answer that was asked for, so nothing is concluded. Delete it and run this again.")
    return data.decode()


def rows(text):
    lines = [l for l in text.splitlines() if not l.startswith("\\")]
    bars = [i for i, c in enumerate(lines[0]) if c == "|"]
    names = [c.strip() for c in lines[0].strip("| \n").split("|")]
    return [{n: l[a + 1:b + 1].strip() for n, a, b in zip(names, bars, bars[1:])} for l in lines if not l.startswith("|")]


def noise(seen, extra, name):
    """Middle and width of the noise at 22 micrometres where nothing is extra at 12, and how many errors it moves for each one at 12."""
    # Real light can only add, so what is below the middle is noise
    low = extra < np.median(extra)
    x, y = extra[low], np.minimum(seen[low], np.median(seen) + 3)
    link, start = np.polyfit(x, y, 1)
    link_error = np.std(y - link * x - start) / np.std(x) / math.sqrt(len(x))
    middle = float(np.median(seen[abs(extra) < 0.5]))
    rest = seen - middle - link * np.clip(extra, -3, 3)
    wide = math.sqrt(np.mean(rest[rest < 0] ** 2))
    print(f"{name:18} {len(seen):5} stars, middle {middle:+.3f}, width {wide:.3f} +- {wide / math.sqrt(len(seen)):.3f}, link {link:+.3f} +- {link_error:.3f}")
    return middle, wide, link


def width(folder):
    print("In the catalogue's errors, less the star's own light:")
    columns, parts = "w1mpro w2mpro w3flux w3sigflux w4flux w4sigflux".split(), []
    for k, place in enumerate(PLACES):
        text = fetch(folder, f"stars-{k}.tbl", IRSA + "cgi-bin/Gator/nph-query", starts=b"\\", catalog="allwise_p3as_psd", spatial="cone", radius=3600, objstr=place,
                     outfmt=1, selcols=",".join(columns), constraints=LIKE)
        parts.append(np.array([[float(r[c]) for c in columns] for r in rows(text) if "null" not in r.values()]))
    where = np.repeat(np.arange(len(parts)), [len(p) for p in parts])
    w1, w2, light12, error12, light22, error22 = np.concatenate(parts).T
    # W1-W4 of most stars is about 0.1, and a flux of 1 is magnitude 13.0. Their light at 12 micrometres is taken from stars of the same W1-W2
    seen = (light22 - flux(w1 - 0.1 - 13.0)) / error22
    own, colour = np.zeros(len(w1)), np.round((w1 - w2) / 0.03)
    for c in np.unique(colour):
        same = colour == c
        own[same] = np.median(light12[same] / flux(w1[same])) * flux(w1[same])
    extra = (light12 - own) / error12
    each = [noise(seen[where == k], extra[where == k], place) for k, place in enumerate(PLACES)]
    for name, some in (("W1 under 12", w1 < 12), ("W1 12 to 13", (w1 >= 12) & (w1 < 13)), ("W1 over 13", w1 >= 13), ("W1-W2 over 0.05", w1 - w2 > 0.05)):
        noise(seen[some], extra[some], name)
    middle, wide, link = noise(seen, extra, "all")
    print("From place to place the middles scatter by {:.3f}, the widths by {:.3f} and the links by {:.3f}".format(*np.std(each, axis=0, ddof=1)))
    print("Below, in errors: seen, with this noise, as the program takes it, with the catalogue's own errors")
    clipped = np.clip(extra, -3, 3)
    for c in (1.5, 2, 2.5, 3, 3.4, 3.8):
        print(f"  -{c}: {(seen < -c).sum()}, {cdf((-c - middle - link * clipped) / wide).sum():.1f}, "
              f"{cdf((-c - NOISE[0][2] - NOISE[0][3] * clipped) / NOISE[0][1]).sum():.1f}, {len(seen) * cdf(-c):.1f}")
    far = int((seen - middle - link * clipped < -3.3).sum())
    print("It goes 3.3 errors below its middle, as far as the stars of `stars` need, for {} stars, as noise of width {:.3f} does ({:.3f} to {:.3f})".format(
        far, *(3.3 / -NormalDist().inv_cdf(k / len(seen)) for k in (far, far - far**0.5, far + far**0.5))))
    print("Stars that are too bright at 12 micrometres by so many errors, and what one in 44 and one in 6 of them are below at 22: seen, with this noise")
    for a, b in ((-0.5, 0.5), (0.5, 1.5), (1.5, 2.5), (2.5, 3.5)):
        some = (extra >= a) & (extra < b)
        at = middle + link * np.mean(extra[some])
        print("  {} to {}: {} stars, {:.2f} and {:.2f}, {:.2f} and {:.2f}".format(a, b, some.sum(), *np.quantile(seen[some], [0.0228, 0.1587]), at - 2 * wide, at - wide))


def glow(table, band, kelvin):
    """What a blackbody of one solar luminosity gives in a WISE band at 10 pc, magnitude 0 being 1."""
    h, c, k, sigma = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8
    um, response, (zero, middle) = table[:, 0], table[:, 1], WISE[band]
    x = um * 1e-6
    planck = 2 * h * c * c / x**5 / np.expm1(np.minimum(h * c / (x * k * kelvin), 700))
    light = 3.828e26 * planck / (4 * sigma * kelvin**4 * 3.0856775814913673e17**2)
    return np.trapezoid(response * light, um) / np.trapezoid(response * zero * 1e-26 * (um / middle) ** 2 * c / x**2, um)


def number(r, name):
    return float(r[name]) if r[name] else math.nan


def absolute(r):
    return np.array([number(r, b) for b in MAGS]) - 5 * math.log10(number(r, "r_med_geo")) + 5


def joined(parts):
    """Overlapping stretches made into separate ones."""
    out = []
    for a, b in sorted(parts):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def stars(folder):
    table = {n: list(csv.DictReader(fetch(folder, n, RELEASE + n, SHA256[n]).splitlines())) for n in SHA256}
    wanted = set(re.findall(r"\d{8,}", (HERE / "heat/templates.blood").read_text()))
    likes = [r for r in table["gaia-stars.csv"] if r["source_id"] in wanted]
    assert len(likes) == 265
    templates, light = np.array([absolute(r) for r in likes]), [float(r["lum_flame"]) for r in likes]
    curve = {b: np.array([l.split()[:2] for l in fetch(folder, f"RSR-W{b}.txt", f"{IRSA}data/WISE/docs/release/All-Sky/expsup/figures/RSR-W{b}.EE.txt").splitlines()
                          if l.strip() and l.lstrip()[0] != "#"], dtype=float) for b in WISE}
    warm = np.array([[glow(curve[b], b, t) for b in WISE] for t in KELVINS])

    needed = MAGS + "ruwe classprob_dsc_combmod_star phot_g_mean_flux_over_error phot_g_n_obs w1mjd_mean w3mjd_mean ext_flag".split()
    sample = {r["source_id"]: r for k in (1, 2) for r in table[f"gaia-random-{k}.csv"] if all(r[c] for c in needed) and float(r["r_med_geo"]) < 300}
    flicker = lambda r: math.sqrt(float(r["phot_g_n_obs"])) / float(r["phot_g_mean_flux_over_error"])
    half = lambda r: int(min(43, max(0, 2 * float(r["phot_g_mean_mag"]))))
    usual = {}
    for r in sample.values():
        usual.setdefault(half(r), []).append(flicker(r))
    usual = {b: sorted(v)[len(v) // 2] for b, v in usual.items() if len(v) >= 10}

    lifted = []
    for r in sample.values():
        emits = r["ew_espels_halpha"] and float(r["ew_espels_halpha"]) + 3 * float(r["ew_espels_halpha_uncertainty"] or "nan") < 0
        steady = half(r) not in usual or flicker(r) <= 2 * usual[half(r)]
        if not (r["cc_flags"] == "0000" and r["ext_flag"] == "0" and r["w3mpro_error"] and SNR / float(r["w3mpro_error"]) >= CUT and steady and not emits
                and float(r["ruwe"]) <= 1.4 and float(r["classprob_dsc_combmod_star"]) > 0.9):
            continue
        m = absolute(r)
        apart = m[:6] - templates[:, :6]
        moved = apart.mean(axis=1)
        nearest = ((apart - moved[:, None]) ** 2).sum(axis=1).argmin()
        own = float(flux(templates[nearest, 9] + moved[nearest]))
        # The swarm gives next to nothing in the first six bands, so those rule out nearly every model
        shade = -2.5 * np.log10(1 - COVERS)
        six = ((templates[:, None, :6] + shade[None, :, None] - m[:6]) ** 2).sum(axis=2)
        parts = []
        for t, c in zip(*np.where(six <= 10 * CLOSE**2)):
            models = -2.5 * np.log10((1 - COVERS[c]) * flux(templates[t, 6:]) + COVERS[c] * light[t] * warm)
            left = 10 * CLOSE**2 - six[t, c] - ((models[:, :3] - m[6:9]) ** 2).sum(axis=1)
            parts += [(float(flux(w4 + math.sqrt(q))), float(flux(w4 - math.sqrt(q)))) for w4, q in zip(models[:, 3], left) if q >= 0]
        if parts:
            extra = SNR / float(r["w3mpro_error"]) * (1 - float(flux(templates[nearest, 8] + moved[nearest] - m[8])))
            lifted.append((r, own, extra, float(flux(m[9])), number(r, "w4mpro_error"), joined(parts)))

    steps = NormalDist()
    firsts = [steps.inv_cdf((k + 0.5) / 400) for k in range(400)]

    def lifts(own, extra, seen, listed, parts, wide, middle, link):
        """For how many stars of the search this one stands that the noise lifts."""
        if listed == listed:
            errors = [seen * listed / SNR]
        else:
            # A limit is two errors above what was seen, or above nothing if that was less
            errors = []
            for n in (NOISE[0][2] + NOISE[0][3] * extra + NOISE[0][1] * z for z in firsts):
                error = (seen - own) / (2 + n) if n > -2 else 0
                if error > 0 and own / error + n > 0:
                    errors += [error] * (own / error + n < 2)
                else:
                    errors.append(seen / 2)
        errors = np.array(errors)
        at = own / errors + middle + link * extra
        return EACH * float(np.mean(sum(cdf((np.maximum(b / errors, CUT) - at) / wide) - cdf((np.maximum(a / errors, CUT) - at) / wide) for a, b in parts)))

    counts = np.array([[lifts(*star[1:], *n[1:]) for n in NOISE] for star in lifted])
    # The others change nothing
    count = [k for k in range(len(lifted)) if counts[k].max() > 1e-3]
    haze = np.full(len(lifted), math.nan)
    for k in count:
        r = lifted[k][0]
        # The program's own question to IRSA's dust service (Schlegel et al. 1998)
        text = fetch(folder, f"dust-{r['source_id']}.xml", f"{IRSA}cgi-bin/DUST/nph-dust?locstr={float(r['ra']):.6f}+{float(r['dec']):+.6f}".replace("++", "+%2B") + "+equ+j2000&regSize=2")
        haze[k] = float(re.search(r"100 Micron Emission.*?<refPixelValue>\s*([-\d.]+)", text, re.S)[1])
    clear = haze <= DUSTY
    print(f"{len(sample)} random stars, each of which stands for {EACH:.0f}. {len(count)} of them count, {clear.sum()} where little dust glows")
    most = sorted(np.where(clear)[0], key=lambda k: lifted[k][2])
    middle_of = np.interp([0.05, 0.5, 0.95], np.cumsum(counts[most, 0]) / counts[most, 0].sum(), [lifted[k][2] for k in most])
    print("These are too bright at 12 micrometres by {:.1f} errors in the middle, and nine in ten by {:.2f} to {:.1f}".format(middle_of[1], middle_of[0], middle_of[2]))
    for k, (name, wide, middle, link) in enumerate(NOISE):
        print(f"{name:28} width {wide}, middle {middle:+.2f}, link {link}: {counts[clear, k].sum():5.2f} +- {math.sqrt((counts[clear, k]**2).sum()):.2f} stars where little dust glows, {counts[:, k].sum():5.2f} in all")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("width", "stars"):
        sys.exit(__doc__)
    where = Path(sys.argv[2])
    where.mkdir(parents=True, exist_ok=True)
    {"width": width, "stars": stars}[sys.argv[1]](where)
