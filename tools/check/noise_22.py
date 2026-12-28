"""How strong AllWISE's noise at 22 micrometres is, and how many stars it alone brings through the cuts of the heat search.
docs/research/05-reproducing-hephaistos.md quotes both.

    uv run --no-project --with numpy==2.3.1 python -I tools/check/noise_22.py width DIR    # 20 small questions to IRSA, 3 minutes
    uv run --no-project --with numpy==2.3.1 python -I tools/check/noise_22.py stars DIR    # the search's 5,443 random stars, 20 seconds

Answers are kept in DIR, so a second run asks nothing. It shares no code with the program, but reads its list of template stars.

`width` asks AllWISE for red dwarfs, by their colours, within a degree of 20 places. These are every second one of the 40 around which the
search of results-2 looked for neighbours: random stars of the search where little dust glows. Galaxies have such colours too, but
nothing that shines has less than no light. So the width is taken from what lies below the middle value.

`stars` fits every swarm of the search's first grid to every random star, with its flux at 22 micrometres left open. That gives all the
fluxes there that some model takes. The bell curve is then added up over them: nothing is drawn, as the program does it.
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
# As bright as the stars that noise can lift: nine in ten of those have W1 from 11.1 to 13.4
LIKE = ("w1mpro>10.5 and w1mpro<14.5 and ext_flg=0 and cc_flags='0000' and w1mpro-w2mpro>0.05 and w1mpro-w2mpro<0.35 "
        "and j_m_2mass-h_m_2mass<0.72 and h_m_2mass-k_m_2mass>0.15")
MAGS = "phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag j_m h_m ks_m w1mpro w2mpro w3mpro w4mpro".split()
# Jy at magnitude 0 and isophotal wavelength (Wright et al. 2010)
WISE = {1: (306.682, 3.3526), 2: (170.663, 4.6028), 3: (29.045, 11.5608), 4: (8.284, 22.0883)}
# The cuts of Hephaistos II, and its first grid
CUT, CLOSE, KELVINS, COVERS = 3.5, 0.2, np.linspace(100, 700, 49), np.linspace(0.1, 0.9, 17)
# Width and middle of the noise, in the catalogue's errors: as the program takes it, its errors of both, and other choices
NOISE = [("as the program takes it", 0.92, 0.12), ("one error wider", 0.935, 0.12), ("its middle one error higher", 0.92, 0.17),
         ("with its middle at zero", 0.92, 0.0), ("the catalogue's own errors", 1.0, 0.0), ("as in note 13", 0.92, 0.18)]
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


def spread(z, name):
    middle, below = median(z), NormalDist()
    width = math.sqrt(sum((v - middle) ** 2 for v in z if v < middle) / (len(z) / 2))
    tails = "; ".join(f"{sum(v < -c for v in z)} below -{c} ({len(z) * below.cdf(-c):.0f}, {len(z) * below.cdf((-c - middle) / width):.0f})" for c in (1.5, 2, 2.5, 3))
    print(f"{name:18} {len(z):5} stars, middle {middle:+.3f}, width below it {width:.3f}; {tails}")
    return width, middle


def width(folder):
    print("In the catalogue's errors, less the star's own light. In brackets what its errors predict, and what this width and middle do.")
    together, each = [], []
    for k, place in enumerate(PLACES):
        text = fetch(folder, f"noise-{k}.tbl", IRSA + "cgi-bin/Gator/nph-query", starts=b"\\", catalog="allwise_p3as_psd", spatial="cone", radius=3600, objstr=place,
                     outfmt=1, selcols="ra,dec,w1mpro,w3mpro,w3flux,w3sigflux,w4mpro,w4sigmpro,w4flux,w4sigflux", constraints=LIKE)
        # W1-W4 of a bare red dwarf is about 0.35, and a flux of 1 is magnitude 13.0
        z = [(float(r["w4flux"]) - float(flux(float(r["w1mpro"]) - 0.35 - 13.0))) / float(r["w4sigflux"]) for r in rows(text) if "null" not in (r["w4flux"], r["w4sigflux"])]
        each.append(spread(z, place))
        together += z
    spread(together, "all")
    print("From place to place the widths scatter by {:.3f} and the middles by {:.3f}".format(*np.std(each, axis=0, ddof=1)))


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
            lifted.append((r["source_id"], own, float(flux(m[9])), number(r, "w4mpro_error"), joined(parts)))

    steps = NormalDist()
    firsts = [steps.inv_cdf((k + 0.5) / 400) for k in range(400)]
    print(f"{len(sample)} random stars, each of which stands for {EACH:.0f}")
    for name, wide, middle in NOISE:
        counts = []
        for _, own, seen, listed, parts in lifted:
            if listed == listed:
                errors = [seen * listed / SNR]
            else:
                # A limit is two errors above what was seen, or above nothing if that was less
                errors = []
                for n in (0.12 + 0.92 * z for z in firsts):
                    error = (seen - own) / (2 + n) if n > -2 else 0
                    if error > 0 and own / error + n > 0:
                        errors += [error] * (own / error + n < 2)
                    else:
                        errors.append(seen / 2)
            errors = np.array(errors)
            total = sum(cdf((np.maximum(b / errors, CUT) - own / errors - middle) / wide) - cdf((np.maximum(a / errors, CUT) - own / errors - middle) / wide) for a, b in parts)
            counts.append(EACH * float(np.mean(total)))
        print(f"{name:28} width {wide}, middle {middle:+.2f}: {sum(counts):5.2f} +- {math.sqrt(sum(c * c for c in counts)):.2f} stars, from {sum(c > 1e-4 for c in counts)} of the random ones")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("width", "stars"):
        sys.exit(__doc__)
    where = Path(sys.argv[2])
    where.mkdir(parents=True, exist_ok=True)
    {"width": width, "stars": stars}[sys.argv[1]](where)
