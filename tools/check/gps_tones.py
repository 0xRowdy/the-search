"""How often does the program take a tone for a line of a GPS satellite by mistake (docs/research/11-tones-from-gps.md)? Adds SIMULATED steady
tones to cuts of real scans, in the scans of the target only, and counts what the program says of them. Shares no code with it.

    pip install numpy sgp4==2.27
    python3 -I gps_tones.py put CUTS OUT ORBITS.txt WHERE SEED [APART]
WHERE is `random`: any place and drift, or `line`: on a line of a satellite that was up, moving as it moves, or `loud`: the same with one to three
neighbours 10 to 100 times louder, up to 127 lines away, or `bright`: like `line` within 1.1 MHz of 1575.42 MHz, where satellites are strongest. CUTS holds scan0.fil to scan5.fil of a cadence that begins with the target, as gj447_cut.py makes them, ORBITS two-line elements of
days near them, APART the distance of the tones in Hz, for a smaller sample. Then
    the-search radio --json --simulated OUT/scan0.fil CUTS/scan1.fil OUT/scan2.fil CUTS/scan3.fil OUT/scan4.fil CUTS/scan5.fil > OUT/report.json
    python3 -I gps_tones.py count OUT..."""
import json, re, struct, sys
import numpy as np

L1, LIGHT, KHZ = 1575.42e6, 299792458.0, 1000.0
LEVELS = [10, 15, 20, 30, 50]
# So far apart that the tones on lines of one satellite, of ten or more, are not among the lines that the program compares each other with.
APART = 11_000.0
GBT = np.array([882589.289, -4924872.368, 3943729.418]) / 1000   # km; PINT 1.1.1, observatories.json


def field(b, name, kind):
    return struct.unpack_from("<" + kind, b, b.index(name.encode()) + len(name))[0]


def moves(sat, mjd):
    """What the motion of a satellite multiplies a frequency by, and its height over the horizon in degrees."""
    _, r, v = sat.sgp4(2400000.5 + np.floor(mjd), mjd - np.floor(mjd))
    t = (mjd - 51544.5) / 36525
    turn = np.radians(((67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t) % 86400) / 240)
    spin = np.array([[np.cos(turn), np.sin(turn), 0], [-np.sin(turn), np.cos(turn), 0], [0, 0, 1]])
    r = spin @ np.array(r)
    v = spin @ np.array(v) - np.cross([0, 0, 7.292115e-5], r)
    away, up = r - GBT, GBT / [1, 1, 1 - 6.69437999014e-3]
    far = np.linalg.norm(away)
    return 1 - (v @ away) / far * 1000 / LIGHT, np.degrees(np.arcsin(away @ up / far / np.linalg.norm(up)))


