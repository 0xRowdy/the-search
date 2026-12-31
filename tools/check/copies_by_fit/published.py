"""published look FOLDER [LOOSER], then published say FOLDER [LOOSER]: the rule of note 26 on real interference in the published list of Price et al. 2020, L band. FOLDER is what `ordinary_tones.py read` writes.
In each search of another star: how lines of one sender follow each other, whether the rule still sees one of them as a copy of the other (SIMULATED as in kept.py), and whether a line fits each fast tone that is
heard only elsewhere. `look` takes a minute with 4 processors and 4 GB, and writes FOLDER/published-LOOSER.json. LOOSER: how many times as much room a line gets from scan to scan, 1 if not given.
It decides much. With 1 only steady lines are followed, and with 2, which takes two minutes, those too that wander more. Most of what comes in are the same lines (control).
Wolf 359, Lalande 21185 and all that was observed within 12 hours of our scans of them is dropped before anything is looked at, and so are the other scans that we searched ourselves."""
import sys, os, re, json, copy, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import fit as F, families as S, kept as K, elsewhere as E, ordinary_tones as T
R = F.R; HEARD = 10.    # the S/N that a hit in the list has at least (Price et al. 2020, section 3.1)
UNASKED = {"GJ406": (164.12, 7.01), "GJ411": (165.83, 35.97)}   # degrees, J2000 (SIMBAD), to find the two stars under other names
WRONG = tuple(x * 1.00713 for x in (1.5625, 10, 10.23))         # nothing sends at multiples of these, so a family found there is chance
CODE, ODD, ALIKE = 1000., (937., 971., 1033., 1063., 1151.), 6. # Hz. The code of a navigation satellite repeats each millisecond (IS-GPS-200), so its lines lie whole kilohertz apart. The odd ones are for chance
LINE = (1426.55, 1426.70)                                       # MHz, the known line in the protected band (note 25)
BESIDE = ((40, 60, 80, 100), (700, 930, 1170, 1400), (2000, 3000, 4000, 5000), (9000, 10000, 11000, 12000))   # channels to each side, for `control`
LOOSER = 1.
def degrees(ra, dec): part = lambda t: sum(float(x) / 60 ** i for i, x in enumerate(re.findall(r"[\d.]+", t)[:3])); return 15 * part(ra), part(dec) * (-1 if dec.strip().startswith("-") else 1)
def dropped(scans):
    """Whether each scan is not to be looked at: one of our own, one of the two stars that nobody has asked, or one of their nights."""
    def star(s):
        if any(n in s.star.upper().replace("_", "") for n in UNASKED): return True
        if not s.ra or not s.dec: return False
        a, d = degrees(s.ra, s.dec); return any(np.hypot((a - x) * np.cos(np.radians(y)), d - y) < .5 for x, y in UNASKED.values())
    nights = [(int(k[:5]) * 86400 + int(k[6:])) for k in T.OURS if k[:5] in ("57532", "57542")]
    return [s.key in T.OURS or star(s) or any(abs(s.at - n) < 43200 for n in nights) for s in scans]
def as_lists(six):
    """A search of the list, as `rule.load` gives one of ours. The list has no breadth of a line, so all count as narrow."""
    w, t = six[0].width, six[0].tsamp; f0 = 1000.; heard = []
    for s in six: n = len(s.mhz); z = (s.mhz - f0) * 1e6 / w; heard.append(dict(chan=z, steps=s.drift * 15 * t / w, low=z, high=z, wide=np.ones(n), snr=s.snr.astype(float)))
    return dict(report={}, f0=f0, foff=w * 1e-6, tsamp=t, starts=[s.at - six[0].at for s in six], rows=[16] * 6, heard=heard, tones=[], listed=[], on=[True, False] * 3)
