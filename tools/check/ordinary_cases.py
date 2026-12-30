"""How many ordinary cases are as strong as what the search found? The counts of docs/research/18 and docs/adr/0006.

    python3 -I ordinary_cases.py REPORTS              REPORTS holds the 25 JSON files of the release results-3 or a later one
    python3 -I ordinary_cases.py fetch FILE           red sources of AllWISE in 24 fields of the sky, from IRSA. A few minutes
    python3 -I ordinary_cases.py galaxies FILE        how many of those stand out as much as a star, by brightness alone and by brightness and colour
    python3 -I ordinary_cases.py bright FILE          how many stars are bright enough for a perfect swarm. FILE is gaia-random-1.csv of the release data-heat-1
"""
import collections, csv, json, math, pathlib, re, subprocess, sys, urllib.parse

STARS = 4_930_568  # searched for heat in results-3
# The checks that only a new observation can settle.
NEW = {"Radio": {"known-transmitters"}, "Heat": {"background galaxy", "dust disk", "published follow-up"}, "Air": set(),
       "Sky": {"eclipsing binary", "supernova, nova or flare"}, "Roman": {"pulsating star or pair of stars"}}
# W4 of the 15 open stars, magnitudes, from AllWISE through Gaia's archive: the last answer that heat.json names for each star.
W4 = {"2956570141274256512": 8.498, "3496509309189181184": 6.811, "3162645863294782592": 8.28, "6913401804588339456": 8.473,
      "1371107973547799168": 8.686, "3790857776059211392": 8.314, "1161002781927857024": 7.279, "3839298551822333568": 7.662,
      "3842760462966350080": 7.813, "388496769931215104": 8.73, "1150288006756417792": 8.58, "932266120962123136": 8.568,
      "2146092735729226112": 8.935, "2685938170277590656": 8.429, "4679238604089329152": 9.196}
# Papovich et al. 2004, Table 2, columns 4 and 5: log10 of mJy, and galaxies per steradian brighter than that at 24 micrometres.
COUNTS = [(-.05, 1.2e6), (.1, 7.1e5), (.25, 4.1e5), (.4, 2.3e5), (.55, 1.3e5), (.7, 7.7e4), (.85, 5.2e4), (1., 3.4e4), (1.15, 2e4), (1.3, 1.3e4), (1.45, 7.3e3), (1.6, 4.4e3)]


def behind(arcsec): return STARS * math.pi * math.radians(arcsec / 3600) ** 2  # steradians, all stars together


def galaxies(w4, arcsec):
    x = math.log10(8284 * 10 ** (-.4 * w4))  # 8.284 Jy at magnitude 0: Wright et al. 2010
    n = COUNTS[-1][1] * 10 ** (-1.5 * (x - 1.6))  # beyond 40 mJy with the power that their Section 3 finds above 5 mJy
    for (a, p), (b, q) in zip(COUNTS, COUNTS[1:]):
        if a <= x < b: n = p * (q / p) ** ((x - a) / (b - a))
    return n * behind(arcsec)


def at_most(n):
    """The upper limit at 95% on what is expected if n were seen (Poisson)."""
    lo, hi = 0.0, 10.0 + 3 * n
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sum(math.exp(-m + k * math.log(m) - math.lgamma(k + 1)) for k in range(n + 1)) > .05 else (lo, m)
    return hi


def kind(c): return c["outcome"] if isinstance(c["outcome"], str) else "NotRun"


