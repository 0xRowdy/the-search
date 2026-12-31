"""blc1 [LISTS.json]: does blc1 still have its lookalikes? By strength alone, with the S/N of note 06 (712 and 856 MHz) and those that the search itself measures (712 MHz). With the lists of the cuts of `the-search verify radio-blc1`, by the whole rule."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
from scipy.stats import chi2
on = [n in "1" for n in "101001010"]; nan = np.nan
for name, tone, off, line in (("note 06, 712 MHz", [12, 25, 19, 17], [4, 4, 4, 3, 4], [125, 20, 159, 11, nan, 262, 20, 92, 11]), ("note 06, 856 MHz", [12, 25, 19, 17], [4, 4, 4, 3, 4], [19, nan, 59, nan, nan, 24, 8, 26, nan]), ("the search, 712 MHz", [11.6, 26.8, 16.8, 14.8], [1.8, 3.6, 3.5, 2.2, 2.4], [126.5, 18, 55.2, 10.3, nan, 219.5, 19.3, 77.3, nan])):
    for p in F.POWERS: q, k = F.strengths(np.array(tone, float), np.array(off) + 2.33, on, np.array([line], float), p); print(f"{name}, power {p}: sum of squares {q[0]:.1f} for {k[0] - 1} degrees, chance {chi2.sf(q[0], k[0] - 1):.2g}")
if len(sys.argv) > 1:
    B = F.Band(sys.argv[1]); B.on = [n == max(B.D["rows"]) for n in B.D["rows"]]; k = min(B.D["listed"], key=lambda k: abs(k["mhz"] - 982.0024)); own = k["on"]; M = F.matches(own, B.D["heard"], B.on, B.path(own), B.freq, B.turns); f = F.fits(own["snr"], B.limits(k), B.on, M, B.speed(own), B.bend(own))
    print(f"blc1 in the cuts: {len(f)} matches; the best is as bad as this or worse for {max(f, default=0):.2g} of real copies; those that count, S/N in each scan:", M[0][f >= F.LIMIT])
