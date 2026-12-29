"""Does a score on made-up scenes say anything about the sky? This uses REAL scans, which stay where they are: Breakthrough Listen states no
licence for them. Needs h5py and hdf5plugin.

    python3 study/real.py hide  OUT.csv WORKERS CHANNELS ENTRY... -- DAY=PATTERN...     the same hidden signals in real scans, scored as in run.py
    python3 study/real.py false OUT.csv WORKERS CHANNELS ENTRY... -- DAY=PATTERN...     what an entry lists where nothing was hidden
    python3 study/real.py shape OUT.csv WORKERS CHANNELS -- DAY=PATTERN...              what the noise is like, to set up scene.py

PATTERN names six scans in the order of their names (.h5 or .fil). CHANNELS coarse channels are taken evenly over their band."""
import glob, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run, scene
from scene import CHANS, DOF, SPECTRA

VIEWS = ("as observed", "played backwards", "each scan reversed", "spectra shuffled")
LIMIT = float(os.environ.get("LIMIT", 300))   # seconds for one channel. The most crowded one took 169 s


def read(path, channel=None):
    """One coarse channel of a scan; or how many there are, and when the scan starts."""
    if path.endswith(".h5"):
        import hdf5plugin, h5py
        with h5py.File(path, "r") as f:
            d = f["data"]
            if channel is None: return d.shape[2] // CHANS, float(d.attrs["tstart"])
            return d[:SPECTRA, 0, channel * CHANS:(channel + 1) * CHANS]
    from blimpy.io.sigproc import read_header, len_header
    if channel is None: h = read_header(path); return h["nchans"] // CHANS, h["tstart"]
    n = read_header(path)["nchans"]
    return np.array(np.memmap(path, "<f4", "r", len_header(path), (SPECTRA, n))[:, channel * CHANS:(channel + 1) * CHANS])


def write(paths, channel, folder, secret=None, view="as observed"):
    """The files an entry gets: a real coarse channel under the header of a made-up one, which hides where it comes from."""
    starts = np.array([read(p)[1] for p in paths]) * 86400
    if view == "played backwards": paths, starts = paths[::-1], -starts[::-1]       # begins beside the target, so the roles are swapped
    starts = np.rint(starts - starts[0])
    answers = scene.hidden(scene.stream(secret, "hidden"), starts) if secret else []
    def scans():
        for i, path in enumerate(paths):
            y = read(path, channel)
            if view in ("played backwards", "each scan reversed"): y = y[::-1]
            if view == "spectra shuffled": y = y[scene.stream(b"shuffle", str(i)).permutation(SPECTRA)]
            if secret:                                                      # add power as a transmitter would, with its beat against the noise
                rng = scene.stream(secret, f"beat {i}")
                pure, noisy = scene.excess(rng, answers, i, [], centre=0)
                level = np.repeat(np.median(y.reshape(SPECTRA, -1, 1024), axis=(0, 2)), 1024)
                power = pure + noisy * rng.standard_gamma(DOF / 2, y.shape) / (DOF / 2)
                y = y + level * (power + np.sqrt(4 * (pure + noisy) / DOF) * rng.standard_normal(y.shape))
            yield y.astype("<f4")
    scene.save(folder, starts, scans())
    return answers


def false(day, paths, channel, entries):
    out = []
    for view in VIEWS:
        with tempfile.TemporaryDirectory() as tmp:
            write(paths, channel, f"{tmp}/scene", view=view)
            for entry in entries:
                rows, _, problem = run.ask(entry, f"{tmp}/scene", LIMIT)
                if problem: raise SystemExit(f"{entry}: {problem}")
                out.append([day, channel, entry, view, len(rows)])
            print(out[-1], flush=True)
    return out


def shape(day, paths, channel, entries):
    """Noise of one sample, by the median and the median distance from it; level at the edge of the channel, 2, 5 and 10% into it over that in
    the middle; how far the level wanders within the first scan."""
    y = read(paths[0], channel).astype("f8")
    part = y[:, CHANS // 4:3 * CHANS // 4].reshape(SPECTRA, -1, 1024)
    middle = np.median(part, 2, keepdims=True)
    level = np.median(y.sum(0).reshape(-1, 1024), 1)
    at = [level[int(x * 1024)] / np.median(level) for x in (0, 0.02, 0.05, 0.1)]
    gain = np.median(part, (1, 2))
    return [[day, channel, *(f"{v:.4f}" for v in (np.median(1.4826 * np.median(abs(part - middle), 2) / middle[..., 0]), *at, gain.max() / gain.min() - 1))]]


def channels(days, count):
    """(day, its six files, coarse channel), from DAY=PATTERN."""
    for day, pattern in (d.split("=", 1) for d in days):
        paths = sorted(glob.glob(os.path.expanduser(pattern)))
        if len(paths) != 6: raise SystemExit(f"{pattern} names {len(paths)} files, not 6")
        n = read(paths[0])[0]
        for k in range(count): yield day, paths, int((k + 0.5) * n / count)


if __name__ == "__main__":
    what, out, workers, count, *rest = sys.argv[1:]
    entries, days = rest[:rest.index("--")], rest[rest.index("--") + 1:]
    if what == "false": run.COLUMNS = "day,coarse_channel,entry,view,listed".split(",")
    if what == "shape": run.COLUMNS = "day,coarse_channel,noise,at_0,at_2,at_5,at_10_percent,gain".split(",")
    if what == "hide":
        secret = {(day, k): partial(write, paths, k, secret=f"real {day}/{k}".encode()) for day, paths, k in channels(days, int(count))}
        rows = run.compare(secret, entries, int(workers), LIMIT)
    else:
        with ProcessPoolExecutor(int(workers)) as pool:
            rows = [row for job in [pool.submit(globals()[what], *c, entries) for c in channels(days, int(count))] for row in job.result()]
    run.save(out, rows)
    if what == "hide": sys.exit(run.summary(rows))
