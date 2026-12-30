"""What did others find in the scans of the release results-2? (docs/research/12-what-others-found-in-the-same-scans.md)

    python3 -I published_hits.py lists FOLDER RADIO.json...      40 MB. The hits of Enriquez et al. 2017, the events of Price et al. 2020, the windows of Ma et al. 2023
    python3 -I published_hits.py archive FOLDER RADIO.json...    2.67 GB, once, 40 minutes. Every hit of Price et al. 2020. 62 MB stay in FOLDER, those of `lists` among them
    python3 -I published_hits.py flashes FOLDER RADIO.json...    75 MB, some minutes. The flash search doi:10.5281/zenodo.25506374
    python3 -I published_hits.py again FOLDER                    105 MB. The published hits of a crowded channel, made again from two scans

    python3 -I published_hits.py crowd FOLDER                    320 MB. The same around 1575.42 MHz in six scans
    python3 -I published_hits.py lines FOLDER RADIO.json...      0.7 GB. What stands in the scans where the lists leave a tone open. Needs what `archive` kept
    python3 -I published_hits.py orbits FOLDER RADIO.json...     0.02 MB. Which satellites have lines where the hits are. Needs what `archive` kept

    pip install numpy==2.5.5 pyarrow==27.0.0 h5py==3.16.0 hdf5plugin==7.1.0 sgp4==2.27      for all but the first two. Python 3.14: h5py has no wheel for 3.15

FOLDER keeps what was fetched. RADIO.json are radio-gj406.json, radio-gj411.json, radio-gj447.json, radio-gj699-l.json and radio-gj699-s.json
of https://github.com/0xRowdy/the-search/releases/tag/results-2. It shares no code with the program.

Of the 10.8 GB of hits it asks for the parts with our scans only. A web server sends a part of a file if asked for its bytes."""
import bisect, collections, csv, hashlib, http.client, importlib.util, io, json, math, os, random, re, statistics, struct, sys, tarfile, time, urllib.request, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor

ALL_HITS = "http://blpd0.ssl.berkeley.edu/lband2017/All_hits_turbo_seti.csv"  # 10,774,706,331 bytes, of 2017 April 19
PARTS = [("hits-gj406-gj447.csv", 2479084378, 2508071644, "eac9609784c33bc69c6df2a1756d7084083cd64e3d83501ba4b22506df70ed56"),
         ("hits-gj411.csv", 3641142898, 3651174420, "32f9b28809c55a123863df3990013e37c846d3b74cc6c5bc008756acca9e3056")]
EVENTS = [("lband2019_events.csv", "86ffab24a0725d2f6b5f722973b8a419ac3eeaa3208ac1f18dd0e1f92ac9dcda"),
          ("sband2019_events.csv", "37e7f97b41dedfcdfb00c96805aee2ae148b51ccc64a534a9ba034c31e3950df")]
MA = "https://raw.githubusercontent.com/PetchMa/ML_GBT_SETI/7b165930c03cfa4a0c6ab344aca2e0eb543dd783/GBT_pipeline/"
ORBITS = ("https://web.archive.org/web/20160529155151id_/http://celestrak.com:80/NORAD/elements/gps-ops.txt", "f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3")
GLONASS = {  # orbits of the days of the scans, and the frequency channel of the satellite, from the block SATELLITE/FREQUENCY_CHANNEL of files.igs.org/pub/station/general/igs_satellite_metadata.snx
    "57457_48006_GJ699_0003": ("20160310122843", "3f07fff818e95c306a783cb406cd3ac47120bc3b76a4439e0b00c19177cfc941", "COSMOS 2460 (732)", 3),
    "57532_03272_GJ447_0009": ("20160526185157", "b4ead959346290b1713484395ab61f2f5682aa379b0fd2324c2788709ae4e3bf", "COSMOS 2477 (745)", 5),
    "57542_84369_GJ411_0003": ("20160526185157", "b4ead959346290b1713484395ab61f2f5682aa379b0fd2324c2788709ae4e3bf", "COSMOS 2514 (751)", 4)}
WINDOWS = {"57532_01166_GJ406_0003": ("result_BLPC0/GJ406-93.csv", "f04a06e85249e52115e42ef6d861ec5022a5c85953be51cb38d5a589f7d0e377"),
           "57542_84369_GJ411_0003": ("result_BLPC0/GJ411-142.csv", "0b09fe500e0ce01ae544831407352bc092330d6e272fd0e4a058ead4df79506e"),
           "57532_03272_GJ447_0009": ("result_BLPC0/GJ447-94.csv", "4c714a4b704a6ac0798d865998c7bb2495e06db83c4ba1438d5a85a7209316e4"),
           "57457_48006_GJ699_0003": ("result_BLPC2/GJ699-1625.csv", "37b610cde6ca438f4898e4a3006a01e5af05597032013990c7d2897020101a8c")}
HITS_2020 = "https://zenodo.org/api/records/7600403/files/sband2019.tar.gz/content"  # it holds L band too, whatever its name says
HITS_2020_SIZE, HITS_2020_MD5 = 2667735955, "4f6bc082ca294ec4e3fb06a8bc3b0b45"  # as the archive gives them
HITS_2020_SHA = "6a7b1754356b922ee5927999483e7e1b953572fb1a137722382c18190f288486"  # as we read it
HIDDEN_2020 = 575  # channels, as HIDDEN below: no two hits of a coarse channel are nearer than 1630 Hz
FLASHES = "https://zenodo.org/api/records/25506374/files/freeze-t3.10e2e7.m2.6b01.zip/content"
FLASHES_SIZE = 497605060

