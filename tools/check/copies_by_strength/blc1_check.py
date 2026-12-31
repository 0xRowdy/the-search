"""blc1_check BLC1.json: what the check says of blc1 in the three cuts of `the-search verify radio-blc1`, today and with the draft, for each scatter. And which of its lookalikes agree in strength."""
import sys, re, json
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R, chance as C, outcome as O
D = R.load(sys.argv[1]); D["on"] = [n == max(D["rows"]) for n in D["rows"]]; M = C.moving(D["heard"]); mhz = O.width(D) if "Of the band" in json.dumps(D["report"]) else 0
k = min(D["listed"], key=lambda k: abs(k["mhz"] - 982.0024)); print("blc1 at", round(k["mhz"], 6), "S/N in the scans of the star", k["on"]["snr"], "elsewhere at most", [round(o[0], 1) for o in k["off"]])
print("  today:", O.outcome(k, D, M, None, 392, mhz)); over = O.steps_over(D["rows"]); path = R.path_of(k["on"], D["on"], D["starts"], over * D["tsamp"]); c, a = R.matches(k["on"], D["heard"], D["on"], path, lambda c: D["f0"] + D["foff"] * c, [over / (n - 1) for n in D["rows"]])
print("  its matches, MHz and S/N in each scan:"); seen = {round(D["f0"] + D["foff"] * x, 4): y for x, y in zip(c, a)}; [print("   ", q, y) for q, y in seen.items()]
for s in (.05, .1, .2, .3, .4, .5, .6, .7, .8, 1.0, 1.2): print(f"  s = {s}:", O.outcome(k, D, M, O.by_strength(D, s), 392, mhz), "powers that fit:", [q for q in (1, 2, 3) if R.could_be(k["on"]["snr"], np.maximum([o[0] for o in k["off"]], 0) + 2.33, D["on"], a, s, q).any()])
