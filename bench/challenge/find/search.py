"""A plain search, and the one to beat:  python3 search.py FOLDER LIST.csv

It adds up all spectra of the three scans of the target along straight tracks, and only then asks whether something is there. So it hears signals that are too weak
to be seen in any single scan. After that it looks along the same track in the scans beside the target: a transmitter that is there too is no hidden signal.
It knows nothing of scene.py but the format of the files. Much can be better: speed, the shape of a pulse, tracks that bend, and the rules at the end."""
import csv, glob, struct, sys
import numpy as np

DT, DF = 18.253611008, 2.7939677238464355               # seconds of a spectrum, Hz of a channel
N, NT = 1 << 20, 16                                     # channels, spectra of a scan
FASTEST = 27                                            # channels that a track may move in one spectrum: 4.1 Hz/s
FINE = 110                                              # steps of drift for each of these. The last scan ends 110 spectra after the start, so one step moves the end by a channel
WIDTHS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128)    # channels added up side by side
PAD = 4096                                              # empty channels at both ends, for tracks that leave the band
TILE, BIN = 1 << 14, 32                                 # channels searched in one go, and those of which only the best track is kept
LEAST = 5.3                                             # S/N for a second look


def header(path):
    """MJD when the scan starts, frequency of the first channel in MHz, and where the numbers begin."""
    with open(path, "rb") as f: h = f.read(4096)
    def number(name): at = h.index(name) + len(name); return struct.unpack("<d", h[at:at + 8])[0]
    return number(b"tstart"), number(b"fch1"), h.index(b"HEADER_END") + 10


def load(path): return np.memmap(path, "<f4", "r", header(path)[2], (NT, N))


def starts(paths):
    """Seconds from the start of the first scan to that of each. They differ from one set of scans to the next, so never build them in."""
    t = np.array([header(p)[0] for p in paths])
    return np.rint((t - t[0]) * 864000) / 10


def smooth(values):
    """One value for each channel, from one for each block of channels."""
    n = N // len(values)
    return np.interp(np.arange(N), (np.arange(len(values)) + 0.5) * n, values).astype("f4")


