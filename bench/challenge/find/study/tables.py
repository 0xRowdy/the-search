"""Prints the tables of the note from the files of run.py, real.py and rules.py:  python3 study/tables.py FOLDER"""
import collections, csv, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scene import CHANS, DF, DOF, EACH, KINDS, ODD, ON, STRONGEST, WEAKEST, tones_of
from score import ALLOWED, REACH, T

rng = np.random.default_rng(1)
FAR = 99                                        # rank of a signal that is not found
POWER = (1.96 + 0.84) ** 2                      # a true difference is seen in 80 of 100 cases, chance looks like one in 5 of 100
GB = 6 * 64 * 2 ** 20 / 1e9                     # of one scene
Q, TEN, SEVEN, TS = "the-search-0.2.0-quick", "the-search-0.2.0-quick-at-10", "the-search-0.2.0-at-7", "turboseti-2.3.2-at-2"
PLAIN = "search"
Run = collections.namedtuple("Run", "ranks snr scenes seconds")             # ranks and snr by [scene, kind, signal]


def load(name, kinds=KINDS):
    data = collections.defaultdict(lambda: collections.defaultdict(list))
    with open(f"{sys.argv[1]}/{name}.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["problem"]: raise SystemExit(f"{name}.csv: {r['entry']} in scene {r['seed']}/{r['scene']}: {r['problem']}")
            if r["kind"] in kinds: data[r["entry"]][r["seed"], r["scene"]].append((float(r["rank"] or FAR), float(r["snr"]), float(r["seconds"])))
    out = {}
    for entry, scenes in data.items():
        a = np.array(list(scenes.values())).reshape(len(scenes), len(KINDS), EACH, 3)
        out[entry] = Run(a[..., 0], a[..., 1], list(scenes), a[:, 0, 0, 2])
    return out


def table(title, head, rows):
    print(f"\n### {title}\n\n| {' | '.join(head)} |\n|{'---|' * len(head)}")
    for r in rows: print(f"| {' | '.join(f'{x:.3f}' if isinstance(x, float) else str(x) for x in r)} |")


def points(ranks, k=ALLOWED): return np.maximum(0, k - ranks) / k           # of one signal: found before the 1st, 2nd .. k-th false alarm
def by_scene(ranks, k=ALLOWED): return points(ranks, k).mean((1, 2))
def spread(x): return x.std(ddof=1)


def half(ranks, snr):
    """S/N at which half are found within the allowance: a logistic curve in log S/N, by Newton's method, held a little so that it ends."""
    x, y, w = np.log(snr.ravel() / 19), (ranks.ravel() < ALLOWED) * 1.0, np.zeros(2)
    X = np.c_[np.ones_like(x), x]
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        w += np.clip(np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + 1e-2 * np.eye(2), X.T @ (y - p) - 1e-2 * w), -2, 2)
    return 19 * np.exp(-w[0] / w[1])


def scores(name, kinds=KINDS):
    rows = []
    for entry, run in load(name, kinds).items():
        seeds = np.array([s for s, _ in run.scenes])
        each = np.array([by_scene(run.ranks[seeds == s]).mean() for s in dict.fromkeys(seeds)])
        rows.append([entry, len(seeds), by_scene(run.ranks).mean(), " ".join(f"{e:.3f}" for e in each),
                     spread(each) if len(each) > 1 else "", *points(run.ranks).mean((0, 2)), f"{np.median(run.seconds):.1f}"])
    table(f"Scores ({name}.csv)", ["entry", "scenes", "score", "by seed or day", "SD of these", *kinds, "s for a scene"], rows)


def known_change(data):
    """Lowering a threshold is a known gain. Which way of scoring sees it with the fewest scenes?"""
    a, b, c, snr = data[Q].ranks, data[TEN].ranks, data[SEVEN].ranks, data[Q].snr
    rows = []
    for name, new, old, most in (("10 to 8", a, b, 10 / 8), ("8 to 7", c, a, 8 / 7)):
        gain = 100 * (points(new) - points(old))
        rows.append([name, 100 * np.log(most) / np.log(STRONGEST / WEAKEST), *gain.mean((0, 2)), gain.mean(), spread(gain.mean((1, 2))) / len(gain) ** 0.5])
    table("A known change of the threshold, in points", ["S/N threshold", "at most", *KINDS, "score", "standard error"], [[r[0], *map(float, r[1:])] for r in rows])

    ways = {f"D, first {k} false alarms": (lambda r, s, k=k: by_scene(r, k).mean()) for k in (1, 2, 3, 5, 10)}
    ways["C, S/N at which half are found (in dB)"] = lambda r, s: -10 * np.log10(half(r, s))
    picks, rows = [rng.integers(0, len(a), 20) for _ in range(300)], []
    for name, way in ways.items():
        def need(new, old): return POWER * 20 * np.var([way(new[p], snr[p]) - way(old[p], snr[p]) for p in picks]) / (way(new, snr) - way(old, snr)) ** 2
        rows.append([name, way(a, snr), way(c, snr) - way(a, snr), np.std([way(a[p], snr[p]) for p in picks]) * 20 ** 0.5, f"{need(a, b):.1f}", f"{need(c, a):.1f}"])
    table("Scenes that a way of scoring needs to see the known change, both programs on the same scenes",
          ["way", "The Search at 8", "gain from 8 to 7", "SD of one scene", "scenes for 10 to 8", "scenes for 8 to 7"], rows)


