"""Note 27, SIMULATED: does `size` in shapes.py give back the errors that were put in, and is p even for noise alone?

    python3 -I tools/check/detector_errors/selftest.py DATA SEED     needs numpy; the note used seed 7
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contextlib
import shapes
from shapes import size
from spectra import *

S = load(sys.argv[1])
shapes.DRAWS = 1000
rng = shapes.rng = np.random.default_rng(int(sys.argv[2]))
like = [S["K2-18 b", "G395H Hu 3 transits"], S["L 98-59 c", "visit 1 Eureka"], S["L 98-59 c", "visit 2 Eureka"]]
parts = [m for l in like for m in segments(l[3], l[2])]
for kind, tau in ((0, 0), (0, 50), (1, 50), (0, 150), (1, 150)):
    ps, got = [], []
    for trial in range(12):
        groups = []
        for m in parts:
            two = []
            for v in (1, 2):
                x = m[:, 0]; t = (x - (x[0] + x[-1]) / 2) / (x[-1] - x[0])
                shape = t if kind == 0 else (np.arange(len(x)) >= rng.integers(3, len(x) - 2)).astype(float)
                d = m.copy(); d[:, 2] = 1000 + rng.normal() * tau * shape + rng.normal(size=len(x)) * m[:, 3]
                two.append((f"visit {v}", d))
            groups.append(("SIMULATED", two))
        with contextlib.redirect_stdout(io.StringIO()) as out: size("", groups, sizes=np.array([0, 25, 50, 75, 100, 150, 200, 250, 300, 400]))
        got.append([[float(v) for v in re.findall(r"alone ([\d.]+), size +(\d+) ppm, below +([\dinf]+)", l)[0]] for l in out.getvalue().splitlines() if "p for noise" in l][kind])
    got = np.array(got)
    print(f"SIMULATED {'jump' if kind else 'slope'} of {tau} ppm (1 sigma) in 12 spectra: p {np.round(np.sort(got[:, 0]), 2)}, size median {np.median(got[:, 1]):.0f} ({got[:, 1].min():.0f}-{got[:, 1].max():.0f}), limit above the truth in {(got[:, 2] >= tau).sum()} of 12")
