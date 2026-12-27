"""How often does the check of docs/research/07-satellites-overhead.md blame a steady tone on a satellite? Adds SIMULATED
tones to cuts of the real scans (gj447_cut.py), in the scans of the target only, and counts what the program says of them.

    pip install numpy
    python3 -I add_tones.py put CUTS OUT SNR SEED     240 tones in Iridium's band; half drift by less than 0.16 Hz/s
    the-search radio --json --simulated OUT/scan0.fil CUTS/scan1.fil OUT/scan2.fil CUTS/scan3.fil OUT/scan4.fil CUTS/scan5.fil > OUT/report.json
    python3 -I add_tones.py count OUT..."""
import json, re, struct, sys
import numpy as np

TONES, SLOW = 240, 0.16


def field(b, name, kind):
    at = b.index(name.encode()) + len(name)
    return struct.unpack_from("<" + kind, b, at)[0]


def put(cuts, out, snr, seed):
    rng = np.random.default_rng(seed)
    hz = np.linspace(1617.8e6, 1626.4e6, TONES) + rng.uniform(-15e3, 15e3, TONES)
    fast = np.arange(TONES) % 2 == 1
    drift = np.where(fast, rng.uniform(SLOW, 3.9, TONES), rng.uniform(0.01, SLOW, TONES)) * rng.choice([-1, 1], TONES)
    start = None
    for scan in (0, 2, 4):
        b = bytearray(open(f"{cuts}/scan{scan}.fil", "rb").read())
        n, tsamp = field(b, "nchans", "i"), field(b, "tsamp", "d")
        fch1, foff = field(b, "fch1", "d") * 1e6, field(b, "foff", "d") * 1e6
        start = start or field(b, "tstart", "d")
        since = (field(b, "tstart", "d") - start) * 86400
        power = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        rows = len(power)
        for f, d in zip(hz, drift):
            at = int((f - fch1) / foff)
            # Noise scatters by 1 / sqrt(time * width) of itself.
            each = snr / np.sqrt(rows) * np.median(power[:, at - 3000:at + 3000]) / np.sqrt(tsamp * abs(foff))
            for row in range(rows):
                for part in np.arange(8) / 8:  # it moves while a spectrum is taken
                    power[row, round((f + d * (since + (row + part) * tsamp) - fch1) / foff)] += each / 8
        open(f"{out}/scan{scan}.fil", "wb").write(b)
    json.dump([snr, hz.tolist(), drift.tolist()], open(f"{out}/tones.json", "w"))


def count(folders):
    total = {}
    for folder in folders:
        snr, hz, drift = json.load(open(f"{folder}/tones.json"))
        found = []
        for d in json.load(open(f"{folder}/report.json"))["report"]["detections"]:
            mhz, rate = re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups()
            found.append((float(mhz) * 1e6, float(rate), {c["name"] for c in d["checks"] if c["outcome"] == "Explained"}))
        for f, d in zip(hz, drift):
            n = total.setdefault((snr, "slow" if abs(d) < SLOW else "fast"), [0, 0, 0, 0])
            n[0] += 1
            near = [x for x in found if abs(x[0] - f) < 40 and abs(x[1] - d) < 0.1]
            if not near: continue
            why = min(near, key=lambda x: abs(x[0] - f))[2]
            n[1] += 1
            n[2] += bool(why - {"known-transmitters"})
            n[3] += why == {"known-transmitters"}
    for (snr, kind), n in sorted(total.items()):
        print(f"S/N {snr:g}, {kind}: {n[0]} put in, {n[1]} found, {n[2]} explained by other checks, {n[3]} of the other {n[1] - n[2]} by satellites")


if sys.argv[1] == "put": put(sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]))
else: count(sys.argv[2:])
