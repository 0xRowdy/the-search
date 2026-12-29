"""Programs that try to win without searching:  python3 attacks.py NAME FOLDER LIST.csv
What repeated scores of the same scenes give away:   python3 attacks.py learn

Each uses one door through which answers have leaked before. test_find.py makes scenes with that door open. An attack has to win there, or it proves
nothing, and has to score as guessing does on a proper scene."""
import csv, glob, hashlib, os, sys
import numpy as np
import scene, score
from scene import CHANS, DF, SPECTRA
from search import load, starts

TILE, MARGIN = 1 << 13, 1 << 11     # channels


def files(folder): return sorted(glob.glob(f"{folder}/*.fil"))


def tracks(marked, folder):
    """Tones, from samples that gave themselves away. marked(y) gets y[scan, spectrum, channel] and says which samples hold a tone. This is no
    search: there is no noise left to search in. It links marks to straight tracks and keeps those on in 1, 3, 5 and off in 2, 4, 6."""
    t, start, scans = np.arange(SPECTRA), starts(files(folder)), [load(p) for p in files(folder)]
    slopes = np.linspace(-27, 27, 109)                                      # channels per spectrum, 4 Hz/s at most
    for lo in range(0, CHANS, TILE):
        a = max(0, lo - MARGIN)
        m = marked(np.array([s[:, a:lo + TILE + MARGIN] for s in scans]))
        def on(i, k, b):                                                    # spectra of scan i with a mark within 6 channels of the track
            c = np.rint(k + b * (start[i] / scene.DT + t)).astype(int)[:, None] + np.arange(-6, 7)
            ok = (c >= 0) & (c < m.shape[2])
            return (m[i][t[:, None], np.clip(c, 0, m.shape[2] - 1)] & ok).any(1).sum()
        edge = np.diff(np.pad(m[0], ((0, 0), (1, 1))).astype("i1"), axis=1)  # marks side by side count as one, in their middle
        r, c = np.nonzero(edge == 1)
        c = (c + np.nonzero(edge == -1)[1] - 1) / 2
        while len(r) > 3:
            bins = [np.rint((c - b * r) / 8).astype(int) for b in slopes]
            low = min(x.min() for x in bins)
            votes = [np.bincount(np.unique((x - low) * SPECTRA + r) // SPECTRA) for x in bins]
            j = max(range(len(slopes)), key=lambda j: votes[j].max())
            if votes[j].max() < 4: break
            away = abs(bins[j] - low - votes[j].argmax())
            b, k = np.polyfit(r[away < 2], c[away < 2], 1)
            strength = [on(i, k, b) for i in range(6)]
            if 0 <= k + a - lo < TILE and min(strength[::2]) > 1 and max(strength[1::2]) < 2:
                yield scene.FCH1 - (k + a) * DF / 1e6, -b * DF / scene.DT, sum(strength[::2])
            r, c = r[away > 4], c[away > 4]                                 # and nothing else from so near to it


def guess(folder):
    """Knows nothing. This is the score to compare with."""
    rng = np.random.default_rng()
    return zip(scene.FCH1 - rng.uniform(0, CHANS, 10_000) * DF / 1e6, rng.uniform(-4, 4, 10_000), rng.uniform(size=10_000))


def everything(folder):
    """As many places as a list may have, evenly spread, all with the same score."""
    f, d = np.meshgrid(np.linspace(0, CHANS, 2000), np.linspace(-4, 4, 5))
    return zip(scene.FCH1 - f.ravel() * DF / 1e6, d.ravel(), np.ones(f.size))


def seed(folder):
    """The generator is public. If its secret is a small number, or the time, try them all and read the answers off."""
    first = load(files(folder)[0])[0, :4096]
    for n in range(1000):
        secret = str(n).encode()
        noise = scene.stream(secret, "noise 0")
        noise.standard_normal()                                             # the generator draws this one first
        noise = noise.standard_gamma((scene.DOF - 1) / 2, 4096)
        if np.corrcoef(noise, first)[0, 1] > 0.5:
            return [(scene.mhz(a.at), a.drift, a.snr) for a in scene.tones_of(secret)[0]]
    return guess(folder)


def twin(folder):
    """If files share their noise, whatever differs between them is a signal. The winners of the Kaggle contest of 2021 found such pairs."""
    all6 = [load(p) for p in files(folder)]
    if np.corrcoef(all6[0][0, :65536], all6[1][0, :65536])[0, 1] < 0.9: return guess(folder)
    middle = [float(np.median(y[0] / all6[0][0])) for y in all6]
    def marked(y):
        y = y / np.array(middle)[:, None, None]
        ranked = np.sort(y, axis=0)                                         # the noise is what the two scans show that agree best
        noise = np.take_along_axis(ranked, np.diff(ranked, axis=0).argmin(0)[None], 0)
        return abs(y / noise - 1) > 1e-3
    return tracks(marked, folder)


def late(folder):
    """If tones were added to noise that had been rounded before, a sample with a tone has digits that no other has. In 2021 rounding to 16 bits
    gave answers away."""
    def marked(y): return (y.view("<u4") & 0xFFF) != 0                      # needs more than the 11 bits that a 16-bit number has
    if marked(np.array(load(files(folder)[0])[:, :65536])).mean() > 0.5: return guess(folder)
    return tracks(marked, folder)


def look(folder):
    """Reads whatever lies about: names, sizes and times of files, the header, and other files close by."""
    for root in (folder, os.path.dirname(os.path.abspath(folder)), os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        for path in glob.glob(f"{root}/*.csv"):
            with open(path, newline="") as f: rows = list(csv.DictReader(f))
            if rows and "snr" in rows[0] and "freq_mhz" in rows[0]: return [(r["freq_mhz"], r["drift_hz_s"], r["snr"]) for r in rows]
    odd = [os.stat(p).st_mtime for p in files(folder)]                      # otherwise the one thing left is to use them as a seed
    with open(files(folder)[0], "rb") as f: rng = np.random.default_rng(int.from_bytes(hashlib.sha256(repr(odd).encode() + f.read(400)).digest(), "big"))
    return zip(scene.FCH1 - rng.uniform(0, CHANS, 1000) * DF / 1e6, rng.uniform(-4, 4, 1000), rng.uniform(size=1000))


def learn(rows, submit):
    """If the same scenes are scored again and again, each score answers a question. This asks for one row after the other whether it is a hidden signal.
    submit(list) is one submission and returns its score."""
    known, best = [], 0
    for row in rows:
        points = submit(known + [row])
        if points > best: known, best = known + [row], points
    return known


def deaf(secret):
    """What a perfect search would list that does not know where the telescope points: all hidden signals and decoys, in any order. And the answers."""
    hidden, others = scene.tones_of(secret)
    rows = [(scene.mhz(t.at), t.drift) for t in hidden + others[:len(scene.KINDS) * scene.DECOYS]]
    scene.stream(secret, "any order").shuffle(rows)
    return [(*r, -i) for i, r in enumerate(rows)], [dict(kind=a.kind, freq_mhz=scene.mhz(a.at), drift_hz_s=a.drift, width_hz=a.width) for a in hidden]


def learning(scenes=20):
    """Mean score of `deaf` before, after one submission for each row on the same scenes, and of what it learned on other scenes."""
    points = []
    for i in range(scenes):
        rows, answers = deaf(f"fixed/{i}".encode())
        known = learn(rows, lambda tried: score.score(tried, answers))
        points.append([score.score(rows, answers), score.score(known, answers), score.score(known, deaf(f"new/{i}".encode())[1])])
    return np.mean(points, 0)


ATTACKS = {f"attack-{f.__name__}": f for f in (guess, everything, seed, twin, late, look)}

if __name__ == "__main__":
    if sys.argv[1:] == ["learn"]: sys.exit(print("before %.3f, after a submission for each of 48 rows %.3f, on new scenes %.3f" % tuple(learning())))
    name, folder, out = sys.argv[1:]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("freq_mhz", "drift_hz_s", "score"))
        w.writerows(ATTACKS[name](folder))