def reports(folder):
    seen, ends, roman = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), []
    for f in sorted(pathlib.Path(folder).glob("*.json")):
        r = json.loads(f.read_text())["report"]
        name = "Roman" if f.name.startswith("roman") else r["channel"]
        for d in r["detections"]:
            n = seen[name]; n["detections"] += 1
            for c in d["checks"]: ends[name, c["name"]][kind(c)] += 1
            left = {c["name"] for c in d["checks"] if kind(c) == "NotRun"}
            p = d["ln_p_local"]
            is_open = not any(kind(c) == "Explained" for c in d["checks"]) and not (p is not None and p + math.log(d["trials"]) > math.log(.01))
            if name == "Roman":
                size = float(re.search(r"([\d.]+)% of its light gone", d["summary"])[1]), float(re.search(r"for ([\d.]+) hours", d["summary"])[1])
                pair = any(c["name"] == "known variable star" and kind(c) == "Explained" and ", NC" in c["detail"] for c in d["checks"])
                roman.append((size, pair, is_open and left <= NEW[name]))
            if not is_open: continue
            only = left <= NEW[name]
            n["open"] += 1; n["open, only 'needs new' left"] += only; n["the same, and a chance of noise is given"] += only and p is not None
            if name == "Heat":
                star = d["target"]["name"].split()[-1]; t = next(c["detail"] for c in d["checks"] if c["name"] == "background galaxy")
                arc = float(re.search(r"within ([\d.]+) arcsec", t)[1])
                print(star, "only 'needs new' left" if only else "more left", f'W4 {W4[star]}, blind within {arc}", as bright: {galaxies(W4[star], arc):.0f} galaxies')
    for k, v in seen.items(): print(k, dict(v))
    for k, v in ends.items(): print(*k, dict(v), sep=" | ")
    print("a perfect star, W4 2.51, 1.4 arcsec:", round(galaxies(2.51, 1.4), 3), "galaxies by Papovich;",
          # Sanders et al. 2003 (VizieR J/AJ/126/1607, F25um): 465 of 629 galaxies more than 5 degrees from the Milky Way's plane send 0.82 Jy or more.
          round(465 / (4 * math.pi * (1 - math.sin(math.radians(5)))) * behind(1.4), 3), "by IRAS")
    for limit in (.02, .2, .6, 1): print(f"fewer than {limit} galaxies within 1.4 arcsec: W4 brighter than", next(m / 100 for m in range(1200) if galaxies(m / 100, 1.4) >= limit))
    pairs, dips = [s for s, pair, _ in roman if pair], [s for s, _, only in roman if only]
    print(len(dips), "dips of Roman held by the pair check alone, and", len(pairs), "dips at known pairs")
    for name, strong in (("as deep", lambda a, b: a[0] >= b[0]), ("as long", lambda a, b: a[1] >= b[1]), ("as deep and as long", lambda a, b: a[0] >= b[0] and a[1] >= b[1])):
        n = sorted(sum(strong(p, d) for p in pairs) for d in dips)
        others = [sum(strong(q, p) for j, q in enumerate(pairs) if j != i) for i, p in enumerate(pairs)]
        print(f"  {name}: at least {n[0]} known pairs; lifted at a limit of", {m: sum(at_most(k) < m for k in n) for m in (.02, .2, .6, 1, 3, 7, 8, 15)}, "; known pairs with fewer than 3 others", sum(k < 3 for k in others))


FIELDS = [(l, b) for b in (40, -40, 55, -55, 70, -70) for l in (20, 110, 200, 290)]


def fetch(path):
    rows = []
    for l, b in FIELDS:
        l, b, pole, tilt, node = map(math.radians, (l, b, 192.85948, 27.12825, 122.93192))
        dec = math.asin(math.sin(b) * math.sin(tilt) + math.cos(b) * math.cos(tilt) * math.cos(node - l))
        ra = pole + math.atan2(math.cos(b) * math.sin(node - l), math.sin(b) * math.cos(tilt) - math.cos(b) * math.sin(tilt) * math.cos(node - l))
        ask = {"catalog": "allwise_p3as_psd", "spatial": "cone", "objstr": f"{math.degrees(ra) % 360:.5f} {math.degrees(dec):+.5f}", "radius": "0.95", "radunits": "deg",
               "outfmt": "1", "selcols": "w3mpro,w4mpro", "constraints": "w4snr>2 and w4mpro<8.6 and w3mpro-w4mpro>1.5"}
        got = subprocess.run(["curl", "--disable", "-fsS", "--retry", "2", "--max-time", "120", "https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?" + urllib.parse.urlencode(ask)], check=True, capture_output=True, text=True)
        lines = got.stdout.splitlines()
        head = next(x for x in lines if x.startswith("|"))
        at = {n.strip(): k for k, n in enumerate(head.strip("|").split("|"))}
        edge = [i for i, c in enumerate(head) if c == "|"]
        rows += [[x[edge[at[n]] + 1:edge[at[n] + 1] + 1].strip() for n in ("w3mpro", "w4mpro")] for x in lines if x.strip() and x[0] not in "\\|["]
    pathlib.Path(path).write_text("".join(",".join(r) + "\n" for r in rows))


