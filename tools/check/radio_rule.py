"""What it is worth, and what it costs, to let a radio source explain the heat of a star. docs/research/15-radio-beside-heat-stars.md
quotes this.

    python3 -I tools/check/radio_rule.py heat.json DIR    # a minute, once the answers are in DIR

heat.json is in the release results-2. Every good answer is kept in DIR, so a second run asks nothing. The first run asks ASTRON four
questions about many places at once, Gaia's archive about 20, and IRSA for 152 small pictures. It shares no code with the program, but
reads its list of template stars. The stars that the search left open are not looked at: the rule was meant for them.
"""
import csv, json, math, random, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import heat_by_hand as hand

# The rule: within so many arcsec, at so many times its error, so many errors from the star
NEAR, STRONG, ERRORS = 5, 5, 3
LIMITS = (4.6, 6, 9, 11.8, 16, math.inf)
SOUTH = -4.6
BEAM = hand.BEAM[3] / 2.3548


def many(folder, name, places, what, reach, rest=""):
    """One question to ASTRON about many places: they go along as a table of number, right ascension and declination."""
    path = folder / name
    if not path.exists():
        table = folder / (name + ".vot")
        rows = "".join(f"<TR><TD>{i}</TD><TD>{ra:.6f}</TD><TD>{dec:.6f}</TD></TR>" for i, (ra, dec) in enumerate(places))
        table.write_text('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE><FIELD name="n" datatype="int"/>'
                         '<FIELD name="ura" datatype="double" unit="deg"/><FIELD name="udec" datatype="double" unit="deg"/>'
                         f"<DATA><TABLEDATA>{rows}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>")
        ask = (f"select u.n,{what} from tap_upload.mine as u join lotss_dr3.main_sources as l "
               f"on 1=contains(point('ICRS',l.ra,l.dec),circle('ICRS',u.ura,u.udec,{reach / 3600:.6f})) {rest}")
        form = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "MAXREC": "200000", "UPLOAD": "mine,param:mine", "QUERY": ask}
        part = path.with_suffix(".part")
        subprocess.run(["curl", "--disable", "-fsS", "--max-time", "170", "-o", part, *(x for k, v in form.items() for x in ("--form-string", f"{k}={v}")),
                        "-F", f"mine=@{table};type=application/x-votable+xml", hand.TAP], check=True)
        if not part.read_bytes().startswith(b"n,"):
            sys.exit(f"{name}: not the answer that was asked for, so nothing is concluded")
        part.rename(path)
    return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(path.read_text().splitlines())]


COLUMNS = "l.ra,l.dec,l.e_ra,l.e_dec,l.peak_flux,l.e_peak_flux"


def place_errors(r):
    """East and north, arcsec: the error of the fit, and what LoTSS adds to every place (equation 4 of its paper)."""
    survey = 1.0e-4 * (r["dec"] - 42.14) ** 2 + 0.2448
    return math.hypot(r["e_ra"], survey), math.hypot(r["e_dec"], survey)


def misfit(seen, east, north, errors):
    """Chi-square of 2 numbers: does the light at 12 um sit where a source there puts it? The star keeps its own light."""
    e, n, own, _, share, _ = seen
    apart = math.hypot(east, north)
    f = hand.pull(1 - share, share, apart, BEAM) / apart
    return sum((a - f * b) ** 2 / (own**2 + (f * c) ** 2) for a, b, c in zip((e, n), (east, north), errors))


def beside(heat, folder):
    """The stars whose heat something else explains, but no dust: for most of them WISE shows it beside the star."""
    found = json.loads(Path(heat).read_text())
    likes = hand.template_stars(hand.fetch(folder, "gaia-stars.csv", hand.RELEASE + "gaia-stars.csv", hand.GAIA_STARS).decode())
    answers, stars = {}, []
    for d, status in zip(found["report"]["detections"], found["statuses"]):
        explained = {c["name"] for c in d["checks"] if c["outcome"] == "Explained"}
        picture = [q for q in d["sources"] if "-w3-int-" in q["url"]]
        if status == "Unvetted" or "nebula" in explained or not picture or d["target"]["dec"] < SOUTH:
            continue
        name, gaia = d["target"]["name"].split()[-1], d["sources"][-1]
        if gaia["sha256"] not in answers:
            text = hand.fetch(folder, gaia["sha256"][:16] + ".csv", gaia["url"], gaia["sha256"]).decode()
            answers[gaia["sha256"]] = {r["source_id"]: r for r in csv.DictReader(text.splitlines())}
        r, ra, dec = answers[gaia["sha256"]][name], d["target"]["ra"], d["target"]["dec"]
        raw = hand.fetch(folder, f"wise-{name}-w3.fits", picture[0]["url"], picture[0]["sha256"], b"SIMPLE")
        stars.append((name, ra, dec, hand.moved_since(r), hand.shift(raw, r, ra, dec, 3, likes), "heat beside the star" in explained))
    rows, near, ring = many(folder, "lotss-beside.csv", [s[1:3] for s in stars], COLUMNS, 60), [], 0
    for r in rows:
        name, ra, dec, moved, seen, shown = stars[int(r["n"])]
        if r["peak_flux"] < STRONG * r["e_peak_flux"]:
            continue
        east, north = hand.offset(r, ra, dec)
        far = math.hypot(east, north)
        ring += 20 < far < 60
        if far < 10:
            near.append((far, name, misfit(seen, east - moved[0], north - moved[1], place_errors(r)), shown))
    print(f"{len(stars)} stars have heat that is explained, but not by dust; for {sum(s[5] for s in stars)} WISE shows it beside them. "
          f"LoTSS sources of S/N {STRONG} within 10\" of the {len(stars)}: {len(near)}, by chance {ring * 100 / (60**2 - 20**2):.1f}")
    for far, name, chi2, shown in sorted(near):
        print(f"  {name:>19} {far:4.1f}\"  misfit {chi2:7.1f}{'' if shown else '  (the pictures show no shift)'}")
    good = [n[2] for n in near if n[2] < 30]
    print(f"Of the {len(good)} with a misfit under 30 the middle one is {median(good):.1f} (chi-square of 2 numbers: 1.4), and "
          + ", ".join(f"{sum(c > l for c in good)} are above {l} ({len(good) * math.exp(-l / 2):.1f})" for l in LIMITS[:3]))
    return [s[4] for s in stars]


