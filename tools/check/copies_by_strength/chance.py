"""How well a band follows a track, and 400 others that move more or less: the rule of note 09, written again from its description, with the strengths of note 24 if asked."""
import sys, math
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R
OTHERS, AROUND = 400, 1000.0
def is_near(s, g, by, far):
    return ~np.isnan(R.seek(s, g, by, far))
def moving(heard):
    need = max((len(heard) + 1) // 2, 3); out = []
    for i, g in enumerate(heard):
        z = np.zeros(len(g["chan"])); n = 1 + sum(is_near(heard[j], g, z, z + 3.).astype(int) for j in range(len(heard)) if j != i); out.append(R.pick(g, n < need))
    return out
def ln_fisher(x, k):
    term = np.zeros_like(x); total = np.ones_like(x)
    t = np.ones_like(x)
    for i in range(1, k): t = t * x / i; total = total + t
    return np.log(total) - x
def nearest(s, g, by):
    """Width of all places as close as the closest of s to where g would be, and its S/N; NaN if none is close enough."""
    lo = np.searchsorted(s["chan"], g["low"] + by - g["play"], "left"); hi = np.searchsorted(s["chan"], g["high"] + by + g["play"], "right")
    out = np.full(len(lo), np.nan); snr = out.copy(); least = np.full(len(lo), np.inf); live = np.flatnonzero(hi > lo); at = lo[live].copy()
    while len(live):
        a, b, c = s["chan"][at] - g["chan"][live], s["low"][at] - g["low"][live], s["high"][at] - g["high"][live]; l = np.minimum(a, np.minimum(b, c)); h = np.maximum(a, np.maximum(b, c))
        off = abs(a + b + c - l - h - by[live]); ok = (off <= g["play"][live]) & (off < least[live]); w = live[ok]; least[w] = off[ok]; out[w] = (2 * off + 1 + h - l)[ok]; snr[w] = s["snr"][at[ok]]
        at += 1; more = at < hi[live]; live, at = live[more], at[more]
    return out, snr
class Trail:
    def __init__(self, own, movers, on, path, freq, strength=None, turns=None):
        wide = own["wide"][0]; self.on, self.path, self.wide, self.strength = on, path, wide, strength; self.turns = turns or [1] * len(on); self.m = []; seen = 0
        for i, s in enumerate(movers):
            if on[i]: s = R.pick(s, (s["high"] < own["low"][seen]) | (s["low"] > own["high"][seen])); seen += 1
            s = dict(s); s["broad"] = s["high"] - s["low"] + s["wide"]; s["play"] = 2 + wide + s["wide"] + np.minimum((s["high"] - s["low"]) // 8, 8); s["same"] = freq(s["chan"]) / freq(own["chan"][0]); self.m.append(s)
    def how_well(self, s):
        n = len(self.path); looked = 0; P, S = [], []
        for way in range(4):
            ratio = lambda g: (np.ones(len(g["same"])) if way < 2 else g["same"]) * (1 if way % 2 == 0 else -1); half = lambda x: np.sign(x) * np.floor(abs(x) + .5); lanes = []
            for j in range(n): g = self.m[j]; lanes.append(R.pick(g, abs(g["steps"] - half(ratio(g) * s * self.path[j][1])) <= (1 + self.wide + g["broad"]) * self.turns[j]))
            for i in range(n):
                if self.on[i]: continue
                g = lanes[i]; looked += len(g["chan"])
                if not len(g["chan"]): continue
                r = s * ratio(g); agree = np.ones(len(r), int); total = np.zeros(len(r)); a = np.full((len(r), n), np.nan); a[:, i] = g["snr"]
                for j in range(n):
                    if j == i: continue
                    by = half(r * (self.path[j][0] - self.path[i][0])); w, q = nearest(lanes[j], g, by); ok = ~np.isnan(w); a[:, j] = q
                    around = np.searchsorted(lanes[j]["chan"], g["chan"] + by + AROUND) - np.searchsorted(lanes[j]["chan"], g["chan"] + by - AROUND); e = np.maximum(around, 1) / (2 * AROUND) * np.where(ok, w, 1)
                    total += np.where(ok, -np.log(-np.expm1(-e)), 0); agree += ok
                ok = agree >= min(n, 3)
                if self.strength is not None and ok.any(): k = np.flatnonzero(ok); ok[k] = self.strength(a[k])
                P.append((g["chan"] - r * (self.path[i][0] - self.path[0][0]))[ok]); S.append(total[ok])
        if not P or not sum(map(len, P)): return 0.0
        P, S = np.concatenate(P), np.concatenate(S); o = np.argsort(P, kind="stable"); ln_p = ln_fisher(S[o], n - 1) + math.log(looked); every = best = 0.0; start = -math.inf
        for place, l in zip(P[o], ln_p):
            if l >= 0: continue
            if place - start >= 1000: every += best; best = 0.0; start = place
            best = max(best, -l)
        return every + best
def odds(tr, most):
    own = tr.how_well(1.0); ch = [p[0] for p in tr.path]; steep = max(abs(p[1]) for p in tr.path); slow = math.log(2 * (3 + tr.wide) / max(max(ch) - min(ch), 1e-9)); fast = min(-slow, math.log(most / steep)) if steep else -slow
    if own < -math.log(.01) or slow >= 0: return own, 0, 0
    apart = (max(fast, 0) - slow) / OTHERS; tried = well = 0
    for i in range(OTHERS):
        tried += 1; well += tr.how_well(math.exp(slow + ((i * 211) % OTHERS + .5) * apart)) >= own
        if (well + 1) > .01 * (OTHERS + 1): break
    return own, tried, well
if __name__ == "__main__":
    import re
    D = R.load(sys.argv[1]); on = D["on"]; t = 15 * D["tsamp"]; F = lambda c: D["f0"] + D["foff"] * c; M = moving(D["heard"]); good = bad = 0; same = [0, 0]
    T = [k for k in D["tones"] if "lnp=" in k["words"]][::max(1, len(D["tones"]) // int(sys.argv[2]))]
    for k in T:
        said = float(re.search(r"lnp=(-?[\d.eE+-]+)", k["words"])[1].rstrip(".")); m = re.search(r"follows (\d+) of (\d+) other", k["words"]); o = odds(Trail(k["on"], M, on, R.path_of(k["on"], on, D["starts"], t), F), int(sys.argv[3]))
        ok = abs(o[0] + said) < .01 * max(1, abs(said)); good += ok; bad += not ok; w = (int(m[2]), int(m[1])) if m else (0, 0); same[w != o[1:]] += 1
        if not ok or w != o[1:]: print("  differs", k["level"], k["kind"], said, o, w)
    print("evidence as the program has it:", good, "not:", bad, "| other drifts tried and followed as well: the same", same[0], "not", same[1])