def rules():
    """Scores by scene for each rule of rules.py: {(scenes, rule): [scene]}, the kinds counting the same."""
    got, loud = collections.defaultdict(lambda: collections.defaultdict(list)), {}
    with open(f"{sys.argv[1]}/rules.csv", newline="") as f:
        for r in csv.DictReader(f):
            loud[r["scenes"], r["scene"]] = int(r["loud"])
            got[r["scenes"], r["rule"]][r["scene"]].append((r["kind"], float(r["score"])))
    out = {key: np.array([np.mean([p for _, p in v]) for v in by.values()]) for key, by in got.items()}
    rows = [[what, rule, len(p), p.mean(), 100 * (p - out[what, "plain"]).mean(), 100 * spread(p - out[what, "plain"]) / len(p) ** 0.5,
             " ".join(f"{k} {np.mean([v for scene in got[what, rule].values() for kind, v in scene if kind == k]):.3f}" for k in dict.fromkeys(k for v in got[what, rule].values() for k, _ in v))]
            for (what, rule), p in out.items()]
    table("Rules for the same finds of search.py (rules.csv)", ["scenes", "rule", "number", "score", "minus plain, in points", "standard error", "kinds"], rows)
    rows, bins = [], {}
    for what in dict.fromkeys(w for w, _ in out if "odd" not in w):
        many = np.array([loud[what, scene] for scene in got[what, "plain"]])
        for rule in ("steady", "calm", "fitted"):
            less = 100 * (out[what, rule] - out[what, "plain"])
            bins[what, rule] = parts = [less[(many >= lo) & (many < hi)] for lo, hi in ((0, 2), (2, 5), (5, 10), (10, 1e9))]
            rows.append([what, f"{np.median(many):.0f}", rule, *(f"{x.mean():+.1f} ({spread(x) / len(x) ** 0.5:.1f}), {len(x)}" if len(x) > 1 else f"{len(x)}" for x in parts)])
    table("The same by how much interference there is: change in points (standard error), scenes", ["scenes", "median number of loud transmitters", "rule", "0 or 1 of them", "2 to 4", "5 to 9", "10 or more"], rows)
    share = [len(x) / len(out["real", "calm"]) for x in bins["real", "calm"]]
    made = [(w, x) for w, x in zip(share, bins["made", "calm"]) if w]
    print(f"\ncalm minus plain on made-up scenes, each of the four groups counted as often as it occurs among the real channels: {sum(w * x.mean() for w, x in made):+.1f} "
          f"(standard error {sum((w * spread(x)) ** 2 / len(x) for w, x in made) ** 0.5:.1f})")
    return out


def busy():
    """How many transmitters the plain search finds beside the hidden signals. The distance is that of Kolmogorov and Smirnov: how far the two shares of channels with at most n of them are apart, for the worst n."""
    seen = collections.defaultdict(dict)
    with open(f"{sys.argv[1]}/rules.csv", newline="") as f:
        for r in csv.DictReader(f):
            if "odd" not in r["scenes"]:
                for name in (r["scenes"], *([f"real {r['scene'].split('-')[0]}"] if r["scenes"] == "real" else [])): seen[name][r["scene"]] = [int(r[c]) for c in ("over_10", "over_20", "loud")]
    n, rows = {name: np.array(list(by.values())) for name, by in seen.items()}, []
    def below(x, at): return np.searchsorted(np.sort(x), at, "right") / len(x)
    for name, x in n.items():
        for i, s in enumerate((10, 20, 40)):
            both = np.union1d(x[:, i], n["real"][:, i])
            rows.append([name, len(x), s, *(f"{q:.0f}" for q in np.quantile(x[:, i], (0.1, 0.25, 0.5, 0.75, 0.9))), f"{abs(below(x[:, i], both) - below(n['real'][:, i], both)).max():.2f}"])
    table("Transmitters that search.py finds beside the hidden signals", ["scenes", "number", "S/N above", "10%", "25%", "50%", "75%", "90%", "distance from real"], rows)


