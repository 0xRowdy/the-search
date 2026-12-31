"""How often is an ordinary tone heard only at the star where nobody may send? The count of docs/research/25, from every hit of Price et al. 2020.

    python3 -I ordinary_tones.py read sband2019.tar.gz FOLDER            as for docs/research/22: writes FOLDER/hits.npz and scans.json
    python3 -I where_nobody_sends.py count FOLDER radio/bands.blood      the searches with such a tone, their upper limits, and whether the bar holds. Writes FOLDER/where.json
    python3 -I where_nobody_sends.py list FOLDER radio/bands.blood       whether the list is there at all in these bands: hits in each scan, and in the bands beside them
    python3 -I where_nobody_sends.py ours FOLDER radio/bands.blood       what the list has there of the 30 scans that we searched too. Writes FOLDER/ours.json
    python3 -I where_nobody_sends.py again ours.json radio/bands.blood SCAN.h5...   searches these scans again there by their rule, and says which hits the list lacks. Two minutes and a line of JSON for each
    python3 -I where_nobody_sends.py lacks FILE...                       adds up what `again` printed
    python3 -I where_nobody_sends.py roles FOLDER radio/bands.blood      after the count: L band with twice the room in the three scans, in all six, and with the roles of star and elsewhere swapped
    python3 -I where_nobody_sends.py lines FOLDER radio/bands.blood      after `count`: near which lines the tones lie, and in how many of all scans something is there. The places were chosen after the count
    python3 -I where_nobody_sends.py loud SEED radio/bands.blood SCAN1.h5 SCAN3.h5 SCAN5.h5   hides SIMULATED tones there in the three scans of the star. A line of JSON, about a minute
    python3 -I where_nobody_sends.py louder FILE...                      which share of them has S/N 10, or 15, by their rule in all three scans
    python3 -I where_nobody_sends.py try                                 a made-up list with a known answer. Needs nothing

    pip install numpy==2.5.5, and h5py==3.16.0 hdf5plugin==7.1.0 for `again`

The bands come from the program's own table, and nothing else does. The rule for a tone is that of ordinary_tones.py, which lies beside this file."""
import collections, importlib.util, json, math, os, re, sys
import numpy as np

