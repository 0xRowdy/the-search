"""kept SEED BEND LISTS.json...: does a rule still see that one real line is a copy of another, if nothing else is in the band? Places, drifts and the changes in strength are those of real lines of one family.
Only this is made up, so each case is SIMULATED: one of the two is only heard at the star, because what sends both is fainter elsewhere, and how loud the other is. With BEND their
track is bent further, as that of a satellite may be: by so many channels in the middle, the line through the first and the last scan of the star being straight."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F, families as S
R = F.R
def fade(a, b, on, level, rng):
    """S/N of the tone and of its copy in each scan, if what sends both is fainter elsewhere: the tone is not heard there, the copy is in one scan or more, and in three in all."""
    on = np.array(on); a = level * a / np.exp(np.log(a[on]).mean()); b = b / np.exp(np.log(b[on]).mean())
    while True:
        gone = np.where(on, 1, np.exp(-rng.uniform(np.log(level / 4), np.log(300)))); t = a * gone; s = level * np.exp(rng.uniform(np.log(.1), np.log(100))) * b * gone + rng.normal(size=len(on))
        if (t[on] >= 8).all() and (s[~on] >= 8).any() and (s >= 8).sum() >= 3 and s.max() < 5000: return t, s
        if (a[on] < 8).any(): return None, None
def seen(B, L, much, rng, cases=400):
    """For each case whether the copy is seen: by its places as today, by the lead, and by the rule with a limit of 1e-2 to 1e-6. And how well it fits."""
    D = B.D; on = np.array(B.on); w = B.starts[on]; arc = lambda x: much * (x - w[0]) * (x - w[-1]) / ((w[1] - w[0]) * (w[1] - w[-1])); two = [(a, b) for a in L for b in L if a is not b]; out = []; fit = []
    for n in range(max(cases, len(two))):
        a, b = two[n % len(two)]; level = (38., 20., 12.)[n % 3]; t, q = fade(a["snr"], b["snr"], on, level, rng)   # about what tones of S/N 70, 45 and 30 have in one scan
        if t is None: continue
        a, b = ({**x, **{k: x[k] + np.round(z * arc(B.starts)) for k in ('chan', 'low', 'high')}, 'steps': x['steps'] + np.round(z * (arc(B.starts + B.t) - arc(B.starts)))} for x, z in ((a, 1.), (b, B.freq(b['chan'][0]) / B.freq(a['chan'][0]))))
        own = {k: a[k][on] for k in R.KEYS}; own["snr"] = t[on]; limit = np.maximum(t[~on] + rng.normal(size=(~on).sum()), 0) + 2.33; heard = [R.lists("") if q[j] < 8 else {k: b[k][j:j + 1] if k != "snr" else q[j:j + 1] for k in R.KEYS} for j in range(len(on))]
        M = F.matches(own, heard, B.on, B.path(own), B.freq, B.turns); p = F.fits(own["snr"], limit, B.on, M, B.speed(own), B.bend(own))
        out.append([len(p) > 0, F.lead(own["snr"], limit, B.on, M).any() if len(p) else False] + [(p >= g).any() for g in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6)]); fit.append(max(p, default=0.))
    return out, fit
if __name__ == "__main__":
    rng = np.random.default_rng(int(sys.argv[1])); much = float(sys.argv[2]); by = {}
    for name in sys.argv[3:]:
        B = F.Band(name)
        for s, L in S.families(B.D) + (S.comb(B.D) if "ross" in name else []): by.setdefault(f"{os.path.basename(name)[:14]} {s}", []).extend(seen(B, L, much, rng)[0])
    x = np.array([np.mean(r, 0) for r in by.values()]); print("copies seen, of 100, mean over", len(x), "families, and the worst family")
    for i, q in enumerate(("places as today", "the lead: 1.5 channels, scatter 0.4", "fit, limit 1e-2", "fit, limit 1e-3", "fit, limit 1e-4", "fit, limit 1e-5", "fit, limit 1e-6")): print(f"  {q:38s}{100 * x[:, i].mean():6.1f}{100 * x[:, i].min():6.0f}  {list(by)[x[:, i].argmin()]}; under 90: {(x[:, i] < .9).sum()}")
