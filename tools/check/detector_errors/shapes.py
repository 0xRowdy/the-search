"""A slope and a jump inside a detector: how large they are between spectra, and what noise alone does. For errors.py, selftest.py and check.py (note 27)."""
import itertools, math
import numpy as np

rng = np.random.default_rng(254)
DRAWS = 4000


def on_grid(a, edges):
    lo, hi = a[:, 0] - a[:, 1] / 2, a[:, 0] + a[:, 1] / 2
    inside = np.clip(np.minimum(hi, edges[1:, None]) - np.maximum(lo, edges[:-1, None]), 0, None)
    w = inside / a[:, 1] / a[:, 3]**2
    w = w / np.where(w.sum(1) > 0, w.sum(1), 1)[:, None]
    return w @ a[:, 2], (w * a[:, 3]**2) @ w.T, inside.sum(1) > .5 * np.diff(edges)


def common(parts):
    """The spectra of one detector on one grid: centres, and (depths, covariance) for each. A cell is at least 1% wide and at least as wide as any bin that it touches."""
    low, high = max(p[0, 0] - p[0, 1] / 2 for p in parts), min(p[-1, 0] + p[-1, 1] / 2 for p in parts)
    edges = [low]
    while True:
        at = edges[-1]
        wide = .01 * at
        for _ in range(5): wide = max([wide] + [p[(p[:, 0] + p[:, 1] / 2 > at) & (p[:, 0] - p[:, 1] / 2 < at + wide), 1].max(initial=0) for p in parts])
        if at + wide > high * (1 + 1e-9): break
        edges.append(at + wide)
    edges = np.array(edges)
    got = [on_grid(p, edges) for p in parts]
    keep = np.all([g[2] for g in got], 0)
    return ((edges[1:] + edges[:-1]) / 2)[keep], [(g[0][keep], g[1][np.ix_(keep, keep)]) for g in got]


def root(C):
    """Square root of a covariance, also of one that is not quite of full rank because one wide bin fills two cells."""
    w, v = np.linalg.eigh(C)
    return v * np.sqrt(np.clip(w, 0, None))


class Shapes:
    """A slope and a jump at every place, each beside a free offset, for noise with this covariance."""
    def __init__(s, x, C):
        n = len(x)
        s.x, s.C = x, C
        s.t = (x - (x[0] + x[-1]) / 2) / (x[-1] - x[0])
        s.places = np.arange(3, n - 2)
        s.H = np.array([s.t] + [(np.arange(n) >= k).astype(float) for k in s.places])
        Ci, one = np.linalg.inv(C), np.ones(n)
        G = s.H - np.outer(s.H @ Ci @ one, one) / (one @ Ci @ one)
        info = np.einsum("ij,jk,ik->i", G, Ci, s.H)
        s.A, s.err = (G @ Ci) / info[:, None], info**-.5
        L = np.eye(n)[1:] - np.eye(n)[:-1]
        s.L, s.dv = L, np.einsum("ij,jk,ik->i", L, C, L)
        s.root = root(C)

    def look(s, D):
        """D: draws x points. Slope z, size and place of the best jump, its z, and the scatter from point to point against the error bars."""
        e = D @ s.A.T
        z = e / s.err
        b = 1 + np.argmax(np.abs(z[:, 1:]), 1)
        i = np.arange(len(D))
        return e[:, 0], z[:, 0], e[i, b], z[i, b], s.places[b - 1], np.sqrt(((D @ s.L.T)**2 / s.dv).mean(1))


def row(name, x, D, C):
    s = Shapes(x, C)
    slope, zs, jump, zj, place, scale = (v[0] for v in s.look(D[None]))
    sim = s.look(rng.normal(size=(DRAWS, len(x))) @ s.root.T)
    p = lambda a, b: (1 + (np.abs(b) >= abs(a)).sum()) / (1 + DRAWS)
    r = dict(name=name, n=len(x), lo=x[0], hi=x[-1], scale=scale, slope=slope, slope_err=s.err[0], zs=zs, jump=jump, at=(x[place] + x[place - 1]) / 2, zj=zj,
             noise_jump=np.median(np.abs(sim[2])), noise_jump95=np.quantile(np.abs(sim[2]), .95), noise_slope95=1.96 * s.err[0],
             ps=p(zs, sim[1]), pj=p(zj, sim[3]), ps2=p(zs / scale, sim[1] / sim[5]), pj2=p(zj / scale, sim[3] / sim[5]))
    print(f"{name:58} {len(x):3} {x[0]:5.2f}-{x[-1]:5.2f} {scale:5.2f} | {slope:+6.0f} ± {s.err[0]:3.0f} p {r['ps']:.3f} {r['ps2']:.3f} | {jump:+6.0f} at {r['at']:.2f}, noise {r['noise_jump']:3.0f} ({r['noise_jump95']:3.0f}) p {r['pj']:.3f} {r['pj2']:.3f}")
    return r


