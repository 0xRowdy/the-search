"""How often is an ordinary tone heard only at the star, in quiet bands? The count of docs/research/22, from every hit of Price et al. 2020.

    python3 -I ordinary_tones.py read sband2019.tar.gz FOLDER     some minutes, 3 GB of memory. doi:10.5281/zenodo.7600403, 2.67 GB. Writes FOLDER/hits.npz, scans.json and two tables
    python3 -I ordinary_tones.py paper FOLDER                     the paper's own counts, by the paper's own rule
    python3 -I ordinary_tones.py tones FOLDER                     how crowded each MHz is, and the tones heard only at the star. A few minutes with 4 processors
    python3 -I ordinary_tones.py count FOLDER                     the upper limits. Writes FOLDER/quiet.json, the quiet MHz
    python3 -I ordinary_tones.py alarms FOLDER radio/bands.blood  what a tone heard only elsewhere in the same band says about it
    python3 -I ordinary_tones.py try                              the same on a made-up list with a known answer. Needs nothing

    pip install numpy==2.5.5

It shares no code with the program. The hits are read from the archive without unpacking it."""
import collections, csv, hashlib, json, math, os, re, sys, tarfile
import numpy as np

SIZE, SHA = 2667735955, "6a7b1754356b922ee5927999483e7e1b953572fb1a137722382c18190f288486"  # docs/research/12
ROWS = 16
# The first scan of the star in each set that we searched ourselves (results-5), and the other five.
OURS = {"57457_48006", "57457_48334", "57457_48661", "57457_48988", "57457_49314", "57457_49640", "57689_78091", "57689_78440", "57689_78789", "57689_79138", "57689_79487", "57689_79829",
        "57532_01166", "57532_01508", "57532_01850", "57532_02193", "57532_02535", "57532_02883", "57532_03272", "57532_03613", "57532_03953", "57532_04295", "57532_04637", "57532_04976",
        "57542_84369", "57542_84744", "57542_85092", "57542_85446", "57542_85812", "57542_86169"}
COARSE = 187.5 / 64   # MHz, a coarse channel
LIMITS = (.01, .03, .1, .3)
MIDDLE = 3            # channels to each side of the middle of a coarse channel in which hits are the receiver's own
BARS = (10, 11, 12, 12.3, 13, 15, 20, 25, 30, 40, 50, 70, 100, 200, 500, 1000)


