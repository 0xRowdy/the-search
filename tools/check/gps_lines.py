"""Is a tone near 1575.42 MHz a line of a GPS satellite's C/A code? (docs/research/11-tones-from-gps.md)

    pip install sgp4==2.27 numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I gps_lines.py ORBITS.txt TONE_MHZ[,TONE_MHZ...] SCAN.h5 SCAN.h5 ...

The code repeats every millisecond, so its power lies in lines 1 kHz apart, and all move as the satellite does. This asks where the orbits
put the lines of each satellite, whether its code is in the scans, and whether the tones are as strong as its other lines say. It shares no
code with the program. ORBITS: two-line elements, of days near the scans. SCANS: from Green Bank, in the order in which they were made.

A tone matches some satellite's place to within 4 Hz in about 1 of 12 cases by chance, with ten satellites up. So the place proves nothing.
"""
import functools, sys
import h5py, hdf5plugin, numpy as np
from sgp4.api import Satrec

L1, LIGHT, CHIPS, KHZ = 1575.42e6, 299792458.0, 1023, 1000.0
# IS-GPS-200N, table 3-Ia: the two taps of the register G2 for each satellite's code
TAPS = "26 37 48 59 19 2A 18 29 3A 23 34 56 67 78 89 9A 14 25 36 47 58 69 13 46 57 68 79 8A 16 27 38 49".split()


def code(prn):
    """The chips, 0 or 1: G1 = 1 + x^3 + x^10, G2 = 1 + x^2 + x^3 + x^6 + x^8 + x^9 + x^10."""
    a, b = (int(c, 16) - 1 for c in TAPS[prn - 1])
    g1, g2, chips = [1] * 10, [1] * 10, []
    for _ in range(CHIPS):
        chips.append(g1[9] ^ g2[a] ^ g2[b])
        g1 = [g1[2] ^ g1[9]] + g1[:9]
        g2 = [g2[1] ^ g2[2] ^ g2[5] ^ g2[7] ^ g2[8] ^ g2[9]] + g2[:9]
    return np.array(chips)


# The first ten chips of three satellites, in octal, from the same table
for prn, chips in ((1, "1440"), (6, "1455"), (19, "1633")):
    assert int("".join(map(str, code(prn)[:10])), 2) == int(chips, 8)


@functools.lru_cache(None)
def strengths(prn):
    return np.abs(np.fft.fft(1 - 2 * code(prn))) / CHIPS


def line_powers(prn, lines, turned=0):
    """The power of these lines of the code, as parts of the whole. Turned: each line gets the strength that belongs to another one, which
    many places away. That is as rough a pattern as the right one, and a wrong one."""
    return (strengths(prn)[(lines + turned) % CHIPS] * np.sinc(lines / CHIPS)) ** 2


# Green Bank Telescope: 38.433129 N, 79.839835 W, 807.43 m (NRAO, GBT Proposer's Guide), on the ellipsoid WGS 84, in km
LAT, LON, HEIGHT = np.radians(38.433129), np.radians(-79.839835), 0.80743
UP = np.array([np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)])
N = 6378.137 / np.sqrt(1 - 6.69437999014e-3 * np.sin(LAT) ** 2)
GBT = (N + HEIGHT) * UP - np.array([0, 0, 6.69437999014e-3 * N * np.sin(LAT)])


def spin(mjd):
    """From the frame of the stars to that of the turning Earth."""
    t = (mjd - 51544.5) / 36525
    turn = np.radians(((67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t) % 86400) / 240)
    return np.array([[np.cos(turn), np.sin(turn), 0], [-np.sin(turn), np.cos(turn), 0], [0, 0, 1]])


def seen(sat, mjd):
    """The Doppler shift in Hz at L1, degrees above the horizon, and the direction."""
    wrong, r, v = sat.sgp4(2400000.5 + np.floor(mjd), mjd - np.floor(mjd))
    if wrong or abs(sat.jdsatepoch + sat.jdsatepochF - 2400000.5 - mjd) > 30:
        sys.exit(f"the orbit of satellite {sat.satnum} cannot be used: error {wrong}, or more than 30 days from the scans")
    r, v = spin(mjd) @ np.array(r), spin(mjd) @ np.array(v)
    v = v - np.cross([0, 0, 7.292115e-5], r)
    away = (r - GBT) / np.linalg.norm(r - GBT)
    return -(v @ away) * 1000 / LIGHT * L1, np.degrees(np.arcsin(away @ UP)), away


