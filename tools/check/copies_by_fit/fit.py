"""The rule of note 26: how badly does a line fit as a copy of a tone, by place, drift and strength together? No code of the program.
Its scatters and its limit were measured on real lines of one family (families.py, kept.py), its smear on SIMULATED straight tones (law.py). Note 26 says what was changed after a count."""
import sys, os, json
import numpy as np
from scipy.stats import chi2
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "copies_by_strength"))
import rule as R, outcome as O
PLACE, DRIFT = .69, .93   # channels: one place, one drift within a scan, of real lines of one family
RATIO = .39               # ln: the ratio of two such lines from scan to scan
POWERS = (1, 2, 3)        # equal strength, square, cube
SLOW = .44                # billionths of the frequency each second (nHz): up to this the rule is not asked (note 26)
LIMIT = 1e-4              # a match that a real copy would be only this rarely does not count
def seek(s, g, by, far):
    """Of the signals of s within `far` of g moved by `by` the closest: how far off, its S/N, drift and breadth. NaN if there is none."""
    lo = np.searchsorted(s["chan"], g["low"] + by - far, "left"); hi = np.searchsorted(s["chan"], g["high"] + by + far, "right"); n = len(lo); out = np.full((4, n), np.nan); best = np.full(n, np.inf); live = np.flatnonzero(hi > lo); at = lo[live].copy()
    while len(live):
        d = R.med(s["chan"][at] - g["chan"][live], s["low"][at] - g["low"][live], s["high"][at] - g["high"][live]) - by[live]; ok = (abs(d) <= far[live]) & (abs(d) < best[live]); w, q = live[ok], at[ok]
        best[w] = abs(d)[ok]; out[:, w] = d[ok], s["snr"][q], s["steps"][q], (s["high"] - s["low"])[q]; at += 1; more = at < hi[live]; live, at = live[more], at[more]
    return out
