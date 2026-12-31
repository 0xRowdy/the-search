"""What S/N does a tone have in the list of Price et al. 2020 that has S/N 30 in ours? Measured in the 30 scans that are in both, for docs/research/22.

    python3 -I two_scales.py again FOLDER N SCAN.h5...            repeats the hits of the list in N coarse channels of each scan, and compares the noise by both rules
    python3 -I two_scales.py hide FOLDER N SEED SCAN1 SCAN3 SCAN5  hides N SIMULATED tones in the three scans of the star, as our completeness test does, and searches by their rule.
                                                                   Each prints a line of JSON
    python3 -I two_scales.py table FILE...                         the tables of the note from what `again` and `hide` printed
    python3 -I two_scales.py one MHZ DRIFT SCAN1 SCAN3 SCAN5       which S/N a tone of a report has by their rule in the three scans of the star, and whether the list could have it. MHZ is where
                                                                   it is when the first scan begins, DRIFT is in Hz/s

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0

FOLDER holds hits.npz, scans.json and quiet.json, which ordinary_tones.py writes. The scans are whole files, 15 GB each; their addresses are in the reports of results-5.
Both take about a minute for each search. It shares no code with the program."""
import collections, json, math, os, re, sys
import numpy as np

ROWS, FASTEST = 16, 4  # spectra in a scan, and the largest drift of the list, Hz/s
LEVELS = (70, 100, 150, 200, 300, 500, 1000)
HIDDEN = 575           # channels to each side of a hit in which the list has no weaker one (docs/research/12)