def days(ruled):
    """How much real channels and days differ."""
    data = load("real")
    day, one, rows = np.array([d for d, _ in data[PLAIN].scenes]), {e: 100 * by_scene(r.ranks) for e, r in data.items()}, []
    for entry, p in one.items():
        each = [p[day == d] for d in dict.fromkeys(day)]
        worst = p.argmin()
        rows.append([entry, f"{spread(p):.1f}", f"{spread(np.array([x.mean() for x in each])):.1f}", f"{np.mean([x.var(ddof=1) / len(x) for x in each]) ** 0.5:.1f}", f"{p[worst]:.1f} in {'/'.join(data[entry].scenes[worst])}"])
    table("Real channels, in points", ["entry", "SD of one channel", "SD of the days", "the same if only luck made it", "lowest"], rows)
    pairs = {"thresholds 8 and 10": one[Q] - one[TEN], "search.py, two orders": 100 * (ruled["real", "calm"] - ruled["real", "plain"]), "search.py, rule and classifier": 100 * (ruled["real", "learned"] - ruled["real", "plain"]),
             "The Search and turboSETI": one[Q] - one[TS], "search.py and The Search": one[PLAIN] - one[Q]}
    table("Real channels to tell 1 point from luck", ["compared on the same channels", "difference, in points", "standard error", "SD of the difference", "channels"],
          [[name, f"{d.mean():.1f}", f"{spread(d) / len(d) ** 0.5:.1f}", f"{spread(d):.1f}", math.ceil(POWER * d.var(ddof=1))] for name, d in pairs.items()])


def luck(data, ruled):
    one = {name: by_scene(data[e].ranks) for name, e in (("The Search at 8", Q), ("at 7", SEVEN), ("at 10", TEN), ("turboSETI", TS), ("search.py", PLAIN))}
    print("\nSD of one scene, in points:", ", ".join(f"{name} {100 * spread(p):.1f}" for name, p in one.items()))
    pairs = {"thresholds 7 and 8": one["at 7"] - one["The Search at 8"], "thresholds 7 and 10": one["at 7"] - one["at 10"], "search.py, two orders": ruled["made", "calm"] - ruled["made", "plain"],
             "search.py, rule and classifier": ruled["made", "learned"] - ruled["made", "plain"], "The Search and turboSETI": one["The Search at 8"] - one["turboSETI"],
             "search.py and The Search": one["search.py"] - one["The Search at 8"]}
    rows = [["each on its own scenes (search.py)", 100 * 2 ** 0.5 * spread(one["search.py"])]] + [[name, 100 * spread(d)] for name, d in pairs.items()]
    table("Scenes to tell an improvement from luck", ["compared on the same scenes", "SD of the difference, in points", *(f"for {c} points" for c in (5, 2, 1))],
          [[name, f"{sd:.1f}", *(max(2, math.ceil(POWER * (sd / c) ** 2)) for c in (5, 2, 1))] for name, sd in rows])

    kinds, alike = points(data[PLAIN].ranks).mean(2), points(data[PLAIN].ranks).var(0, ddof=1).sum(1) / EACH ** 2      # variance of a scene's mean if only strength mattered
    print("\nVariance between scenes over that of independent signals:", *(f"{k} {np.var(kinds[:, i], ddof=1) / alike[i]:.2f}" for i, k in enumerate(KINDS)))
    record({name: d for name, d in pairs.items() if name != "thresholds 7 and 10"}, 100 * spread(one["search.py"]))


