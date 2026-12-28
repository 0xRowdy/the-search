"""What did others find in the scans of the release results-2? (docs/research/12-what-others-found-in-the-same-scans.md)

    python3 -I published_hits.py lists FOLDER RADIO.json...      40 MB. The hits of Enriquez et al. 2017, the events of Price et al. 2020, the windows of Ma et al. 2023
    python3 -I published_hits.py flashes FOLDER RADIO.json...    75 MB, some minutes. The flash search doi:10.5281/zenodo.25506374
    python3 -I published_hits.py again FOLDER                    105 MB. The published hits of a crowded channel, made again from two scans

    python3 -I published_hits.py crowd FOLDER                    320 MB. The same around 1575.42 MHz in six scans
    python3 -I published_hits.py orbits FOLDER                   0.01 MB. Which satellites have lines where the hits near 1575.42 MHz are

    pip install numpy==2.5.5 pyarrow==27.0.0 h5py==3.16.0 hdf5plugin==7.1.0 sgp4==2.27      for all but the first

FOLDER keeps what was fetched. RADIO.json are radio-gj406.json, radio-gj411.json, radio-gj447.json, radio-gj699-l.json and radio-gj699-s.json
of https://github.com/0xRowdy/the-search/releases/tag/results-2. It shares no code with the program.

Of the 10.8 GB of hits it asks for the parts with our scans only. A web server sends a part of a file if asked for its bytes."""
import bisect, collections, csv, hashlib, importlib.util, io, json, math, os, re, statistics, struct, sys, time, urllib.request, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor

ALL_HITS = "http://blpd0.ssl.berkeley.edu/lband2017/All_hits_turbo_seti.csv"  # 10,774,706,331 bytes, of 2017 April 19
PARTS = [("hits-gj406-gj447.csv", 2479084378, 2508071644, "eac9609784c33bc69c6df2a1756d7084083cd64e3d83501ba4b22506df70ed56"),
         ("hits-gj411.csv", 3641142898, 3651174420, "32f9b28809c55a123863df3990013e37c846d3b74cc6c5bc008756acca9e3056")]
EVENTS = [("lband2019_events.csv", "86ffab24a0725d2f6b5f722973b8a419ac3eeaa3208ac1f18dd0e1f92ac9dcda"),
          ("sband2019_events.csv", "37e7f97b41dedfcdfb00c96805aee2ae148b51ccc64a534a9ba034c31e3950df")]
MA = "https://raw.githubusercontent.com/PetchMa/ML_GBT_SETI/7b165930c03cfa4a0c6ab344aca2e0eb543dd783/GBT_pipeline/"
ORBITS = ("https://web.archive.org/web/20160529155151id_/http://celestrak.com:80/NORAD/elements/gps-ops.txt", "f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3")
WINDOWS = {"57532_01166_GJ406_0003": ("result_BLPC0/GJ406-93.csv", "f04a06e85249e52115e42ef6d861ec5022a5c85953be51cb38d5a589f7d0e377"),
           "57542_84369_GJ411_0003": ("result_BLPC0/GJ411-142.csv", "0b09fe500e0ce01ae544831407352bc092330d6e272fd0e4a058ead4df79506e"),
           "57532_03272_GJ447_0009": ("result_BLPC0/GJ447-94.csv", "4c714a4b704a6ac0798d865998c7bb2495e06db83c4ba1438d5a85a7209316e4"),
           "57457_48006_GJ699_0003": ("result_BLPC2/GJ699-1625.csv", "37b610cde6ca438f4898e4a3006a01e5af05597032013990c7d2897020101a8c")}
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
FAR = [-.101, -.083, -.067, -.053, -.037, -.023, .023, .037, .053, .067, .083, .101]  # MHz, the same for the windows, which are 11.6 kHz wide


def ask(url, a=None, b=None):
    """The bytes a to b, b not included, or all."""
    for wait in (1, 3, 9, 0):
        try:
            head = {"User-Agent": "curl/8"} | ({} if a is None else {"Range": f"bytes={a}-{b - 1}"})
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=90) as r:
                got = r.read()
                assert a is None or r.status == 206 and len(got) == b - a, (r.status, len(got))
                return got
        except OSError as e:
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


