"""Is a tone near 1575.42 MHz a line of a GPS satellite's C/A code? (docs/research/11-tones-from-gps.md)

    python3 -I gps_lines.py ORBITS.txt TONE_MHZ[,TONE_MHZ...] SCAN.h5 SCAN.h5 ...

The code repeats every millisecond, so its power lies in lines 1 kHz apart, and all move as the satellite does. This asks three
things that do not depend on each other: where the orbits put the lines of each satellite, whether the scans hold such a comb, and
which lines of the code should be the brightest. It shares no code with the program. Needs numpy, h5py, hdf5plugin and sgp4.

ORBITS: two-line elements, of days near the scans. SCANS: those of Green Bank, the first one first.

What it prints for the two tones of GJ 411 is in the note. A tone matches some satellite's place to within 4 Hz in about 1 of 12 cases by
chance, with ten satellites up. So the place alone proves nothing, and the code decides.
"""
import sys
import h5py, hdf5plugin, numpy as np
from sgp4.api import Satrec

L1, LIGHT, CHIPS, KHZ = 1575.42e6, 299792458.0, 1023, 1000.0
# IS-GPS-200, table 3-Ia: the two taps of the register G2 for each satellite's code
TAPS = "26 37 48 59 19 2A 18 29 3A 23 34 56 67 78 89 9A 14 25 36 47 58 69 13 46 57 68 79 8A 16 27 38 49".split()


def line_powers(prn, lines):
    """The power of these lines of the code, as parts of the whole: IS-GPS-200, G1 = 1 + x^3 + x^10, G2 = 1 + x^2 + x^3 + x^6 + x^8 + x^9 + x^10."""
    a, b = (int(c, 16) - 1 for c in TAPS[prn - 1])
    g1, g2, chips = [1] * 10, [1] * 10, []
    for _ in range(CHIPS):
        chips.append(1 - 2 * (g1[9] ^ g2[a] ^ g2[b]))
        g1 = [g1[2] ^ g1[9]] + g1[:9]
        g2 = [g2[1] ^ g2[2] ^ g2[5] ^ g2[7] ^ g2[8] ^ g2[9]] + g2[:9]
    return (np.abs(np.fft.fft(chips))[lines % CHIPS] / CHIPS * np.sinc(lines / CHIPS)) ** 2


# Green Bank Telescope: 38.433129 N, 79.839835 W, 807 m, on the ellipsoid WGS 84, in km
LAT, LON, HEIGHT = np.radians(38.433129), np.radians(-79.839835), 0.807
UP = np.array([np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)])
N = 6378.137 / np.sqrt(1 - 6.69437999014e-3 * np.sin(LAT) ** 2)
GBT = (N + HEIGHT) * UP - np.array([0, 0, 6.69437999014e-3 * N * np.sin(LAT)])


def seen(sat, mjd):
    """Doppler shift in Hz at L1, degrees above the horizon, and the direction."""
    _, r, v = sat.sgp4(2400000.5 + np.floor(mjd), mjd - np.floor(mjd))
    t = (mjd - 51544.5) / 36525
    turn = np.radians(((67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t) % 86400) / 240)
    spin = np.array([[np.cos(turn), np.sin(turn), 0], [-np.sin(turn), np.cos(turn), 0], [0, 0, 1]])
    r = spin @ np.array(r)
    v = spin @ np.array(v) - np.cross([0, 0, 7.292115e-5], r)
    away = r - GBT
    far = np.linalg.norm(away)
    return -(v @ away) / far * 1000 / LIGHT * L1, np.degrees(np.arcsin(away @ UP / far))


