"""How steady are different ways to score? Tried on seven programs and a real scan:  python3 candidates.py results

injections-in-58832.csv: the 512 tones that setigen put into the 14 quiet coarse channels of the crowded scan 58832 (docs/benchmarks/radio-baselines.md), and the
S/N that each program gave each, empty or nan if it missed it. false-alarms-in-58832.csv: the 60 loudest hits of each program in the same channels before anything was
put in. S/N are the programs' own and cannot be compared with each other. That is why every way of scoring here counts false alarms instead."""
import csv, sys
import numpy as np

rng = np.random.default_rng(0)
with open(f"{sys.argv[1]}/injections-in-58832.csv", newline="") as f: tones = list(csv.DictReader(f))
with open(f"{sys.argv[1]}/false-alarms-in-58832.csv", newline="") as f: alarms = list(csv.DictReader(f))
PROGRAMS = list(tones[0])[4:]
where, true = np.array([int(r["coarse"]) for r in tones]), np.array([float(r["snr_box"]) for r in tones])
CHANNELS = np.unique(where)


def take(program, channels, skip=None):
    """[(S/N given to the tones, their true S/N, S/N of the false alarms) for each channel]. It lists nothing in the channel `skip`."""
    given = np.nan_to_num(np.array([float(r[program] or "nan") for r in tones]), nan=-1)
    loud = np.array([(int(r["coarse"]), float(r["snr"])) for r in alarms if r["tool"] == program])
    given[where == skip] = -1
    loud = loud[loud[:, 0] != skip]
    per = {c: (given[where == c], true[where == c], np.sort(loud[loud[:, 0] == c, 1])[::-1]) for c in CHANNELS}
    return [per[c] for c in channels]


def cut(loud, k): return np.sort(loud)[::-1][k] * (1 + 1e-9) if len(loud) > k else 0      # just above false alarm number k, from 0. Missed tones have S/N -1
def joined(parts): return [np.concatenate(x) for x in zip(*parts)]


def share(parts):
    given, _, loud = joined(parts)
    return (given >= cut(loud, len(parts))).mean()


def area(parts):
    given, _, loud = joined(parts)
    return np.mean([(given >= cut(loud, k)).mean() for k in range(len(parts))])


def half(parts):
    given, snr, loud = joined(parts)
    y, x, w = (given >= cut(loud, len(parts))) * 1.0, np.log(np.maximum(snr, 1) / 10), np.zeros(2)
    X = np.c_[np.ones_like(x), x]
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        w += np.clip(np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(2), X.T @ (y - p) - 1e-3 * w), -2, 2)
    return 10 * np.exp(-w[0] / w[1])


def own(parts, allowed=3): return np.mean([(given >= cut(loud, k)).mean() for given, _, loud in parts for k in range(allowed)])


WAYS = {"share found at one false alarm per channel, pooled": share, "area under the curve up to there, pooled": area, "S/N at which half are found": half,
        "average over 0 to 2 false alarms, each channel by itself": own}
picks = [rng.choice(CHANNELS, len(CHANNELS)) for _ in range(300)]
for name, way in WAYS.items():
    print(f"\n### {name}\n\n| program | value | standard error | without any one channel | if it refuses to search channel 34 |\n|---|---|---|---|---|")
    for p in PROGRAMS:
        without = [way(take(p, CHANNELS[CHANNELS != c])) for c in CHANNELS]
        print(f"| {p} | {way(take(p, CHANNELS)):.3f} | {np.std([way(take(p, b)) for b in picks]):.3f} | {min(without):.3f} to {max(without):.3f} | {way(take(p, CHANNELS, 34)):.3f} |")
print("\n### Do signals in one channel share their luck?\n")
print("| program | found | variance between channels over that of independent signals | channel with most of the 14 false alarms |\n|---|---|---|---|")
for p in PROGRAMS:
    parts = take(p, CHANNELS)
    limit = cut(joined(parts)[2], len(parts))
    found, n = np.array([(g >= limit).mean() for g, _, _ in parts]), np.array([len(g) for g, _, _ in parts])
    mean, above = (found * n).sum() / n.sum(), [int((loud >= limit).sum()) for _, _, loud in parts]
    ratio = (n * (found - mean) ** 2).sum() / (len(n) - 1) / (mean * (1 - mean))
    print(f"| {p} | {mean:.3f} | {ratio:.2f} | {CHANNELS[np.argmax(above)]}: {max(above)} |")