def follow(D):
    """Lines in all six scans that move 12 channels or more. From scan to scan the place has to agree to 4 channels with the mean of the two drifts, and the drifts to 4 and a tenth, times LOOSER.
    families.py asks for less, since it does not use the drifts after the first scan."""
    H, s, t = D["heard"], np.array(D["starts"]), 15 * D["tsamp"]; way = np.arange(len(H[0]["chan"]))[:, None]
    for j in range(1, 6):
        c, v = (H[j - 1][k][way[:, -1]] for k in ("chan", "steps")); g = H[j]; dt = (s[j] - s[j - 1]) / t; turn = LOOSER * (4 + .1 * abs(v)); far = 4 * LOOSER + turn * dt / 2
        lo, hi = np.searchsorted(g["chan"], c + v * dt - far), np.searchsorted(g["chan"], c + v * dt + far, "right"); n = hi - lo; row = np.repeat(np.arange(len(c)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(lo, n)
        off = abs(g["chan"][k] - c[row] - (v[row] + g["steps"][k]) / 2 * dt); ok = (off <= 4 * LOOSER) & (abs(g["steps"][k] - v[row]) <= turn[row]); row, k, off = row[ok], k[ok], off[ok]; o = np.lexsort((off, row)); row, k = row[o], k[o]
        first = np.concatenate([[True], row[1:] != row[:-1]])[:len(row)]; way = np.column_stack([way[row[first]], k[first]])
    way = way[np.unique(way[:, 1], return_index=True)[1]]; moved = abs(H[5]["chan"][way[:, 5]] - H[0]["chan"][way[:, 0]]) >= S.MOVED
    return [{k: np.array([H[q][k][i] for q, i in enumerate(w)]) for k in R.KEYS} for w in way[moved]]
def control(D, L):
    """Are these lines or swapped ones? How many were followed through five scans, and how many are in the sixth where they should be: within the close limits, and only within twice as wide ones.
    Then the same at places beside them, for each ring of BESIDE all eight together. The nearest ring cannot tell: within about 575 channels the list keeps only the loudest hit (note 22), so nothing else is there."""
    H, s, t = D["heard"], np.array(D["starts"]), 15 * D["tsamp"]; g = H[5]; dt = (s[5] - s[4]) / t; out = np.zeros((1 + len(BESIDE), 2), int)
    for x in L:
        c, v = x["chan"][4], x["steps"][4]; turn = 4 + .1 * abs(v)
        for q, shift in [(0, 0)] + [(q, side * b) for q, ring in enumerate(BESIDE, 1) for b in ring for side in (-1, 1)]:
            a, b = np.searchsorted(g["chan"], [c + v * dt + shift - 30, c + v * dt + shift + 30]); off = abs(g["chan"][a:b] - shift - c - (v + g["steps"][a:b]) / 2 * dt); dv = abs(g["steps"][a:b] - v)
            near = bool(((off <= 4) & (dv <= turn)).any()); out[q] += near, bool(((off <= 8) & (dv <= 2 * turn)).any()) and not near
    return [len(L)] + out.ravel().tolist()
def quiet(six, role):
    """How many fast tones are only at the star (role 0) or only elsewhere (1) from 1400 to 1427 MHz, where nobody may send. Only their number."""
    cut = []
    for s in six: a, b = np.searchsorted(s.mhz, (1399.95, 1427.05)); x = copy.copy(s); x.mhz, x.drift, x.snr = s.mhz[a:b], s.drift[a:b], s.snr[a:b]; cut.append(x)
    return sum(abs(z[1]) / z[0] * 1e3 > F.SLOW for z in T.only_there(cut, role))
def codes(D, L):
    """Groups of lines of one satellite: within 4 MHz, moving alike to LOOSE channels, and whole kilohertz apart to ALIKE Hz. Only groups of 6 or more, twice as large as with any of the odd spacings. The 12 loudest of each.
    Also how large the groups are: with the right spacing, and with each odd one."""
    c = np.array([x["chan"] for x in L]).reshape(-1, 6); mhz = D["f0"] + D["foff"] * c[:, 0]; out = []; size = np.zeros(1 + len(ODD), int)
    for block in np.unique(mhz // 4):
        g = np.flatnonzero(mhz // 4 == block)
        if len(g) < 8: continue
        move = (c[g] - c[g][:, :1]) * (mhz[g].mean() / mhz[g])[:, None]; o = np.argsort(move[:, 5]); n = np.searchsorted(move[o, 5], move[o, 5] + S.LOOSE, "right") - np.arange(len(g)); i = n.argmax(); g = g[o[i:i + n[i]]]
        if len(g) < 8: continue
        def largest(step): r = mhz[g] * 1e6 % step; o = np.argsort(r); r = np.concatenate([r[o], r[o] + step]); n = np.searchsorted(r, r[:len(g)] + ALIKE, "right") - np.arange(len(g)); i = n.argmax(); return g[np.concatenate([o, o])[i:i + n[i]]]
        best = largest(CODE); wrong = [len(largest(x)) for x in ODD]; size += [len(best)] + wrong
        if len(best) >= max(6, 2 * max(wrong)): out.append((f"{CODE:g} Hz +0", [L[i] for i in sorted(best, key=lambda i: -L[i]["snr"].mean())[:12]]))
    return out, size.tolist()
def protected(six, D, B):
    """The known line near 1426.62 MHz, as if it had been heard only at the star: its speed (nHz), whether our own search would follow it, and how well another line fits, with its strengths and by place and drift alone. None if it is not in all scans."""
    own = []
    for s, h in zip(six, D["heard"]):
        m = np.flatnonzero((s.mhz > LINE[0]) & (s.mhz < LINE[1]))
        if not len(m): return None
        own.append(m[np.argmax(s.snr[m])])
    x = {k: np.array([h[k][i] for h, i in zip(D["heard"], own)]) for k in R.KEYS}; o = {k: v[::2] for k, v in x.items()}; dt = np.diff(B.starts) / B.t; stray = abs(np.diff(x["chan"]) - (x["steps"][1:] + x["steps"][:-1]) / 2 * dt).max()
    heard = [h if j % 2 == 0 else R.pick(h, abs(h["chan"] - x["chan"][j]) > 8) for j, h in enumerate(D["heard"])]; M = F.matches(o, heard, B.on, B.path(o), B.freq, B.turns); p = []
    for ratio in (F.RATIO, 1e3): keep, F.RATIO = F.RATIO, ratio; p.append(float(max(F.fits(o["snr"], np.full(3, 4.5), B.on, M, B.speed(o), B.bend(o)), default=0.))); F.RATIO = keep   # 1e3: any strength will do
    return [B.rate(o) / B.freq(o["chan"][0]) * 1e3, bool(stray <= 8 and B.bend(o) < 8), *p, float(o["snr"].min()), float(o["snr"].max())]
def look(i):
    """All that is counted in one search"""
    six = SIX[i]; D = as_lists(six); B = F.Band(D); out = dict(day=six[0].day, at=six[0].at, star=six[0].star, families=[], elsewhere=[]); rng = np.random.default_rng([26, i]); L = follow(D); loud = [x for x in L if x["snr"].min() >= S.LOUD]
    speed = lambda x: float(abs(x["chan"][-1] - x["chan"][0]) / (B.starts[-1] - B.starts[0]) / B.freq(x["chan"][0]) * abs(D["foff"]) * 1e9)   # nHz
    fast = [x for x in L if speed(x) > F.SLOW]; groups, out["sizes"] = codes(D, fast); 
    for name, lines in S.families(D, L=loud) + groups + [("chance " + n, g) for n, g in S.families(D, WRONG, loud)]:
        P = S.pairs(D, lines); one = dict(name=name, lines=len(lines), nhz=float(np.median([speed(x) for x in lines])), mhz=float(B.freq(lines[0]["chan"][0])), scatter=[float(x) for x in S.scatter(P)], bend=float(np.median([B.bend({"chan": x["chan"][::2]}) for x in lines]))); out["families"].append(one)
        seen, fit = K.seen(B, lines, 0., rng, 60); one["seen"] = np.mean(seen, 0).tolist() if seen else None; near = [x for x, q in zip(fit, seen) if q[0]]; one["cases"] = len(near); one["below"] = int(sum(x < F.LIMIT for x in near))
        x, y = np.concatenate([p["off"] for p in P]), np.concatenate([p["drift"] - p["drift"].mean() for p in P]); one["r"] = [float(z @ y / max(np.sqrt((z @ z) * (y @ y)), 1e-9)) for z in (x, x + y / 2)]   # at the start of the scan and in its middle
    out["lines"] = [[float(B.freq(x["chan"][0])), speed(x), float(x["snr"].min())] for x in L]; out["protected"] = protected(six, D, B); out["quiet"] = [quiet(six, 0), quiet(six, 1)]
    out["control"] = control(D, [x for x in follow(dict(D, heard=D["heard"][:5] + D["heard"][4:5], starts=D["starts"][:5] + D["starts"][4:5])) if speed(x) * (D["starts"][5] / D["starts"][4]) > F.SLOW])
    B.on = [False, True] * 3; R.FOUND = HEARD
    for way, those in (("elsewhere.py", E.tones(B)), ("ordinary_tones.py", there(six, D))):
        for o in those:
            if B.slow(o): continue
            M = F.matches(o, D["heard"], B.on, B.path(o), B.freq, B.turns); out["elsewhere"].append([way, float(B.freq(o["chan"][0])), B.rate(o) / B.freq(o["chan"][0]) * 1e3, float(o["snr"].mean())] + [float(max(F.fits(o["snr"], np.full(3, l), B.on, M, B.speed(o), B.bend(o)), default=0.)) for l in (4.5, 8., HEARD)])
    R.FOUND = 8.; return out
def there(six, D):
    """The tones only elsewhere as `ordinary_tones.only_there` finds them: something at the star counts only if it drifts alike too."""
    out = []; w, t = six[0].width, six[0].tsamp
    for f, d, *_ in T.only_there(six, 1):
        if abs(d) / f * 1e3 < .3: continue
        own = []
        for j in (1, 3, 5): h = D["heard"][j]; c = (f + d * (six[j].at - six[1].at) * 1e-6 - D["f0"]) * 1e6 / w; own.append(np.argmin(abs(h["chan"] - c) + 2 * abs(h["steps"] - d * 15 * t / w)))
        out.append({k: np.array([D["heard"][j][k][i] for j, i in zip((1, 3, 5), own)]) for k in R.KEYS})
    return out
def say(all_):
    print(len(all_), "searches of", len({x["star"] for x in all_}), "stars on", len({x["day"] for x in all_}), "days"); every = [dict(f, search=i, day=x["day"], at=x["at"]) for i, x in enumerate(all_) for f in x["families"]]; rms = lambda v: np.sqrt((np.array(v) ** 2).mean(0)).round(2)
    def show(words, X):
        A = [f for f in X if f["seen"]]
        if not A: print(words, "none"); return
        s = 100 * np.array([f["seen"] for f in A]); n, k = sum(f["cases"] for f in A), sum(f["below"] for f in A)
        print(f"{words}: {len(X)} in {len({f['search'] for f in X})} searches on {len({f['day'] for f in X})} days, up to {max(f['nhz'] for f in X):.2f} nHz; place, drift, ratio {rms([f['scatter'] for f in X])}, of the middle one {np.median([f['scatter'] for f in X], 0).round(2)}; bend {np.median([f['bend'] for f in X]):.1f}")
        print(f"    seen of 100: as today {s[:, 0].mean():.1f}, the lead {s[:, 1].mean():.1f}, limits 1e-2 to 1e-6 {s[:, 2:].mean(0).round(1)}; with 1e-4 the worst {s[:, 4].min():.0f}, below 95 {(s[:, 4] < 95).sum()}, below 80 {(s[:, 4] < 80).sum()}; of the copies near enough for today's check {k} of {n} fit worse than 1 in 10,000, 1 of {n / max(k, 1):.0f}; place and drift in one scan: r = {np.median([f['r'] for f in X], 0).round(2)} (place at the start, in the middle)")
    code = lambda f: f["name"].startswith("1000 "); slow = lambda f: f["nhz"] <= F.SLOW; real = [f for f in every if not code(f) and not f["name"].startswith("chance")]
    show("multiples of 1.5625, 10, 10.23 MHz, slow", [f for f in real if slow(f)]); show("  the same, faster than 0.44 nHz", [f for f in real if not slow(f)]); show("whole kilohertz apart, faster than 0.44 nHz", [f for f in every if code(f)])
    show("found by chance, at multiples of what nobody uses", [f for f in every if f["name"].startswith("chance")])
    print("lines in the largest group of fast lines whole kilohertz apart", sum(x["sizes"][0] for x in all_), ", with odd spacings", np.sum([x["sizes"][1:] for x in all_], 0))
    fast = [(i, *l) for i, x in enumerate(all_) for l in x["lines"] if l[1] > F.SLOW]; print(f"lines in all six scans: {sum(len(x['lines']) for x in all_)}; faster than 0.44 nHz {len(fast)} in {len({l[0] for l in fast})} searches, than 0.8 nHz {sum(l[2] > .8 for l in fast)} in {len({l[0] for l in fast if l[2] > .8})}")
    for way in ("elsewhere.py", "ordinary_tones.py"):
        t = [(i, *e[1:]) for i, x in enumerate(all_) for e in x["elsewhere"] if e[0] == way]; low = [[e for e in t if e[q] < F.LIMIT] for q in (4, 5, 6)]
        print(f"fast tones only elsewhere, by {way}: {len(t)} in {len({e[0] for e in t})} searches on {len({all_[e[0]]['day'] for e in t})} days, S/N {np.median([e[3] for e in t]):.0f}, up to {max(e[2] for e in t):.2f} nHz; no line fits, if at most 4.5, 8 and 10 at the star: {', '.join(f'{len(x)} in {len({e[0] for e in x})} searches' for x in low)}; near {dict(collections.Counter(int(e[1]) for e in low[0]))} MHz")
    print("fast tones from 1400 to 1427 MHz, only at the star:", sum(x["quiet"][0] for x in all_), ", only elsewhere:", sum(x["quiet"][1] for x in all_))
    c = np.sum([x["control"] for x in all_], 0); print(f"fast lines followed through five scans: {c[0]}; in the sixth within the close limits {c[1]}, only within twice as wide ones {c[2]}; by chance, at one place so many channels beside it:", "; ".join(f"{b[0]} to {b[-1]}: {c[3 + 2 * q] / 8:.1f} and {c[4 + 2 * q] / 8:.1f}" for q, b in enumerate(BESIDE)))
    p = [x["protected"] for x in all_ if x["protected"]]; q = [x for x in p if x[0] > F.SLOW and x[1]]; print(f"the line near 1426.62 MHz: in all six scans of {len(p)} searches, faster than 0.44 nHz in {sum(x[0] > F.SLOW for x in p)}, and on a track that our search follows in {len(q)}; how well another line fits then: {[f'{x[2]:.1e}' for x in q]}, by place and drift alone {[f'{x[3]:.1e}' for x in q]}, S/N {[f'{x[4]:.0f} to {x[5]:.0f}' for x in q]}")
    clocks = [(f["at"], f["name"].split(" ")[0], float(f["name"].split(" ")[2])) for f in real if not f["name"].startswith("10.23") and f["lines"] > 2]; when = np.array(sorted(x["at"] for x in all_))
    for a, b, words in ((0, 2400, "less than 40 minutes later"), (2400, 86400, "up to a day later"), (100 * 86400, 1e9, "more than 100 days later")):
        n = k = 0
        for at, base, share in clocks: later = when[(when > at + a) & (when <= at + b)]; n += len(later); k += len({q[0] for q in clocks if at + a < q[0] <= at + b and q[1] == base and abs(q[2] - share) <= .15})
        print(f"a clock with 3 lines or more is there again in a search {words}: {100 * k / max(n, 1):.0f}% of {n}")
if __name__ == "__main__":
    folder = sys.argv[2]; LOOSER = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; file = os.path.join(folder, f"published-{LOOSER:g}.json")
    if sys.argv[1] == "look":
        import multiprocessing
        scans = T.load(folder); no = dropped(scans); SIX = [six for six in T.searches([s for s, x in zip(scans, no) if not x]) if six[0].band == "L"]; print(len(scans), "scans, not looked at:", sum(no))
        with multiprocessing.get_context("fork").Pool(4) as pool: out = pool.map(look, range(len(SIX)), chunksize=4)
        with open(file, "w") as f: json.dump(out, f)
    else:
        with open(file) as f: say(json.load(f))