def record(pairs, alone, runs=1_000_000, at_once=50_000):
    """How often a rule takes a program for a new best. Its leads over the best in 200 scenes are drawn from what was seen, moved to a true lead. An equal
    program is tried both ways round, and the worse one counts."""
    twice = "1 point, twice, in 100 scenes each"
    rules = {twice: lambda x: (x.reshape(-1, 2, 100).mean(2) > 1).all(1)} | {f"1 point and {k} standard errors, over all 200": lambda x, k=k: (x.mean(1) > 1) & (x.mean(1) > k * x.std(1, ddof=1) / 200 ** 0.5)
                                                                              for k in (3.5, 4)}
    rows = []
    for pair, d in pairs.items():
        d = (100 * (d - d.mean())).astype("f4")
        passes = {name: [] for name in rules}
        for sign, true, n in ((1, 0, runs), (-1, 0, runs), (1, 1, at_once), (1, 2, at_once), (1, 3, at_once)):
            got = collections.Counter()
            for _ in range(n // at_once):
                x = sign * d[rng.integers(0, len(d), (at_once, 200))] + true
                for name, rule in rules.items(): got[name] += rule(x).sum()
            for name in rules: passes[name].append(got[name] / n)
        for name, (up, down, *gains) in passes.items():
            rows.append([name, pair, f"{spread(d):.1f}", *(f"{100 * (1 - (1 - max(up, down)) ** tries):.1f}%" for tries in (200, 1000)), *(f"{100 * g:.0f}%" for g in gains)])
    z, tail = 10 / (2 ** 0.5 * alone), lambda z: math.erfc(z / 2 ** 0.5) / 2                                                # 1 point in 100 scenes each, by a bell curve
    rows.append([twice, "the recorded score of the best, on other scenes", f"{2 ** 0.5 * alone:.1f}", *(f"{100 * (1 - (1 - tail(z) ** 2) ** tries):.1f}%" for tries in (200, 1000)),
                 *(f"{100 * tail(z * (1 - g)) ** 2:.0f}%" for g in (1, 2, 3))])
    table("When is a program a new best? 200 scenes for each submission", ["rule", "compared with", "SD of a scene, in points", "one of 200 equal programs passes", "one of 1,000 does",
                                                                           *(f"true lead of {t}" for t in (1, 2, 3))], sorted(rows, key=lambda r: list(rules).index(r[0])))


def strengths(data):
    edges = WEAKEST * (STRONGEST / WEAKEST) ** (np.arange(7) / 6)
    rows = [[entry, kind, *(f"{v:.2f}" for v in points(run.ranks)[:, i].reshape(-1, 6, 2).mean((0, 2))), f"{half(run.ranks[:, i], run.snr[:, i]):.0f}"]
            for entry, run in data.items() for i, kind in enumerate(KINDS)]
    table("Share found by strength", ["entry", "kind", *(f"S/N {a:.0f} to {b:.0f}" for a, b in zip(edges, edges[1:])), "half found at"], rows)


def drifts():
    got = collections.defaultdict(lambda: ([], [], []))
    with open(f"{sys.argv[1]}/scenes.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["kind"] in KINDS: got[r["entry"]][min(2, int(math.log(abs(float(r["drift_hz_s"])) / 0.02) / math.log(200) * 3))].append(points(float(r["rank"] or FAR)))
    table("Share found by drift", ["entry", "0.02 to 0.12 Hz/s", "to 0.68", "to 4"], [[entry, *(f"{np.mean(p):.2f}" for p in thirds)] for entry, thirds in got.items()])


def false():
    seen = collections.defaultdict(collections.Counter)
    with open(f"{sys.argv[1]}/real-false.csv", newline="") as f:
        for r in csv.DictReader(f): seen[r["day"], r["coarse_channel"]][r["view"]] += int(r["listed"])
    views = list(next(iter(seen.values())))
    rows = [[day, len(c), *(f"{sum(x[v] for x in c)} in {sum(x[v] > 0 for x in c)}" for v in views)]
            for day in dict.fromkeys(d for d, _ in seen) for c in [[x for (d, _), x in seen.items() if d == day]]]
    table("Tones listed in real scans in which nothing was hidden, and in how many channels", ["day", "channels", *views], rows)


def facts(scenes=200):
    """About the generator, from its lists of tones alone."""
    fits, heard, alike = [], [], []
    for i in range(scenes):
        hidden, others = tones_of(f"facts/{i}".encode())
        fits.append(sum((2 * REACH + a.width) ** 2 for a in hidden) / T / (CHANS * DF * 8))        # share of all places and drifts within reach
        heard += [t.gain[~ON].any() for t in others]
        strong = [(np.array([((t.gain[i] * t.spread(i)[1]) ** 2).sum() for i in range(6)]) * DOF / 2) * t.level ** 2 for t in others]      # S/N squared in each scan
        alike.append(sum(s[ON].sum() > 7 ** 2 and s[ON].min() > 1 and s[~ON].max() < 4 for s in strong))
    print(f"\nIn {scenes} scenes a row at random fits a hidden signal in 1 of {1 / np.mean(fits):.0f} tries. {np.mean(heard):.1%} of the other transmitters are on in a scan beside "
          f"the target. {np.mean(alike):.2f} in each scene look like a hidden signal by chance: S/N above 7 on the target, 1 in each of its scans, and below 2 in each scan beside it.")


if __name__ == "__main__":
    for name in ("scenes", "loose", "real"): scores(name)
    scores("scenes", ODD)
    data = load("scenes")
    known_change(data)
    ruled = rules()
    busy()
    luck(data, ruled)
    days(ruled)
    strengths(data)
    drifts()
    false()
    facts()