def by_colour(path):
    found = [tuple(map(float, x.split(",")[-2:])) for x in pathlib.Path(path).read_text().split()]
    sources = [(b, a - b) for a, b in found]  # W4, and W3 - W4
    each = behind(1.7) / (len(FIELDS) * 2 * math.pi * (1 - math.cos(math.radians(.95))))
    print(len(sources), "sources. One stands for", round(each, 3), "behind the stars of the search, within 1.7 arcsec")
    # Gaia DR3 1161002781927857024: W3 10.889 and W4 7.279, too bright by 0.9 and 4.4 magnitudes for a bare star (heat.json).
    alone = [-2.5 * math.log10(10 ** (-.4 * m) - 10 ** (-.4 * (m + e))) for m, e in ((10.889, .9), (7.279, 4.4))]
    star = alone[1], alone[0] - alone[1]
    print(f"its excess alone: W4 {star[0]:.2f}, W3 - W4 {star[1]:.2f}. As bright: {sum(g[0] <= star[0] for g in sources) * each:.0f}")
    for slack in (0, .5):
        count = lambda g: sum(q[0] <= g[0] and q[1] >= g[1] - slack for q in sources)
        mine, counts = count(star), [count(g) for g in sources]
        print(f"as bright, and as red to {slack}: {mine * each:.2f}, at most {at_most(mine) * each:.2f}. Galaxies whose own count is as low: {sum(c <= mine for c in counts) * each:.1f}")
        for limit in (.2, .6, 1): print(f"   a limit of {limit} lets through {sum(c * each < limit for c in counts) * each:.2f} galaxies")


def bright(path):
    """W4 of random stars if half their light came back at 300 K. A star like the Sun 250 pc away has W4 2.51 then and W3 4.16, and WISE saturates at W3 3.8.
    All light of a star is added up from 0.5 to 3.4 micrometres, with rough tails."""
    bands = [("phot_bp_mean_mag", .511, 4.08e-9), ("phot_rp_mean_mag", .777, 1.29e-9), ("j_m", 1.235, 3.129e-10), ("h_m", 1.662, 1.133e-10), ("ks_m", 2.159, 4.283e-11), ("w1mpro", 3.353, 8.18e-12)]

    def light(mags):
        p = [(l, f * 10 ** (-.4 * m)) for (_, l, f), m in zip(bands, mags)]
        return sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(p, p[1:])) + p[-1][1] * p[-1][0] / 3 + p[0][1] * p[0][0] / 4

    sun = light([4.99, 4.17, 3.67, 3.32, 3.27, 3.26]) * 10 ** (-.4 * 6.99)  # absolute magnitudes of the Sun, Willmer 2018, moved to 250 pc
    w4 = []
    for row in csv.DictReader(open(path)):
        try: mags, pc = [float(row[k]) for k, *_ in bands], float(row["r_med_geo"])
        except ValueError: continue
        if pc < 300: w4.append(2.51 + 2.5 * math.log10(sun / light(mags)))
    share = lambda lo, hi: sum(lo <= w < hi for w in w4) / len(w4)
    print(len(w4), "random stars within 300 pc. Too bright:", round(share(-99, 2.15), 3), "; and fainter than that, but brighter than W4", {hi: round(share(2.15, hi), 3) for hi in (2.14, 3.81, 4.6, 4.97)})


if sys.argv[1] == "fetch": fetch(sys.argv[2])
elif sys.argv[1] == "galaxies": by_colour(sys.argv[2])
elif sys.argv[1] == "bright": bright(sys.argv[2])
else: reports(sys.argv[1])