def loudest(x, last):
    """turboSETI's search written anew, as in published_hits.py: the most power on any path from each channel, and the label of its drift"""
    n = x.shape[1]

    def tree(x):
        half = 1
        while half < len(x):
            y = np.empty_like(x)
            for base in range(0, len(x), 2 * half):
                for d in range(2 * half):
                    by = (d + 1) // 2
                    y[base + d] = x[base + d // 2]
                    y[base + d, :n - by] += x[base + half + d // 2, by:]
            x, half = y, 2 * half
        return x

    best, label = np.full(n, -np.inf, "f4"), np.zeros(n, int)
    for way in (1, -1):
        for b in range(last // ROWS + 1):
            moved = np.zeros_like(x)
            for t in range(ROWS): moved[t, :n - b * t] = x[t, ::way][b * t:]
            for j, line in enumerate(tree(moved)[:last + 1 - ROWS * b]):
                more = line[::way] > best
                best[more], label[more] = line[::way][more], -way * (ROWS * b + j)
    return best, label


def theirs(total):
    """The middle and the spread of a coarse channel by their rule: the spread of the middle 90% of its values"""
    s = np.sort(total)
    return float(np.median(s)), float(s[len(s) // 20:len(s) * 19 // 20].std())


def ours(total, c):
    """The same around one channel by ours: the median, and 1.4826 times the median distance from it, of 1,024 channels (docs/adr/0004)"""
    v = total[max(0, c - 512):c + 512]
    m = np.median(v)
    return float(m), 1.4826 * float(np.median(np.abs(v - m)))


class File:
    def __init__(self, path):
        import h5py, hdf5plugin  # the second reads the compression
        self.data = h5py.File(path, "r")["data"]
        a = self.data.attrs
        self.first, self.step, self.tsamp, start = (float(np.ravel(a[k])[0]) for k in ("fch1", "foff", "tsamp", "tstart"))
        self.width = -self.step * 1e6                       # Hz
        self.wide = round(187.5 / 64 / -self.step)          # channels in a coarse channel
        self.many = self.data.shape[2] // self.wide
        self.day, self.start = int(start), start * 86400    # s
        self.last = int(FASTEST * ROWS * self.tsamp / self.width)

    def coarse(self, c): return self.data[:, 0, c * self.wide:(c + 1) * self.wide].astype("f4")
    def mhz(self, c, a): return self.first + self.step * (c * self.wide + a)


def again(folder, n, *paths):
    with open(os.path.join(folder, "scans.json")) as f: scans = json.load(f)
    with open(os.path.join(folder, "quiet.json")) as f: quiet = json.load(f)
    z, at = np.load(os.path.join(folder, "hits.npz")), {}
    where = np.cumsum([0] + [s["n"] for s in scans])
    for i, s in enumerate(scans):
        if s["mjd"]: at[round(float(s["mjd"]) * 86400)] = i
    mhz, snr = z["mhz"], z["snr"]
    rng = np.random.default_rng(1)
    for path in paths:
        f = File(path)
        i = next(at[k] for k in (round(f.start) + d for d in (0, -1, 1)) if k in at)
        listed, strong = mhz[where[i]:where[i + 1]], snr[where[i]:where[i + 1]]
        cells = quiet["L" if f.first < 2000 else "S"]
        can = sorted({int((c + .5 - f.first) / f.step) // f.wide for c in cells} & set(range(f.many)))
        out = {"kind": "again", "scan": scans[i]["name"], "hits": [], "noise": []}
        for c in rng.choice(can, min(int(n), len(can)), replace=False).tolist():
            x = f.coarse(c)
            total = x.sum(0, dtype="f8")
            mid, spread = theirs(total)
            # The list has frequencies 4 Hz too low, and the middle of a coarse channel is the receiver's own (docs/research/12)
            there = np.rint((listed + 4e-6 - f.first) / f.step).astype(int) - c * f.wide
            for a, s in [(int(a), float(s)) for a, s in zip(there, strong) if 1200 < a < f.wide - 1200 and abs(a - f.wide // 2) > 5][:20]:
                best, _ = loudest(x[:, a - 1200:a + 1200], f.last)
                k = 1197 + int(best[1197:1204].argmax())
                m, own = ours(total, a)
                out["hits"].append([round(f.mhz(c, a), 6), s, (float(best[k]) - mid) / spread, (float(best[k]) - m) / own, int(f.mhz(c, a)) in cells])
            for a in range(2048, f.wide - 2048, 8192):
                if int(f.mhz(c, a)) in cells:
                    m, own = ours(total, a)
                    out["noise"].append([(m - mid) / spread, own / spread])
        print(json.dumps(out), flush=True)


def hide(folder, n, seed, *paths):
    """The tones are those of our own completeness test (radio/inject.blood): a quarter drift by less than a quarter of a channel in each spectrum, a quarter by up to one, half by up to the
    fastest searched. S/N is that of the scan if all power fell into one channel in each spectrum. Their places are random in the whole band."""
    with open(os.path.join(folder, "quiet.json")) as f: quiet = json.load(f)
    rng, files, tones = np.random.default_rng(int(seed)), [File(p) for p in paths], []
    one = files[0]
    for c in rng.choice(one.many, math.ceil(int(n) / 10), replace=False).tolist():
        for k in range(10):
            lo, hi = ((.5, 3.75), (3.75, 15), (15, 390))[(0, 2, 1, 2)[k % 4]]
            tones.append({"c": c, "a": int(rng.integers(8000, one.wide - 8000)), "steps": float(rng.uniform(lo, hi) * rng.choice([-1, 1])), "kind": (0, 2, 1, 2)[k % 4], "seen": [[] for _ in LEVELS]})
    for f in files:
        for c in sorted({t["c"] for t in tones}):
            x = f.coarse(c)
            total = x.sum(0, dtype="f8")
            mid, spread = theirs(total)
            for t in (t for t in tones if t["c"] == c):
                row = t["steps"] / (ROWS - 1)                  # channels in each spectrum
                a = t["a"] + row * (f.start - one.start) / f.tsamp
                at = round(a)
                if t["seen"] is None or not 1500 < at < f.wide - 1500: t["seen"] = None; continue
                _, own = ours(total, at)
                shape = np.zeros((ROWS, 3000), "f4")
                part = np.arange(max(8, int(4 * abs(row)) + 4)); part = (part + .5) / len(part)
                for r in range(ROWS):
                    path = 1500 + a - at + row * (r + part)
                    k = np.arange(max(int(path.min()) - 12, 0), min(int(path.max()) + 13, 3000))
                    shape[r, k] = (np.sinc(k[:, None] - path[None, :]) ** 2).mean(1)
                for i, level in enumerate(LEVELS):
                    best, _ = loudest((x[:, at - 1500:at + 1500] + level * own / ROWS * shape).astype("f4"), f.last)
                    s = (best - mid) / spread
                    here, beside = float(s[1470:1531].max()), float(np.concatenate([s[1500 - HIDDEN:1470], s[1531:1501 + HIDDEN]]).max())
                    t["seen"][i].append(here if here >= beside else -1.0)
    cells = quiet["L" if one.first < 2000 else "S"]
    print(json.dumps({"kind": "hide", "scan": os.path.basename(paths[0]), "tones": [[t["kind"], int(one.mhz(t["c"], t["a"])) in cells, t["seen"] and [round(min(v), 2) for v in t["seen"]]] for t in tones]}))


def one(mhz, drift, *paths):
    weakest, first = math.inf, None
    for path in paths:
        f = File(path)
        first = f.start if first is None else first
        c, a = divmod(round((float(mhz) + float(drift) * (f.start - first) * 1e-6 - f.first) / f.step), f.wide)
        if not 0 <= c < f.many: sys.exit(f"{mhz} MHz is not in {os.path.basename(path)}")
        x = f.coarse(c)
        mid, spread = theirs(x.sum(0, dtype="f8"))
        lo, hi = max(0, a - 1500), min(f.wide, a + 1500)
        best, _ = loudest(x[:, lo:hi], f.last)
        s, near = (best - mid) / spread, np.arange(lo, hi) - a
        here, beside = float(s[np.abs(near) <= 30].max()), float(s[(np.abs(near) > 30) & (np.abs(near) <= HIDDEN)].max())
        lost = [why for why, so in (("weaker than S/N 10", here < 10), ("beside something louder", beside > here), ("in the middle of a coarse channel", abs(a - f.wide // 2) <= 3)) if so]
        print(f"{os.path.basename(path)}: S/N {here:.1f} by their rule; the loudest within {HIDDEN} channels beside it {beside:.1f}; {a - f.wide // 2} channels from the middle of its coarse channel", *lost, sep="; not in the list: " if lost else "")
        weakest = min(weakest, -math.inf if lost else here)
    print(f"The list would have it with S/N {weakest:.1f} in the weakest scan" if weakest > 0 else "The list says nothing about such a tone")


def table(*paths):
    lines = [json.loads(line) for p in paths for line in open(p)]
    q = lambda v, d=1: " ".join(str(round(float(x), d)) for x in np.quantile(v, [.05, .5, .95]))
    a = [x for x in lines if x["kind"] == "again"]
    h = np.array([x[1:] for s in a for x in s["hits"]], "f8")
    off = np.abs(h[:, 1] / h[:, 0] - 1)
    print(f"{len(a)} scans, {len(h)} hits of the list measured again: {(off < .001).sum()} with the same S/N to 0.1%, {(off < .01).sum()} to 1%")
    n = np.array([x for s in a for x in s["noise"]])
    print(f"quiet MHz, {len(n)} places. Their noise over ours (one in 20 less, the middle, one in 20 more): {q(1 / n[:, 1], 2)}")
    for s in (10, 12.3, 15): print(f"  S/N {s} of theirs is this of ours, for a thin line that does not drift: {q((s - n[:, 0]) / n[:, 1])}")
    t = [x for s in lines if s["kind"] == "hide" for x in s["tones"]]
    print(f"{len(t)} SIMULATED tones hidden, {sum(x[1] for x in t)} of them in quiet MHz")
    for bar in (10, 12.3, 15):
        print(f"in quiet MHz, and in the list with S/N {bar} or more in the weakest scan, % of all that were hidden:")
        for name, kinds in (("up to 0.04 Hz/s", (0,)), ("0.04 to 0.16", (1,)), ("0.16 to 4", (2,)), ("all", (0, 1, 2))):
            those = [x for x in t if x[0] in kinds]
            print(f"  {name:16} of {len(those):4}, in quiet MHz {100 * sum(x[1] for x in those) / len(those):.0f}%:", *(f"S/N {level}: {100 * sum(bool(x[1] and x[2] and x[2][i] >= bar) for x in those) / len(those):.1f}" for i, level in enumerate(LEVELS)))


if __name__ == "__main__": {"again": again, "hide": hide, "one": one, "table": table}[sys.argv[1]](*sys.argv[2:])