# Channel width and time between spectra of the scans of GJ 406, 411 and 447, from their headers
WIDTH, TSAMP, ROWS = 2.835503418452676, 17.986224128, 16
STEP = WIDTH / ((ROWS - 1) * TSAMP)  # the drift that moves a line by one channel from the first spectrum to the last
LISTED = WIDTH / (ROWS * TSAMP)      # what turboSETI took it for until version 2.2.3
LOWER = 4e-6     # MHz. The hits' frequencies are this much below ours and those of Price et al. for one and the same line
NEAR = 30e-6     # MHz. Two entries nearer than this are one tone. The lines of GPS are about 40 Hz wide, a channel 3 Hz
HIDDEN = 287     # channels to each side of a hit in which their search kept no weaker one: `again` shows it
SHIFTS = [-7.37e-3, -5.71e-3, -3.63e-3, -2.29e-3, 2.71e-3, 3.37e-3, 5.29e-3, 6.83e-3]  # MHz, to see what fits by chance. None is near a whole kHz
_some = random.Random(1)
MOVES = [s for s in (_some.choice((-1, 1)) * _some.uniform(2e-3, 60e-3) for _ in range(125)) if 0.1 < abs(s) * 1e3 % 1 < 0.9][:100]  # MHz, the same where it costs little
FAR = [-.101, -.083, -.067, -.053, -.037, -.023, .023, .037, .053, .067, .083, .101]  # MHz, the same for the windows, which are 11.6 kHz wide


def ask(url, a=None, b=None):
    """The bytes a to b, b not included, or all."""
    for wait in (1, 3, 9, 30, 60, 60, 0):
        try:
            head = {"User-Agent": "curl/8"} | ({} if a is None else {"Range": f"bytes={a}-{b - 1}"})
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=90) as r:
                got = r.read()
                if a is not None and (r.status != 206 or len(got) != b - a): raise OSError(f"asked for {b - a} bytes, got {len(got)} with status {r.status}")
                return got
        except (OSError, http.client.HTTPException) as e:
            if not wait: raise e
            time.sleep(wait)


def side_by_side(url, a, b, each=2_000_000):
    with ThreadPoolExecutor(4) as pool: return b"".join(pool.map(lambda s: ask(url, s, min(s + each, b)), range(a, b, each)))


def kept(folder, name, sha, fetch):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        with open(path + ".part", "wb") as f: f.write(fetch())
        os.rename(path + ".part", path)
    with open(path, "rb") as f: data = f.read()
    assert hashlib.sha256(data).hexdigest() == sha, f"{path} is not what it was in December 2026"
    return data.decode()


def slope(listed, width=WIDTH, tsamp=TSAMP):
    """Hz/s. The old turboSETI took a line that moves by 15 b + j channels, 0 <= j < 16, for one that moves by 16 b + j."""
    b, j = divmod(round(abs(listed) / (width / (ROWS * tsamp))), ROWS)
    return math.copysign(((ROWS - 1) * b + j) * width / ((ROWS - 1) * tsamp), listed)


def scan_of(file): return file.split("_guppi_")[1].split(".")[0]
def seconds(scan): return int(scan.split("_")[1])


def hits(folder):
    """scan -> hits in order of frequency: MHz, Hz/s, S/N, Hz/s as listed"""
    out = collections.defaultdict(list)
    for name, a, b, sha in PARTS:
        for x in csv.reader(io.StringIO(kept(folder, name, sha, lambda: side_by_side(ALL_HITS, a, b)))):
            out[scan_of(x[5])].append((float(x[6]) + LOWER, slope(float(x[4])), float(x[15]), float(x[4])))
    for v in out.values(): v.sort()
    return out


def events(folder):
    """The events of our stars: star, scan, MHz, Hz/s as listed, S/N"""
    numbers = lambda s: [float(q) for q in re.findall(r"-?\d+\.?\d*", s)]
    out = []
    for name, sha in EVENTS:
        text = kept(folder, name, sha, lambda: ask("https://seti.berkeley.edu/listen2019/" + name))
        for r in csv.DictReader(io.StringIO(text)):
            if r["Source"] in ("GJ406", "GJ411", "GJ447", "GJ699"):
                out += [(r["Source"], scan_of(r["FileID"]), f, d, s) for f, d, s in zip(numbers(r["Freqs"]), numbers(r["DriftRates"]), numbers(r["SNR"]))]
    return out


Tone = collections.namedtuple("Tone", "mhz drift snr elsewhere")


def reports(paths):
    """scans in time order, the target first and then in turn, and the listed tones"""
    for p in paths:
        with open(p) as f: r = json.load(f)["report"]
        tones = []
        for d in r["detections"]:
            if d["summary"].startswith("Only in three"): continue  # too faint for one scan, and the lists have only what one scan shows
            f, v, s = map(float, re.match(r"A tone at ([\d.]+) MHz drifting by (-?[\d.]+) Hz/s, S/N ([\d.]+)", d["summary"]).groups())
            tones.append(Tone(f, v, s, next(c for c in d["checks"] if c["name"] == "off-source")["outcome"] == "Explained"))
        yield r["detections"][0]["target"]["name"], [scan_of(s["url"]) for s in r["sources"] if "_guppi_" in s["url"]], tones


def near(found, mhz, far=NEAR):
    return found[bisect.bisect_left(found, (mhz - far,)):bisect.bisect_right(found, (mhz + far, math.inf))]


def nearest(found, mhz, far=NEAR): return min(near(found, mhz, far), key=lambda h: abs(h[0] - mhz), default=None)


def later(tone, scans, i): return tone[0] + tone[1] * (seconds(scans[i]) - seconds(scans[0])) * 1e-6


def alone(hits, on, off, bar=25, by=0):
    """The hits of the first scan with this S/N that drift, are in the other scans of `on` too, and in none of `off`. Moved by some kHz, what is left is chance."""
    out = []
    for h in hits[on[0]]:
        at = lambda z: h[0] + h[1] * (seconds(z) - seconds(on[0])) * 1e-6 + by
        if h[3] == 0 or h[2] < bar or not all(near(hits[z], at(z), max(abs(h[1]) * ROWS * TSAMP, 12) * 1e-6) for z in on[1:]): continue
        if not any(near(hits[z], at(z), 600e-6) for z in off): out.append(h)
    return out


