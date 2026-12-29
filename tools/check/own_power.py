"""What docs/adr/0007 says of a path that leads through signals which are also there elsewhere: how often would the rule (`may_be_a_tone`, radio/together.blood) call a SIMULATED steady
tone explained that would be found if nothing were in its way? By numbers alone, and it shares no code with the program.

    pip install numpy
    python3 -I own_power.py

A steady tone has S/N `own` in each scan. The others take a part of its samples and add power there, so that the whole path has more. The noise of each part is drawn by itself."""
import numpy as np

RARE = 2.713                                        # standard deviations: once in 300 times to one side
rng = np.random.default_rng(11)


def found(snr):
    """What the sum asks of the S/N in the three scans: 8 in all, a quarter of the loudest in each, and 5 a scan in the two others."""
    most = snr.max(-1)
    return (snr.sum(-1) / 3 ** 0.5 >= 8) & (snr.min(-1) >= most / 4) & (snr.sum(-1) - most >= 5 * 2 ** 0.5)


def may_be_a_tone(left, share, path):
    stray, root = RARE * np.sqrt(1 - share), np.sqrt(np.maximum(share, 1e-12))
    high = np.where(share > 0, np.minimum((left + stray) / root, path), path)
    low = np.where(share > 0, (left - stray) / root, 0)
    return (high.sum(-1) / 3 ** 0.5 >= 8) & (high.min(-1) >= low.max(-1) / 4) & (high.sum(-1) - high.max(-1) >= 5 * 2 ** 0.5)


samples, times, lost = 1000, 4000, []
for _ in range(3000):
    own = np.exp(rng.uniform(np.log(3), np.log(60), 3))
    share = np.round(rng.uniform(0, 1, 3) * samples) / samples * (rng.random(3) > 0.15)       # in one scan of seven nothing is left
    part = own * samples ** 0.5 * share + np.sqrt(samples * share) * rng.normal(size=(times, 3))
    rest = own * samples ** 0.5 * (1 - share) + np.sqrt(samples * (1 - share)) * rng.normal(size=(times, 3))
    alone = (part + rest) / samples ** 0.5                                                    # its S/N if nothing were in its way
    path = alone + rng.exponential(20, 3) * (rng.random() < 0.7) * np.sqrt(1 - share)
    left = part / np.sqrt(np.maximum(samples * share, 1))
    ok = found(alone)
    if share.any() and ok.sum() >= 500: lost.append((ok.sum(), (~may_be_a_tone(left[ok], share, path[ok])).sum()))
n, bad = np.array(lost).T
print(f"{n.sum()} steady tones that would be found with nothing in their way, in {len(n)} settings: {bad.sum()} called explained; in the worst setting {100 * (bad / n).max():.2f} in 100")
gone = np.mean([(~may_be_a_tone(rng.normal(size=(200, 3)), rng.uniform(0.2, 0.9, 3), rng.uniform(6, 40, 3))).mean() for _ in range(2000)])
print(f"paths with nothing of their own, where 20 to 90 in 100 samples are left: {100 * gone:.0f} in 100 called explained")