def matches(own, heard, on, path, freq, turns=None):
    """All that the program lets in today. For each: S/N in each scan, how far off in place and in drift, by how much it moves more than the tone, and how broad it is."""
    n = len(on); wide = own["wide"][0]; others = []; seen = 0; out = []
    for i, s in enumerate(heard):
        if on[i]: s = R.pick(s, (s["high"] < own["low"][seen]) | (s["low"] > own["high"][seen])); seen += 1
        others.append(s)
    for i, s in enumerate(others):
        if on[i]: continue
        same = freq(s["chan"]) / freq(own["chan"][0]); turn = (1 + wide + s["high"] - s["low"] + s["wide"]) * (turns[i] if turns else 1)
        for r in (np.ones(len(same)), same, -np.ones(len(same)), -same):
            m = np.flatnonzero(abs(s["steps"] - r * path[i][1]) <= turn); k = len(m)
            if not k: continue
            g = R.pick(s, m); r = r[m]; breadth = g["high"] - g["low"]; far = 2 + wide + g["wide"] + np.minimum(breadth // 8, 8); still = np.ones(k); snr, off, drift = (np.full((k, n), np.nan) for _ in range(3))
            snr[:, i] = g["snr"]; off[:, i] = 0; drift[:, i] = (g["steps"] - r * path[i][1]) / (1 + breadth / 4)
            for j in range(n):
                if j == i: continue
                off[:, j], snr[:, j], st, br = seek(others[j], g, r * (path[j][0] - path[i][0]), far); drift[:, j] = (st - r * path[j][1]) / (1 + br / 4); still += ~np.isnan(seek(others[j], g, np.zeros(k), far)[0])
            found = (~np.isnan(snr)).sum(1); ok = (found >= 3) & (found > still); out.append((snr[ok], off[ok], drift[ok], r[ok], breadth[ok]))
    return [np.concatenate(x) for x in zip(*out)] if out else [np.zeros((0, n))] * 3 + [np.zeros(0)] * 2
def strengths(tone_on, limit_off, on, a, power, ratio=None):
    """The least sum of squares for one factor, as in note 24, and how many scans say something."""
    ratio = RATIO if ratio is None else ratio; on = np.array(on); t = np.zeros(len(on)); t[on] = tone_on; t[~on] = limit_off; there = ~np.isnan(a); A = np.where(there, a, R.FOUND); x = np.log(t) - power * np.log(A); s2 = ratio ** 2 + power ** 2 / A ** 2 + np.where(on, 1 / t ** 2, 0)
    kind = np.where(on & there, 0, np.where(on, 1, np.where(there, -1, 9))); up, down, says = kind != -1, kind != 1, kind != 9; grid = np.linspace(-25, 7, 641)
    def squares(i): d = x - grid[i][:, None]; return np.where(says & np.where(d > 0, up, down), d * d / s2, 0).sum(1)
    lo, hi = np.zeros(len(a), int), np.full(len(a), 640)
    while (lo < hi).any(): m = (lo + hi) // 2; right = squares(np.minimum(m + 1, 640)) < squares(m); lo, hi = np.where(right & (lo < hi), m + 1, lo), np.where(right, hi, np.minimum(m, hi))
    return squares(lo), says.sum(1)
def bend(own, on, starts):
    """How far the tone's own places at the star are off from a straight line, in channels."""
    s = np.array(starts)[np.array(on)]; c = own["chan"]; return max((abs(c[j] - c[i] - (c[k] - c[i]) * (s[j] - s[i]) / (s[k] - s[i])) for i in range(len(c)) for j in range(i + 1, len(c)) for k in range(j + 1, len(c))), default=0.)
def fits(tone_on, limit_off, on, M, speed, bent):
    """For each match the chance that a real copy fits as badly as this or worse. `speed`: channels that the tone crosses in one spectrum. The place of a signal smeared over D channels is known to D / (S/N).
    `bent`: where the tone was while the telescope pointed elsewhere is known only as well as its track is straight, and to half of that bend."""
    snr, off, drift, r, breadth = M
    if not len(r): return np.zeros(0)
    there = ~np.isnan(off); n = there.sum(1); r2 = (r * r)[:, None]; smear = speed ** 2 * r2 * (np.exp(-2 * np.log(tone_on).mean()) + 1 / np.where(there, snr, 1.) ** 2); loose = np.where(np.array(on), 0, r2 * (bent / 2) ** 2); w = there / (PLACE ** 2 * (1 + r2) * (1 + breadth[:, None] / 8) ** 2 + smear + loose); x = np.where(there, off, 0)
    place = (w * (x - ((w * x).sum(1) / w.sum(1))[:, None]) ** 2).sum(1); turn = np.where(there, np.nan_to_num(drift) ** 2 / (DRIFT ** 2 * (1 + r2) + 2 * smear + loose), 0).sum(1); best = np.zeros(len(r))
    for p in POWERS: q, k = strengths(tone_on, limit_off, on, snr, p); best = np.maximum(best, chi2.sf(q + place + turn, np.maximum(k - 1, 1) + 2 * n - 1))
    return best
def lead(tone_on, limit_off, on, M, near=1.5, scatter=.4):
    """The lead of issue 30, for comparison: places agree to `near` channels, strength follows the tone itself. Which matches count."""
    a = np.where(abs(M[1]) <= near, M[0], np.nan); ok = (~np.isnan(a)).sum(1) >= 3; q, k = strengths(tone_on, limit_off, on, a, 1, scatter); return ok & (q <= np.array(R.CHI99)[np.clip(k - 1, 1, 8)])
class Band:
    """The lists of one search, and what the program takes from them. `lists` is a file, or what `load` makes of one."""
    def __init__(self, lists):
        D = lists if isinstance(lists, dict) else R.load(lists); self.D = D; self.on = D["on"]; over = O.steps_over(D["rows"]); self.t = over * D["tsamp"]; self.turns = [over / (n - 1) for n in D["rows"]]; self.mhz = O.width(D) if "Of the band" in json.dumps(D["report"]) else 0.; self.freq = lambda c: D["f0"] + D["foff"] * c; self.starts = np.array(D["starts"])
    def path(self, own): return R.path_of(own, self.on, self.D["starts"], self.t)
    def speed(self, own): c, s = own["chan"], self.starts[np.array(self.on)]; return abs(c[-1] - c[0]) / (s[-1] - s[0]) * self.D["tsamp"]
    def bend(self, own): return bend(own, self.on, self.starts)
    def rate(self, own): return self.speed(own) / self.D["tsamp"] * abs(self.D["foff"]) * 1e6
    def slow(self, own): return self.rate(own) / self.freq(own["chan"][0]) * 1e3 <= SLOW
    def limits(self, k): return np.maximum([o[0] for o in k["off"]], 0) + 2.33
    def best(self, k, heard=None):
        """How well the best match fits, and how many there are."""
        f = fits(k["on"]["snr"], self.limits(k), self.on, matches(k["on"], heard or self.D["heard"], self.on, self.path(k["on"]), self.freq, self.turns), self.speed(k["on"]), self.bend(k["on"])); return (float(f.max()) if len(f) else 0., len(f))
def outcome(B, k):
    """What the check says with the rule: S, E, or N and why. Only a tone that the program leaves open because its matches may be there by chance can change, and only a fast one."""
    said = k["checks"]["lookalikes"]
    if not said.startswith("N:they could be there by chance") or B.slow(k["on"]): return said
    best, _ = B.best(k)
    if best >= LIMIT: return said
    why = O.open_still(k, B.D, B.path(k["on"]), B.mhz); return "N:" + why if why else "S"
