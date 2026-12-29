"""Compares rules for what search.py finds loud, on the files of keep.py:  python3 study/rules.py OUT.csv MADE [REAL] [--learn TRAIN]

- plain: `search.hidden`, as an entry uses it.
- deaf: all that is loud, whatever the scans beside the target say.
- steady: also asks that the weakest scan of the target is at least half as loud as the loudest.
- calm: the same finds as plain, but in the order of their S/N without the loudest scan.
- fitted: also leaves out all that is stronger or drifts faster or slower than any hidden signal in scene.py.
- learned: a classifier trained on made-up scenes (--learn; needs scikit-learn). Its features are those of the review of pull request 155.

OUT.csv has the score of each kind of signal in each scene for each rule. `over_10`, `over_20` and `loud` say how many transmitters that are no hidden signals the plain
search finds there with S/N above 10, 20 and 40."""
import argparse, csv, glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scene, score, search

HZ_S = search.DF / search.DT


class Kept:
    def __init__(self, path):
        self.name = os.path.basename(path)[:-4]
        data = np.load(path)
        self.found, self.each, self.start, self.label, self.kinds = (data[k] for k in ("found", "each", "start", "label", "kinds"))
        self.scan = self.each.sum(2) / 4
        self.on, self.off = self.scan[:, ::2], self.scan[:, 1::2]
        self.loud = (self.label < 0) & (self.found[:, 0] > 40)


def points(k, worth):
    """Of each kind of signal, as in score.py. Rows with a `worth` of -inf are not listed."""
    got, false = {}, 0
    for i in np.lexsort((k.label >= 0, -worth)):
        if worth[i] == -np.inf or false == score.ALLOWED: break
        if k.label[i] < 0: false += 1
        else: got.setdefault(k.label[i], (score.ALLOWED - false) / score.ALLOWED)
    return {kind: sum(got.get(j, 0) for j in np.flatnonzero(k.kinds == kind)) / (k.kinds == kind).sum() for kind in dict.fromkeys(k.kinds)}


def plain(k): return np.where(search.hidden(k.found, k.each, k.start), k.found[:, 0], -np.inf)
def deaf(k): return k.found[:, 0]
def steady(k): return np.where(k.on.min(1) > 0.5 * k.on.max(1), plain(k), -np.inf)
def calm(k): return np.where(np.isfinite(plain(k)), k.on.sum(1) - k.on.max(1), -np.inf)


def fitted(k):
    speed = abs(k.found[:, 2]) * HZ_S
    return np.where((k.found[:, 0] < 1.15 * scene.STRONGEST) & (speed > 0.85 * scene.SLOWEST) & (speed < 1.02 * scene.FASTEST), plain(k), -np.inf)


def features(k):
    snr, c, d, w = k.found.T
    on, off = np.sort(k.on, 1), np.sort(k.off, 1)
    along, beside = (np.sort(k.each[:, i::2].reshape(len(snr), -1), 1) for i in (0, 1))
    order = np.argsort(c)
    crowd = np.searchsorted(c[order], c + 3000) - np.searchsorted(c[order], c - 3000)
    gap, louder = np.full(len(snr), 1e6), np.zeros(len(snr))                    # how near a louder track comes, and how much louder it is
    t = np.concatenate([k.start[i] + np.array([0, 8, 15]) for i in (0, 2, 4)])
    for i in range(len(snr)):                                                   # found is sorted by loudness
        n = np.searchsorted(-snr, -1.3 * snr[i])
        if n:
            near = abs(c[:n, None] - c[i] + (d[:n, None] - d[i]) * t).min(1)
            gap[i], louder[i] = near.min(), snr[near.argmin()] / snr[i]
    return np.c_[snr, on.sum(1), off.sum(1), on, off, on[:, 0] / np.maximum(on[:, 2], 1), off[:, 2] / np.maximum(on[:, 0], 0.5), abs(d), w, w / (1 + abs(d)),
                 along[:, [0, 6, 12, 24, 36, 42, 45, 47]], beside[:, [0, 12, 24, 36, 45, 47]], crowd, gap, louder, (along > 1.5).sum(1), along.std(1) / np.maximum(on.sum(1), 1)]


def learn(folder):
    from sklearn.ensemble import HistGradientBoostingClassifier
    kept = [Kept(p) for p in sorted(glob.glob(f"{folder}/*.npz"))]
    x, y = np.concatenate([features(k) for k in kept]), np.concatenate([k.label >= 0 for k in kept])
    models = [HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=30, l2_regularization=1, random_state=s).fit(x, y) for s in range(3)]
    return lambda k: np.mean([m.decision_function(features(k)) for m in models], 0)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("folders", nargs="+"); a.add_argument("--learn"); a = a.parse_args()
    rules = dict(plain=plain, deaf=deaf, steady=steady, calm=calm, fitted=fitted)
    if a.learn: rules["learned"] = learn(a.learn)
    got, varies = {}, {}
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("scenes,scene,over_10,over_20,loud,rule,kind,score".split(","))
        for folder in a.folders:
            for path in sorted(glob.glob(f"{folder}/*.npz")):
                k = Kept(path)
                varies.setdefault(os.path.basename(folder.rstrip("/")) + (" " + k.name.split("-")[0] if "real" in folder else ""), []).append(k.scan[k.loud].std(1) / k.scan[k.loud].mean(1))
                what = os.path.basename(folder.rstrip("/")) + (" odd" if k.kinds[0] in scene.ODD else "")
                others = k.found[k.label < 0, 0]
                for name, rule in rules.items():
                    for kind, p in (by := points(k, rule(k))).items(): w.writerow([what, k.name, *((others > s).sum() for s in (10, 20, 40)), name, kind, f"{p:.4f}"])
                    got.setdefault((what, name), []).append(list(by.values()))
    for (what, name), p in got.items():
        p, base = np.array(p), np.array(got[what, "plain"])
        less = (p - base).mean(1)
        print(f"{what:10s} {name:8s} {len(p):3d} scenes: {p.mean():.3f} {p.mean(0).round(3)}  minus plain {100 * less.mean():+.1f} +- {100 * less.std(ddof=1) / len(p) ** 0.5:.1f} points")
    for what, v in varies.items():
        n, v = [len(x) for x in v], np.concatenate(v)
        if len(v): print(f"{what}: {len(v)} transmitters with S/N above 40 that are not hidden signals, {max(n)} of them in one channel. Their strength varies over the six scans by "
                         f"{np.quantile(v, 0.25):.2f} to {np.quantile(v, 0.75):.2f} of its mean (middle half)")