def against(star, scans, tones, theirs, fastest, hidden, bar):
    """Our tones of one star in a list of all hits, which goes up to `fastest` Hz/s and keeps no weaker hit within `hidden` channels of a hit. Returns our S/N over theirs."""
    print(f"\n== {star}: published hits in the scans of the star", [len(theirs[s]) for s in scans[::2]], "and elsewhere", [len(theirs[s]) for s in scans[1::2]])
    first, ratios = theirs[scans[0]], []
    loud = [t for t in tones if t.elsewhere]
    pairs = [(t, nearest(first, t.mhz)) for t in loud]
    both = [(t, h) for t, h in pairs if h]
    chance = [sum(nearest(first, t.mhz + s) is not None for t in loud) for s in MOVES]
    steps = collections.Counter(round((t.drift - h[1]) / STEP) for t, h in both)
    print(f"our {len(loud)} loudest: {len(both)} have a hit within 30 Hz in the first scan, by chance {statistics.mean(chance):.1f}. Drift, ours less theirs, in steps:", sorted(steps.items()))
    beside = lambda t, times=1: near(first, t.mhz, times * hidden * WIDTH * 1e-6)
    left = [t for t, h in pairs if not h and not beside(t)]
    print(f"  {len(loud) - len(both) - len(left)} of the other {len(loud) - len(both)} lie within {hidden} channels of a hit, {sum(bool(beside(t, 2)) for t in left)} of the rest within twice that. The rest:", [t[:3] for t in left], f"(their first hit is at {first[0][0]:.1f} MHz)")
    for t, h in both:
        s = [h[2]] + [max((x[2] for x in near(theirs[scans[i]], later(h, scans, i), 2 * NEAR)), default=0) for i in (2, 4)]
        if min(s) > 0 and abs(t.drift) < 1: ratios.append(t.snr / (sum(s) / 3 ** 0.5))
    quiet = [t for t in tones if not t.elsewhere]
    same = lambda t, by, those: any((h := nearest(theirs[scans[i]], later(t, scans, i) + by)) and abs(h[1] - t.drift) <= 3 * STEP for i in those)
    print(f"our {len(quiet)} not shown to be heard elsewhere: " + ", ".join(f"{sum(same(t, 0, those) for t in quiet)} have a hit with the same drift in any scan {name}, by chance {statistics.mean(sum(same(t, s, those) for t in quiet) for s in MOVES):.1f}" for name, those in (("of the star", (0, 2, 4)), ("elsewhere", (1, 3, 5)))) + ".",
          f"{sum(abs(t.drift) > fastest for t in quiet)} drift faster than their {fastest} Hz/s; {sum(abs(t.drift) <= fastest and bool(beside(t)) for t in quiet)} of the others lie within {hidden} channels of a hit in the first scan")
    for t in quiet:
        found = [[(round((h[0] - later(t, scans, i)) * 1e6), round(h[1], 2), round(h[2], 1)) for h in near(theirs[scans[i]], later(t, scans, i), 100e-6)] for i in range(6)]
        if any(found[1::2]) or any(abs(h[1] - t.drift) <= 3 * STEP and abs(h[0]) <= 30 for f in found for h in f): print("  hits within 100 Hz of the track of", t[:3], "in the six scans, Hz from it, Hz/s, S/N:", found)
    for role, name in ((0, "the star"), (1, "elsewhere")):
        only, chance = alone(theirs, scans[role::2], scans[1 - role::2], bar), statistics.mean(len(alone(theirs, scans[role::2], scans[1 - role::2], bar, s)) for s in MOVES)
        print(f"  their hits with S/N {bar} and a drift, in all three scans of {name} and in none of the others: {len(only)}, by chance {chance:.1f}.", *(f"{h[0]:.6f} ({h[1]:.3f}, {h[2]:.1f}, {kilohertz(h[0])} Hz)" for h in only))
    return ratios


def say_ratios(ratios):
    r = statistics.quantiles(ratios, n=20)
    print(f"\nour S/N over theirs, {len(ratios)} tones: median {statistics.median(ratios):.1f}, 9 in 10 from {r[0]:.1f} to {r[-1]:.1f}")


