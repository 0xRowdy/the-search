"""choose DIAG.json: pairs of real lines that belong together, and the smallest scatter with which the draft would keep 99 of 100 of them.

Two kinds of families, both without a look at how steady a ratio is:
  clock: lines at multiples of 12.5 MHz that are off by the same share, to 0.3 parts in a million, and drift alike. This kind sets the scatter.
  drift: lines that only drift alike. Among many lines some do by chance, and the count with stretched movements says how many. This kind is for comparison."""
import sys, math
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R
LOUD, MOVED, FAR, CLOSE = 20.0, 12, 1000, 1.0
def chains(D, side):
    """Lines with S/N LOUD in all three scans of one side that move by MOVED channels or more: their places and strengths there."""
    H, S, t = D["heard"], np.array(D["starts"]), 15 * D["tsamp"]; a, b, c = side; A = R.pick(H[a], (H[a]["snr"] >= LOUD) & (H[a]["high"] - H[a]["low"] <= 12)); B, C = (R.pick(H[s], H[s]["snr"] >= LOUD) for s in (b, c)); out = []
    for x, st, q in zip(A["chan"], A["steps"], A["snr"]):
        g = x + st / t * (S[b] - S[a]); room = 3 + (S[b] - S[a]) / t
        for i in range(*np.searchsorted(B["chan"], [g - room, g + room])):
            y = B["chan"][i]; h = y + (y - x) / (S[b] - S[a]) * (S[c] - S[b]); lo, hi = np.searchsorted(C["chan"], [h - 5, h + 5])
            if lo == hi: continue
            z = min(range(lo, hi), key=lambda j: abs(C["chan"][j] - h))
            if abs(C["chan"][z] - x) >= MOVED: out.append((x, y, C["chan"][z], q, B["snr"][i], C["snr"][z]))
    out = np.array(out).reshape(-1, 6); return out[np.unique(out[:, 0], return_index=True)[1]] if len(out) else out
def elsewhere(D, L, side, rest):
    """The loudest signal within 6 channels of where each line would be in the scans of the other side, NaN if there is none."""
    S = np.array(D["starts"]); out = np.full((len(L), 3), np.nan)
    for n, l in enumerate(L):
        for m, s in enumerate(rest):
            j = 0 if S[s] < S[side[1]] else 1; g = l[j] + (l[j + 1] - l[j]) / (S[side[j + 1]] - S[side[j]]) * (S[s] - S[side[j]]); lo, hi = np.searchsorted(D["heard"][s]["chan"], [g - 6, g + 6])
            if hi > lo: out[n, m] = D["heard"][s]["snr"][lo:hi].max()
    return out
def pairs(D, L, rng, stretch=1.0, clock=False):
    """Each line once, with one other line of its family, drawn at random: those that move as far to CLOSE channels, in hertz or in proportion, the same way or mirrored."""
    if not len(L): return []
    F = lambda c: D["f0"] + D["foff"] * c; f = F(L[:, 0]); m = L[:, 1:3] - L[:, :1]; out = []; n = np.round(f / 12.5); off = (f / (12.5 * n) - 1) * 1e6
    for i in range(len(L)):
        ok = np.zeros(len(L), bool)
        for r in (np.ones(len(L)), f / f[i]):
            for way in (1, -1): ok |= (abs(m - way * stretch * r[:, None] * m[i]) <= CLOSE).all(1)
        ok &= abs(L[:, 0] - L[i, 0]) > FAR
        if clock: ok &= (abs(off) <= 30) & (abs(off - off[i]) <= .3) & (n != n[i])
        k = np.flatnonzero(ok)
        if len(k): out.append((i, int(rng.choice(k))))
    return out
def measure(D, clock):
    on = np.array(D["on"]); ons, offs = tuple(np.flatnonzero(on)), tuple(np.flatnonzero(~on)); rng = np.random.default_rng(3); T, A, YS, ZS, DS = [], [], [], [], []
    print("\nfamilies by " + ("clock" if clock else "drift alone"))
    for name, side, rest in (("at the star", ons, offs), ("elsewhere", offs, ons)):
        L = chains(D, side); O = elsewhere(D, L, side, rest); P = pairs(D, L, rng, 1.0, clock); chance = [len(pairs(D, L, rng, s, clock)) for s in (.7, .8, 1.25, 1.4)]
        print(f"  lines chosen {name}: {len(L)}; with a partner: {len(P)}; by chance, with movements stretched by 0.7, 0.8, 1.25, 1.4: {chance}")
        for i, j in P:
            a, b = np.empty(6), np.empty(6); a[list(side)] = L[i, 3:]; b[list(side)] = L[j, 3:]; a[list(rest)] = O[i]; b[list(rest)] = O[j]; T.append(a); A.append(b)
            y = np.log(a / b); YS.append(y[list(side)] - y[list(side)].mean())
            if not np.isnan(y).any(): ZS.append(y[list(rest)] - y[list(rest)].mean()); DS.append(y[on].mean() - y[~on].mean())
    if not DS: print("  no pair found in all six"); return
    k = 1.5 ** .5; YS, ZS, DS = map(np.array, (YS, ZS, DS))
    print(f"  ratio in ln: sd from scan to scan where they were chosen {YS.std() * k:.2f}, on the other side {ZS.std() * k:.2f}; between star and elsewhere {np.sqrt((DS ** 2).mean()):.2f}, of which {math.sqrt((YS.var() + ZS.var()) / 2):.2f} comes from three scans each; {len(DS)} of {len(T)} pairs found in all six")
    for s in np.arange(.3, 2.05, .05):
        keep = []
        for a, b in zip(T, A): t = np.where(np.isnan(a), R.FOUND, a); keep.append(R.could_be(t[on], t[~on], D["on"], b[None], s, 1, ~np.isnan(a))[0])
        print(f"  scatter {s:.2f}: kept {np.sum(keep)} of {len(keep)}")
        if np.mean(keep) >= .99: break
if __name__ == "__main__":
    D = R.load(sys.argv[1]); measure(D, True); measure(D, False)
