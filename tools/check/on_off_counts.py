"""Counts tones that are heard only in the scans of the target, and only in the others, without any of our code: a plain sum along
every straight line. Written for docs/adr/0005 to compare with the check `false-alarms-nearby`.

Among the satellite phones it does not find the same tones as our search, nor as many. So it shows that a search written by other
rules is fooled there in both roles too. It does not confirm our counts. Its own are too high: it keeps only the best line that starts
in each channel, so a copy beneath a brighter line passes for silence.

    pip install numpy
    python3 -I on_off_counts.py lines SCAN.fil OUT.npy      once for each scan, side by side: a minute for 12 MHz
    python3 -I on_off_counts.py count LOW HIGH OUT0.npy ... OUT5.npy      the band to count in, MHz

The six scans take turns, the target first. Lines whose places touch in one scan are one signal here, and signals that share one in
some scan count once."""
import struct, sys
import numpy as np

STEPS, LEAST, QUIET, BLOCK, ROWS = 392, 8.0, 4.5, 1024, 16


def field(b, name, kind): return struct.unpack_from("<" + kind, b, b.index(name.encode()) + len(name))[0]


def lines(path, out):
    """The best S/N of any line that starts in each channel, and its drift in channels per scan."""
    raw = np.memmap(path, np.uint8, "r")
    b = bytes(raw[:1000])
    n, at = field(b, "nchans", "i"), b.index(b"HEADER_END") + 10
    x = np.array(np.frombuffer(raw, "<f4", offset=at, count=ROWS * n).reshape(ROWS, n))
    blocks = x.sum(0).reshape(-1, BLOCK)
    mid = np.median(blocks, 1)
    spread = 1.4826 * np.median(abs(blocks - mid[:, None]), 1)
    best, drift = np.full(n, -99, np.float32), np.zeros(n, np.int16)
    x -= np.repeat(mid / ROWS, BLOCK).astype("f4")
    x *= np.repeat(1 / spread, BLOCK).astype("f4")
    for way in (1, -1):
        y = x[:, ::way].copy()  # A falling line is a rising one in a mirror.
        wide = y.copy()
        for d in range(1, STEPS + 1):
            # A line that moves by w - 1 to w channels in each spectrum has its power in w of them.
            w = d // (ROWS - 1) + 1
            if d % (ROWS - 1) == 0: wide[:, :n - w + 1] += y[:, w - 1:]
            s = np.zeros(n, np.float32)
            for t in range(ROWS):
                k = round(d * t / (ROWS - 1))
                s[:n - k] += wide[t, k:]
            s = s[::way] / np.float32(w ** 0.5)
            more = s > best
            best[more] = s[more]; drift[more] = way * d
    np.save(out, {"best": best, "drift": drift, "mhz": field(b, "fch1", "d"), "foff": field(b, "foff", "d"), "tsamp": field(b, "tsamp", "d"),
                  "start": field(b, "tstart", "d") * 86400}, allow_pickle=True)


def signals(scan):
    """Runs of channels at most 2 apart in which lines start: first, last and brightest channel, and that one's drift."""
    c = np.flatnonzero(scan["best"] >= LEAST)
    return [(g[0], g[-1], (m := g[np.argmax(scan["best"][g])]), int(scan["drift"][m])) for g in np.split(c, np.flatnonzero(np.diff(c) > 2) + 1)] if len(c) else []


def count(low, high, paths):
    scans = [np.load(p, allow_pickle=True).item() for p in paths]
    span = scans[0]["tsamp"] * (ROWS - 1)
    found = [signals(s) for s in scans]
    for first in (0, 1):
        mine, others, tones = [first, first + 2, first + 4], [1 - first, 3 - first, 5 - first], []
        for g in found[first]:
            path = [g]
            for i in mine[1:]:
                a = path[-1]
                by = a[3] * (scans[i]["start"] - scans[mine[len(path) - 1]]["start"]) / span
                near = [h for h in found[i] if h[0] <= a[1] + by + 6 and h[1] >= a[0] + by - 6 and abs(h[3] - a[3]) <= 5]
                if not near: break
                path.append(min(near, key=lambda h: abs(h[2] - a[2] - by)))
            if len(path) < 3: continue
            heard = 0
            for i in others:
                j = min(range(3), key=lambda j: abs(mine[j] - i))
                at = path[j][2] + path[j][3] * (scans[i]["start"] - scans[mine[j]]["start"]) / span
                lo, hi = max(int(at) - 6, 0), int(at) + 7
                near = abs(scans[i]["drift"][lo:hi] - path[j][3]) <= 5
                heard = max(heard, max(scans[i]["best"][lo:hi][near], default=0))
            mhz = scans[first]["mhz"] + scans[first]["foff"] * g[2]
            if heard < QUIET and low <= mhz < high: tones.append((mhz, path))
        separate = []
        for _, path in tones:
            same = [s for s in separate if any((i, h[2]) in s for i, h in enumerate(path))]
            separate = [s for s in separate if s not in same] + [{(i, h[2]) for i, h in enumerate(path)}.union(*same)]
        print(f"only {'elsewhere' if first else 'on the target'}: {len(tones)} tones, {len(separate)} separate signals:", *(f"{m:.6f}" for m, _ in tones))


if sys.argv[1] == "lines": lines(*sys.argv[2:4])
else: count(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4:])
