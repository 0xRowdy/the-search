"""stands_out DIAG.json SCATTER SIDE FROM STEP: can one copy stand out among the matches of a whole band? For each hidden tone with S/N 70 that passes every other check, one SIMULATED copy is planted in the real
lists as band.py does, and once more one that is loud (S/N 100) in all six scans and lies exactly on the track. Does the band then follow this drift better than 400 others, as the check of today asks (1 in 100)?"""
import sys, json
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R, chance as C, outcome as O, band as B
D = R.load(sys.argv[1]); on = D["on"]; t = 15 * D["tsamp"]; D["F"] = F = lambda c: D["f0"] + D["foff"] * c; D["edges"] = (min(h["chan"][0] for h in D["heard"]), max(h["chan"][-1] for h in D["heard"]))
rng = np.random.default_rng(77 + int(sys.argv[4])); rows = []
T = [k for k in D["tones"] if k["kind"] != 9 and k["level"] == 70 and all(v == "S" for q, v in k["checks"].items() if q != "lookalikes")][int(sys.argv[4])::int(sys.argv[5])]; M = C.moving(D["heard"])
def best(k, movers): o = C.odds(C.Trail(k["on"], movers, on, R.path_of(k["on"], on, D["starts"], t), F), 392); return [float(o[0]), int(o[1]), int(o[2]), bool(o[1] and o[2] + 1 <= .01 * (C.OTHERS + 1))]
for k in T:
    p = R.path_of(k["on"], on, D["starts"], t); r = dict(kind=k["kind"], none=best(k, M)); g = B.plant(k, D, p, rng, float(sys.argv[2]), float(sys.argv[3]))
    if g is not None and sum(x is not None for x in g) >= 3 and any(g[i] is not None for i in range(6) if not on[i]): r["copy"] = best(k, B.with_copy(M, g, k["on"]["wide"][0])); r["scans"] = sum(x is not None for x in g)
    at = rng.uniform(D["edges"][0] + 3000, D["edges"][1] - 3000); g = [dict(chan=round(at + a[0] - p[0][0]), steps=round(a[1]), snr=100.) for a in p]; r["loud"] = best(k, B.with_copy(M, g, k["on"]["wide"][0])); rows.append(r)
json.dump(rows, sys.stdout)