class Scan:
    """The power around each line in each spectrum, in units of its scatter: a cell is 1 kHz wide and begins at a whole kHz from L1."""

    def __init__(self, path, low, high):
        with h5py.File(path, "r") as h:
            d = h["data"]
            a = {k: np.ravel(v)[0] for k, v in d.attrs.items()}
            first, step = a["fch1"] * 1e6, a["foff"] * 1e6
            self.step, self.times = abs(step), a["tstart"] + (np.arange(d.shape[0]) + 0.5) * a["tsamp"] / 86400
            self.lines = np.arange(int((low - L1) // KHZ) + 1, int((high - L1) // KHZ))
            at, wide = np.round((L1 + self.lines * KHZ - first) / step).astype(int), int(KHZ / self.step)
            c0, c1 = at.min() - wide, at.max() + wide
            cells = at[:, None] - c0 + int(np.sign(step)) * np.arange(wide)
            self.z = np.empty((d.shape[0], len(self.lines), wide))
            for r in range(d.shape[0]):
                y = d[r, 0, c0:c1].astype(float)[cells]
                mid = np.median(y, 1, keepdims=True)
                sigma = 1.4826 * np.median(np.abs(y - mid), 1, keepdims=True)
                if not (np.isfinite(sigma).all() and (sigma > 0).all()):
                    sys.exit(f"{path}: spectrum {r} has no usable data there")
                self.z[r] = (y - mid) / sigma
            ra, dec = np.radians(a["src_raj"] * 15), np.radians(a["src_dej"])
            self.name = a["source_name"].decode() if isinstance(a["source_name"], bytes) else str(a["source_name"])
            self.star = spin(self.times[0]) @ np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])

    def along(self, shifts):
        """The S/N of each line along a track of Doppler shifts at L1, in the 100 Hz that hold a line with 50 bits a second."""
        out, rows = np.zeros(len(self.lines)), np.arange(len(self.lines))
        near = np.arange(-int(50 / self.step), int(50 / self.step) + 1)
        for r, shift in enumerate(shifts):
            own = shift * (1 + self.lines * KHZ / L1)
            whole = np.floor(own / KHZ).astype(int)             # by more than 1 kHz a line lies in the cell of another
            k = (((own % KHZ) / self.step).astype(int)[:, None] + near) % self.z.shape[2]
            out += self.z[r][np.clip(rows + whole, 0, len(rows) - 1)[:, None], k].sum(1) / np.sqrt(len(near))
        return out / np.sqrt(len(shifts))

    def brightest(self, shifts, line):
        """How far above the place of a line its brightest channel lies, Hz, on the satellite's own track and up to 60 Hz away."""
        row, offs = list(self.lines).index(line), np.arange(-60, 61)
        own = np.array(shifts) * (1 + line * KHZ / L1)
        power = [sum(self.z[r][row + int((o + off) // KHZ), int(round((o + off) % KHZ / self.step)) % self.z.shape[2]] for r, o in enumerate(own)) for off in offs]
        return offs[int(np.argmax(power))]


def pattern(scan, power, prn, leave):
    """How well the lines follow the strengths in the code. In standard deviations above the 1022 wrong turns of it, and how many of those do
    as well. By ranks, so that no strong line decides."""
    keep = ~np.isin(scan.lines, leave) & (scan.lines % CHIPS != 0)
    ranks = lambda x: np.argsort(np.argsort(x)) - (len(x) - 1) / 2
    y = ranks(power[keep])
    lobes = np.sinc(scan.lines[keep] / CHIPS) ** 2              # the same for every code, so it is left out
    fit = np.array([y @ ranks(line_powers(prn, scan.lines[keep], t) / lobes) for t in range(CHIPS)])
    return (fit[0] - fit[1:].mean()) / fit[1:].std(), int((fit[1:] >= fit[0]).sum())


def main():
    orbits, tones = open(sys.argv[1], encoding="ascii").read().splitlines(), [float(x) * 1e6 for x in sys.argv[2].split(",")]
    side = np.sign(tones[0] - L1)
    scans = [Scan(p, *sorted((L1 + side * 2.2e6, L1 + side * 9.2e6))) for p in sys.argv[3:]]
    start = scans[0].times[0]
    for f in tones:
        print(f"tone at {f / 1e6:.6f} MHz: {(f - L1) % KHZ:.0f} Hz above a whole kHz from L1")
    found = []
    for i in range(0, len(orbits) - 2, 3):
        name, sat = orbits[i].strip(), Satrec.twoline2rv(orbits[i + 1], orbits[i + 2])
        shift, up, _ = seen(sat, start)
        if up > 0:
            tracks = [np.array([seen(sat, t)[0] for t in s.times]) for s in scans]
            off = max((((f - L1) - shift + 500) % KHZ - 500 for f in tones), key=abs)
            found.append((abs(off), name, up, shift, (tracks[0][-1] - tracks[0][0]) / ((scans[0].times[-1] - start) * 86400), tracks, sat))
    found.sort(key=lambda x: x[0])
    print(f"\nin the middle of the first spectrum, and the code of each in the {len(scans[0].lines)} lines from {scans[0].lines[0]} to {scans[0].lines[-1]} kHz")
    print("without the tones' own: standard deviations above its 1022 wrong turns, and in brackets how many of those fit as well")
    print("satellite                  up    Doppler   above a whole kHz    Hz/s   in each scan")
    for _, name, up, shift, rate, tracks, _ in found:
        prn = int(name.split("PRN")[1].strip(" )"))
        cells = ["%5.1f (%3d)" % pattern(s, s.along(t), prn, [round((f - L1 - shift) / KHZ) for f in tones]) for s, t in zip(scans, tracks)]
        print(f"{name:25s}{up:4.0f}{shift:11.0f}{shift % KHZ:16.0f}{rate:14.3f}   " + " ".join(cells), flush=True)

    off, name, _, shift, _, tracks, sat = found[0]
    prn, ours = int(name.split("PRN")[1].strip(" )")), [round((f - L1 - shift) / KHZ) for f in tones]
    print(f"\nthe nearest is {name}, {off:.0f} Hz off. Degrees from where the telescope points:")
    print("  " + ", ".join(f"{s.name} {np.degrees(np.arccos(seen(sat, s.times[0])[2] @ s.star)):.1f}" for s in scans))
    lobe = np.arange(ours[0] // CHIPS * CHIPS, (ours[0] // CHIPS + 1) * CHIPS)
    strong = lambda p: lobe[np.argsort(line_powers(p, lobe))[::-1]]
    apart = [abs(int(strong(p)[0] - strong(p)[1])) for p in range(1, 33)]
    print(f"of the {len(lobe)} lines of its code from {lobe[0]} to {lobe[-1]} kHz the two brightest are {apart[prn - 1]} kHz apart, as for {sum(a == apart[prn - 1] for a in apart) - 1} of the 31 other codes")
    near = np.abs(scans[0].lines - np.mean(ours)) < 1.5 * CHIPS
    say = line_powers(prn, scans[0].lines)
    use = near & ~np.isin(scans[0].lines, ours) & (say > np.quantile(say[near], 0.9))
    for f, n in zip(tones, ours):
        k, row = list(scans[0].lines).index(n), []
        for s, t in zip(scans, tracks):
            y = s.along(t)
            row.append(f"{say[k] * np.median(y[use] / say[use]):.0f}/{y[k]:.0f}")
        print(f"  tone at {f / 1e6:.6f} MHz is line {n}, number {list(strong(prn)).index(n) + 1} in brightness; S/N that {use.sum()} strong lines around it say / its own, in each scan: " + ", ".join(row))
        print("    its brightest channel lies " + ", ".join(f"{s.brightest(t, n)}" for s, t in zip(scans, tracks)) + " Hz above the place of the line in each scan")


if __name__ == "__main__": main()
