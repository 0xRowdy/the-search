"""How far does a perfect tone get in real scans? Adds SIMULATED tones to the scans of the target only, spread evenly over the band, and counts what
the program says of each. For docs/research/18.

    pip install h5py==3.16.0 hdf5plugin==7.1.0 numpy
    python3 -I perfect_tones.py put IN OUT TONES SNR SEED      IN holds scan0 to scan5, as .h5 or as .fil (gj447_cut.py). Drifts are 0.03 to 3.8 Hz/s
    the-search radio --json --simulated OUT/scan?.fil > OUT/report.json
    python3 -I perfect_tones.py count OUT"""
import collections, json, os, re, struct, sys
import numpy as np


def text(s): return struct.pack("<i", len(s)) + s.encode()


def field(b, name, kind):
    at = b.index(name.encode()) + len(name)
    return struct.unpack_from("<" + kind, b, at)[0]


def packed(x):
    """SIGPROC's digits: 12.5 degrees or hours are 123000.0."""
    whole = int(abs(x)); minutes = (abs(x) - whole) * 60
    return float(np.copysign(whole * 1e4 + int(minutes) * 100 + (minutes - int(minutes)) * 60, x))


def read(path):
    if os.path.exists(path + ".fil"): return bytearray(open(path + ".fil", "rb").read())
    import h5py, hdf5plugin  # the second reads the compression
    d = h5py.File(path + ".h5", "r")["data"]
    a = {k: np.ravel(v)[0] for k, v in d.attrs.items()}
    name = a["source_name"]
    head = text("HEADER_START") + text("source_name") + text(name.decode() if isinstance(name, bytes) else str(name))
    for k, v in [("src_raj", packed(a["src_raj"])), ("src_dej", packed(a["src_dej"])), *((k, a[k]) for k in ("tstart", "tsamp", "fch1", "foff"))]: head += text(k) + struct.pack("<d", v)
    for k, v in [("telescope_id", a["telescope_id"]), ("nchans", d.shape[2]), ("nbits", 32), ("nifs", 1)]: head += text(k) + struct.pack("<i", int(v))
    return bytearray(head + text("HEADER_END") + d[:, 0, :].astype("<f4").tobytes())


def put(src, out, tones, snr, seed):
    os.makedirs(out, exist_ok=True)
    rng, start, hz = np.random.default_rng(seed), None, None
    for scan in range(6):
        b = read(f"{src}/scan{scan}")
        n, tsamp, fch1, foff = field(b, "nchans", "i"), field(b, "tsamp", "d"), field(b, "fch1", "d") * 1e6, field(b, "foff", "d") * 1e6
        if start is None:
            start = field(b, "tstart", "d")
            hz = fch1 + foff * n * (np.arange(tones) + 0.5 + rng.uniform(-.2, .2, tones)) / tones
            drift = np.exp(rng.uniform(np.log(.03), np.log(3.8), tones)) * rng.choice([-1, 1], tones)
        since = (field(b, "tstart", "d") - start) * 86400
        power = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        for f, d in zip(hz, drift) if scan % 2 == 0 else ():
            at = int((f - fch1) / foff)
            near = power[:, max(at - 2000, 0):at + 2000]
            each = snr / np.sqrt(len(power)) * 1.4826 * np.median(abs(near - np.median(near)))  # of the noise in one spectrum
            for row in range(len(power)):
                for part in (np.arange(20) + .5) / 20:  # it moves while a spectrum is taken
                    power[row, round((f + d * (since + (row + part) * tsamp) - fch1) / foff)] += each / 20
        open(f"{out}/scan{scan}.fil", "wb").write(b)
    json.dump([hz.tolist(), drift.tolist()], open(f"{out}/tones.json", "w"))


def count(out):
    hz, drift = json.load(open(f"{out}/tones.json"))
    j = json.load(open(f"{out}/report.json"))
    found = []
    for d, status in zip(j["report"]["detections"], j["statuses"]):
        mhz, rate = map(float, re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups())
        found.append((mhz * 1e6, rate, status, d["checks"]))
    held, statuses, lost = collections.Counter(), collections.Counter(), []
    for f, d in zip(hz, drift):
        near = [x for x in found if abs(x[0] - f) < 40 and abs(x[1] - d) < .1 + .05 * abs(d)]
        if not near: lost.append(f"{f / 1e6:.4f} MHz, {d:.2f} Hz/s"); continue
        _, _, status, checks = min(near, key=lambda x: abs(x[0] - f))
        statuses[status] += 1
        for c in checks:
            o = c["outcome"]
            if o != "Survived": held[c["name"], o if isinstance(o, str) else "NotRun: " + re.sub(r"[\d.]+", "#", o["NotRun"]["why"])] += 1
    print(len(hz), "put in,", sum(statuses.values()), "listed:", dict(statuses), "; not listed:", lost)
    for (name, how), n in held.most_common(): print("  ", n, name, "-", how)
    print("  not put in by us:", len(found) - sum(statuses.values()))


if sys.argv[1] == "put": put(sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]))
else: count(sys.argv[2])
