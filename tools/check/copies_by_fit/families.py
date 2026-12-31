"""families LISTS.json...: real lines of one family, found by their frequency, and how well they follow each other in place, drift and strength. Which tones pass is not asked.
Lines: heard in all six scans with S/N 15 or more, 12 channels or more of movement from the first scan to the last.
A family: lines that are off from multiples of a round frequency by the same share, to 0.03 parts in a million: of 1.5625 MHz (an eighth of 12.5 MHz), 10 MHz, or 10.23 MHz, of which all carriers of GPS and Galileo are multiples."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
R = F.R; LOUD, MOVED, MOST, SAME, LOOSE, CROWD = 15., 12, 20., .03, 8., 5
def lines(D):
    H, S, t = [R.pick(h, (h["snr"] >= LOUD) & (h["high"] - h["low"] <= 12)) for h in D["heard"]], np.array(D["starts"]), 15 * D["tsamp"]; out = []
    for a in range(len(H[0]["chan"])):
        ways = [(a,)]
        for j in range(1, 6):
            more = []
            for w in ways:
                x = [H[q]["chan"][i] for q, i in enumerate(w)]; dt = S[j] - S[j - 1]
                if j == 1: g, room = x[0] + H[0]["steps"][a] / t * dt, 3 + 1.5 * dt / t
                else: g, room = x[-1] + (x[-1] - x[-2]) / (S[j - 1] - S[j - 2]) * dt, 4 + .15 * abs(x[-1] - x[-2])
                lo, hi = np.searchsorted(H[j]["chan"], [g - room, g + room]); more += [w + (i,) for i in range(lo, min(hi, lo + 4))]
            ways = more[:12]
            if not ways: break
        if not ways: continue
        c = np.array([[H[q]["chan"][i] for q, i in enumerate(w)] for w in ways]); b = abs(np.diff(np.diff(c, axis=1) / np.diff(S), axis=1)).sum(1).argmin()   # the smoothest way
        if abs(c[b][-1] - c[b][0]) >= MOVED: out.append({k: np.array([H[q][k][i] for q, i in enumerate(ways[b])]) for k in R.KEYS})
    first = {}; [first.setdefault(x["chan"][1], x) for x in out]; return list(first.values())
def families(D, bases=(1.5625, 10., 10.23), L=None):
    """Name and lines of each. A line in a crowd (CROWD others within 20 kHz) may fit by chance and is left out, and so is one that moves LOOSE channels unlike the others: far more than the scatter."""
    L = lines(D) if L is None else L; at = np.array([D["f0"] + D["foff"] * x["chan"][0] for x in L]); ok = [i for i in range(len(L)) if (abs(at - at[i]) < .02).sum() <= CROWD]; out = []; used = set()
    for base in bases:
        n = np.maximum(np.round(at / base), 1); off = (at / base / n - 1) * 1e6; o = sorted((i for i in ok if abs(off[i]) <= MOST and i not in used), key=lambda i: off[i]); i = 0
        while i < len(o):
            j = i + 1
            while j < len(o) and off[o[j]] - off[o[i]] <= 2 * SAME: j += 1
            g = o[i:j]; m = {q: L[q]["chan"] - L[q]["chan"][0] for q in g}; mid = np.median([m[q] / at[q] for q in g], 0); loudest = {}
            for q in g:
                if abs(m[q] - mid * at[q]).max() <= LOOSE and (n[q] not in loudest or L[q]["snr"].mean() > L[loudest[n[q]]]["snr"].mean()): loudest[n[q]] = q
            g = sorted(loudest.values(), key=lambda q: at[q])
            if len(g) > 1: out.append((f"{base:g} MHz {off[g].mean():+.2f}", [L[q] for q in g])); used |= set(g); i = j
            else: i += 1
    return out
def comb(D):
    """The one family that was found by eye, in the band of Ross 128: 14 lines at multiples of 33.17735 MHz."""
    x = families(D, (1094.85260 / 33,)); return [max(x, key=lambda s: len(s[1]))] if x else []
def pairs(D, L):
    """For each two lines, one as the tone and heard at the star only: how far the other is off as its copy, scan by scan."""
    on = D["on"]; t = 15 * D["tsamp"]; out = []
    for a in L:
        own = {k: a[k][::2] for k in R.KEYS}; path = R.path_of(own, on, D["starts"], t)
        for b in L:
            if a is b: continue
            r = (D["f0"] + D["foff"] * b["chan"][0]) / (D["f0"] + D["foff"] * a["chan"][0]); off = np.array([R.med(*(b[q][j] - b[q][0] for q in ("chan", "low", "high"))) - r * path[j][0] for j in range(6)]); ratio = np.log(b["snr"] / a["snr"])
            out.append(dict(r=r, off=off - off.mean(), drift=b["steps"] - r * np.array([p[1] for p in path]), ratio=ratio - ratio.mean()))
    return out
def scatter(P): r2 = np.array([1 + p["r"] ** 2 for p in P]); return [np.sqrt(np.mean([(p["off"] ** 2).sum() / 5 for p in P] / r2)), np.sqrt(np.mean([(p["drift"] ** 2).mean() for p in P] / r2)), np.sqrt(np.mean([(p["ratio"] ** 2).sum() / 5 for p in P]))]
if __name__ == "__main__":
    all_ = []
    for name in sys.argv[1:]:
        D = R.load(name)
        for s, L in families(D) + (comb(D) if "ross" in name else []):
            x = scatter(pairs(D, L)); all_.append(x); print(f"{os.path.basename(name)[:16]:17s}{s:18s}{len(L):3d} lines, S/N {np.exp(np.median([np.log(l['snr']) for l in L])):4.0f}: one place {x[0]:.2f}, one drift {x[1]:.2f} channels, ratio {x[2]:.2f} (ln)")
    print(len(all_), "families, each counted alike, root of the mean square: place, drift, ratio", np.sqrt((np.array(all_) ** 2).mean(0)).round(2))