def lists(folder, paths):
    theirs, ours = hits(folder), {}
    ratios = []
    for star, scans, tones in reports(paths):
        ours[star, scans[0]] = tones, scans
        if scans[0] in theirs: ratios += against(star, scans, tones, theirs, 2, HIDDEN, 25)
    say_ratios(ratios)
    print("\n== The events of Price et al. 2020")
    for star, scan, f, d, s in events(folder):
        if (star, scan) not in ours:
            print(f"{star} {f:.6f}: in scans we did not search, {scan}")
            continue
        tones, scans = ours[star, scan]
        t = min(tones, key=lambda t: abs(t.mhz - f))
        line = f"{star} {f:.6f} {d:+.3f} S/N {s:.1f}: " + (f"ours is {t.mhz:.6f} {t.drift} S/N {t.snr}" if abs(t.mhz - f) < NEAR else f"none of ours, nearest {abs(t.mhz - f) * 1e3:.1f} kHz away")
        if on_comb(f): line += f"; {kilohertz(f):.0f} Hz above a whole kHz from 1575.42 MHz"
        if scan in theirs:
            v = slope(d) if on_comb(f) else (h[1] if (h := nearest(theirs[scan], f)) else slope(d))
            line += "; hits elsewhere, Hz from the track and S/N: " + str([[(round((h[0] - later((f, v), scans, i)) * 1e6), round(h[2], 1)) for h in near(theirs[scans[i]], later((f, v), scans, i), 300e-6)] for i in (1, 3, 5)])
        print(line)
    comb = [e for e in events(folder) if e[0] == "GJ411" and e[1].startswith("57542") and abs(slope(e[3]) + 0.32) < 0.02]
    print(len(comb), "events of GJ411 drift by -0.30 to -0.34 Hz/s. Hz above a whole kHz from 1575.42 MHz:", [round(kilohertz(e[2])) for e in comb])

    print("\n== Hits of Enriquez et al. within 150 Hz of our tones that hardly drift and are not shown to be heard elsewhere, in the scans of the other stars")
    for (star, first), (tones, scans) in ours.items():
        other = [z for z in theirs if z not in scans]
        count = lambda mhz: sum(bool(near(theirs[z], mhz, 150e-6)) for z in other)
        for t in tones:
            if not t.elsewhere and abs(t.drift) < 0.15 and (n := count(t.mhz)):
                strong = [max(h[2] for h in near(theirs[z], t.mhz, 150e-6)) for z in other if near(theirs[z], t.mhz, 150e-6)]
                print(f"{star} {t.mhz:.6f} of {first}: in {n} of {len(other)} scans, S/N {min(strong)} to {max(strong)}; moved by some kHz in {[count(t.mhz + s) for s in SHIFTS]}")
    print("\n== The windows of 11.6 kHz that the model of Ma et al. 2023 picked")
    for (star, first), (tones, scans) in ours.items():
        if first not in WINDOWS: continue
        name, sha = WINDOWS[first]
        w = [(float(r["start_freq"]), float(r["end_freq"])) for r in csv.DictReader(io.StringIO(kept(folder, os.path.basename(name), sha, lambda: ask(MA + name))))]
        quiet = [t for t in tones if not t.elsewhere]
        inside = lambda by: [t for t in quiet if any(a <= t.mhz + by <= b for a, b in w)]
        print(f"{star}: {len(w)} windows. Of our {len(quiet)} tones not shown to be heard elsewhere {len(inside(0))} lie in one, by chance {statistics.mean(len(inside(s)) for s in FAR):.1f}:", [t.mhz for t in inside(0)])


def kilohertz(mhz): return round((mhz - 1575.42) * 1e6) % 1000
def on_comb(mhz): return abs(mhz - 1575.42) < 10 and abs(kilohertz(mhz) - 57) <= 3  # where docs/research/11 has PRN 19 in the first scan of GJ 411