def normal(y):
    """The scan with the noise at 0 +- 1, judged by medians nearby. Nothing counts more than 10: one loud moment is no signal."""
    y = y / smooth(np.median(y.reshape(NT, N // 512, 512).swapaxes(0, 1).reshape(N // 512, -1), 1))
    for row in y: row /= smooth(np.median(row.reshape(-1, 4096), 1))
    y -= 1
    y /= smooth(np.maximum(1.4826 * np.median(abs(y.reshape(NT, -1, 4096)), (0, 2)), 0.05))
    return np.clip(y - 0.033, -6, 10)                   # the mean of such noise is a little above its median


def slanted(rows):
    """rows[scan, spectrum, channel] added up along 16 slopes, from 0 to 15 channels between the first and the last spectrum. Halves are added, then halves of halves."""
    size = 1
    while size < NT:
        out = np.zeros_like(rows)
        for j in range(2 * size):
            shift, first = (j + 1) // 2, rows[:, j // 2::2 * size]
            second = rows[:, size + j // 2::2 * size]
            out[:, j::2 * size] = first
            out[:, j::2 * size, :rows.shape[2] - shift] += second[..., shift:]
        rows, size = out, 2 * size
    return rows


def tracks(z, start):
    """The best track in each BIN of channels and for each whole step of drift: S/N, channel in the first spectrum, channels moved in a spectrum, and width.
    z[scan, spectrum, channel] are the three scans of the target."""
    long, found = TILE + 256 + NT, []
    for tile in range(0, N, TILE):
        for whole in range(-FASTEST, FASTEST):
            base = np.floor(whole * start).astype(int)
            rows = np.array([[z[k, t, (a := PAD + tile + base[k] + whole * t - 1):a + long] for t in range(NT)] for k in range(3)])
            sums = np.zeros((3, NT, long + 1), "f4")
            np.cumsum(slanted(rows), axis=2, out=sums[..., 1:])
            best, which = np.full(TILE // BIN, LEAST, "f4"), np.zeros((TILE // BIN, 3))
            for step in range(FINE):
                drift = whole + step / FINE
                shift = np.rint(drift * start).astype(int) - base + 1
                row = sums[:, round(step / FINE * (NT - 1))]
                for w in WIDTHS:
                    if w < 0.6 * abs(drift) or step % max(1, w // 3): continue     # a fast tone is smeared over more channels; a wide box needs fewer steps
                    a, b, c = (row[k, (o := shift[k]) + w:o + w + TILE] - row[k, o:o + TILE] for k in range(3))
                    total = a + b + c
                    if total.max() < LEAST * (48 * w) ** 0.5: continue
                    without = total - np.maximum(np.maximum(a, b), c)              # one scan alone is not enough
                    snr = np.minimum(total / (48 * w) ** 0.5, 2 * without / (32 * w) ** 0.5).reshape(-1, BIN)
                    top = snr.max(1)
                    more = np.flatnonzero(top > best)
                    if len(more):
                        best[more] = top[more]
                        which[more] = np.c_[tile + more * BIN + snr[more].argmax(1) + (w - 1) / 2, np.full(len(more), drift), np.full(len(more), w)]
            more = best > LEAST
            found.append(np.c_[best[more], which[more]])
    return np.concatenate(found)


def loudest(found):
    """Each transmitter once: the strongest track hides those that lie on top of it."""
    found = found[np.argsort(-found[:, 0])]
    _, c, d, w = found.T
    middle = c + 45 * d
    order = np.argsort(middle)
    ranked, hidden, keep = middle[order], np.zeros(len(found), bool), []
    for i in range(len(found)):
        if hidden[i]: continue
        keep.append(i)
        reach = (w[i] + max(WIDTHS)) / 2 + 10
        near = order[np.searchsorted(ranked, middle[i] - reach):np.searchsorted(ranked, middle[i] + reach)]
        hidden[near[(abs(middle[near] - middle[i]) < (w[i] + w[near]) / 2 + 10) & (abs(c[near] - c[i]) < (w[i] + w[near]) / 2 + 80)]] = True
    return found[keep]


def along(z, start, found):
    """S/N in each spectrum of each scan along the tracks: [track, scan, spectrum]."""
    out = np.zeros((len(found), len(start), NT), "f4")
    for w in np.unique(found[:, 3]).astype(int):
        mine = np.flatnonzero(found[:, 3] == w)
        for k in range(len(start)):
            for t in range(NT):
                first = np.rint(found[mine, 1] + found[mine, 2] * (start[k] + t) - (w - 1) / 2).astype(int) + PAD
                out[mine, k, t] = z[k, t, first[:, None] + np.arange(w)].sum(1) / w ** 0.5
    return out


def crossing(found, each, good, start):
    """Drops what is loud only where a stronger track crosses it."""
    t, strong = np.concatenate([start[k] + np.arange(NT) for k in (0, 2, 4)]), []
    for i in np.flatnonzero(good):                      # from the strongest to the weakest
        snr, c, d, w = found[i]
        for j in strong:
            if snr > 0.6 * found[j, 0]: continue
            free = abs(c - found[j, 1] + (d - found[j, 2]) * t) >= (w + found[j, 3]) / 2 + 3
            if not free.all() and (free.sum() < 8 or each[i, ::2].ravel()[free].sum() < 0.6 * snr * free.sum() / 48 ** 0.5):
                good[i] = False
                break
        else: strong.append(i)
    return good


def candidates(folder):
    """Everything that is loud on the target: found[track] = S/N, channel, drift, width; each[track, scan, spectrum]; and the times of the scans in spectra."""
    paths = sorted(glob.glob(f"{folder}/*.fil"))
    start = starts(paths) / DT
    z = np.zeros((6, NT, N + 2 * PAD), "f4")
    for k, path in enumerate(paths): z[k, :, PAD:-PAD] = normal(load(path))
    found = loudest(tracks(z[::2], start[::2]))
    return found, along(z, start, found), start


def hidden(found, each, start):
    """Which of them are there in the scans of the target and not in those beside it."""
    scan = each.sum(2) / NT ** 0.5
    on, off = scan[:, ::2], scan[:, 1::2]
    good = (found[:, 0] > 6) & (on.min(1) > 1.2) & (off.sum(1) / 3 ** 0.5 < 3) & (off.max(1) < 3.3)
    good &= abs(found[:, 2]) * DF / DT > 0.006          # Hz/s. What does not move is on Earth
    return crossing(found, each, good, start)


def rows(found, fch1): return zip(fch1 - (found[:, 1] - found[:, 2] / 2) * DF / 1e6, -found[:, 2] * DF / DT, found[:, 0])


def find(folder):
    found, each, start = candidates(folder)
    return rows(found[hidden(found, each, start)], header(f"{folder}/1.on.fil")[1])


if __name__ == "__main__":
    folder, out = sys.argv[1:]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("freq_mhz", "drift_hz_s", "score"))
        w.writerows(find(folder))
