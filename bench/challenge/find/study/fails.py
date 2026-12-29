"""How often an entry gets a score if the best so far fails in some scenes, each of which is a lead of 0:  python3 study/fails.py

The leads are made up: normal, with a spread of 6.9 points from scene to scene (NUMBERS.md, "How much is luck?"). It takes a second."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from contest import ERRORS, FORGIVEN, LEAD

RUNS, SCENES, SPREAD = 40_000, 200, 6.9
rng = np.random.default_rng(1)
print(f"share of runs with a score | {'no failure':>12} | {f'{FORGIVEN} by chance':>12} | the {FORGIVEN} in which the entry leads most")
for gain in (0, 1, 2, 3, 4):
    leads = rng.normal(gain, SPREAD, (RUNS, SCENES))            # in any order, so the first ones are as good as any drawn by chance
    chance, worst = leads.copy(), np.sort(leads)
    chance[:, :FORGIVEN] = worst[:, -FORGIVEN:] = 0
    said = [(x.mean(1) >= np.maximum(100 * LEAD, ERRORS * x.std(1, ddof=1) / SCENES ** 0.5)).mean() for x in (leads, chance, worst)]
    print(f"a true lead of {gain} points    |", " | ".join(f"{100 * s:11.2f}%" for s in said))
