"""band DIAG.json SCATTER MEASURED SIDE FROM STEP: the hidden tones that are heard at the star alone, in the real lists of a band. Without a copy: which stay free? With one SIMULATED copy planted in the
lists, which comes and goes as the tone does: how often is that copy noticed? Its strength follows that of the tone with the MEASURED scatter
from scan to scan, and another change SIDE between star and elsewhere, both in ln, and once more with one and a half times as much. SCATTER is what the draft allows. Every STEPth tone from FROM on, so that several can run at the same time."""
import sys, math, json
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R, outcome as O
def plant(k, D, path, rng, true, side):
    """The signals of a copy in each scan: at a random place, by one of the four rules, places known to 0.4 channel, strengths as those of the tone but for the scatter. It is found elsewhere."""
    on = np.array(D["on"]); lo, hi = D["edges"]; F = D["F"]; own = k["on"]; lim = np.maximum([o[0] for o in k["off"]], 0) + 2.33; t = np.zeros(6); t[on] = own["snr"]
    for _ in range(1000):
        at = rng.uniform(lo + 3000, hi - 3000); same = F(at) / F(own["chan"][0]); r = rng.choice([1, same, -1, -same]); c = np.exp(rng.uniform(0, math.log(200)))   # how much fainter the source is elsewhere
        weak = t[on].mean() / c
        if weak > lim.mean() - 1: continue                                                                                                                      # the tone would have been heard there
        q = np.exp(rng.uniform(0, math.log(3000))); t[~on] = weak; s = q * t * np.exp(rng.normal(0, true, 6) + np.where(on, 0, rng.normal(0, side))) + rng.normal(size=6)
        if not (s[~on] >= 8).any() or (s >= 8).sum() < 3 or s.max() > 5000: continue
        out = [None if s[i] < 8 else dict(chan=round(at + r * (path[i][0] - path[0][0]) + rng.normal(0, .4)), steps=round(r * path[i][1] + rng.normal(0, .5)), snr=s[i]) for i in range(6)]
        # In a crowd it is lost in a scan where a louder signal covers its place.
        for i, g in enumerate(out):
            if g is None: continue
            h = D["heard"][i]; a, b = np.searchsorted(h["chan"], [g["chan"] - 600, g["chan"] + 600]); z = slice(a, b); hit = (h["low"][z] - 2 <= g["chan"]) & (h["high"][z] + 2 >= g["chan"]) & (h["snr"][z] > g["snr"])
            if hit.any(): out[i] = None
        return out
    return None
def with_copy(heard, copy, wide):
    out = []
    for h, g in zip(heard, copy):
        if g is None: out.append(h); continue
        i = np.searchsorted(h["chan"], g["chan"]); w = g["chan"] * 1.0; new = dict(chan=w, steps=g["steps"], low=w, high=w, wide=wide, snr=g["snr"]); out.append({q: np.insert(h[q], i, new[q]) for q in R.KEYS})
    return out
if __name__ == "__main__":
    D = R.load(sys.argv[1]); scatter, true, side = map(float, sys.argv[2:5]); first, step = int(sys.argv[5]), int(sys.argv[6]); on = D["on"]; t = 15 * D["tsamp"]; D["F"] = F = lambda c: D["f0"] + D["foff"] * c
    D["edges"] = (min(h["chan"][0] for h in D["heard"]), max(h["chan"][-1] for h in D["heard"])); rng = np.random.default_rng(1000 + first); rows = []; mhz = O.width(D)
    others = lambda k: all(v == "S" for q, v in k["checks"].items() if q != "lookalikes"); T = [k for k in D["tones"] if k["kind"] != 9 and k["level"] >= 20 and others(k)][first::step]
    for k in T:
        p = R.path_of(k["on"], on, D["starts"], t); lim = np.maximum([o[0] for o in k["off"]], 0) + 2.33; c, a = R.matches(k["on"], D["heard"], on, p, F); could = lambda a: np.any([R.could_be(k["on"]["snr"], lim, on, a, scatter, q) for q in (1, 2, 3)], axis=0) if len(a) else np.zeros(0, bool)
        ok = could(a); r = dict(free=not ok.any() and not O.open_still(k, D, p, mhz), level=k["level"], kind=k["kind"], fits=len({int(x) // 1000 for x in c}), left=len({int(x) // 1000 for x in c[ok]}), said=k["checks"]["lookalikes"][:12], snr=float(k["on"]["snr"].mean()))
        for name, much in (("alike", 1.0), ("more", 1.5)):
            g = plant(k, D, p, rng, true * much, side * much)
            if g is None: continue
            left = [x for x in g if x is not None]; r[name] = "lost"
            if len(left) >= 3 and any(g[i] is not None for i in range(6) if not on[i]):
                # Only the neighbourhood of the copy can change, so only that is asked again.
                x0 = min(x["chan"] for x in left) - 3000; x1 = max(x["chan"] for x in left) + 3000; near = [R.pick(h, slice(*np.searchsorted(h["chan"], [x0, x1]))) for h in D["heard"]]; c2, a2 = R.matches(k["on"], with_copy(near, g, k["on"]["wide"][0]), on, p, F)
                r[name] = "no match" if not len(c2) else ("noticed" if could(a2).any() else "other strength")
        rows.append(r)
    json.dump(rows, sys.stdout)
