"""Does the search follow a tone that bends as much as the turning Earth can bend it, wherever it lies in L band? For issue 210 and docs/adr/0004. Shares no code with the program.

    pip install numpy==2.4.0
    python3 -I tools/check/bent_tones.py THE-SEARCH five 1026,1475,1926 11,12,13       three minutes
    python3 -I tools/check/bent_tones.py THE-SEARCH thirty 1026,1475,1926 11,12,13     ten minutes
    python3 -I tools/check/bent_tones.py THE-SEARCH thirty 1026,1475,1926 11,12,13 0.7845

THE-SEARCH is the program. For each frequency in MHz and each seed it records six SIMULATED scans, asks the program, says how many of the 129 SIMULATED tones it followed,
and deletes the scans. `five`: scans of five minutes, as far apart as those of Wolf 359 (Green Bank, 2016). `thirty`: scans of thirty minutes. The program says how fast a
drift it searched for. In long scans that is less than some of these tones have, so those that stay within it in the middle of each scan are counted by themselves too.

A tone is in the three scans of the target. It would have S/N 40 in each if it stood still in the middle of a channel. It begins with a random drift of up to 0.71 Hz/s, and
bends by the most that the Earth can do for a telescope and a star on the equator, spin^3 * radius * f / c (IERS Conventions 2010, tables 1.2 and 1.1), or by the share of it
that is given last. 0.7845 is the most at Green Bank, which is that share of the radius away from the Earth's axis (`Telescope.numbered` in satellites/view.blood). Its power goes
to the channels that it crosses, by the time that it spends there and with the spill of a plain Fourier transform.

The numbers "before" in the note are from a build of commit 3699033 that takes 1475.09765625 MHz, the middle of Green Bank's L-band files, for the middle of these files too."""
import json, os, re, struct, subprocess, sys, tempfile
import numpy as np

CHANNELS, WIDTH, TSAMP, DRAWS = 1 << 19, 2.835503418452676, 17.986224128, 102  # Hz, s, and how many squares a sample of noise is the mean of
SCANS = {"five": (16, (0, 342, 684, 1027, 1369, 1717)), "thirty": (100, (0, 1900, 3800, 5700, 7600, 9500))}  # spectra, and seconds from the first start


def word(s): return struct.pack("<i", len(s)) + s.encode()


def record(folder, mhz, rows, starts, seed, share):
    """Writes the scans. Returns where the tones begin, MHz, and the drift of each in the middle of that scan of the target in which it is fastest, Hz/s."""
    r = np.random.default_rng(seed)
    at = np.arange(6000, CHANNELS - 6000, 4000); at = at + r.uniform(0, 100, len(at))
    drift = r.uniform(-0.25, 0.25, len(at))  # channels per second
    bend = share * 7.292115e-5**3 * 6378136.6 / 299792458.0 * mhz * 1e6 / WIDTH * r.choice([-1, 1], len(at))
    for scan, start in enumerate(starts):
        x = r.chisquare(DRAWS, (rows, CHANNELS)) / DRAWS
        if scan % 2 == 0:
            for row in range(rows):
                for part in range(40):
                    t = start + (row + part / 40) * TSAMP; place = at + drift * t + 0.5 * bend * t * t; low = np.floor(place).astype(int)
                    for d in range(-3, 5): np.add.at(x[row], low + d, 40.0 * np.sqrt(2 / DRAWS / rows) / 40 * np.sinc(place - low - d) ** 2)
        head = word("HEADER_START") + word("source_name") + word("SIMULATED" if scan % 2 == 0 else f"SIMULATED-OFF{scan}")
        for k, v in (("telescope_id", 6), ("nbits", 32), ("nchans", CHANNELS)): head += word(k) + struct.pack("<i", v)
        for k, v in (("tstart", 57532.0 + start / 86400), ("tsamp", TSAMP), ("fch1", mhz), ("foff", -WIDTH * 1e-6), ("src_raj", 1e5), ("src_dej", 7e4 + 2e4 * scan)): head += word(k) + struct.pack("<d", v)
        with open(f"{folder}/{scan}.fil", "wb") as o: o.write(head + word("HEADER_END") + (1000 * x).astype("<f4").tobytes())
    middles = [s + rows * TSAMP / 2 for s in starts[::2]]
    return mhz - at * WIDTH * 1e-6, np.max([abs(drift + bend * t) for t in middles], axis=0) * WIDTH


for mhz in map(float, sys.argv[3].split(",")):
    for seed in map(int, sys.argv[4].split(",")):
        with tempfile.TemporaryDirectory() as folder:
            tones, fastest = record(folder, mhz, *SCANS[sys.argv[2]], seed, float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
            out = subprocess.run([os.path.abspath(sys.argv[1]), "radio", "--json", "--simulated", *(f"{folder}/{i}.fil" for i in range(6))], capture_output=True, text=True, check=True).stdout
        report = json.loads(out)["report"]
        limit = float(re.search(r"tones drifting up to ([\d.]+) Hz/s", report["searched"])[1])
        seen = [float(m[1]) for x in report["detections"] if (m := re.match(r"A tone at ([\d.]+) MHz", x["summary"]))]
        followed = np.array([any(abs(f - t) < 40e-6 for f in seen) for t in tones])
        print(f"{sys.argv[2]}, {mhz:g} MHz, seed {seed}: {followed.sum()} of {len(tones)} SIMULATED tones followed; {(followed & (fastest <= limit)).sum()} of the {(fastest <= limit).sum()} that drift by {limit:g} Hz/s at most", flush=True)
