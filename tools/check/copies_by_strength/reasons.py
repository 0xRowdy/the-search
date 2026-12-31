"""reasons DIAG.json FROM STEP: after the plan has given its answer, why. For hidden tones with S/N 45 and 70 that pass every other check: how many places in the band still match with less scatter allowed,
and what the matches that remain are: in how many of the scans, and how loud."""
import sys, math, json
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R
D = R.load(sys.argv[1]); on = np.array(D["on"]); t = 15 * D["tsamp"]; F = lambda c: D["f0"] + D["foff"] * c; rows = []
T = [k for k in D["tones"] if k["kind"] != 9 and k["level"] in (45, 70) and all(v == "S" for q, v in k["checks"].items() if q != "lookalikes")][int(sys.argv[2])::int(sys.argv[3])]
for k in T:
    lim = np.maximum([o[0] for o in k["off"]], 0) + 2.33; c, a = R.matches(k["on"], D["heard"], D["on"], R.path_of(k["on"], D["on"], D["starts"], t), F); block = c.astype(int) // 1000; n = (~np.isnan(a)).sum(1); r = dict(level=k["level"], kind=k["kind"], all=len(set(block)), by={}, alike={}, six={})
    for s in (0.0, .1, .2, .3, .4, .5, .85):
        one = R.could_be(k["on"]["snr"], lim, D["on"], a, s, 1); ok = one | R.could_be(k["on"]["snr"], lim, D["on"], a, s, 2) | R.could_be(k["on"]["snr"], lim, D["on"], a, s, 3)
        r["by"][s] = len(set(block[ok])); r["alike"][s] = len(set(block[one])); r["six"][s] = [len(set(block[ok & (n >= m)])) for m in (3, 4, 5, 6)]
    rows.append(r)
json.dump(rows, sys.stdout)
