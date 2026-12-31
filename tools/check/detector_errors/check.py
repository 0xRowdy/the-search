"""Note 27: are the spectra read as they were published? Against the table of docs/research/02, 4.4. And are slope and jump those of plain least squares?

    python3 -I tools/check/detector_errors/check.py DATA HU.zip     needs numpy
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import Shapes
from spectra import *

S = load(sys.argv[1]); V = visits(sys.argv[2])
known = {("WASP-39 b", "PRISM Carter"): (33.5, 1128.8, 55.3), ("WASP-39 b", "PRISM Rustamkulov"): (20.02, 1207.3, 60.9), ("WASP-39 b", "G395H Alderson"): (4.95, 1125.0, 55.2),
         ("K2-18 b", "G395H Madhusudhan"): (1.07, 60.8, 32.4), ("K2-18 b", "G395H Hu 3 transits"): (1.40, 31.4, 15.9), ("K2-18 b", "G235H Hu 2 transits"): (1.62, None, None),
         ("K2-18 b", "MIRI JExoRES"): (1.06, None, None), ("K2-18 b", "MIRI JexoPipe"): (1.16, None, None), ("TOI-270 d", "G395H Holmberg"): (3.90, 34.0, 24.2),
         ("TOI-270 d", "G395H Felix"): (1.10, 77.4, 22.0), ("L 98-59 c", "visit 1 Eureka"): (0.96, -18.7, 19.2), ("L 98-59 c", "visit 2 JEDI"): (1.19, 24.3, 18.5),
         ("LHS 1140 b", "G395H Damiano"): (0.92, -15.8, 30.3), ("LHS 1140 b", "NIRISS Cadieux"): (1.96, None, None), ("TRAPPIST-1 b", "PRISM Rathcke"): (1.34, 42.3, 86.5),
         ("TRAPPIST-1 c", "PRISM Rathcke"): (1.38, -137.5, 84.1), ("TRAPPIST-1 e", "visit 1"): (0.99, -106.1, 111.5), ("TRAPPIST-1 e", "visit 3"): (2.37, -149.7, 102.1)}
def mean(a): w = a[:, 3]**-2; return (w * a[:, 2]).sum() / w.sum(), w.sum()**-.5
bad = 0
for k, (chi, c, e) in known.items():
    a = S[k][3]; m, _ = mean(a); got = (((a[:, 2] - m) / a[:, 3])**2).sum() / (len(a) - 1)
    ok = abs(got - chi) < .0055
    if c is not None:
        i, b = mean(a[(a[:, 0] >= 4.18) & (a[:, 0] < 4.39)]), mean(a[(a[:, 0] >= 3.75) & (a[:, 0] < 3.94)])
        ok &= abs(i[0] - b[0] - c) < .06 and abs(math.hypot(i[1], b[1]) - e) < .06
    bad += not ok
    if not ok: print("differs", k, got, chi)
print(len(known), "spectra read,", bad, "differ from docs/research/02, 4.4")
# The averages of Hu et al. from their single visits (Eureka!): the note says the errors of the three agree to 0.5 ppm in the median.
for g, n, name in (("G395H", 3, "G395H Hu 3 transits"), ("G235H", 2, "G235H Hu 2 transits")):
    a = S["K2-18 b", name][3]; v = [V["Eureka", g, i + 1] for i in range(n)]
    e = sum(x[:, 3]**-2 for x in v)**-.5
    print(name, len(a), [len(x) for x in v], "median difference of the errors", round(float(np.median(np.abs(a[:, 3] - e))), 2), "ppm")
# Slope and jump against plain least squares.
rng = np.random.default_rng(1); worst = 0
for n in (10, 24, 60):
    x = np.sort(rng.uniform(2.9, 3.7, n)); A = rng.normal(size=(n, n)); C = 900 * (np.eye(n) + .1 * A @ A.T / n); D = rng.normal(size=n) * 30
    s = Shapes(x, C); L = np.linalg.inv(np.linalg.cholesky(C)); best = []
    for h in s.H:
        M = np.column_stack([np.ones(n), h]); p, *_ = np.linalg.lstsq(L @ M, L @ D, rcond=None); err = np.linalg.inv(M.T @ np.linalg.inv(C) @ M)[1, 1]**.5; best.append((p[1], p[1] / err))
    e, z, j, zj, at, _ = (v[0] for v in s.look(D[None])); k = max(range(1, len(best)), key=lambda i: abs(best[i][1]))
    worst = max(worst, abs(e - best[0][0]), abs(z - best[0][1]), abs(j - best[k][0]), abs(zj - best[k][1])); assert at == k + 2
print("slope and best jump differ from plain least squares by at most", worst)