def orbits(folder, paths):
    """Where does each satellite that was up put its lines? A code that repeats every millisecond makes lines a whole kHz from the carrier, all moved by the Doppler shift."""
    from sgp4.api import Satrec
    spec = importlib.util.spec_from_file_location("gps_lines", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gps_lines.py"))
    gps = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(gps)
    satellites = lambda name, sha, url: {n.strip(): Satrec.twoline2rv(a.rstrip(), b.rstrip()) for n, a, b in zip(*[iter(kept(folder, name, sha, lambda: ask(url)).splitlines())] * 3)}

    def shift(sat, scan, mhz, after=TSAMP / 2):
        """Hz at this frequency, so many seconds after the start of the scan, and degrees above the horizon"""
        hz, up, _ = gps.seen(sat, int(scan[:5]) + (seconds(scan) + after) / 86400)
        return hz * mhz * 1e6 / gps.L1, up

    rate = lambda sat, scan, mhz: (shift(sat, scan, mhz, TSAMP / 2 + 270)[0] - shift(sat, scan, mhz)[0]) / 270
    up = satellites("gps-ops.txt", ORBITS[1], ORBITS[0])
    star, elsewhere = "57542_84369_GJ411_0003", "57542_84744_HIP52936_0004"
    for scan in (star, elsewhere):
        print(f"{scan}: Hz above a whole kHz from 1575.42 MHz, Hz/s, degrees up")
        for u in sorted((round(shift(s, scan, 1575.42)[0] % 1000), round(rate(s, scan, 1575.42), 3), round(shift(s, scan, 1575.42)[1]), n) for n, s in up.items() if shift(s, scan, 1575.42)[1] > 0): print("  ", *u)
    of = lambda prn: next(s for n, s in up.items() if prn in n)
    print(f"{star}: PRN 19 at 1217.37 MHz, 10.23 MHz below its second carrier: {shift(of('PRN 19'), star, 1217.37)[0]:.1f} Hz, {rate(of('PRN 19'), star, 1217.37):.3f} Hz/s. The hit: 43 Hz, -0.242")
    for mhz in (1173.002861, 1174.032362):
        rest = (mhz - 1176.45) * 1e6 - shift(of("PRN 06"), elsewhere, mhz)[0]
        print(f"{elsewhere}: {mhz} MHz without the shift of PRN 6 is {(rest + 25) % 50 - 25:+.1f} Hz from a multiple of 50 Hz from its third carrier, 1176.45 MHz; {rate(of('PRN 06'), elsewhere, mhz):.3f} Hz/s")

    print("\nGLONASS: a carrier each 562.5 kHz from 1602 MHz, a code of 1 ms, and a square wave that turns every 10 ms, which puts the lines 50 Hz beside the whole kHz. Of the hits of 2020 within 0.6 MHz")
    _, theirs = of_2020(folder)
    for _, scans, _ in reports(paths):
        if scans[0] not in GLONASS: continue
        day, sha, name, channel = GLONASS[scans[0]]
        sat = satellites(f"glo-ops-{day}.txt", sha, f"https://web.archive.org/web/{day}id_/http://www.celestrak.com:80/NORAD/elements/glo-ops.txt")[name]
        carrier, there = 1602 + 0.5625 * channel, []
        for z in scans: there.append([((h[0] - carrier) * 1e6 - shift(sat, z, h[0])[0]) % 1000 for h in near(theirs[z], carrier, 0.6) if h[1] and abs(h[1] - rate(sat, z, carrier)) <= 0.035])
        fits = lambda by: [sum(bool(abs(abs((x + by + 500) % 1000 - 500) - 50) <= 10) for x in t) for t in there]
        print(f"{scans[0]} and after, {name}, {carrier} MHz, {shift(sat, scans[0], carrier)[1]:.0f} degrees up, {rate(sat, scans[0], carrier):.2f} to {rate(sat, scans[5], carrier):.2f} Hz/s: {sum(map(len, there))} drift as it does,",
              f"{sum(fits(0))} of them are within 10 Hz of its lines, in the six scans {fits(0)}, and {statistics.mean(sum(fits(by)) for by in range(150, 850, 50)):.1f} when its lines are moved")
        for role, where in ((0, "star"), (1, "elsewhere")):
            for h in alone(theirs, scans[role::2], scans[1 - role::2], 10):
                rest = ((h[0] - carrier) * 1e6 - shift(sat, scans[role], h[0])[0] + 500) % 1000 - 500
                if abs(h[0] - carrier) < 0.6 and abs(h[1] - rate(sat, scans[role], carrier)) <= 0.06: print(f"   {where} only: {h[0]:.6f} MHz, {h[1]:.3f} Hz/s, {rest:+.0f} Hz from a whole kHz from its carrier")


class Once(io.RawIOBase):
    """A large file from a web server, read once from start to end and never stored. Four parts are fetched at a time."""
    def __init__(self, url, size, each=16_000_000):
        self.pool, self.parts = ThreadPoolExecutor(4), collections.deque()
        self.starts, self.fetch = iter(range(0, size, each)), lambda a: ask(url, a, min(a + each, size))
        self.rest, self.done, self.sha, self.md5 = b"", 0, hashlib.sha256(), hashlib.md5()

    def readable(self): return True

    def read(self, n):
        while len(self.parts) < 5 and (a := next(self.starts, None)) is not None: self.parts.append(self.pool.submit(self.fetch, a))
        if not self.rest and self.parts:
            self.rest = memoryview(self.parts.popleft().result())
            self.sha.update(self.rest); self.md5.update(self.rest)
        got, self.rest = bytes(self.rest[:n]), self.rest[n:]
        self.done += len(got)
        return got


def dat_rows(body):
    """The hits of a file of turboSETI: MHz, Hz/s as listed, S/N. The files have the drift with the wrong sign: for the same hits the table of events has the other one,
    and so has every loud tone of ours that drifts."""
    rows = (line.split(b"\t") for line in body.splitlines() if line[:1] not in (b"#", b""))
    return [(float(r[3]), -float(r[1]), float(r[2])) for r in rows]


def read_once(folder, paths):
    """Reads the 2.67 GB once, in 40 minutes. Keeps the names of all files in it, the files of our own scans, and of the other scans only how many have a hit
    within 150 Hz of each of our tones that were not shown to be heard elsewhere, day by day, and how many when the tone is moved."""
    ours = [(star, {"_".join(s.split("_")[:2]) for s in scans}, t) for star, scans, tones in reports(paths) for t in tones if not t.elsewhere]
    mine = set().union(*({"_".join(s.split("_")[:2]) for s in scans} for _, scans, _ in reports(paths)))
    os.makedirs(os.path.join(folder, "dat"), exist_ok=True)
    count, sums = [[collections.defaultdict(lambda: [0, 0]) for _ in [0] + SHIFTS] for _ in ours], {}
    web, begun, n = Once(HITS_2020, HITS_2020_SIZE), time.time(), 0
    with open(os.path.join(folder, "names.tsv"), "w") as names, tarfile.open(fileobj=web, mode="r|gz", bufsize=1 << 20) as tar:
        for m in tar:
            names.write(f"{m.size}\t{m.name}\n")
            n += 1
            if n % 1000 == 0: print(f"{n} files, {web.done / 1e6:.0f} MB, {time.time() - begun:.0f} s", file=sys.stderr, flush=True)
            if not m.isfile() or not m.name.endswith(".dat"): continue
            body, base = tar.extractfile(m).read(), m.name.split("/")[-1]
            found = re.search(r"_(\d{5})_(\d{5})?_?", base)
            scan = found and f"{found[1]}_{found[2]}"
            if scan in mine:
                sums[base] = hashlib.sha256(body).hexdigest()
                with open(os.path.join(folder, "dat", base), "wb") as f: f.write(body)
            try: f = sorted(r[0] for r in dat_rows(body))
            except (ValueError, IndexError) as e:
                print("cannot be read:", base, repr(e), file=sys.stderr, flush=True)
                continue
            for i, (_, own, t) in enumerate(ours):
                if not f or scan in own or not f[0] < t.mhz < f[-1]: continue
                for k, by in enumerate([0] + SHIFTS):
                    at = bisect.bisect_left(f, t.mhz + by - 150e-6)
                    there = at < len(f) and f[at] <= t.mhz + by + 150e-6
                    day = count[i][k][found[1] if found else base]
                    day[0] += there; day[1] += 1
        while web.read(1 << 20): pass
    assert len(sums) == len(mine), f"{len(sums)} of our {len(mine)} scans are in it"
    assert web.done == HITS_2020_SIZE and web.md5.hexdigest() == HITS_2020_MD5 and web.sha.hexdigest() == HITS_2020_SHA, (web.done, web.md5.hexdigest(), web.sha.hexdigest())
    with open(os.path.join(folder, "other-scans.json"), "w") as f:
        json.dump({"sha256": web.sha.hexdigest(), "files": n, "kept": sums, "tones": [{"star": s, "mhz": t.mhz, "drift": t.drift, "days": c} for (s, _, t), c in zip(ours, count)]}, f)


def of_2020(folder):
    """What `read_once` kept: the counts of the other scans, and scan -> hits of ours. Each file must be the one that was read."""
    with open(os.path.join(folder, "other-scans.json")) as f: others = json.load(f)
    theirs = {}
    for name, sha in others["kept"].items():
        path = os.path.join(folder, "dat", name)
        if not os.path.exists(path): sys.exit(f"{path} is missing. The archive has it, and `archive` in an empty FOLDER reads it again")
        with open(path, "rb") as f: body = f.read()
        if hashlib.sha256(body).hexdigest() != sha: sys.exit(f"{path} is not what was read from the archive")
        tsamp, width = map(float, re.search(rb"DELTAT: +([\d.]+)\s+DELTAF\(Hz\): +-([\d.]+)", body).groups())
        theirs[scan_of(name)] = sorted((mhz, slope(d, width, tsamp), snr, d) for mhz, d, snr in dat_rows(body))
    return others, theirs


def archive(folder, paths):
    if not os.path.exists(os.path.join(folder, "other-scans.json")): read_once(folder, paths)
    others, theirs = of_2020(folder)
    print(f"read from an archive of {others['files']} files with SHA-256 {others['sha256']}: {len(theirs)} scans of ours, each file as it was read")
    listed, ratios = collections.defaultdict(set), []
    for _, scan, mhz, _, _ in events(folder): listed[scan].add(mhz)
    older = hits(folder)
    for star, scans, tones in reports(paths):
        ratios += against(star, scans, tones, theirs, 4, HIDDEN_2020, 10)
        for role, name in ((0, "the star"), (1, "elsewhere")):
            on, off, joined = scans[role::2], scans[1 - role::2], {}
            place = lambda h, z: h[0] + h[1] * (seconds(z) - seconds(on[0])) * 1e-6
            if on[0] in older:
                only = alone(theirs, on, off, 10)
                print(f"  of the {len(only)} on {name} only {sum(any(near(older[z], place(h, z)) for z in off) for h in only)} have a hit of 2017 on their track in the other three scans")
            chance = 0
            for h in theirs[on[0]]:  # the rule of the paper: hits within twice the drift in five minutes, and none within 600 Hz of the first
                wide = 2 * abs(h[3]) * 300e-6
                event = lambda by: h[3] and all(near(theirs[z], place(h, z) + by, wide) for z in on[1:]) and not any(near(theirs[z], h[0] + by, 600e-6) for z in off)
                chance += sum(bool(event(s)) for s in MOVES) / len(MOVES)
                if event(0):
                    joined[h[0]] = [h[:3]] + [min(near(theirs[z], place(h, z), wide), key=lambda x: abs(x[0] - place(h, z))) for z in on[1:]]
            print(f"  events on {name} by the rule of the paper: {len(joined)}, by chance {chance:.1f}." + (f" {len(listed[on[0]] & joined.keys())} of the {len(listed[on[0]])} published ones are among them. Their hits in the three scans, Hz/s and S/N:" if role == 0 else ""))
            for f in sorted(joined.keys() & listed[on[0]]): print(f"    {f:.6f}", [(round(x[1], 2), round(x[2], 1)) for x in joined[f]])
    say_ratios(ratios)
    print("\n== Files of other scans with a hit within 150 Hz of our tones that hardly drift and are not shown to be heard elsewhere, of those that cover the place. Nearly every scan is in the archive twice")
    for t in others["tones"]:
        if abs(t["drift"]) >= 0.15: continue
        total = [[sum(x) for x in zip(*c.values())] for c in t["days"]]
        days = [sum(a > 0 for a, _ in c.values()) for c in t["days"]]
        if total[0]: print(f"{t['star']} {t['mhz']:.6f}: {total[0][0]} of {total[0][1]} files, on {days[0]} of {len(t['days'][0])} days; moved by some kHz {[a for a, _ in total[1:]]}, on {days[1:]} days")


class Tail(io.RawIOBase):
    """A file of which only the end was fetched."""
    def __init__(self, end, size): self.end, self.size, self.pos = end, size, 0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos

    def seek(self, to, whence=0):
        self.pos = to + (0, self.pos, self.size)[whence]
        return self.pos

    def readinto(self, buf):
        got = self.end[self.pos - self.size + len(self.end):][:len(buf)]
        buf[:len(got)] = got
        self.pos += len(got)
        return len(got)


def flashes(folder, paths):
    import numpy as np, pyarrow.parquet as pq
    end = ask(FLASHES, FLASHES_SIZE - 1_500_000, FLASHES_SIZE)
    index = {scan_of(i.filename): i for i in zipfile.ZipFile(Tail(end, FLASHES_SIZE)).infolist() if "/hits/GJ" in i.filename and i.filename.endswith(".0000.h5.parquet")}

    def fetch(scan):
        i, path = index[scan], os.path.join(folder, scan + ".parquet")
        if os.path.exists(path): return
        names = struct.unpack("<HH", ask(FLASHES, i.header_offset + 26, i.header_offset + 30))
        start = i.header_offset + 30 + sum(names)
        got = ask(FLASHES, start, start + i.compress_size)
        if i.compress_type == zipfile.ZIP_DEFLATED: got = zlib.decompress(got, -15)
        assert zlib.crc32(got) == i.CRC
        with open(path, "wb") as f: f.write(got)

    everything = [(star, scans, [t for t in tones if not t.elsewhere]) for star, scans, tones in reports(paths)]
    with ThreadPoolExecutor(4) as pool: list(pool.map(fetch, [s for _, scans, _ in everything for s in scans if s in index]))
    found = {}
    for s in {s for _, scans, _ in everything for s in scans if s in index}:
        t = pq.read_table(os.path.join(folder, s + ".parquet"), columns=["freq_mhz", "drift_hz_s", "snr", "width_samples"])
        found[s] = sorted(map(tuple, np.array([c.to_numpy() for c in t.columns]).T.tolist()))

    def alike(scan, mhz, drift):
        """The strongest signal near this place. The shorter it is, the less its drift is known: one channel over its length."""
        return max((h for h in near(found.get(scan, []), mhz) if abs(h[1] - drift) <= max(0.06, WIDTH / (h[3] * TSAMP))), key=lambda h: h[2], default=None)

    print("signals within 30 Hz of the track of ours that drift alike, in the six scans in turn, the star first: S/N, spectra they last, Hz/s")
    for by in [0] + SHIFTS:
        n, twice, away, of = 0, 0, 0, 0
        for star, scans, tones in everything:
            if scans[0] not in index: continue
            for t in tones:
                seen = [alike(s, later(t, scans, i) + by, t.drift) for i, s in enumerate(scans)]
                here = sum(h is not None for h in seen[::2])
                of += 1; n += here > 0; twice += here > 1; away += any(seen[1::2])
                if by == 0 and any(seen): print("  ", star, t[:3], [h and (round(h[2], 1), int(h[3]), round(h[1], 2)) for h in seen])
        print(f"moved by {by * 1e3:+.2f} kHz: of {of} tones {n} are there in a scan of the star, {twice} in two or more, {away} elsewhere")


COARSE, PIECE = 1033216, 1 << 20    # channels in a coarse channel, and in a piece of the file. Both are counted from the top of the band
LAST = int(2 / LISTED)              # the label of 2 Hz/s


class Remote(Tail):
    """A file on a web server. Small reads come in blocks of 16 kB, large ones as they are."""
    def __init__(self, url):
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r: self.size = int(r.headers["Content-Length"])
        self.url, self.pos, self.blocks = url, 0, {}

    def readinto(self, buf):
        a, b = self.pos, min(self.pos + len(buf), self.size)
        if b - a > 1 << 20: got = ask(self.url, a, b)
        else:
            k = range(a >> 14, (b - 1 >> 14) + 1)
            for i in k:
                if i not in self.blocks: self.blocks[i] = ask(self.url, i << 14, min(i + 1 << 14, self.size))
            got = b"".join(self.blocks[i] for i in k)[a - (k[0] << 14):][:b - a]
        buf[:len(got)] = got
        self.pos = b
        return len(got)


def spectra(folder, scan, a, b):
    """The channels a to b of a scan of GJ 411, 16 spectra."""
    import h5py, hdf5plugin, numpy as np
    path = os.path.join(folder, f"{scan}-{a}.npy")
    if not os.path.exists(path):
        url = f"https://bldata.berkeley.edu/pipeline/AGBT16A_999_213/holding/spliced_blc0001020304050607_guppi_{scan}.gpuspec.0000.h5"
        np.save(path, h5py.File(Remote(url), "r", rdcc_nbytes=0)["data"][:, 0, a:b])
    return np.load(path)


def loudest(x, last=LAST):
    """turboSETI's search as it was in 2017, written anew: the most power on any path from each channel, up to 2 Hz/s or the label `last`, and the label of its drift."""
    import numpy as np
    n = x.shape[1]

    def tree(x):
        half = 1
        while half < len(x):
            y = np.empty_like(x)
            for base in range(0, len(x), 2 * half):
                for d in range(2 * half):
                    by = (d + 1) // 2
                    y[base + d] = x[base + d // 2]
                    y[base + d, :n - by] += x[base + half + d // 2, by:]
            x, half = y, 2 * half
        return x

    best, label = np.full(n, -np.inf, "f4"), np.zeros(n, int)
    for way in (1, -1):
        for b in range(last // ROWS + 1):
            moved = np.zeros_like(x)
            for t in range(ROWS): moved[t, :n - b * t] = x[t, ::way][b * t:]
            for j, line in enumerate(tree(moved)[:last + 1 - ROWS * b]):
                more = line[::way] > best
                best[more], label[more] = line[::way][more], -way * (ROWS * b + j)
    return best, label


def peaks(snr):
    """Channels with S/N 20 and nothing louder within 287 channels"""
    import numpy as np
    return [int(c) for c in np.flatnonzero(snr >= 20) if snr[c] >= snr[max(0, c - HIDDEN):c + HIDDEN + 1].max()]


def published(folder, a, b):
    """scan of GJ 411 -> channel, label and S/N of the hits in the channels a to b"""
    out = collections.defaultdict(list)
    for x in csv.reader(io.StringIO(kept(folder, *PARTS[1][::3], lambda: side_by_side(ALL_HITS, *PARTS[1][1:3])))):
        c = round((float(x[6]) + LOWER - 1926.26953125) / -WIDTH * 1e6)
        if a <= c < b: out[scan_of(x[5])].append((c - a, round(float(x[4]) / LISTED), float(x[15])))
    return out


def compare(scan, theirs, snr, label):
    mine = {c: (label[c], snr[c]) for c in peaks(snr)}
    pairs = [(h, mine[c]) for h in theirs for c in range(h[0] - 1, h[0] + 2) if c in mine]
    way = lambda l: round(slope(l * LISTED) / STEP)  # two labels can stand for one path, such as 31 and 32
    lost = [h for h in theirs if not any(c in mine for c in range(h[0] - 1, h[0] + 2))]
    print(f"{scan}: published {len(theirs)}, here {len(mine)}, at the same channel to 1 {len(pairs)},",
          f"of these {sum(way(h[1]) == way(m[0]) for h, m in pairs)} with the same drift and {sum(abs(m[1] / h[2] - 1) < 0.001 for h, m in pairs)} with the same S/N to 0.1%;",
          f"{sum(h[1] != 0 for h in theirs)} drift; S/N {min(h[2] for h in theirs):.2f} to {max(h[2] for h in theirs):.2f}", *(f"; lost: channel {c}, S/N {s:.2f}" for c, _, s in lost))
    return mine


def again(folder):
    """The published hits of coarse channel 136, 1524.9 to 1527.8 MHz, in two scans. It lies in one piece of the file."""
    import numpy as np
    a, b = 136 * COARSE, 137 * COARSE
    assert a // PIECE == (b - 1) // PIECE
    theirs = published(folder, a, b)
    for scan in ("57542_84369_GJ411_0003", "57542_84744_HIP52936_0004"):
        x = spectra(folder, scan, a, b)
        total = np.sort(x.sum(0, dtype="f8"))
        best, label = loudest(x)
        compare(scan, theirs[scan], (best - np.median(total)) / total[COARSE // 20:COARSE * 19 // 20].std(), label)


def scale(there, listed):
    """The spread and the middle of the noise that make the powers `there` the S/N of the published hits"""
    import numpy as np
    fits = np.full(len(listed), True)
    for _ in range(5):
        spread, middle = np.polyfit(listed[fits], there[fits], 1)
        off = abs(there - middle - spread * listed)
        fits = off <= 3 * np.median(off) + 1e-6 * there
    return spread, middle


def crowd(folder):
    """The same around 1575.42 MHz, in six scans, and the tones on the star only and elsewhere only. Coarse channel 119 lies in two pieces of the file.
    This takes the upper one, three quarters of the channel. So the noise of the whole channel is not known: its middle and spread come from the hits."""
    import numpy as np
    a, b = 119 * COARSE, 118 * PIECE
    theirs = published(folder, a, b)
    scans = sorted(theirs, key=seconds)
    mine = {}
    for scan in scans:
        best, label = loudest(spectra(folder, scan, a, b))
        there = np.array([best[max(0, c - 1):c + 2].max() for c, _, _ in theirs[scan]])
        spread, middle = scale(there, np.array([h[2] for h in theirs[scan]]))
        mine[scan] = [(c, *v) for c, v in compare(scan, theirs[scan], (best - middle) / spread, label).items()]
    for name, found in (("published", theirs), ("here", mine)):
        found = {z: sorted((1926.26953125 - (a + c) * WIDTH * 1e-6, slope(l * LISTED), s, l) for c, l, s in found[z]) for z in scans}
        for role, where in ((0, "on the star only"), (1, "elsewhere only")): print(f"{name}, {where}:", [round(h[0], 6) for h in alone(found, scans[role::2], scans[1 - role::2])])


def piece(folder, url, mhz):
    """The piece of a scan with this frequency: 16 spectra of 1,048,576 channels, the frequency of the first and the width of one in MHz"""
    import h5py, hdf5plugin, numpy as np
    path = os.path.join(folder, f"{scan_of(url)}-{mhz:.0f}.npz")
    if not os.path.exists(path):
        h = h5py.File(Remote(url), "r", rdcc_nbytes=0)["data"]
        first, width = (float(np.ravel(h.attrs[k])[0]) for k in ("fch1", "foff"))
        a = int((mhz - first) / width) // PIECE * PIECE
        np.savez(path + ".part.npz", x=h[:, 0, a:a + PIECE], first=first + a * width, width=width)
        os.rename(path + ".part.npz", path)
    with np.load(path) as z: return z["x"], float(z["first"]), float(z["width"])


def by_their_rule(folder, url, mhz, hits):
    """S/N of each channel within 30 kHz of a frequency by the rule of 2020, and the channel numbers of the published hits there. One piece does not hold the whole
    coarse channel, so the middle and the spread of the noise come from those hits, as in `crowd`."""
    import numpy as np
    x, first, width = piece(folder, url, mhz)
    c, half = round((mhz - first) / width), int(30e-3 / -width) + 1300
    a = max(0, c - half)
    best, _ = loudest(x[:, a:c + half].astype("f4"), 406)  # the label of 4 Hz/s
    listed = {round((h[0] - first) / width) - a: h[2] for h in near(hits, mhz, 28e-3)}
    spread, middle = scale(np.array([best[k - 1:k + 2].max() for k in listed]), np.array(list(listed.values())))
    return (best - middle) / spread, c - a, -width * 1e6, listed


def lines(folder, paths):
    """What stands in the scans where the lists leave a tone open"""
    import numpy as np
    _, theirs = of_2020(folder)
    urls = {}
    for p in paths:
        with open(p) as f: urls |= {scan_of(s["url"]): s["url"] for s in json.load(f)["report"]["sources"] if "_guppi_" in s["url"]}
    six = {scans[0]: scans for _, scans, _ in reports(paths)}
    print("by the rule of 2020: the tone, and the loudest place within 575 channels")
    for mhz, scans in [(1535.101128, six["57457_48006_GJ699_0003"])] + [(f, ["57689_78091_GJ699_0039"]) for f in (2188.454038, 2188.455038, 2197.162506)]:
        for z in scans:
            snr, c, wide, listed = by_their_rule(folder, urls[z], mhz, theirs[z])
            at = c - 6 + int(np.argmax(snr[c - 6:c + 7]))
            beside = snr[at - HIDDEN_2020:at + HIDDEN_2020 + 1].copy()
            beside[HIDDEN_2020 - 20:HIDDEN_2020 + 21] = 0
            k = int(np.argmax(beside)) + at - HIDDEN_2020
            is_in = lambda k: "in the list" if any(abs(k - j) <= 2 for j in listed) else "not in the list"
            again = sum(any(abs(j - i) <= 1 and abs(snr[j] / s - 1) < 0.02 for j in range(i - 1, i + 2)) for i, s in listed.items())
            print(f"  {mhz} MHz in {z}: {(c - at) * wide:+.0f} Hz, S/N {snr[at]:.1f}, {is_in(at)}; {(at - k) * wide:+.0f} Hz from it S/N {snr[k]:.1f}, {is_in(k)}. {again} of the {len(listed)} hits within 28 kHz come back")


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    {"lists": lists, "archive": archive, "flashes": flashes, "again": lambda folder, _: again(folder), "crowd": lambda folder, _: crowd(folder), "lines": lines, "orbits": orbits}[sys.argv[1]](sys.argv[2], sys.argv[3:])