def ordinary(folder, heats):
    """Random stars: how many have a source so close, and how many the rule would explain if their heat were their own."""
    stars = {}
    for k, sha in hand.RANDOM.items():
        for r in csv.DictReader(hand.fetch(folder, f"gaia-random-{k}.csv", hand.RELEASE + f"gaia-random-{k}.csv", sha).decode().splitlines()):
            if r["r_med_geo"] and float(r["r_med_geo"]) < 300 and float(r["dec"]) > SOUTH:
                stars[r["source_id"]] = (float(r["ra"]), float(r["dec"]))
    places = list(stars.values())
    counts = {int(r["n"]): int(r["many"]) for r in many(folder, "lotss-count.csv", places, "count(*) as many", 600, "group by u.n")}
    few = [i for i, c in counts.items() if c <= 30]
    around = defaultdict(list)
    for r in many(folder, "lotss-few.csv", [places[i] for i in few], COLUMNS, 600):
        around[int(r["n"])].append(hand.offset(r, *places[few[int(r["n"])]]))
    table = Counter()
    for p in around.values():
        turns = sorted(math.atan2(n, e) for e, n in p)
        gap = max(b - a for a, b in zip(turns, turns[1:] + [turns[0] + 2 * math.pi]))
        table["edge" if gap >= math.pi else "inside", min(math.hypot(*q) for q in p) < 300] += 1
    print(f"\n{len(counts)} of {len(places)} random stars north of {SOUTH} have a LoTSS source within 10 arcmin, {len(few)} of them 30 or fewer. Of these "
          f"{table['edge', True] + table['edge', False]} have all on one side, so they lie at the survey's edge, and {table['edge', False]} of those have none within 5. "
          f"Of the others {table['inside', False]} have none within 5.")
    near = [(math.hypot(*hand.offset(r, *places[int(r["n"])])), r) for r in many(folder, "lotss-random.csv", places, COLUMNS, 45)]
    near = [(far, r) for far, r in near if r["peak_flux"] >= STRONG * r["e_peak_flux"]]
    ring = [r for far, r in near if far > NEAR]
    share = len(ring) / (45**2 - NEAR**2) * NEAR**2 / len(counts)
    print(f"{sum(far < NEAR for far, _ in near)} have one of S/N {STRONG} within {NEAR}\"; by the sources farther out chance gives {share:.2%}, or {share * len(counts):.1f}")
    # Real sources with their own errors, put at random beside a star whose light at 12 um is centred on itself, but for the error of that.
    # The errors and the share of heat are those of the stars above.
    draw, tries, at_star, passed = random.Random(1), 30000, 0, Counter()
    for _ in range(tries):
        r, (_, _, own, sigma, part, snr) = draw.choice(ring), draw.choice(heats)
        far, turn = NEAR * math.sqrt(draw.random()), 2 * math.pi * draw.random()
        east, north, errors = far * math.cos(turn), far * math.sin(turn), place_errors(r)
        if math.hypot(east / errors[0], north / errors[1]) <= ERRORS:
            at_star += 1
            continue
        chi2 = misfit((draw.gauss(0, own), draw.gauss(0, own), own, sigma, part, snr), east, north, errors)
        for l in LIMITS:
            passed[l] += chi2 <= l
    print(f"Too close to the star to tell: {at_star / tries * share:.3%} of ordinary stars. Explained wrongly, by the limit for the misfit:")
    for l in LIMITS:
        print(f"  {l:5}  {passed[l] / tries * share:.3%} of ordinary stars; true sources lost {math.exp(-l / 2):.1%}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    ordinary(folder, beside(sys.argv[1], folder))
