"""edge LISTS.json FROM STEP: is the rule on a sharp edge? How many of the fast SIMULATED tones with S/N 70 that pass every other check no match holds back, if its numbers are a fifth smaller or larger or its limit ten times, and for the lead of issue 30, slow ones too.
Only that is counted, not the older conditions of the check."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
B = F.Band(sys.argv[1]); keep = F.PLACE, F.DRIFT, F.RATIO; rows = {}; edge = {}
T = [k for k in B.D["tones"] if k["kind"] != 9 and k["level"] == 70 and all(v == "S" for q, v in k["checks"].items() if q != "lookalikes" and v)][int(sys.argv[2])::int(sys.argv[3])]
for k in T:
    own = k["on"]; M = F.matches(own, B.D["heard"], B.on, B.path(own), B.freq, B.turns); fast = B.rate(own) > .16; a = (own["snr"], B.limits(k), B.on, M)
    for s in (.3, .4, .5): edge.setdefault((fast, s), []).append(not F.lead(*a, scatter=s).any())
    if not fast: continue
    for much in (.8, 1., 1.2):
        F.PLACE, F.DRIFT, F.RATIO = (much * x for x in keep); best = max(F.fits(*a, B.speed(own), B.bend(own)), default=0.)
        for l in (1e-3, 1e-4, 1e-5) if much == 1 else (1e-4,): rows.setdefault((much, l), []).append(best < l)
print(os.path.basename(sys.argv[1]), "| fast, by the rule:", "; ".join(f"numbers times {m}, limit {l:g}: {sum(v)} of {len(v)}" for (m, l), v in rows.items()), "| the lead,", "; ".join(f"{'fast' if f else 'slow'}, scatter {s}: {sum(v)} of {len(v)}" for (f, s), v in sorted(edge.items())))