_spec = importlib.util.spec_from_file_location("ordinary_tones", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ordinary_tones.py"))
O = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(O)

BARS = (10, 15)        # S/N in the weakest scan of the star, on the scale of the list
SETS = {"L": 4, "S": 1}
SURE = 1 - .05 / 4     # two bands and two strengths, so that all four limits hold together at 95%
MOST = .2              # docs/adr/0006
MARGIN = .05           # MHz beside a band that are kept, so that a track may leave it


def kept_free(bands):
    """The bands of the table in which all transmission is prohibited, and that a receiver of Price et al. hears"""
    with open(bands) as f: found = [(float(a), float(b)) for a, b in re.findall(r"^        protected\(([\d.]+), ([\d.]+)\)", f.read(), re.M)]
    return {"L": next(b for b in found if 1100 <= b[0] and b[1] <= 1900), "S": next(b for b in found if 1900 < b[0] and b[1] <= 2800)}


def like_ours(six):
    """Scans of 16 spectra with channels of 2.8 Hz, which make five minutes, as ours. Anything else is another experiment."""
    return all(abs(s.width / 2.835503418452676 - 1) < .02 and abs(s.tsamp / 17.986224128 - 1) < .02 for s in six)


def cut(s, lo, hi):
    """The part of a list in and near a band"""
    import copy
    a, b = np.searchsorted(s.mhz, (lo - MARGIN, hi + MARGIN))
    t = copy.copy(s); t.mhz, t.snr, t.drift, t.listed = s.mhz[a:b], s.snr[a:b], s.drift[a:b], s.listed[a:b]
    return t


def limit(days, sure):
    return O.limit_of(days, sure)


def groups(those):
    """All searches, and the halves by day and by height: the worst of them counts"""
    out = {"all": those}
    for key in ("day", "height"):
        mid = np.median([s[key] for s in those if s[key] is not None])
        out[f"low {key}"] = [s for s in those if s[key] is not None and s[key] <= mid]
        out[f"high {key}"] = [s for s in those if s[key] is not None and s[key] > mid]
    return out


def tally(those, what, bar, sure):
    """For a group: how many tones, searches with one, days of these, and the upper limit on the share of searches with one"""
    n = [(s["day"], sum(x[2] >= bar for x in s[what])) for s in those]
    with_one = [d for d, k in n if k]
    share = limit(with_one, sure) / len(those)
    # One by one: the limit for the days, times the tones on such a day
    tones = sum(k for _, k in n)
    days = len(set(with_one))
    single = O.poisson_limit(days, sure) * (tones / days if days else 1) / len(those)
    return {"tones": tones, "searches": len(with_one), "days": days, "of": len(those), "share": share, "single": single}


def verdict(all_, sure=SURE):
    """For each strength and each way of finding tones: the count for a release, from the worst group in each band"""
    out = {}
    for bar in BARS:
        for what in ("star", "wide", "elsewhere"):
            total = single = 0; parts = {}
            for band, sets in SETS.items():
                each = {name: tally(g, what, bar, sure) for name, g in groups([s for s in all_ if s["band"] == band]).items()}
                worst = max(each, key=lambda k: each[k]["share"])
                total += sets * each[worst]["share"]; single += sets * max(e["single"] for e in each.values())
                parts[band] = {"worst": worst, **{k: each[k] for k in each}}
            out[f"{bar} {what}"] = {"count": total, "single": single, **parts}
    return out


def holds(v, bar): return v[f"{bar} star"]["count"] < MOST and v[f"{bar} wide"]["count"] < MOST


def find(scans, free):
    middles = {b: x[0][0] for b, x in O.spikes(scans).items()}
    out, left = [], collections.Counter()
    for six in O.searches(scans):
        band = six[0].band; lo, hi = free[band]
        if six[0].key in O.OURS: left["ours"] += 1; continue
        if not like_ours(six): left[f"{band}: another width or length"] += 1; continue
        if not all(len(s.mhz) and s.mhz[0] < lo and s.mhz[-1] > hi for s in six): left[f"{band}: a list that does not reach over the band"] += 1; continue
        near = [cut(s, lo, hi) for s in six]
        def those(**way): return [x for x in O.only_there(near, middle=middles[band], **way) if lo <= x[0] < hi and O.is_one((0, *x), min(BARS), "mended")]
        out.append({"band": band, "day": six[0].day, "key": six[0].key, "star": six[0].star, "height": O.height(six), "hits": [int(((s.mhz >= lo) & (s.mhz < hi)).sum()) for s in six],
                    "star": those(), "wide": those(room=2), "elsewhere": those(role=1), "name": six[0].star})
    return out, left


def show(v):
    for name, x in v.items():
        print(f"S/N {name}: count for a release, at most {x['count']:.3f} (tones one by one {x['single']:.3f})")
        for band in SETS:
            print(f"    {band}, the worst is {x[band]['worst']}:", "; ".join(f"{k} {e['tones']}/{e['searches']}/{e['days']} of {e['of']}, share {100 * e['share']:.2f}%" for k, e in x[band].items() if k != "worst"))


def count(folder, bands):
    free = kept_free(bands); print("bands:", free)
    found, left = find(O.load(folder), free)
    print("searches:", dict(collections.Counter(s["band"] for s in found)), "; left out:", dict(left))
    with open(os.path.join(folder, "where.json"), "w") as f: json.dump(found, f)
    v = verdict(found); show(v)
    print("\nwith 95% for each number by itself:", {k: round(x["count"], 3) for k, x in verdict(found, .95).items()})
    taken = next((b for b in BARS if holds(v, b)), None)
    print("the bar:", f"it holds from S/N {taken} on" if taken else "it does not hold: nobody can tell")


def list_(folder, bands):
    """Was the band searched at all? Hits for each MHz and scan in the band and beside it, and the share of scans with one. The middle of the coarse channels apart: there the receiver writes a line of its own."""
    free, scans = kept_free(bands), O.load(folder)
    middles = {b: x[0][0] for b, x in O.spikes(scans).items()}
    six = [s for x in O.searches(scans) if like_ours(x) for s in x]
    for band, (lo, hi) in free.items():
        wide = hi - lo
        for name, a, b in (("below", lo - wide, lo), ("the band", lo, hi), ("above", hi, hi + wide)):
            n, mid, some, one = 0, 0, 0, 0
            for s in six:
                if s.band != band: continue
                i, j = np.searchsorted(s.mhz, (a, b)); m = O.off_middle(s.mhz[i:j], middles[band]) <= O.MIDDLE * s.width * 1e-6
                n += 1; mid += int(m.sum()); one += int((~m).sum()); some += bool((~m).any())
            print(f"{band} {name:8} {a:.0f} to {b:.0f} MHz, {n} scans: {one / n:.2f} hits a scan, in {100 * some / n:.1f}% of them at least one; in the middle of coarse channels {mid / n:.2f}")


def ours(folder, bands):
    free, out = kept_free(bands), {}
    for s in O.load(folder):
        if s.key in O.OURS:
            lo, hi = free[s.band]; a, b = np.searchsorted(s.mhz, (lo - MARGIN, hi + MARGIN)); out[str(round(s.at))] = {"scan": s.name, "mhz": s.mhz[a:b].tolist(), "snr": [round(float(x), 3) for x in s.snr[a:b]]}
    with open(os.path.join(folder, "ours.json"), "w") as f: json.dump(out, f)
    print(len(out), "scans;", {x["scan"][:48]: len(x["mhz"]) for x in out.values()})


def again(listed, bands, *paths):
    """The most power on any path from each channel, by their rule and their noise (two_scales.py). A hit is what is loudest within 575 channels to each side, as in the list."""
    spec = importlib.util.spec_from_file_location("two_scales", os.path.join(os.path.dirname(os.path.abspath(__file__)), "two_scales.py")); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
    free = kept_free(bands)
    with open(listed) as f: known = json.load(f)
    for path in paths:
        f = T.File(path); lo, hi = free["L" if f.first < 2000 else "S"]
        has = next(known[str(round(f.start) + d)] for d in (0, -1, 1) if str(round(f.start) + d) in known)
        # The list has frequencies 4 Hz too low (docs/research/12)
        there = np.rint((np.array(has["mhz"]) + 4e-6 - f.first) / f.step).astype(int); strong = np.array(has["snr"]); hits, extra = [], []
        for c in range(max(int((hi - f.first) / f.step) // f.wide, 0), min(int((lo - f.first) / f.step) // f.wide, f.many - 1) + 1):
            x = f.coarse(c); mid, spread = T.theirs(x.sum(0, dtype="f8")); best, _ = T.loudest(x, f.last); s = (best - mid) / spread; found = set()
            for a in np.flatnonzero(s[1500:-1500] >= 10) + 1500:
                if s[a] < s[a - T.HIDDEN:a + T.HIDDEN + 1].max() or abs(a - f.wide // 2) <= 5 or not lo <= f.mhz(c, a) < hi: continue
                near = np.flatnonzero(np.abs(there - c * f.wide - a) <= 5); found.add(int(a))
                hits.append([round(f.mhz(c, int(a)), 6), round(float(s[a]), 3), round(float(strong[near].max()), 3) if len(near) else None])
            # And the other way round: what the list has there and we do not find
            for a, q in zip(there - c * f.wide, strong):
                if 1500 <= a < f.wide - 1500 and abs(a - f.wide // 2) > 5 and lo <= f.mhz(c, int(a)) < hi and not any(abs(a - b) <= 5 for b in found): extra.append([round(f.mhz(c, int(a)), 6), round(float(q), 3)])
        print(json.dumps({"scan": has["scan"], "band": "L" if f.first < 2000 else "S", "hits": hits, "only in the list": extra}), flush=True)


def lacks(*paths):
    lines = [json.loads(x) for p in paths for x in open(p) if x.startswith("{")]
    for band in SETS:
        those = [x for x in lines if x["band"] == band]
        for least in (10.5, 15):
            h = [x for s in those for x in s["hits"] if x[1] >= least]; has = [x for x in h if x[2] is not None]
            print(f"{band}, {len(those)} scans: {len(h)} hits with S/N {least} or more by their rule, the list has {len(has)}" + (f" ({100 * len(has) / len(h):.1f}%), {sum(abs(x[2] / x[1] - 1) < .01 for x in has)} of them with the same S/N to 1%" if h else ""))
        print("   not in the list:", [x[:2] for s in those for x in s["hits"] if x[1] >= 10.5 and x[2] is None][:20]); print("   only in the list:", [x for s in those for x in s["only in the list"]][:20])


def as_uneven(a, b):
    """How often a fair coin gives a pair at least as uneven"""
    return min(1.0, 2 * sum(math.comb(a + b, k) for k in range(min(a, b) + 1)) / 2 ** (a + b))


def as_uneven_by_day(here, there, tries=200_000):
    """The same if all searches of a day change their roles together"""
    day = collections.Counter(here); day.subtract(there); d = np.array([v for v in day.values() if v]); rng = np.random.default_rng(1); more = 0
    for _ in range(tries // 1000): more += int((np.abs((rng.integers(0, 2, (1000, len(d))) * 2 - 1) @ d) >= abs(d.sum())).sum())
    return more / tries


def in_l_band(scans, lo, hi):
    """The searches in L band that `count` counts"""
    return [six for six in O.searches(scans) if six[0].band == "L" and six[0].key not in O.OURS and like_ours(six) and all(len(s.mhz) and s.mhz[0] < lo and s.mhz[-1] > hi for s in six)]


def roles(folder, bands):
    free, scans = kept_free(bands), O.load(folder); lo, hi = free["L"]; middle = O.spikes(scans)["L"][0][0]; searches = in_l_band(scans, lo, hi)
    print(len(searches), "searches")
    for name, way in (("the rule", {}), ("twice the room in the three scans", dict(room=2)), ("twice the room in all six", dict(room=2, beside=2))):
        has = []
        for six in searches:
            near = [cut(s, lo, hi) for s in six]
            has.append({"day": six[0].day, "height": O.height(six), **{who: [x for x in O.only_there(near, middle=middle, role=role, **way) if lo <= x[0] < hi and O.is_one((0, *x), min(BARS), "mended")] for who, role in (("star", 0), ("elsewhere", 1))}})
        for bar in BARS:
            days = {who: [s["day"] for s in has if any(x[2] >= bar for x in s[who])] for who in ("star", "elsewhere")}; a, b = map(len, days.values())
            most = {who: SETS["L"] * max(tally(g, who, bar, SURE)["share"] for g in groups(has).values()) for who in days}
            print(f"{name}, S/N {bar}: star {a}, at most {most['star']:.3f}; elsewhere {b}, at most {most['elsewhere']:.3f}; as uneven by chance {100 * as_uneven(a, b):.2f} in 100, by whole days {100 * as_uneven_by_day(*days.values()):.2f}")


PLACES = {"1409.98 to 1410.04": (1409.975, 1410.04), "1419.98 to 1420.02": (1419.98, 1420.02), "1426.62": (1426.61, 1426.635), "1403.94 to 1404.14": (1403.94, 1404.14), "1400.04": (1400.03, 1400.045),
          "1400.000": (1399.9995, 1400.0005), "1419.00": (1418.998, 1419.01), "1425.00": (1424.99, 1425.0), "for comparison, 1405.98 to 1406.04": (1405.975, 1406.04)}


def lines(folder, bands):
    with open(os.path.join(folder, "where.json")) as f: found = [s for s in json.load(f) if s["band"] == "L"]
    every = O.load(folder); scans = [s for s in every if s.band == "L" and like_ours([s])]; six = in_l_band(every, *kept_free(bands)["L"])
    cases = {(way, bar): [x[0] for s in found for x in s[way] if x[2] >= bar] for way, bar in (("star", 10), ("wide", 15), ("elsewhere", 10))}
    print("MHz:", *(f"{way} from {bar}" for way, bar in cases), f"share of {len(scans)} scans with a hit there", f"and in the {len(six)} searches, at the star and elsewhere", sep="; ")
    inside = lambda f, place: place[0] <= f < place[1]
    for name, place in PLACES.items():
        there, here, off = (100 * np.mean([np.searchsorted(s.mhz, place[1]) > np.searchsorted(s.mhz, place[0]) for s in those]) for those in (scans, [s for x in six for s in x[::2]], [s for x in six for s in x[1::2]]))
        print(f"{name}:", *(sum(inside(f, place) for f in c) for c in cases.values()), f"{there:.0f}%", f"{here:.0f}% and {off:.0f}%", sep="; ")
    print("anywhere else:", *(sum(not any(inside(f, p) for p in PLACES.values()) for f in c) for c in cases.values()), sep="; ")
    print("within 40 kHz of a multiple of 5 MHz, at the star from S/N 10:", sum(abs(f - 5 * round(f / 5)) < .04 for f in cases["star", 10]), "of", len(cases["star", 10]))


def loud(seed, bands, *paths):
    """`hide` of two_scales.py, in the coarse channels that lie wholly in the band and nowhere else: ten tones in each, at seven strengths of ours"""
    import tempfile
    spec = importlib.util.spec_from_file_location("two_scales", os.path.join(os.path.dirname(os.path.abspath(__file__)), "two_scales.py")); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
    free = kept_free(bands)

    class Part(T.File):
        def __init__(self, path):
            super().__init__(path); lo, hi = free["L" if self.first < 2000 else "S"]; wide = -self.step * self.wide
            self.from_ = math.ceil((self.first - hi) / wide); self.many = math.floor((self.first - lo) / wide) - self.from_; self.first -= self.from_ * wide
        def coarse(self, c): return super().coarse(c + self.from_)

    T.File, many = Part, Part(paths[0]).many
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "quiet.json"), "w") as f: json.dump({b: list(range(int(lo), int(hi))) for b, (lo, hi) in free.items()}, f)
        T.hide(folder, 10 * many, seed, *paths)


def louder(*paths):
    levels = (70, 100, 150, 200, 300, 500, 1000); kinds = ("up to 0.04 Hz/s", "0.04 to 0.16 Hz/s", "0.16 to 4 Hz/s")
    lines = [json.loads(x) for p in paths for x in open(p) if x.startswith("{")]; tones = [t for x in lines for t in x["tones"] if t[2] is not None]
    assert all(t[1] for t in tones)
    print(len(lines), "sets of three scans,", len(tones), "SIMULATED tones;", sum(t[2] is None for x in lines for t in x["tones"]), "more left their coarse channel")
    for bar in BARS:
        for kind in (None, 0, 1, 2):
            those = [t[2] for t in tones if kind in (None, t[0])]
            print(f"S/N {bar} by their rule, {'all' if kind is None else kinds[kind]}, {len(those)}:", "; ".join(f"ours {q}: {sum(v[i] >= bar for v in those)} ({100 * sum(v[i] >= bar for v in those) / len(those):.0f}%)" for i, q in enumerate(levels)))


def trial():
    """Made-up searches, with answers worked out by hand"""
    assert abs(O.poisson_limit(0, SURE) - math.log(80)) < 1e-6  # nothing seen: e^-m = 1/80
    m = O.poisson_limit(1, SURE); assert abs(math.exp(-m) * (1 + m) - 1 / 80) < 1e-9
    made = [{"band": "L", "day": i, "height": 90 - i * .5, "star": [], "wide": [], "elsewhere": []} for i in range(100)] + [{"band": "S", "day": i, "height": i % 50, "star": [], "wide": [], "elsewhere": []} for i in range(100)]
    v = verdict(made); assert abs(v["10 star"]["count"] - (4 + 1) * math.log(80) / 50) < 1e-6 and not holds(v, 10)  # half of 100 searches in each band
    many = [dict(s, day=s["day"] + 1000 * k) for k in range(20) for s in made]
    v = verdict(many); assert holds(v, 10) and abs(v["15 star"]["count"] - 5 * math.log(80) / 1000) < 1e-3, v["15 star"]["count"]
    many[0] = dict(many[0], star=[(1410.0, .1, 12.0, 5, 99), (1411.0, .1, 11.0, 5, 99)]); v = verdict(many)
    x = v["10 star"]["L"]["all"]; assert (x["tones"], x["searches"], x["days"], x["of"]) == (2, 1, 1, 2000) and abs(x["share"] - m / 2000) < 1e-9 and abs(x["single"] - 2 * m / 2000) < 1e-9
    assert v["15 star"]["L"]["all"]["tones"] == 0 and v["10 elsewhere"]["L"]["all"]["tones"] == 0
    assert as_uneven(1, 6) == .125 and as_uneven(3, 3) == 1 and abs(as_uneven_by_day([1] * 6, []) - 1) < 1e-9 and abs(as_uneven_by_day(range(5), []) - 1 / 16) < .003  # by hand: six of one day are one coin, five days are five
    # A list of hits: one tone in the band, one beside it, one that is heard elsewhere too, one that wanders so far that only twice the room finds it
    w, t = 2.835503418452676, 17.986224128; step = w / (15 * t); starts, lists = [1000, 1342, 1684, 2027, 2369, 2711], [[(1300.0, 0.0, 20.0), (1500.0, 0.0, 20.0)] for _ in range(6)]
    def put(f, where, snr, off=0):
        for i in where: lists[i].append((f + (7 * step * (starts[i] - starts[0]) + (off if i == 2 else 0)) * 1e-6, -7 * w / (16 * t), snr))
    put(1410.1, (0, 2, 4), 12); put(1430.1, (0, 2, 4), 30); put(1410.3, (0, 1, 2, 4), 30); put(1410.7, (0, 2, 4), 30, 15)  # 15 Hz off in the second scan, so 30 off the line through both in the third: 10.6 channels, where 9.0 are allowed
    six = []
    for i, l in enumerate(lists):
        a = np.array(sorted(l)); six.append(O.Scan({"name": f"spliced_guppi_57000_{starts[i]:05d}_{'STAR' if i % 2 == 0 else 'OTHER' + str(i)}_{i:04d}.gpuspec.0000.dat", "width": w, "tsamp": t, "mjd": None}, a[:, 0], a[:, 1], a[:, 2]))
    found, left = find(six, {"L": (1400.0, 1427.0), "S": (2690.0, 2700.0)}); assert len(found) == 1 and not left, left
    assert [round(x[0], 1) for x in found[0]["star"]] == [1410.1] and sorted(round(x[0], 1) for x in found[0]["wide"]) == [1410.1, 1410.7] and found[0]["elsewhere"] == [], found
    print("all as it should be")


if __name__ == "__main__": {"count": count, "list": list_, "ours": ours, "again": again, "lacks": lacks, "lines": lines, "roles": roles, "loud": loud, "louder": louder, "try": trial}[sys.argv[1]](*sys.argv[2:])