def put(cuts, out, orbits, where, seed, apart=APART):
    from sgp4.api import Satrec
    rng = np.random.default_rng(seed)
    files = [bytearray(open(f"{cuts}/scan{scan}.fil", "rb").read()) for scan in (0, 2, 4)]
    start = field(files[0], "tstart", "d")
    end = field(files[2], "tstart", "d") + 300 / 86400
    n, fch1, foff = field(files[0], "nchans", "i"), field(files[0], "fch1", "d") * 1e6, field(files[0], "foff", "d") * 1e6
    low, high = (L1 - 1.1e6, L1 + 1.1e6) if where == "bright" else (fch1 + n * foff + 3e5, fch1 - 3e5)
    l = open(orbits).read().splitlines()
    sats = [Satrec.twoline2rv(l[i + 1], l[i + 2]) for i in range(0, len(l) - 2, 3)]
    sats = [s for s in sats if moves(s, start)[1] > 0 and moves(s, end)[1] > 0]
    tones, louder = [], []
    for k, f in enumerate(np.arange(low, high, apart) + rng.uniform(0, apart)):
        level = LEVELS[(k // len(sats) + seed) % len(LEVELS)]
        drift = (rng.uniform(0.01, 0.16) if k % 2 else rng.uniform(0.16, 3.9)) * rng.choice([-1, 1])
        sat, line = (None, 0) if where == "random" else (sats[k % len(sats)], round((f - L1) / KHZ))
        tones.append((level, f + rng.uniform(-3e3, 3e3), drift, sat, line))
        if where != "loud": continue
        for i in range(1 + k % 3):
            side = line + int(rng.integers(1, 128)) * int(rng.choice([-1, 1]))
            louder.append((level * 10 ** rng.uniform(1, 2), 0.0, 0.0, sat, side))
    truth = []
    for b in files:
        t0, tsamp = field(b, "tstart", "d"), field(b, "tsamp", "d")
        power = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        rows = len(power)
        parts = (np.arange(rows * 8) + 0.5) / 8   # it moves while a spectrum is taken
        each = np.array([moves(s, t0 + tsamp * x / 86400)[0] for s in sats for x in (0, rows / 2, rows)]).reshape(-1, 3)
        for i, (level, f, drift, sat, line) in enumerate(tones + louder):
            since = (t0 - start) * 86400 + parts * tsamp
            if sat is None: hz = f + drift * since
            else:   # the motion over five minutes is a parabola to far better than a channel
                hz = (L1 + line * KHZ) * np.polyval(np.polyfit([0, rows / 2, rows], each[sats.index(sat)], 2), parts)
            at = np.round((hz - fch1) / foff).astype(int)
            # Noise scatters by 1 / sqrt(2 * time * width) of itself: two polarisations are added up (Lebofsky et al. 2019, arXiv:1906.07391).
            one = level * np.sqrt(rows) / rows * np.median(power[:, at[0] - 3000:at[0] + 3000]) / np.sqrt(2 * tsamp * abs(foff))
            np.add.at(power, (np.arange(rows * 8) // 8, at), one / 8)
            if b is files[0] and i < len(tones): truth.append((level, float(hz[rows * 4]), rows / 2 * tsamp))
    for scan, b in zip((0, 2, 4), files): open(f"{out}/scan{scan}.fil", "wb").write(b)
    json.dump([where, truth], open(f"{out}/tones.json", "w"))


def limit(k, n):
    """The largest share that would give at most k of n in 1 case of 20 (Clopper and Pearson 1934)."""
    from math import comb
    low, high = k / n, 1.0
    for _ in range(60):
        p = (low + high) / 2
        if sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)) > 0.05: low = p
        else: high = p
    return high


def count(folders):
    total = {}
    for folder in folders:
        where, tones = json.load(open(f"{folder}/tones.json"))
        said = []
        for d in json.load(open(f"{folder}/report.json"))["report"]["detections"]:
            mhz, rate = re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups()
            said.append((float(mhz) * 1e6, float(rate), {c["name"] for c in d["checks"] if c["outcome"] == "Explained"}))
        hz, rate = np.array([x[0] for x in said]), np.array([x[1] for x in said])
        for level, f, t in tones:
            off = np.abs(hz + rate * t - f)
            near = off.argmin() if len(off) else 0
            for key in ((where, level), (where, "all")):
                c = total.setdefault(key, [0, 0, 0, 0, 0])
                c[0] += 1
                if not len(off) or off[near] > 15: continue
                why = said[near][2]
                c[1] += 1
                c[2] += bool(why - {"known-transmitters"})
                c[3] += "known-transmitters" in why
                c[4] += why == {"known-transmitters"}
    for (where, level), (n, found, others, gps, only) in total.items():
        print(f"{where:7s} S/N {level!s:3s}: {n:5d} put in, {found:5d} found, {others:4d} explained by other checks, {gps:3d} by a satellite. Of the {found - others:4d} that nothing else explains {only:3d} by a satellite, 95% limit {100 * limit(only, found - others) if found > others else 100:.2f}%")


if __name__ == "__main__":
    if sys.argv[1] == "put": put(*sys.argv[2:6], int(sys.argv[6]), *map(float, sys.argv[7:]))
    else: count(sys.argv[2:])
