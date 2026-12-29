"""The most that any search can score:  python3 study/limit.py

It takes a filter for every shape, tried at every place, in noise without any transmitter. Such a filter measures the S/N of a signal with an error of 1. Noise passes
some of its many tries too, and from these come the false alarms. Interference and shapes that are not known exactly can only make it worse."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scene import BEND, CHANS, DF, DT, EACH, FASTEST, KINDS, STRONGEST, T, WEAKEST
from score import ALLOWED

LONG = 5 * 342 + T                                          # s from the first to the last spectrum, on average
drifts = 2 * FASTEST * LONG / DF                            # that end in different channels
bends = max(1, BEND * LONG ** 2 / 8 / DF)
widths = math.log(300 / 10) / math.log(2)                   # each twice the one before
periods = LONG * (1 / 40 - 1 / 300)                         # that differ by one pulse in the whole time
TRIES = dict(thin=CHANS * drifts * bends, wide=CHANS * drifts * widths / 10, pulsed=CHANS * drifts * bends * periods * 10 * 3)     # 10 phases, 3 lengths; a wide signal
                                                                                                                                   # is as wide as 10 channels or more
rng, scenes = np.random.default_rng(1), 4000


def above(x): return math.erfc(x / 2 ** 0.5) / 2            # share of noise above x


def loudest(tries, n=30):
    """The n loudest of so many tries in noise, for each scene."""
    x = np.linspace(4, 12, 8001)
    return np.interp(-np.log(rng.exponential(size=(scenes, n)).cumsum(1) / tries), -np.log([above(v) for v in x]), x)


snr = WEAKEST * (STRONGEST / WEAKEST) ** ((np.arange(EACH) + rng.uniform(size=(scenes, len(KINDS), EACH))) / EACH) + rng.standard_normal((scenes, len(KINDS), EACH))
worth = np.array([math.log(TRIES[k]) for k in KINDS])       # the best order: by how likely the loudness is with a signal and without, so many tries count against a shape
false = np.concatenate([loudest(TRIES[k]) ** 2 / 2 - w for k, w in zip(KINDS, worth)], 1)
true = np.maximum(snr, 0) ** 2 / 2 - worth[:, None]
rank = (false[:, None, None, :] > true[..., None]).sum(-1)
points = np.maximum(0, ALLOWED - rank) / ALLOWED
print("tries:", {k: f"{v:.1e}" for k, v in TRIES.items()})
print(f"at most {points.mean():.3f}", {k: round(float(p), 3) for k, p in zip(KINDS, points.mean((0, 2)))})
