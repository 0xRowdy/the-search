"""How much a trained model gains by its size, if its numbers are written as text and compressed as contest.py does:  python3 study/sizes.py TRAIN SCENES...

The folders are those of keep.py. Like `learned` in rules.py, the models sort what search.py finds. Prints points against the plain search. Needs scikit-learn."""
import glob, lzma, sys
import numpy as np
import rules
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def kept(folder): return [k for k in map(rules.Kept, sorted(glob.glob(f"{folder}/*.npz"))) if k.kinds[0] not in rules.scene.ODD]
def score(k, worth): return np.mean(list(rules.points(k, worth).values()))


def trees(models):
    """Every node of every tree: the value of a leaf, or the feature, the threshold and the two ways on."""
    nodes = [n for m in models for (one,) in m._predictors for n in one.nodes]
    return "\n".join(f"{n['value']:.3g}" if n["is_leaf"] else f"{n['feature_idx']} {n['num_threshold']:.4g} {n['left']} {n['right']}" for n in nodes)


def show(name, text, worth):
    gains = [100 * np.array([score(k, worth(x)) - score(k, rules.plain(k)) for k, x in scenes]) for scenes in tests]
    print(f"| {name} | {len(lzma.compress(text.encode())):,} | " + " | ".join(f"{g.mean():+.1f} ({g.std(ddof=1) / len(g) ** 0.5:.1f})" for g in gains) + " |", flush=True)


train = kept(sys.argv[1])
x, y = np.concatenate([rules.features(k) for k in train]), np.concatenate([k.label >= 0 for k in train])
tests = [[(k, rules.features(k)) for k in kept(folder)] for folder in sys.argv[2:]]
scale = StandardScaler().fit(x)
line = LogisticRegression(max_iter=2000).fit(scale.transform(x).clip(-5, 5), y)
show(f"one weight for each of {x.shape[1]} features", " ".join(f"{v:.3g}" for v in np.r_[line.coef_[0], scale.mean_, scale.scale_]), lambda x: line.decision_function(scale.transform(x).clip(-5, 5)))
for models, many, leaves in ((1, 10, 8), (1, 30, 8), (1, 100, 8), (1, 300, 15), (3, 300, 15)):
    fitted = [HistGradientBoostingClassifier(max_iter=many, learning_rate=0.05 if many >= 100 else 0.15, max_leaf_nodes=leaves, min_samples_leaf=30, l2_regularization=1, random_state=i).fit(x, y)
              for i in range(models)]
    show(f"{f'{models} times ' if models > 1 else ''}{many} trees of {leaves} leaves", trees(fitted), lambda x: np.mean([m.decision_function(x) for m in fitted], 0))
