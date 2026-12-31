"""hidden_sum OUT.json...: the counts of hidden.py, with 95% limits. Slow: up to 0.16 Hz/s."""
import sys, json
import numpy as np
from scipy.stats import beta
def of(k, n): return f"{k} of {n} ({100 * (beta.ppf(.025, k, n - k + 1) if k else 0):.0f} to {100 * (beta.ppf(.975, k + 1, n - k) if k < n else 1):.0f}%)" if n else "none asked"
A = [x for f in sys.argv[1:] for x in json.load(open(f))]
for level in (70, 45, 30):
    for name, lo, hi in (("slow", 0, .16), ("fast", .16, 99)): X = [x for x in A if x["level"] == level and lo <= x["rate"] < hi]; print(f"S/N {level} {name}: Survived {of(sum(x['now'] == 'S' for x in X), len(X))}; today {sum(x['today'] == 'S' for x in X)}; explained {sum(x['now'][0] == 'E' for x in X)}")
print("S/N 70 by drift, Hz/s:", "; ".join(f"{a} to {b}: {sum(x['now'] == 'S' for x in A if x['level'] == 70 and a <= x['rate'] < b)} of {sum(x['level'] == 70 and a <= x['rate'] < b for x in A)}" for a, b in ((0, .16), (.16, .6), (.6, 1.2), (1.2, 2.4), (2.4, 9))))
for q, name in (("alike", "as real lines"), ("more", "half as much scatter again")):
    t = [x["copies"][q] for x in A if x["copies"].get(q)]; k, n = np.array([sum(c) for c in t]), np.array([len(c) for c in t])
    # The copies of one tone are no independent cases, so the limits come from drawing whole tones again.
    if len(t): d = np.random.default_rng(1).integers(len(t), size=(4000, len(t))); print(f"with one copy planted, {name}: no longer Survived {k.sum()} of {n.sum()} ({100 * k.sum() / n.sum():.1f}%, {' to '.join(f'{100 * v:.1f}' for v in np.quantile(k[d].sum(1) / n[d].sum(1), (.025, .975)))}%), on {len(t)} tones")