HEAD = f"{'':58} {'n':>3} {'um':>11} {'scat':>5} | slope ppm, p published / own scatter | best jump ppm, noise alone median (95%), p published / own scatter"


def pairs(title, groups):
    """groups: (name, [(label, points of one detector)])"""
    print(f"\n## {title}\n{HEAD}")
    out = []
    for name, parts in groups:
        x, got = common([p for _, p in parts])
        if len(x) < 8: print(f"{name}: only {len(x)} cells"); continue
        for (i, a), (j, b) in itertools.combinations(enumerate(got), 2):
            out.append(row(f"{name}: {parts[i][0]} - {parts[j][0]}", x, a[0] - b[0], a[1] + b[1]))
    return out


def flat(title, groups):
    print(f"\n## {title}\n{HEAD}")
    return [row(n, p[:, 0], p[:, 2], np.diag(p[:, 3]**2)) for n, p in groups]


def size(title, groups, against_flat=False, sizes=np.concatenate([np.arange(0, 100, 5), np.arange(100, 420, 20)])):
    """Random slopes, or random jumps, of which size give differences like these? Every pair of a group counts, and the simulated visits go through the same pairs."""
    sets, seen = [], np.zeros((2, 2))
    for name, parts in groups:
        x, got = common([p for _, p in parts]) if not against_flat else (parts[0][1][:, 0], [(p[:, 2], np.diag(p[:, 3]**2)) for _, p in parts])
        if len(x) < 8: continue
        duos = [(0,)] if len(got) == 1 else list(itertools.combinations(range(len(got)), 2))
        shapes = [Shapes(x, sum(got[i][1] for i in d)) for d in duos]
        diffs = [got[d[0]][0] - (got[d[1]][0] if len(d) > 1 else 0) for d in duos]
        looks = [s.look(D[None]) for s, D in zip(shapes, diffs)]
        k = math.sqrt(np.mean([l[5][0]**2 for l in looks]))
        sets.append((x, got, duos, shapes, k))
        for l in looks: seen += np.array([[l[1][0]**2, l[3][0]**2], [(l[1][0] / k)**2, (l[3][0] / k)**2]])
    print(f"\n## {title}: {sum(len(s[1]) for s in sets)} spectra of {len(sets)} detectors. Scatter over error bars: {', '.join(f'{s[4]:.2f}' for s in sets)}")
    for scaled in (0, 1):
        for kind in (0, 1):
            low, mid = [], []
            for tau in sizes:
                T = np.zeros(DRAWS)
                for x, got, duos, shapes, k in sets:
                    f = k if scaled else 1.0
                    made = []
                    for d, C in got:
                        v = rng.normal(size=(DRAWS, len(x))) @ root(C).T * f
                        size_ = rng.normal(size=DRAWS) * tau
                        if kind == 0: v += size_[:, None] * shapes[0].t
                        else: v += size_[:, None] * shapes[0].H[1 + rng.integers(len(shapes[0].places), size=DRAWS)]
                        made.append(v)
                    for d, s in zip(duos, shapes):
                        l = s.look(made[d[0]] - (made[d[1]] if len(d) > 1 else 0))
                        T += (l[1 if kind == 0 else 3] / f)**2
                low.append((T <= seen[scaled, kind]).mean()); mid.append((T >= seen[scaled, kind]).mean())
            low, mid = np.array(low), np.array(mid)
            best = np.interp(.5, np.maximum.accumulate(mid), sizes) if mid[0] < .5 else 0.0
            limit = np.interp(-.05, -np.minimum.accumulate(low), sizes) if low[-1] < .05 else float("inf")
            print(f"  {'jump ' if kind else 'slope'} {'error bars x own scatter' if scaled else 'error bars as published '}: T {seen[scaled, kind]:6.1f}, p for noise alone {mid[0]:.4f}, size {best:4.0f} ppm, below {limit:4.0f} ppm (95%)")
