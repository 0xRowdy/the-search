"""edge LISTS.json FROM STEP: is the rule on a sharp edge? How many of the fast SIMULATED tones with S/N 70 that pass every other check pass this one too, if one of its scatters or all three are a fifth smaller or larger, or its limit ten times.
Every tone counts: with 0 1 all are asked at once, and with 0 4 to 3 4 in four parts to be added up. The first version of this script counted every third tone, and changed two of the three scatters only (note 26).
Then for the lead of issue 30, for fast and slow tones, how many no match holds back. That leaves out the older conditions of the check."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
B = F.Band(sys.argv[1]); keep = F.PLACE, F.DRIFT, F.RATIO; rows = {}; edge = {}
WAYS = [("as it is", (1, 1, 1), 1e-4)] + [(f"{what} times {m}", tuple(m if q in on else 1 for q in range(3)), 1e-4) for what, on in (("all three", (0, 1, 2)), ("place", (0,)), ("drift", (1,)), ("strength", (2,))) for m in (.8, 1.2)] + [("limit 1e-3", (1, 1, 1), 1e-3), ("limit 1e-5", (1, 1, 1), 1e-5)]
T = [k for k in B.D["tones"] if k["kind"] != 9 and k["level"] == 70 and all(v == "S" for q, v in k["checks"].items() if q != "lookalikes" and v)][int(sys.argv[2])::int(sys.argv[3])]
for k in T:
    own = k["on"]; M = F.matches(own, B.D["heard"], B.on, B.path(own), B.freq, B.turns); fast = B.rate(own) > .16; a = (own["snr"], B.limits(k), B.on, M)
    for s in (.3, .4, .5): edge.setdefault((fast, s), []).append(not F.lead(*a, scatter=s).any())
    if not fast: continue
    said = k["checks"]["lookalikes"]; asked = said.startswith("N:they could be there by chance") and not B.slow(own); older = asked and not F.O.open_still(k, B.D, B.path(own), B.mhz)
    for words, much, limit in WAYS:
        F.PLACE, F.DRIFT, F.RATIO = (m * x for m, x in zip(much, keep)); rows.setdefault(words, []).append(said == "S" or bool(older) and max(F.fits(*a, B.speed(own), B.bend(own)), default=0.) < limit)
print(os.path.basename(sys.argv[1]), "| fast, by the whole rule:", "; ".join(f"{w}: {sum(v)} of {len(v)}" for w, v in rows.items()), "| the lead,", "; ".join(f"{'fast' if f else 'slow'}, scatter {s}: {sum(v)} of {len(v)}" for (f, s), v in sorted(edge.items())))
