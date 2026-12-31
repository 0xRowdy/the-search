"""hidden LISTS.json PAIRS.json FROM STEP: the SIMULATED tones hidden where nobody may send that pass every other check, in the real lists of a whole band, with the rule. For those that would pass, the same with one SIMULATED copy planted
in the lists: does the check still say Survived? The copy follows the tone as well as real lines of one family follow each other (PAIRS.json, from `hidden pairs LISTS.json...`), and once more with one and a half times as much scatter.
Every STEPth tone from FROM on, so that several can run at the same time."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F, families as S
R = F.R
def plant(B, k, by, rng, much):
    """The copy in each scan: at a random place, by one of the four ways to drift, no fainter than S/N 8, and gone where something louder covers its place. It is heard elsewhere."""
    on = np.array(B.on); own = k["on"]; path = B.path(own); speed = B.speed(own); limit = B.limits(k); t = np.zeros(len(on)); t[on] = own["snr"]; H = B.D["heard"]; lo, hi = min(h["chan"][0] for h in H), max(h["chan"][-1] for h in H)
    for _ in range(1000):
        P = by[rng.integers(len(by))]; p = P[rng.integers(len(P))]; at = rng.uniform(lo + 3000, hi - 3000); same = B.freq(at) / B.freq(own["chan"][0]); r = rng.choice([1, same, -1, -same]); weak = t[on].mean() * np.exp(-rng.uniform(0, np.log(200)))
        if weak > limit.mean() - 1: continue   # the tone would have been heard there
        t[~on] = weak; s = t * np.exp(rng.uniform(0, np.log(3000)) + much * np.array(p["ratio"])) + rng.normal(size=len(on))
        if not (s[~on] >= 8).any() or (s >= 8).sum() < 3 or s.max() > 5000: continue
        smear = speed * abs(r) / np.maximum(s, 1); c = np.round(at + r * (np.array([x[0] for x in path]) - path[0][0]) + much * np.array(p["off"]) + rng.normal(size=len(on)) * smear); d = np.round(r * np.array([x[1] for x in path]) + much * np.array(p["drift"]) + rng.normal(size=len(on)) * smear * 2 ** .5); out = []
        for j, h in enumerate(H):
            z = slice(*np.searchsorted(h["chan"], [c[j] - 600, c[j] + 600])); hidden = s[j] < 8 or ((h["low"][z] - 2 <= c[j]) & (h["high"][z] + 2 >= c[j]) & (h["snr"][z] > s[j])).any(); out.append(None if hidden else dict(chan=c[j], steps=d[j], low=c[j], high=c[j], wide=own["wide"][0], snr=s[j]))
        return out
def near(B, copy):
    """The lists around the copy, with it. Nothing else can change."""
    x = [g["chan"] for g in copy if g]; out = []
    for h, g in zip(B.D["heard"], copy):
        h = R.pick(h, slice(*np.searchsorted(h["chan"], [min(x) - 3000, max(x) + 3000]))) if x else R.lists("")
        if g: i = np.searchsorted(h["chan"], g["chan"]); h = {q: np.insert(h[q], i, g[q]) for q in R.KEYS}
        out.append(h)
    return out
if __name__ == "__main__":
    if sys.argv[1] == "pairs":
        P = []
        for name in sys.argv[2:]: D = R.load(name); P += [[{q: np.array(v).tolist() for q, v in p.items()} for p in S.pairs(D, L)] for _, L in S.families(D) + (S.comb(D) if "ross" in name else [])]
        json.dump(P, sys.stdout); sys.exit()
    B = F.Band(sys.argv[1]); by = json.load(open(sys.argv[2])); first, step = int(sys.argv[3]), int(sys.argv[4]); rng = np.random.default_rng(2600 + first); out = []
    for k in [k for k in B.D["tones"] if k["kind"] != 9 and k["level"] >= 30 and all(v == "S" for q, v in k["checks"].items() if q != "lookalikes")][first::step]:
        r = dict(level=k["level"], rate=B.rate(k["on"]), today=k["checks"]["lookalikes"], now=F.outcome(B, k), copies={})
        if r["now"] == "S":
            for name, much in (("alike", 1.), ("more", 1.5)): r["copies"][name] = [B.best(k, near(B, c))[0] >= F.LIMIT for c in (plant(B, k, by, rng, much) for _ in range(10)) if c]
        out.append(r)
    json.dump(out, sys.stdout)
