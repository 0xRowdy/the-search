"""How often does the check `echo-in-the-recorder` take a tone for an echo that is none? Adds SIMULATED tones to whole coarse channels cut from real
scans, in the scans of the target only, and counts what the program says of them. Shares no code with the program.

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I echo_tones.py cut SCANS OUT FIRST      SCANS holds the six files of a search. Coarse channels FIRST and the next two, from the top of the file:
                                                      with fewer the program does not know where they begin
    python3 -I echo_tones.py put OUT WITH SEED        100 tones in the first two: 80 within 0.4 MHz of their outer borders, whose echoes come from the
                                                      other of the two, and 20 farther from any border
    the-search radio --json --simulated WITH/0.fil OUT/1.fil WITH/2.fil OUT/3.fil WITH/4.fil OUT/5.fil > WITH/report.json
    python3 -I echo_tones.py count WITH...
Breakthrough Listen states no licence for its data, so do not pass the cuts on."""
import glob, json, os, re, struct, sys
from collections import Counter
import numpy as np

MHZ = 187.5 / 64                         # of a coarse channel
LEVELS = (5.5, 9.0, 11.0, 14.0, 20.0)    # S/N in each scan. The first is one that only the sum of three shows: there it has 9.5


def cut(scans, out, first):
    import h5py, hdf5plugin
    os.makedirs(out, exist_ok=True)
    text = lambda t: struct.pack("<i", len(t)) + t.encode()
    paths = sorted(glob.glob(scans + "/*.h5"))
    assert len(paths) == 6, paths
    for i, path in enumerate(paths):
        with h5py.File(path, "r") as f:
            d, a = f["data"], f["data"].attrs
            coarse = round(MHZ / abs(a["foff"]))
            assert d.shape[2] % coarse == 0 and abs(coarse * abs(a["foff"]) - MHZ) < 1e-8
            name = a["source_name"]
            head = text("HEADER_START") + text("source_name") + text(name.decode() if isinstance(name, bytes) else str(name))
            head += text("telescope_id") + struct.pack("<i", int(a["telescope_id"]))
            for k, v in (("tstart", a["tstart"]), ("tsamp", a["tsamp"]), ("fch1", a["fch1"] + a["foff"] * coarse * first), ("foff", a["foff"])):
                head += text(k) + struct.pack("<d", float(v))
            head += text("nchans") + struct.pack("<i", 3 * coarse) + text("nbits") + struct.pack("<i", 32) + text("HEADER_END")
            with open(f"{out}/{i}.fil", "wb") as o:
                o.write(head)
                for row in range(d.shape[0]): o.write(d[row, 0, coarse * first:coarse * (first + 3)].astype("<f4").tobytes())


def field(b, name, kind): return struct.unpack_from("<" + kind, b, b.index(name.encode()) + len(name))[0]


def put(out, there, seed):
    rng = np.random.default_rng(seed)
    os.makedirs(there, exist_ok=True)
    files = [bytearray(open(f"{out}/{scan}.fil", "rb").read()) for scan in (0, 2, 4)]
    n, fch1, foff, tsamp = field(files[0], "nchans", "i"), field(files[0], "fch1", "d") * 1e6, field(files[0], "foff", "d") * 1e6, field(files[0], "tsamp", "d")
    coarse = n // 3
    near = rng.permutation(np.linspace(-0.395e6, 0.395e6, 80)) + rng.uniform(-500, 500, 80)     # Hz from the first border, or before the third
    far = rng.integers(0, 2, 20) * coarse * abs(foff) + rng.uniform(0.45e6, MHZ * 1e6 - 0.45e6, 20)
    away = np.r_[near, np.minimum(far % (MHZ * 1e6), MHZ * 1e6 - far % (MHZ * 1e6))]
    hz = fch1 + np.sign(foff) * np.r_[np.where(near > 0, near, 2 * coarse * abs(foff) + near), far]
    drift, snr = rng.uniform(-3.9, 3.9, 100), np.resize(LEVELS, 100)
    start = field(files[0], "tstart", "d")
    for scan, b in zip((0, 2, 4), files):
        since = (field(b, "tstart", "d") - start) * 86400
        power = np.frombuffer(b, "<f4", offset=b.index(b"HEADER_END") + 10).reshape(-1, n)
        rows = len(power)
        for f, d, s in zip(hz, drift, snr):
            at = min(max(int((f + d * since - fch1) / foff), 3000), n - 3000)
            # Noise scatters by 1 / sqrt(2 * time * width) of itself: two polarisations are added up (Lebofsky et al. 2019, arXiv:1906.07391).
            # The program adds up as many channels as a tone crosses during one spectrum, and their noise.
            wide = max(1, np.ceil(abs(d) * tsamp / abs(foff)))
            each = s * np.sqrt(wide / rows) * np.median(power[:, at - 3000:at + 3000]) / np.sqrt(2 * tsamp * abs(foff))
            # One channel in each spectrum, on the straight path that the program follows, so that S/N is what is put in.
            for row in range(rows):
                c = round((f + d * (since + row * tsamp) - fch1) / foff)
                if 0 <= c < n: power[row, c] += each
        open(f"{there}/{scan}.fil", "wb").write(b)
    json.dump([(away / 1e3).tolist(), hz.tolist(), drift.tolist(), snr.tolist(), abs(foff)], open(f"{there}/tones.json", "w"))


def count(folders):
    said, wrong = {}, []
    for folder in folders:
        away, hz, drift, snr, width = json.load(open(f"{folder}/tones.json"))
        found = []
        for d in json.load(open(f"{folder}/report.json"))["report"]["detections"]:
            mhz, rate = re.search(r"at ([\d.]+) MHz drifting by (-?[\d.]+)", d["summary"]).groups()
            c = [c for c in d["checks"] if c["name"] == "echo-in-the-recorder"][0]
            found.append((float(mhz) * 1e6, float(rate), c["outcome"] if isinstance(c["outcome"], str) else "NotRun", d["summary"], c["detail"]))
        for a, f, d, s in zip(away, hz, drift, snr):
            near = [x for x in found if abs(x[0] - f) < 12 * width and abs(x[1] - d) < 0.15]
            where = "farther away" if abs(a) > 400 else "within 60 kHz" if abs(a) < 60 else "60 to 160 kHz" if abs(a) < 160 else "160 to 400 kHz"
            n = said.setdefault((where, s), Counter())
            n["put in"] += 1
            if not near: continue
            best = min(near, key=lambda x: abs(x[0] - f))
            n["found"] += 1
            n[best[2]] += 1
            if best[2] == "Explained": wrong.append(f"{folder}, {a:+.0f} kHz: {best[3]}\n    {best[4]}")
    print("SIMULATED tones by their distance from the nearest border and their S/N in each scan")
    for where in ("within 60 kHz", "60 to 160 kHz", "160 to 400 kHz", "farther away"):
        for s in LEVELS:
            n = said.get((where, s), Counter())
            print(f"{where:>15}, S/N {s:4}: {n['put in']:4} put in, {n['found']:4} found, {n['Explained']:3} called echoes, {n['NotRun']:3} left open")
    print("\n".join(wrong))


if sys.argv[1] == "cut": cut(sys.argv[2], sys.argv[3], int(sys.argv[4]))
if sys.argv[1] == "put": put(sys.argv[2], sys.argv[3], int(sys.argv[4]))
if sys.argv[1] == "count": count(sys.argv[2:])