def slope(listed, width, tsamp):
    """Hz/s. The old turboSETI took a line that moves by 15 b + j channels, 0 <= j < 16, for one that moves by 16 b + j (note 12). The list has the wrong sign too."""
    label = np.rint(np.abs(listed) / (width / (ROWS * tsamp))).astype(int)
    return -np.sign(listed) * ((ROWS - 1) * (label // ROWS) + label % ROWS) * width / ((ROWS - 1) * tsamp)


def head(body):
    """What the comment lines of a list say of its scan"""
    top = b"\n".join(line for line in body[:6000].splitlines() if line[:1] == b"#").decode("ascii", "replace")
    find = lambda what: (re.search(what, top) or [None, None])[1]
    return {"source": find(r"Source: *(\S+)"), "mjd": find(r"MJD: *([\d.]+)"), "ra": find(r"RA: *(\S+)"), "dec": find(r"DEC: *(\S+)"),
            "tsamp": find(r"DELTAT: *([\d.]+)"), "width": find(r"DELTAF\(Hz\): *-?([\d.]+)"), "last": find(r"max_drift_rate: *([\d.]+)"), "length": find(r"obs_length: *([\d.]+)")}


def read(archive, folder):
    assert os.path.getsize(archive) == SIZE
    seen, scans, parts, twice, odd = {}, [], [], collections.Counter(), collections.Counter()
    with open(archive, "rb") as f: assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    with tarfile.open(archive, "r|gz", bufsize=1 << 22) as tar:
        for m in tar:
            base = m.name.split("/")[-1]
            if m.isfile() and base in ("Lband_out_corrected.csv", "Sband_out_corrected.csv"):  # their own table of what is only at the star
                with open(os.path.join(folder, base), "wb") as f: f.write(tar.extractfile(m).read())
            if not m.isfile() or not base.endswith(".dat"): odd["dir" if m.isdir() else "link" if m.issym() or m.islnk() else base.split(".")[-1]] += 1; continue
            body = tar.extractfile(m).read()
            sha = hashlib.sha256(body).hexdigest()
            if base in seen: twice["the same" if seen[base] == sha else "another list under the same name"] += 1; continue
            seen[base] = sha
            rows = [line for line in body.split(b"\n") if line[:1] not in (b"#", b"")]
            try: table = np.loadtxt(rows, usecols=(3, 1, 2), ndmin=2) if rows else np.empty((0, 3))
            except (ValueError, IndexError) as e: odd[f"cannot be read: {type(e).__name__}"] += 1; continue
            scans.append({"name": base, "n": len(table), **head(body)})
            parts.append(table[np.argsort(table[:, 0], kind="stable")])
    all_ = np.concatenate(parts)
    np.savez(os.path.join(folder, "hits.npz"), mhz=all_[:, 0], drift=all_[:, 1].astype("f4"), snr=all_[:, 2].astype("f4"))
    with open(os.path.join(folder, "scans.json"), "w") as f: json.dump(scans, f)
    print(len(scans), "lists,", len(all_), "hits; twice in the archive:", dict(twice), "; not lists:", dict(odd))


class Scan:
    def __init__(self, s, mhz, drift, snr):
        self.name, self.mhz, self.snr = s["name"], mhz, snr
        found = re.search(r"_(\d{5})_(?:(\d{5})_)?(.+?)_(\d{4})\.", s["name"])  # some names have the day alone
        mjd = float(s["mjd"]) if s["mjd"] else int(found[1]) + int(found[2]) / 86400
        self.day, self.sec, self.star = int(mjd), round(mjd % 1 * 86400), found[3]
        self.width, self.tsamp = float(s["width"]), float(s["tsamp"])
        self.listed, self.drift = drift, slope(drift, self.width, self.tsamp)
        self.at = mjd * 86400
        self.key = f"{found[1]}_{found[2]}"
        self.ra, self.dec = s.get("ra"), s.get("dec")
        self.band = "L" if len(mhz) and mhz[0] < 1700 else "S"


def load(folder):
    with open(os.path.join(folder, "scans.json")) as f: scans = json.load(f)
    z, at, out = np.load(os.path.join(folder, "hits.npz")), 0, []
    mhz, drift, snr = z["mhz"], z["drift"], z["snr"]
    for s in scans:
        a, at = at, at + s["n"]
        out.append(Scan(s, mhz[a:at], drift[a:at], snr[a:at]))
    return out


def searches(scans):
    """Six scans in turn, the star first, third and fifth, from one receiver, each at most 500 s after the one before"""
    out, by = [], collections.defaultdict(list)
    for s in scans: by[s.band].append(s)
    for those in by.values():
        those.sort(key=lambda s: s.at)
        i = 0
        while i + 6 <= len(those):
            six = those[i:i + 6]
            if len({s.star for s in six[::2]}) == 1 and all(s.star != six[0].star for s in six[1::2]) and max(b.at - a.at for a, b in zip(six, six[1:])) < 500: out.append(six); i += 6
            else: i += 1
    return out


# Channels per second each second, at most, for a frequency in MHz: SPIN^3 RADIUS f / c (docs/adr/0004)
def bend(mhz, width): return 8.25e-15 * mhz * 1e6 / width


def reach(mhz, width, seconds): return (3 + 2 * abs(seconds) / 270 + .5 * bend(mhz, width) * seconds ** 2) * width * 1e-6  # MHz


def on_track(scan, mhz, drift, seconds, step, moved=0, room=1):
    """The hits of a scan that a tone at this frequency reaches after so many seconds, with a drift within 4 steps, or `room` times as far off in both"""
    at = mhz + drift * seconds * 1e-6 + moved
    far = room * reach(mhz, scan.width, seconds)
    a, b = np.searchsorted(scan.mhz, (at - far, at + far))
    return [k for k in range(a, b) if abs(scan.drift[k] - drift) <= 4.01 * step * room]


def off_middle(mhz, middle):
    """How far from the middle of the nearest coarse channel, MHz"""
    return np.abs((np.asarray(mhz) - middle + COARSE / 2) % COARSE - COARSE / 2)


def only_there(six, role=0, moved=0, middle=0, room=1, beside=1):
    """The tones in three scans of a search that are in none of the other three: frequency, drift, S/N in the weakest of the three, how many channels it moves, and how many channels from the middle
    of a coarse channel its nearest hit lies. `moved` shifts the second and third scan, MHz, so that what is left is chance.
    `room`: how many times as much room the tone gets in the three scans in which it is heard, and only there. `beside`: the same for the three others."""
    on, off, out = six[role::2], six[1 - role::2], []
    first = on[0]
    step = first.width / ((ROWS - 1) * first.tsamp)
    t1, t2 = on[1].at - first.at, on[2].at - on[1].at
    # Only hits with something on their track in the second scan, whatever its drift
    at = first.mhz + first.drift * t1 * 1e-6 + moved
    far = room * reach(first.mhz, first.width, t1)
    some = np.flatnonzero(np.searchsorted(on[1].mhz, at + far) > np.searchsorted(on[1].mhz, at - far))
    for i in some:
        f, d = float(first.mhz[i]), float(first.drift[i])
        best = None
        for j in on_track(on[1], f, d, t1, step, moved, room):
            g = float(on[1].mhz[j]) - moved
            mean = (g - f) * 1e6 / t1
            for k in on_track(on[2], g, mean, t2, step, moved, room):
                h = float(on[2].mhz[k]) - moved
                s = min(first.snr[i], on[1].snr[j], on[2].snr[k])
                if best is None or s > best[2]: best = (f, d, float(s), abs(h - f) * 1e6 / first.width, (f, g, h))
        if best is None: continue
        f, d, s, by, places = best
        heard = False
        for z in off:
            k = min(range(3), key=lambda k: abs(z.at - on[k].at))
            drift = (places[min(k + 1, 2)] - places[max(k - 1, 0)]) * 1e6 / (on[min(k + 1, 2)].at - on[max(k - 1, 0)].at)
            if on_track(z, places[k], drift, z.at - on[k].at, step, room=beside): heard = True; break
        if not heard: out.append((f, d, s, by, float(off_middle(places, middle).min()) * 1e6 / first.width))
    return out


def poisson_limit(n, sure):
    """The upper limit on what is expected if n were seen"""
    lo, hi = 0.0, 20.0 + 3 * n
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sum(math.exp(-m + k * math.log(m) - math.lgamma(k + 1)) for k in range(n + 1)) > 1 - sure else (lo, m)
    return hi


def limit_of(days, sure=.975):
    """The upper limit on the number of searches with such a tone, where `days` has the day of each that has one: that for the days, times the searches on such a day"""
    d = len(set(days))
    return poisson_limit(d, sure) * (len(days) / d if d else 1)


def spikes(scans):
    """Where the middle of a coarse channel lies, MHz beyond a multiple of 2.9296875, in the files of each receiver: the place where most hits that stand still pile up"""
    out = {}
    for band in "LS":
        f = np.concatenate([s.mhz[s.drift == 0] for s in scans if s.band == band] or [np.empty(0)]) % COARSE
        if not len(f): continue
        n, edge = np.histogram(f, bins=round(COARSE * 1e5), range=(0, COARSE))
        out[band] = [(round(float(edge[i]) + 5e-6, 6), int(n[i])) for i in np.argsort(-n)[:6]]
    return out


def height(six):
    """How high the star was above the horizon at Green Bank in the middle of the search, degrees. 38.4331 N, 79.8398 W; sidereal time to a few seconds."""
    s = six[0]
    if not s.ra or not s.dec: return None
    part = lambda t: [abs(float(x)) for x in re.findall(r"[\d.]+", t)[:3]] + [0, 0]
    r, d = part(s.ra), part(s.dec)
    ra = 15 * (r[0] + r[1] / 60 + r[2] / 3600)
    dec = math.radians((d[0] + d[1] / 60 + d[2] / 3600) * (-1 if s.dec.strip().startswith("-") else 1))
    days = s.day + (s.sec + 900) / 86400 - 51544.5
    turn = math.radians(280.46062 + 360.98564737 * days - 79.8398 - ra)
    lat = math.radians(38.4331)
    return math.degrees(math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(turn)))


def crowded(those, which, middle):
    """band -> for each MHz from 0 to 4000 how many scans elsewhere have a hit in it, and how many cover it. `which` picks the days."""
    hit, there = np.zeros(4000, int), np.zeros(4000, int)
    for six in those:
        if not which(six[0].day): continue
        for s in six[1::2]:
            if not len(s.mhz): continue
            away = off_middle(s.mhz, middle) > MIDDLE * s.width * 1e-6
            cell = np.unique(s.mhz[away].astype(int))
            hit[cell] += 1
            there[int(s.mhz[0]) + 1:int(s.mhz[-1])] += 1
    return hit, there


_all, _middles = [], {}


def _one(i):
    six, middle = _all[i], _middles[_all[i][0].band]
    return [(i, *t) for t in only_there(six, middle=middle)], [(i, *t) for t in only_there(six, 1, middle=middle)]


def tones(folder):
    """Finds the tones that are only at the star, and those only elsewhere, in all searches"""
    import multiprocessing
    global _all, _middles
    scans = load(folder)
    _all = [six for six in searches(scans)]
    print(len(scans), "scans,", len(_all), "searches:", dict(collections.Counter(six[0].band for six in _all)))
    _middles = {b: v[0][0] for b, v in spikes(scans).items()}
    with multiprocessing.get_context("fork").Pool(4) as pool: found = pool.map(_one, range(len(_all)), chunksize=8)
    out = {"searches": [{"band": six[0].band, "day": six[0].day, "key": six[0].key, "star": six[0].star, "ours": six[0].key in OURS, "height": height(six), "from": float(six[0].mhz[0]), "to": float(six[0].mhz[-1])} for six in _all],
           "star": [t for a, _ in found for t in a], "elsewhere": [t for _, b in found for t in b]}
    crowd = {}
    for band in _middles:
        those = [six for six in _all if six[0].band == band and six[0].key not in OURS]
        for name, which in (("even", lambda d: d % 2 == 0), ("odd", lambda d: d % 2 == 1)):
            hit, there = crowded(those, which, _middles[band])
            crowd[f"{band} {name}"] = [hit.tolist(), there.tolist()]
    with open(os.path.join(folder, "tones.json"), "w") as f: json.dump(out | {"crowd": crowd, "middles": _middles}, f)
    print("only at the star:", len(out["star"]), " only elsewhere:", len(out["elsewhere"]))


def their_events(folder, band):
    """The archive's own table of what is only at the star: for each event the name of the first list, and the frequency and S/N in each scan that has a row. Not every event has three rows."""
    with open(os.path.join(folder, f"{band}band_out_corrected.csv")) as f: rows = list(csv.DictReader(f))
    out, before = collections.defaultdict(dict), {}
    for r in sorted(rows, key=lambda r: (r["Hit_ID"], float(r["MJD"]))):
        near = before.get(r["Hit_ID"])
        if near is None or float(r["MJD"]) - near[1] > .05: near = (r["FileID"].replace(".h5", ".dat"), float(r["MJD"]))  # a star seen again later has events of the same names
        before[r["Hit_ID"]] = near
        out[r["Hit_ID"], near[0]].setdefault(round(float(r["MJD"]), 5), []).append((float(r["Freq"]), float(r["SNR"])))
    return [(name, list(scans.values())) for (_, name), scans in out.items()], len(rows)


def paper(folder):
    """The counts of Table 4 by the rule of sections 3.2 and 3.4, and how many of the events in the archive's own tables come back. In L and S band these tables hold 15,994 and 5,105
    events, three rows each."""
    scans = load(folder)
    for band in "LS":
        those = [six for six in searches(scans) if six[0].band == band]
        events, rows = their_events(folder, band)
        listed = collections.defaultdict(set)
        for name, scans_ in events: listed[name] |= {round(f, 6) for f, _ in scans_[0]}
        mine, table = set(), set()
        for six in those:
            first, off = six[0], np.sort(np.concatenate([s.mhz for s in six[1::2]]))
            alone = lambda s: np.searchsorted(off, s.mhz + 600e-6) == np.searchsorted(off, s.mhz - 600e-6)  # no hit in any scan elsewhere within 600 Hz
            ok, far = (first.listed != 0) & alone(first), 2 * np.abs(first.drift) * 300e-6
            for s in six[2::2]:
                at, there = first.mhz + first.drift * (s.at - first.at) * 1e-6, s.mhz[alone(s)]
                ok &= np.searchsorted(there, at + far) > np.searchsorted(there, at - far)
            mine |= {(first.name, round(float(f), 6)) for f in first.mhz[ok]}
            table |= {(first.name, f) for f in listed[first.name]}
        hits = sum(len(s.mhz) for s in scans if s.band == band)
        print(f"{band}: {hits / 1e6:.2f} million hits; {len(those)} searches; events by the rule {len(mine)}, in the archive's table {rows // 3}, of these in our searches {len(table)}, and {len(mine & table)} of them come back")


SETS = {"L": 4, "S": 1}  # searches of a release, as in results-5


def quiet(t, band, limit, half="even"):
    """The MHz of a band in which at most this share of the scans elsewhere has a hit"""
    hit, there = (np.array(x) for x in t["crowd"][f"{band} {half}"])
    return set(np.flatnonzero((there >= 100) & (hit <= limit * there)).tolist())


WAYS = ("first", "mended", "now")
# first: as it was counted first, with the receiver's own hits and tones that move by 2 channels. mended: the rule as written. now: the same, and always the half with the star lower in the sky


def is_one(x, bar, way):
    """Is this a tone as rules 3 to 5 have it? The list gives whole hertz, so a tone that moves by 2 channels, 5.7 Hz, looks like one of 2.1. More than 2.5 is 3 or more."""
    return x[3] >= bar and (x[4] > 2 if way == "first" else x[4] > 2.5 and x[5] > MIDDLE)


def with_one(t, cells, band, bar, which, those="star", way="now"):
    """The searches of a band that `which` picks, those of them with such a tone in a quiet MHz, and these tones"""
    all_ = {i for i, s in enumerate(t["searches"]) if s["band"] == band and not s["ours"] and which(s)}
    tones = [x for x in t[those] if x[0] in all_ and is_one(x, bar, way) and int(x[1]) in cells[band]]
    return all_, sorted({x[0] for x in tones}), tones


def once_in(a, b, of_a, of_b):
    """How often chance deals a + b searches out at least as unevenly to two groups of these sizes (binomial, both sides)"""
    n, p = a + b, of_a / (of_a + of_b)
    each = [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]
    return sum(x for x in each if x <= each[a] * (1 + 1e-9))


def halves(t, band, key):
    """The searches of a band split at the middle day, or at the middle height of the star"""
    mid = np.median([s[key] for s in t["searches"] if s["band"] == band and not s["ours"]])
    return {f" low {key}": lambda s: s[key] <= mid, f" high {key}": lambda s: s[key] > mid}


def uneven(t, cells, band, bar, key, way):
    """For the two halves the searches with a tone and all searches, how often chance does that, and the worse half"""
    n = {name: [len(x) for x in with_one(t, cells, band, bar, h, way=way)[:2]] for name, h in halves(t, band, key).items()}
    (low, (all_a, a)), (high, (all_b, b)) = n.items()
    return n, once_in(a, b, all_a, all_b), low if a / all_a > b / all_b else high


def upper(t, cells, bar, which, way="now"):
    """The count for a release, and for each band the tones, the searches with one, their days, all searches, and which half was taken (rule 8)"""
    total, parts = 0, {}
    for band, sets in SETS.items():
        picks, names = [which], ""
        for key in ("day", "height"):
            _, chance, worse = uneven(t, cells, band, 10 if way == "now" else bar, key, way)
            if way == "now" and key == "height": worse = " low height"
            elif chance >= .01: continue
            picks.append(halves(t, band, key)[worse]); names += worse
        all_, found, tones = with_one(t, cells, band, bar, lambda s: all(p(s) for p in picks), way=way)
        days = [t["searches"][i]["day"] for i in found]
        total += sets * limit_of(days) / len(all_)
        parts[band] = f"{band} {len(tones)}/{len(found)}/{len(set(days))} of {len(all_)}{names}"
    return total, " ".join(parts.values())


def rule_7(t, which, half, way):
    """The highest limit of crowdedness at which the count is below 0.2 from S/N 10 on, or else from some S/N up to 100 on"""
    for start in (10, 100):
        for limit in reversed(LIMITS):
            cells = {b: quiet(t, b, limit, half) for b in SETS}
            if all(upper(t, cells, bar, which, way)[0] < .2 for bar in BARS if bar >= start): return limit
    return None


def below(t, cells, which, way):
    """The S/N from which on the count is below 0.2"""
    return next(bar / 10 for bar in range(100, 1000) if all(upper(t, cells, x / 10, which, way)[0] < .2 for x in range(bar, bar + 100, 5)))


def count(folder):
    with open(os.path.join(folder, "tones.json")) as f: t = json.load(f)
    even, odd, every = (lambda s: s["day"] % 2 == 0), (lambda s: s["day"] % 2 == 1), (lambda s: True)
    print("the count for a release (its upper limit, 95%), then for each band: tones / searches with one / days of these, of so many searches")
    for way in WAYS:
        for limit in LIMITS:
            cells = {b: quiet(t, b, limit) for b in SETS}
            print(f"\n== {way}: MHz in which at most {100 * limit:g}% of the scans elsewhere have a hit:", {b: len(c) for b, c in cells.items()}, "of", {b: int((np.array(t["crowd"][b + " even"][1]) >= 100).sum()) for b in SETS})
            for bar in BARS:
                a, b, c = (upper(t, cells, bar, which, way) for which in (even, odd, every))
                print(f"  S/N {bar:>4} | even days {a[0]:.3f} {a[1]} | odd days {b[0]:.3f} {b[1]} | all {c[0]:.3f} {c[1]}")
        print(f"\n{way}: rule 7 takes", rule_7(t, even, "even", way), "; with the halves exchanged", rule_7(t, odd, "odd", way))
    chosen = rule_7(t, even, "even", "mended")  # rule 7 and rule 8 as written
    cells, back = ({b: quiet(t, b, chosen, half) for b in SETS} for half in ("even", "odd"))
    with open(os.path.join(folder, "quiet.json"), "w") as f: json.dump({b: sorted(c) for b, c in cells.items()}, f)
    for limit in (chosen, rule_7(t, even, "even", "now")):  # rule 7 with rule 8 as written, and with the stricter one
        those = {b: quiet(t, b, limit) for b in SETS}
        print(f"\nat most {100 * limit:g}%: the count of the odd days with the lower half is below 0.2 from S/N", below(t, those, odd, "now"), "on")
        for b, c in those.items(): print(b, stretches(c))
    print(f"\nfrom here on at most {100 * chosen:g}%:")
    for way in WAYS:
        for key in ("day", "height"):
            for bar in (10, 15): print(f"{way}, S/N {bar}, halves by {key}:", *(f"{b} {n}, chance {p:.4f};" for b in SETS for n, p, _ in [uneven(t, cells, b, bar, key, way)]))
        print(f"{way}: from which S/N on the odd days give less than 0.2:", below(t, cells, odd, way))
        for bar in (10, 12.3, 15, 20, 50, 100):
            low = [halves(t, b, "height")[" low height"] if way == "now" else every for b in SETS]
            alone = [[(all_, tones, len({t["searches"][x[0]]["day"] for x in tones})) for b, l in zip(SETS, low) for all_, _, tones in [with_one(t, cells, b, bar, lambda s: which(s) and l(s), way=way)]] for which in (odd, every)]
            each = [sum(sets * poisson_limit(d, .975) * (len(tones) / d if d else 1) / len(all_) for sets, (all_, tones, d) in zip(SETS.values(), a)) for a in alone]
            print(f"  S/N {bar}: halves exchanged {upper(t, back, bar, even, way)[0]:.3f}; tones counted one by one, odd days {each[0]:.2f}, all {each[1]:.2f}; tones in each search, all days:",
                  *(f"{b} {sorted(collections.Counter(x[0] for x in with_one(t, cells, b, bar, every, way=way)[2]).values(), reverse=True)}" for b in SETS))


def stretches(cells):
    out = []
    for c in sorted(cells):
        if out and out[-1][1] == c: out[-1][1] = c + 1
        else: out.append([c, c + 1])
    return " ".join(f"{a}-{b}" for a, b in out)


def alarms(folder, bands):
    """Does a tone heard only elsewhere in the same band of the FCC's table, as `false-alarms-nearby` asks for, say that one only at the star is more likely? BANDS is radio/bands.blood."""
    with open(os.path.join(folder, "tones.json")) as f: t = json.load(f)
    with open(os.path.join(folder, "quiet.json")) as f: cells = {b: set(c) for b, c in json.load(f).items()}
    with open(bands) as f: edges = sorted({float(x) for a in re.findall(r"^        \w+\(([\d.]+), ([\d.]+)", f.read(), re.M) for x in a})
    part = lambda mhz: int(np.searchsorted(edges, mhz, "right"))
    away = collections.defaultdict(set)
    for x in t["elsewhere"]:
        if is_one(x, 10, "now"): away[x[0]].add(part(x[1]))
    for bar in (10, 15):
        star = collections.defaultdict(set)
        for x in t["star"]:
            if is_one(x, bar, "now") and int(x[1]) in cells[t["searches"][x[0]]["band"]]: star[x[0]].add(part(x[1]))
        for band in SETS:
            n = collections.Counter((p in away[i], p in star[i]) for i, s in enumerate(t["searches"]) if s["band"] == band and not s["ours"] for p in {part(c + .5) for c in cells[band]})
            print(f"S/N {bar}, {band}: a quiet tone only at the star is in {n[1, 1]} of {n[1, 1] + n[1, 0]} bands of a search with a tone only elsewhere, and in {n[0, 1]} of {n[0, 1] + n[0, 0]} without")


def trial():
    """Six made-up lists with a known answer, a thousand hits by chance among them, and a few known numbers"""
    assert [round(poisson_limit(n, .975), 2) for n in (0, 1, 5, 10)] == [3.69, 5.57, 11.67, 18.39]  # Garwood 1936: half of chi-squared at 97.5% for 2 n + 2
    assert round(limit_of([3, 3, 3, 8]), 2) == round(7.225 * 2, 2)  # four searches on two days
    # Voyager 1 is listed with labels 39 and 41 for lines that move by 37 and 39 channels (docs/research/01)
    w, t = 2.7939677, 18.253611
    assert np.rint(slope(np.array([39, 41]) * w / (16 * t), w, t) / (w / (15 * t))).tolist() == [-37, -39]
    rng, w, t = np.random.default_rng(5), 2.835503418452676, 17.986224128
    step = w / (15 * t)
    starts, lists = [1000, 1342, 1684, 2027, 2369, 2711], [[] for _ in range(6)]
    want = {}

    def put(f, steps, where, snr=30, bent=0, off=0):
        for i in where:
            s = starts[i] - starts[0]
            label = abs(steps) // 15 * 16 + abs(steps) % 15  # as the old turboSETI wrote it, for what does not fall on the first line of a block
            lists[i].append((f + (steps * step * s + bent * s * s / 2 + (off if i == 4 else 0)) * 1e-6, -math.copysign(label * w / (16 * t), steps), snr + i))

    put(1410.1, 7, (0, 2, 4)); want[1410.1] = 30           # only at the star
    put(1410.2, 7, range(6))                                # everywhere
    put(1410.3, 7, (0, 1, 2, 4))                            # once elsewhere
    put(1410.4, 7, (0, 2))                                  # not in the third
    put(1410.5, -33, (0, 2, 4), 12); want[1410.5] = 12     # fast
    put(1410.6, 7, (0, 2, 4), off=200)                      # off its track in the third
    put(1410.7, 7, (0, 2, 4), bent=1.1e-5); want[1410.7] = 30  # bends as much as the Earth can make it
    put(1410.8, 0, (0, 2, 4), 50); want[1410.8] = 50        # stands still: counted here, and left out later by how far it moves
    put(1410.9, 7, (0, 2, 4)); put(1410.9 + 7 * step * 342e-6, -20, (1,)); want[1410.9] = 30  # another line crosses it elsewhere
    put(1411.1, 7, (1, 3, 5))                               # only elsewhere
    for i in range(6): lists[i] += [(f, 0.0, 11.0) for f in rng.uniform(1412, 1700, 1000)]
    six = []
    for i, l in enumerate(lists):
        a = np.array(sorted(l))
        six.append(Scan({"name": f"spliced_guppi_57000_{starts[i]:05d}_{'STAR' if i % 2 == 0 else 'OTHER' + str(i)}_{i:04d}.gpuspec.0000.dat", "width": w, "tsamp": t, "mjd": None}, a[:, 0], a[:, 1], a[:, 2]))
    assert len(searches(six)) == 1
    found = {round(f, 4): (s, by) for f, _, s, by, _ in only_there(six) if f < 1412}
    assert {f: s for f, (s, _) in found.items()} == want, found
    assert found[1410.8][1] < 1 and round(found[1410.1][1]) == round(7 * step * 1369 / w), found
    assert [round(f, 1) for f, *_ in only_there(six, 1) if f < 1412] == [1411.1]
    print("all as it should be; by chance among 1,000 hits in each list:", len(only_there(six)) - len(want), "tones")


if __name__ == "__main__": {"read": read, "paper": paper, "tones": tones, "count": count, "alarms": alarms, "try": trial}[sys.argv[1]](*sys.argv[2:])
