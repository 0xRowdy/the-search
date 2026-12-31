"""elsewhere LISTS.json...: real interference as a test. A tone that is there each time the telescope points elsewhere, and never at the star, is no signal from the star. How many of those does the rule let pass?
Tones that are only at the star are not asked. No other check is asked either. How loud such a tone is at most at the star is not in the lists: 4.5 is taken, about what hidden tones have (S/N 2.2 on their track and 2.33 more), and 8, the most it can be."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit as F
R = F.R; MOVED = 4
def tones(B):
    """Tones heard in all three scans elsewhere, on one line and with the drift of that line, MOVED channels or more, and with nothing on their track at the star."""
    H, S, t = B.D["heard"], B.starts, B.t; a, b, c = H[1], H[3], H[5]; blind = np.array([False, True] * 3); out = {}
    for i in np.flatnonzero(abs(a["steps"]) >= 1):
        x = a["chan"][i]; g = x + a["steps"][i] / t * (S[3] - S[1]); room = 3 + 1.5 * (S[3] - S[1]) / t
        for j in range(*np.searchsorted(b["chan"], [g - room, g + room])):
            y = b["chan"][j]; rate = (y - x) / (S[3] - S[1]); h = y + rate * (S[5] - S[3]); loose = 2.5 + abs(rate) * B.D["tsamp"] / 2
            if abs(b["steps"][j] - rate * t) > loose: continue
            for k in range(*np.searchsorted(c["chan"], [h - 4, h + 4])):
                if abs(c["steps"][k] - rate * t) > loose or abs(c["chan"][k] - x) < MOVED: continue
                own = {q: np.array([a[q][i], b[q][j], c[q][k]]) for q in R.KEYS}; path = R.path_of(own, list(blind), B.D["starts"], t); far = np.array([6. + own["wide"][0]])
                if all(np.isnan(R.seek(H[s], {q: np.array([path[s][0]]) for q in ("chan", "low", "high")}, np.zeros(1), far)[0]) for s in (0, 2, 4)): out.setdefault(int(y), own)
    return list(out.values())
if __name__ == "__main__":
    for name in sys.argv[1:]:
        B = F.Band(name); T = tones(B); B.on = [False, True] * 3; rows = []
        for o in T: M = F.matches(o, B.D["heard"], B.on, B.path(o), B.freq, B.turns); rows.append([0 if B.slow(o) else 1, B.freq(o["chan"][0])] + [max(F.fits(o["snr"], np.full(3, l), B.on, M, B.speed(o), B.bend(o)), default=0.) for l in (4.5, 8.)] + [o["snr"].mean()])
        for q, fast in (("too slow for the rule", 0), ("fast enough", 1)): X = [r for r in rows if r[0] == fast]; print(f"{os.path.basename(name)} {q}: {len(X)} tones only elsewhere, in {len({round(r[1]) for r in X})} MHz, S/N {np.median([r[4] for r in X]) if X else 0:.0f}; no match fits, if at most 4.5 at the star: {sum(r[2] < F.LIMIT for r in X)}, if at most 8: {sum(r[3] < F.LIMIT for r in X)}")