def slope(listed):
    """Hz/s. The old turboSETI took a line that moves by 15 b + j channels, 0 <= j < 16, for one that moves by 16 b + j."""
    b, j = divmod(round(abs(listed) / LISTED), ROWS)
    return math.copysign(((ROWS - 1) * b + j) * STEP, listed)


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
            f, v, s = map(float, re.match(r"A tone at ([\d.]+) MHz drifting by (-?[\d.]+) Hz/s, S/N ([\d.]+)", d["summary"]).groups())
            tones.append(Tone(f, v, s, next(c for c in d["checks"] if c["name"] == "off-source")["outcome"] == "Explained"))
        yield r["detections"][0]["target"]["name"], [scan_of(s["url"]) for s in r["sources"] if "_guppi_" in s["url"]], tones


def near(found, mhz, far=NEAR):
    return found[bisect.bisect_left(found, (mhz - far,)):bisect.bisect_right(found, (mhz + far, math.inf))]


def nearest(found, mhz, far=NEAR): return min(near(found, mhz, far), key=lambda h: abs(h[0] - mhz), default=None)


def later(tone, scans, i): return tone[0] + tone[1] * (seconds(scans[i]) - seconds(scans[0])) * 1e-6


def alone(hits, on, off):
    """The hits of the first scan with S/N 25 that drift, are in the other scans of `on` too, and in none of `off`"""
    out = []
    for h in hits[on[0]]:
        at = lambda z: h[0] + h[1] * (seconds(z) - seconds(on[0])) * 1e-6
        if h[3] == 0 or h[2] < 25 or not all(near(hits[z], at(z), max(abs(h[1]) * ROWS * TSAMP, 12) * 1e-6) for z in on[1:]): continue
        if not any(near(hits[z], at(z), 600e-6) for z in off): out.append(h)
    return out


def lists(folder, paths):
    theirs, ours = hits(folder), {}
    ratios = []
    for star, scans, tones in reports(paths):
        ours[star, scans[0]] = tones, scans
        if scans[0] not in theirs: continue
        print(f"\n== {star}: published hits in the scans of the star", [len(theirs[s]) for s in scans[::2]], "and elsewhere", [len(theirs[s]) for s in scans[1::2]])
        first = theirs[scans[0]]
        loud = [t for t in tones if t.elsewhere]
        pairs = [(t, nearest(first, t.mhz)) for t in loud]
        both = [(t, h) for t, h in pairs if h]
        chance = [sum(nearest(first, t.mhz + s) is not None for t in loud) for s in SHIFTS]
        steps = collections.Counter(round((t.drift - h[1]) / STEP) for t, h in both)
        print(f"our {len(loud)} loudest: {len(both)} have a hit within 30 Hz in the first scan, by chance {statistics.mean(chance):.1f}. Drift, ours less theirs, in steps:", sorted(steps.items()))
        lost = [t for t, h in pairs if not h]
        hidden = [t for t in lost if near(first, t.mhz, HIDDEN * WIDTH * 1e-6)]
        print(f"  {len(hidden)} of the other {len(lost)} lie within {HIDDEN} channels of a hit. Left:", [t[:3] for t in lost if t not in hidden], f"(their first hit is at {first[0][0]:.1f} MHz)")
        for t, h in both:
            s = [h[2]] + [max((x[2] for x in near(theirs[scans[i]], later(h, scans, i), 2 * NEAR)), default=0) for i in (2, 4)]
            if min(s) > 0 and abs(t.drift) < 1: ratios.append(t.snr / (sum(s) / 3 ** 0.5))
        quiet = [t for t in tones if not t.elsewhere]
        same = lambda t, by, those: any((h := nearest(theirs[scans[i]], later(t, scans, i) + by)) and abs(h[1] - t.drift) <= 3 * STEP for i in those)
        beside = [t for t in quiet if any(near(theirs[scans[i]], later(t, scans, i), 100e-6) for i in (1, 3, 5))]
        print(f"our {len(quiet)} not shown to be heard elsewhere: " + ", ".join(f"{sum(same(t, 0, those) for t in quiet)} have a hit with the same drift in any scan {name}, by chance {statistics.mean(sum(same(t, s, those) for t in quiet) for s in SHIFTS):.1f}" for name, those in (("of the star", (0, 2, 4)), ("elsewhere", (1, 3, 5)))) + ".",
              f"{sum(abs(t.drift) > 2 for t in quiet)} drift faster than their 2 Hz/s; {sum(abs(t.drift) <= 2 and bool(near(first, t.mhz, HIDDEN * WIDTH * 1e-6)) for t in quiet)} of the others lie within {HIDDEN} channels of a hit in the first scan")
        for t in beside: print("  a hit elsewhere within 100 Hz of the track of", t[:3], [[(round((h[0] - later(t, scans, i)) * 1e6), round(h[2], 1)) for h in near(theirs[scans[i]], later(t, scans, i), 100e-6)] for i in (1, 3, 5)])
        for role, name in ((0, "the star"), (1, "elsewhere")):
            on, off = scans[role::2], scans[1 - role::2]
            only = alone(theirs, on, off)
            print(f"  their hits with S/N 25 and a drift, in all three scans of {name} and in none of the others: {len(only)}.", *(f"{h[0]:.6f} ({h[1]:.3f}, {kilohertz(h[0])} Hz)" for h in only))
    r = statistics.quantiles(ratios, n=20)
    print(f"\nour S/N over theirs, {len(ratios)} tones: median {statistics.median(ratios):.1f}, 9 in 10 from {r[0]:.1f} to {r[-1]:.1f}")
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


