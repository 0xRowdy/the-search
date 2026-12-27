"""How often does the check of docs/research/07-satellites-overhead.md blame a tone on a satellite? Adds SIMULATED tones
to cuts of the real scans (gj447_cut.py), in the scans of the target only, and counts what the program says of them.

    pip install numpy
    python3 -I add_tones.py put CUTS OUT SNR SEED [WHEN]     240 tones in Iridium's band; half drift by less than 0.16 Hz/s
WHEN is `always`, or `random`: in 1 to 8 of the 16 spectra, or `bursts`: in 1 to 8 of those in which the tone is within 17.5 kHz of
the centre of a burst shaped as Iridium's. SNR is that of a scan, whenever the tone is on. Then
    the-search radio --json --simulated OUT/scan0.fil CUTS/scan1.fil OUT/scan2.fil CUTS/scan3.fil OUT/scan4.fil CUTS/scan5.fil > OUT/report.json
    python3 -I add_tones.py count OUT..."""
import json, re, struct, sys
import numpy as np

TONES, SLOW = 240, 0.16


def field(b, name, kind):
    at = b.index(name.encode()) + len(name)
    return struct.unpack_from("<" + kind, b, at)[0]


def in_bursts(spectrum, at, width):
    """Whether channel `at` lies in a burst: the measurement of radio/overhead.blood, in bins of 64 channels."""
    step = 64 * width
    x = np.arange(-int(1e6 / 48 / step), int(1e6 / 48 / step) + 1) * step
    shape = 0.5 * (1 + np.cos(np.pi * np.clip((abs(x) - 7500) / 10000, 0, 1)))
    shape -= shape.mean()
    reach = int(17500 / step)
    half = len(x) // 2 + reach
    bins = spectrum[at - half * 64 - 32:at + half * 64 + 32].reshape(-1, 64).mean(1)
    fit = np.correlate(np.log(bins), shape / (shape ** 2).sum(), "valid")
    return fit.max() >= 0.1 and 0 < fit.argmax() < 2 * reach


def put(cuts, out, snr, seed, when="always"):
    rng = np.random.default_rng(seed)
    hz = np.linspace(1617.8e6, 1626.4e6, TONES) + rng.uniform(-15e3, 15e3, TONES)
    fast = np.arange(TONES) % 2 == 1
    drift = np.where(fast, rng.uniform(SLOW, 3.9, TONES), rng.uniform(0.01, SLOW, TONES)) * rng.choice([-1, 1], TONES)
    files = [bytearray(open(f"{cuts}/scan{scan}.fil", "rb").read()) for scan in (0, 2, 4)]
    start = field(files[0], "tstart", "d")
    on = []
    for b in files:
        n, tsamp = field(b, "nchans", "i"), field(b, "tsamp", "d")
        fch1, foff = field(b, "fch1", "d") * 1e6, field(b, "foff", "d") * 1e6
        since = (field(b, "tstart", "d") - start) * 86400
        clean = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        spectra = np.arange(len(clean))
        at = lambda f, d, row: int((f + d * (since + (row + 0.5) * tsamp) - fch1) / foff)
        can = [[row for row in spectra if when != "bursts" or in_bursts(clean[row], at(f, d, row), abs(foff))] for f, d in zip(hz, drift)]
        on.append([c if when == "always" or not c else rng.choice(c, min(len(c), rng.integers(1, 9)), replace=False) for c in can])
    there = [k for k in range(TONES) if all(len(x[k]) for x in on)]
    for scan, b, spectra in zip((0, 2, 4), files, on):
        n, tsamp = field(b, "nchans", "i"), field(b, "tsamp", "d")
        fch1, foff = field(b, "fch1", "d") * 1e6, field(b, "foff", "d") * 1e6
        since = (field(b, "tstart", "d") - start) * 86400
        power = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        rows = len(power)
        for k in there:
            f, d = hz[k], drift[k]
            at = int((f - fch1) / foff)
            # Noise scatters by 1 / sqrt(2 * time * width) of itself: these files add up two polarisations (Lebofsky et al. 2019,
            # arXiv:1906.07391). Measured in the six cuts: 0.100, and this is 0.099.
            each = snr * np.sqrt(rows) / len(spectra[k]) * np.median(power[:, at - 3000:at + 3000]) / np.sqrt(2 * tsamp * abs(foff))
            for row in spectra[k]:
                for part in np.arange(8) / 8:  # it moves while a spectrum is taken
                    power[row, round((f + d * (since + (row + part) * tsamp) - fch1) / foff)] += each / 8
        open(f"{out}/scan{scan}.fil", "wb").write(b)
    middle = [(np.mean(on[0][k]) + 0.5) * field(files[0], "tsamp", "d") for k in there]
    json.dump([f"S/N {snr:g}, {when}", hz[there].tolist(), drift[there].tolist(), middle], open(f"{out}/tones.json", "w"))


def count(folders):
    total = {}
    for folder in folders:
        kind, hz, drift, middle = json.load(open(f"{folder}/tones.json"))
        found = []
        for d in json.load(open(f"{folder}/report.json"))["report"]["detections"]:
            mhz, rate = re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups()
            found.append((float(mhz) * 1e6, float(rate), {c["name"] for c in d["checks"] if c["outcome"] == "Explained"}))
        for f, d, t in zip(hz, drift, middle):
            n = total.setdefault((kind, "slow" if abs(d) < SLOW else "fast"), [0, 0, 0, 0])
            n[0] += 1
            # Compared in the middle of when it is on in the first scan: a tone in few spectra tells little of its drift.
            off = lambda x: abs(x[0] + x[1] * t - f - d * t)
            near = [x for x in found if off(x) < 40]
            if not near: continue
            why = min(near, key=off)[2]
            n[1] += 1
            n[2] += bool(why - {"known-transmitters"})
            n[3] += why == {"known-transmitters"}
    for (kind, speed), n in sorted(total.items()):
        print(f"{kind}, {speed}: {n[0]} put in, {n[1]} found, {n[2]} explained by other checks, {n[3]} of the other {n[1] - n[2]} by satellites")


if sys.argv[1] == "put": put(sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), *sys.argv[6:])
else: count(sys.argv[2:])