def lines_of(path, low, high):
    """The lines, in kHz from L1, that lie between two frequencies; the power around each in each spectrum, in units of its scatter;
    and the times. The power around a line is cut into channels, of which the first is the one at the whole kHz."""
    with h5py.File(path, "r") as h:
        d = h["data"]
        a = {k: np.ravel(v)[0] for k, v in d.attrs.items()}
        first, step = a["fch1"] * 1e6, a["foff"] * 1e6
        lines = np.arange(int((low - L1) // KHZ) + 1, int((high - L1) // KHZ))
        at = np.round((L1 + lines * KHZ - first) / step).astype(int)
        wide = int(KHZ / abs(step))
        c0, c1 = at.min() - wide, at.max() + wide
        out = np.empty((d.shape[0], len(lines), wide))
        for r in range(d.shape[0]):
            x = d[r, 0, c0:c1].astype(float)
            y = x[at[:, None] - c0 - np.arange(wide)] if step < 0 else x[at[:, None] - c0 + np.arange(wide)]
            mid = np.median(y, 1, keepdims=True)
            sigma = 1.4826 * np.median(np.abs(y - mid), 1, keepdims=True)
            sigma[sigma == 0] = np.inf
            out[r] = np.clip((y - mid) / sigma, -4, 4)   # no single strong line may decide
        return lines, out, a["tstart"] + (np.arange(d.shape[0]) + 0.5) * a["tsamp"] / 86400, abs(step)


def along(scan, track):
    """The power of each line along a track of Doppler shifts, added up over 100 Hz, which is how wide 50 bits a second make a line."""
    lines, z, _, step = scan
    out = np.zeros(len(lines))
    for r, shift in enumerate(track):
        whole = int(shift // KHZ)                       # a shift of more than 1 kHz puts a line beside the place of another
        k = int((shift % KHZ) / step) + np.arange(-int(50 / step), int(50 / step) + 1)
        y = z[r][:, k % z.shape[2]].sum(1) / np.sqrt(len(k))
        out += np.roll(y, -whole)
    return out / np.sqrt(len(track))


def like(power, prn, lines, leave):
    """How much the lines that are strong in this satellite's code are stronger than the others: S/N, 0 for a pattern that has nothing to do with it."""
    w = line_powers(prn, lines) / np.convolve(line_powers(prn, lines), np.ones(301) / 301, "same")
    keep = np.abs(lines % CHIPS) > 0
    keep &= ~np.isin(lines, leave)
    w, y = w[keep] - w[keep].mean(), power[keep] - np.median(power[keep])
    return (w @ y) / np.sqrt((w @ w)) / y.std()


def main():
    orbits, tones = open(sys.argv[1]).read().splitlines(), [float(x) * 1e6 for x in sys.argv[2].split(",")]
    scans = [lines_of(p, L1 - 9.2e6, L1 - 2.2e6) if tones[0] < L1 else lines_of(p, L1 + 2.2e6, L1 + 9.2e6) for p in sys.argv[3:]]
    lines, start = scans[0][0], scans[0][2][0]
    for f in tones:
        print(f"tone at {f / 1e6:.6f} MHz: {(f - L1) % KHZ:.0f} Hz above a whole kHz from L1")
    found = []
    for i in range(0, len(orbits) - 2, 3):
        name, sat = orbits[i].strip(), Satrec.twoline2rv(orbits[i + 1], orbits[i + 2])
        shift, up = seen(sat, start)
        if up > 0:
            tracks = [np.array([seen(sat, t)[0] for t in s[2]]) for s in scans]
            off = max((((f - L1) - shift + 500) % KHZ - 500 for f in tones), key=abs)
            found.append((abs(off), name, up, shift, (tracks[0][-1] - tracks[0][0]) / ((scans[0][2][-1] - start) * 86400), tracks))
    found.sort(key=lambda x: x[0])
    ours = [round((f - L1 - found[0][3]) / KHZ) for f in tones]
    print(f"\nIts code in the scans, by the {len(lines)} lines from {lines[0]} to {lines[-1]} kHz without the tones' own: S/N, and in brackets how")
    print("many of the 31 other codes fit the same track as well")
    print("satellite                  up    Doppler   above a whole kHz    Hz/s   in each scan")
    for off, name, up, shift, rate, tracks in found:
        prn, cells = int(name.split("PRN")[1].strip(" )")), []
        for s, t in zip(scans, tracks):
            y = along(s, t)
            fit = {p: like(y, p, lines, ours) for p in range(1, 33)}
            cells.append(f"{fit[prn]:5.1f} ({sum(v >= fit[prn] for p, v in fit.items() if p != prn):2d})")
        print(f"{name:25s}{up:4.0f}{shift:11.0f}{shift % KHZ:16.0f}{rate:14.3f}   " + " ".join(cells), flush=True)
    prn = int(found[0][1].split("PRN")[1].strip(" )"))
    lobe = np.arange(-6 * CHIPS, -5 * CHIPS) if tones[0] < L1 else np.arange(5 * CHIPS, 6 * CHIPS)
    rank = list(lobe[np.argsort(line_powers(prn, lobe))[::-1]])
    print(f"\nthe nearest is {found[0][1]}, {found[0][0]:.0f} Hz off. Of the {len(lobe)} lines of its code from {lobe[0]} to {lobe[-1]} kHz:")
    for f, n in zip(tones, ours):
        own = " ".join(f"{along(s, t)[list(lines).index(n)]:.1f}" for s, t in zip(scans, found[0][5]))
        print(f"  tone at {f / 1e6:.6f} MHz is line {n}, " + (f"number {rank.index(n) + 1} in brightness" if n in rank else "outside") + f"; its own S/N in each scan: {own}")


main()
