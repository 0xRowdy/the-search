"""law LISTS.json...: how well are the place and the drift of a straight tone known? SIMULATED tones are straight, so how far the middle one of their three places is off from the line through the others is error alone.
The law: a place is rounded to a whole channel (1/sqrt(12) = 0.29), and a tone smeared over D channels in one spectrum, with S/N Q in a scan, is placed to D/Q. A drift within a scan has two ends, so sqrt(2) times as much of the second; its first part, 0.6, is measured.
1.0 means: off by just as much as said."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
rows = []
for name in sys.argv[1:]:
    B = F.Band(name); s = B.starts[::2]
    for k in B.D["tones"]:
        o = k["on"]; c = o["chan"]
        if k["kind"] == 9 or len(c) != 3: continue
        rate = (c[2] - c[0]) / (s[2] - s[0]); rows.append((B.speed(o), (c[1] - c[0] - rate * (s[1] - s[0])) / 1.5 ** .5, np.sqrt(((o["steps"] - rate * B.t) ** 2).mean()), np.exp(np.log(o["snr"]).mean())))
D, place, drift, Q = np.array(rows).T; rms = lambda x: np.sqrt((x ** 2).mean()); print(len(D), "SIMULATED tones. Channels in a spectrum, S/N in a scan: tones, place, drift, each over what was said")
for lo, hi in ((0, 1), (1, 4), (4, 8), (8, 12), (12, 20), (20, 40)):
    for q0, q1 in ((8, 12), (12, 20), (20, 200)):
        m = (D >= lo) & (D < hi) & (Q >= q0) & (Q < q1)
        if m.sum() > 9: print(f"  {lo:2d} to {hi:2d}, {q0:2d} to {q1:3d}: {m.sum():4d}  {rms(place[m] / np.sqrt(1 / 12 + (D[m] / Q[m]) ** 2)):.2f}  {rms(drift[m] / np.sqrt(.36 + 2 * (D[m] / Q[m]) ** 2)):.2f}")
