"""How often does interference that goes on and off by itself pass for a tone from the target, and what does the check
`false-alarms-nearby` do about it (docs/adr/0005)? Writes SIMULATED cadences T o T o T o at 1420 MHz, runs the program on
them, and compares its counts with what was put in.

    pip install numpy
    python3 -I false_alarms.py PROGRAM FOLDER EXPECTED CADENCES SEED

Each cadence has 64 * EXPECTED drifting lines. A line is on in half of the scans, at random, whatever the telescope does, so it is
on in just the three of the target once in 64 times, and on in just the other three as often. FOLDER is emptied again."""
import json, math, os, re, struct, subprocess, sys
import numpy as np

ROWS, WIDTH, TSAMP, FOFF, LAST = 16, 1 << 16, 18.253611, 2.7939677e-6, 15
SNR = 60


def text(s): return struct.pack("<i", len(s)) + s.encode()


def write(path, power, after):
    head = text("HEADER_START") + text("source_name") + text("TARGET" if int(after / 320) % 2 == 0 else "OTHER")
    for k, v in [("tstart", 59000 + after / 86400), ("tsamp", TSAMP), ("fch1", 1420.0), ("foff", FOFF)]: head += text(k) + struct.pack("<d", v)
    for k, v in [("nchans", WIDTH), ("nbits", 32)]: head += text(k) + struct.pack("<i", v)
    with open(path, "wb") as f: f.write(head + text("HEADER_END") + power.astype("<f4").tobytes())


def one(program, folder, lines, rng):
    """The tones put in only on the target and only elsewhere, and for each tone the program calls quiet elsewhere the verdict
    and both counts of the check."""
    apart = WIDTH // (lines + 1)
    chan = apart * (np.arange(lines) + 1) + rng.integers(-apart // 8, apart // 8 + 1, lines)
    steps = rng.integers(4, 13, lines) * rng.choice([-1, 1], lines)
    there = rng.random((lines, 6)) < 0.5
    paths = [f"{folder}/{i}.fil" for i in range(6)]
    for i, path in enumerate(paths):
        power = rng.normal(1000, 30, (ROWS, WIDTH))
        for t in range(ROWS):
            at = np.rint(chan + steps * (320 * i / (LAST * TSAMP) + t / LAST)).astype(int)
            power[t, at[there[:, i]]] += SNR * 30 / math.sqrt(ROWS)
        write(path, power, 320.0 * i)
    report = json.loads(subprocess.run([program, "radio", "--json", "--simulated"] + paths, check=True, capture_output=True).stdout)["report"]
    for p in paths: os.remove(p)
    on = np.arange(6) % 2 == 0
    said = []
    for d in report["detections"]:
        c = {x["name"]: x for x in d["checks"]}
        if c["off-source"]["outcome"] != "Survived": continue
        near = c["false-alarms-nearby"]
        said.append((near["outcome"] == "Survived", *map(int, re.search(r"target: (\d+)\. .*elsewhere: (\d+)\.", near["detail"]).groups())))
    return int((there == on).all(1).sum()), int((there == ~on).all(1).sum()), said


if __name__ == "__main__":
    program, folder, mean, cadences, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    rng = np.random.default_rng(seed)
    put, back, passed, kept, same = [0, 0], [0, 0], 0, 0, 0
    for _ in range(cadences):
        here, there, said = one(program, folder, round(64 * mean), rng)
        put[0] += here; put[1] += there
        back[0] += len(said)
        passed += bool(said)
        kept += any(s[0] for s in said)
        if said: back[1] += said[0][2]; same += said[0][1:] == (here, there)
    print(json.dumps(dict(expected=mean, cadences=cadences, seed=seed, only_target=put[0], only_elsewhere=put[1], found_target=back[0],
                          cadences_with_one=passed, still_survived=kept, counts_as_put_in=same, elsewhere_counted=back[1])))