def orbits(folder):
    """The lines of GPS are whole kHz from 1575.42 MHz plus the Doppler shift. Where does each satellite that was up put them?"""
    from sgp4.api import Satrec
    spec = importlib.util.spec_from_file_location("gps_lines", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gps_lines.py"))
    gps = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(gps)
    lines = kept(folder, "gps-ops.txt", ORBITS[1], lambda: ask(ORBITS[0])).splitlines()
    for scan in ("57542_84369_GJ411_0003", "57542_84744_HIP52936_0004"):
        at, up = 57542 + (seconds(scan) + TSAMP / 2) / 86400, []
        for name, a, b in zip(*[iter(lines)] * 3):
            sat = Satrec.twoline2rv(a.rstrip(), b.rstrip())
            (shift, height, _), (later_shift, _, _) = gps.seen(sat, at), gps.seen(sat, at + 270 / 86400)
            if height > 0: up.append((round(shift % 1000), round((later_shift - shift) / 270, 3), round(height), name.strip()))
        print(f"{scan}: Hz above a whole kHz from 1575.42 MHz, Hz/s, degrees up")
        for u in sorted(up): print("  ", *u)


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


def loudest(x):
    """turboSETI's search as it was in 2017, written anew: the most power on any path from each channel, up to 2 Hz/s, and the label of its drift."""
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
        for b in range(LAST // ROWS + 1):
            moved = np.zeros_like(x)
            for t in range(ROWS): moved[t, :n - b * t] = x[t, ::way][b * t:]
            for j, line in enumerate(tree(moved)[:LAST + 1 - ROWS * b]):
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
        listed = np.array([h[2] for h in theirs[scan]])
        fits = np.full(len(listed), True)
        for _ in range(5):
            spread, middle = np.polyfit(listed[fits], there[fits], 1)
            off = abs(there - middle - spread * listed)
            fits = off <= 3 * np.median(off) + 1e-6 * there
        mine[scan] = [(c, *v) for c, v in compare(scan, theirs[scan], (best - middle) / spread, label).items()]
    for name, found in (("published", theirs), ("here", mine)):
        found = {z: sorted((1926.26953125 - (a + c) * WIDTH * 1e-6, slope(l * LISTED), s, l) for c, l, s in found[z]) for z in scans}
        for role, where in ((0, "on the star only"), (1, "elsewhere only")): print(f"{name}, {where}:", [round(h[0], 6) for h in alone(found, scans[role::2], scans[1 - role::2])])


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    {"lists": lists, "flashes": flashes, "again": lambda folder, _: again(folder), "crowd": lambda folder, _: crowd(folder), "orbits": lambda folder, _: orbits(folder)}[sys.argv[1]](sys.argv[2], sys.argv[3:])
