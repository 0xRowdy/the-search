"""The spectra for note 27 (docs/research/27-errors-inside-a-detector.md): read by their SHA-256 in air/catalog.blood, cut at the seam between two detectors and merged
to points at least 1% wide, as `segments` in air/fit.blood does. It shares no code with the program. Used by the other scripts here, which need numpy.

DATA is the folder `data` in which `the-search air` keeps what it fetched. HU.zip is https://osf.io/download/j6p7r/ (Hu et al. 2025, 275,602 bytes, SHA-256 below).
The archive names no licence, so it is not in this repository."""
import csv, hashlib, io, math, pathlib, re, zipfile, zlib
import numpy as np

HU = "4ee5cb6ad42015bd8fb10f64e54329d250137ab1fa129c89a14830946adc8f18"
ROOT = pathlib.Path(__file__).resolve().parents[3]
LONGEST, BINS = 12.0217129, 248  # the longest wave and the number of bins of 1% of the opacities
G395H, G235H = 3.77, 2.25  # um, the seams


def ipac(raw):
    """NASA table: fixed columns between the bars of the header; depth in percent."""
    rows = raw.decode("latin-1").splitlines()
    i = next(k for k, r in enumerate(rows) if r.startswith("|"))
    bars = [k for k, c in enumerate(rows[i]) if c == "|"]
    names = [rows[i][a + 1:b].strip() for a, b in zip(bars, bars[1:])]
    out = []
    for r in rows[i + 1:]:
        if not r.strip() or r[0] == "|": continue
        c = {n: r[a:b].strip() for n, a, b in zip(names, bars, bars[1:])}
        if "null" in (c["PL_TRANDEP"], c["PL_TRANDEPERR1"], c["PL_TRANDEPERR2"]) or float(c["PL_TRANDEPLIM"]) != 0: continue
        w = 0.0 if c["BANDWIDTH"] == "null" else float(c["BANDWIDTH"])
        out.append((float(c["CENTRALWAVELNG"]), w, 1e4 * float(c["PL_TRANDEP"]), 1e4 * (float(c["PL_TRANDEPERR1"]) - float(c["PL_TRANDEPERR2"])) / 2))
    return tidy(out)


def table(raw):
    """The Zenodo files in air/data."""
    rows = list(csv.reader(io.StringIO(raw.decode())))
    head, body = rows[0], [[float(x) for x in r] for r in rows[1:] if r]
    if head[0].startswith("#central"): return tidy([(r[0], 0.0, 1e6 * r[1], 1e6 * r[2]) for r in body])
    return tidy([(r[0], 2 * r[1], r[2], (r[3] + r[4]) / 2 if head[-1] == "dppm_err_pos" else r[3]) for r in body])


def hu(raw):
    """The averages of Hu et al.: both edges and the centre, the share of the light, its error; no header."""
    return tidy([(float(w[2]), float(w[1]) - float(w[0]), 1e6 * float(w[3]), 1e6 * float(w[4])) for w in map(str.split, raw.decode().splitlines()) if w])


def ecsv(raw):
    """Single visits of Hu et al. from Eureka! (share of the light; `bin_width` is half the width) and exoTEDRF (ppm)."""
    lines = [l for l in raw.decode().splitlines() if l and l[0] != "#"]
    if lines[0].startswith("wavelength"):
        r = [[float(x) for x in l.split()] for l in lines[1:]]
        return tidy([(a, 2 * b, 1e6 * c, 1e6 * (d + e) / 2) for a, b, c, d, e in r])
    rows = list(csv.DictReader(lines))
    return tidy([(float(r["wave"]), float(r["waveMax"]) - float(r["waveMin"]), float(r["yval"]), (abs(float(r["yerrLow"])) + abs(float(r["yerrUpp"]))) / 2) for r in rows if r["yval"] not in ("", "nan")])


def tidy(rows):
    a = np.array(sorted(rows))
    for i in range(len(a)):
        if a[i, 1] > 0: continue
        lo, hi = max(i - 1, 0), min(i + 1, len(a) - 1)
        a[i, 1] = (a[hi, 0] - a[lo, 0]) / (hi - lo)
    return a


def merged(a, share=0.01):
    """Neighbours averaged until each point is at least `share` of its wavelength wide, as `merged` in air/fit.blood."""
    out, s, w, low, high = [], 0.0, 0.0, 0.0, 0.0
    for i, (wave, width, d, e) in enumerate(a):
        if w == 0: low = wave - width / 2
        high = wave + width / 2
        s, w = s + d / e**2, w + 1 / e**2
        last = i + 1 == len(a) or a[i + 1, 0] - a[i + 1, 1] / 2 - high > share * wave
        if last or high - low >= share * wave:
            out.append(((low + high) / 2, high - low, s / w, w**-.5))
            s = w = 0.0
    return np.array(out)


def segments(a, seam, share=0.01):
    a = a[(a[:, 0] - a[:, 1] / 2 >= LONGEST * math.exp(-.01 * BINS)) & (a[:, 0] + a[:, 1] / 2 <= LONGEST)]
    parts = [a[a[:, 0] < seam], a[a[:, 0] >= seam]] if seam else [a]
    return [m for m in (merged(p, share) for p in parts if len(p)) if len(m) > 1]


# planet, version, which transits (as the paper says), instrument, seam between its two detectors, digests
LIST = """
WASP-39 b|PRISM Carter|2022-07-10 PRISM|PRISM|0|3359e371
WASP-39 b|PRISM Rustamkulov|2022-07-10 PRISM|PRISM|0|135d6f22
WASP-39 b|G395H Alderson|G395H|G395H|3.77|673864e0
WASP-39 b|MIRI Powell|MIRI|MIRI|0|51285c7a
K2-18 b|G395H Madhusudhan|2023-01-20|G395H|3.77|38f3d22c
K2-18 b|G395H Luque|2023-01-20|G395H|3.77|fa73e452 25b3235a
K2-18 b|G395H Hu 3 transits|2023-01-20+2|G395H|3.77|3316d127 9796a195
K2-18 b|G235H Hu 2 transits|2024-01-18+1|G235H|2.25|8ad1b191 0b73510d
K2-18 b|NIRISS Madhusudhan|2023-06-01|NIRISS|0|70123cee
K2-18 b|NIRISS Luque|2023-06-01|NIRISS|0|6c515630
K2-18 b|MIRI JExoRES|MIRI|MIRI|0|da76c097
K2-18 b|MIRI JexoPipe|MIRI|MIRI|0|d969a1cc
K2-18 b|MIRI SPARTA|MIRI|MIRI|0|fe2774ec
K2-18 b|MIRI exoTEDRF|MIRI|MIRI|0|34342ab8
K2-18 b|MIRI Eureka|MIRI|MIRI|0|bb081551
TOI-270 d|G395H Holmberg|G395H|G395H|3.77|d66803a1
TOI-270 d|G395H Felix|G395H|G395H|3.77|7b493309
TOI-270 d|NIRISS Felix|NIRISS|NIRISS|0|6ff51f2c
LHS 1140 b|NIRISS Cadieux|NIRISS|NIRISS|0|0bde3699
LHS 1140 b|G235H Damiano|G235H|G235H|2.25|72fb0cb1
LHS 1140 b|G395H Damiano|G395H|G395H|3.77|68bfa2a1
L 98-59 c|visit 1 Eureka|visit 1|G395H|3.77|fca4b5bb
L 98-59 c|visit 2 Eureka|visit 2|G395H|3.77|b766ad80
L 98-59 c|visit 1 JEDI|visit 1|G395H|3.77|16d17cc6
L 98-59 c|visit 2 JEDI|visit 2|G395H|3.77|eebb2ea4
TRAPPIST-1 b|PRISM Rathcke|all|PRISM|0|47e4cba3
TRAPPIST-1 c|PRISM Rathcke|all|PRISM|0|90717693
TRAPPIST-1 d|visit 1|visit 1|PRISM|0|37f0bb81
TRAPPIST-1 d|visit 2|visit 2|PRISM|0|0393d3ac
TRAPPIST-1 e|visit 1|visit 1|PRISM|0|bd23c5be
TRAPPIST-1 e|visit 2|visit 2|PRISM|0|277ba54b
TRAPPIST-1 e|visit 3|visit 3|PRISM|0|f99f6fbd
TRAPPIST-1 e|visit 4|visit 4|PRISM|0|2710c554
TRAPPIST-1 f|NIRISS Lim|all five|NIRISS|0|cf2002cb
"""


def load(data):
    """Every listed spectrum: {(planet, version): (transits, instrument, seam, points)}. A file counts only if its bytes have the digest in air/catalog.blood."""
    catalog = re.findall(r"[0-9a-f]{64}", (ROOT / "air/catalog.blood").read_text())
    files = {}
    for f in (pathlib.Path(data), ROOT / "air/data"):
        for p in f.iterdir():
            if p.is_file(): files[hashlib.sha256(p.read_bytes()).hexdigest()] = p
    out = {}
    for line in LIST.strip().splitlines():
        planet, name, transits, instrument, seam, digests = line.split("|")
        rows = []
        for short in digests.split():
            full = next(c for c in catalog if c.startswith(short))
            raw = files[full].read_bytes()
            rows.append(hu(zlib.decompress(raw, -15)) if name.startswith(("G395H Hu", "G235H Hu")) else ipac(raw) if raw[:1] in b"\\|" else table(raw))
        a = np.vstack(rows)
        out[planet, name] = (transits, instrument, float(seam), a[np.argsort(a[:, 0])])
    return out


def visits(archive):
    """The five transits of K2-18 b with NIRSpec by Hu et al. 2025, each from two pipelines: not in the gas search. {(pipeline, grating, visit): points}"""
    raw = pathlib.Path(archive).read_bytes()
    if hashlib.sha256(raw).hexdigest() != HU: raise SystemExit(f"{archive} is not the file of note 27")
    z = zipfile.ZipFile(io.BytesIO(raw))
    out = {}
    for n in sorted(z.namelist()):
        m = re.search(r"g(395|235)_nrs(\d)_[bc](\d)\.txt$", n) or re.search(r"G(395|235)H_NRS(\d)_0004um_Spectrum_Visit(\d)", n)
        if m: out.setdefault(("Eureka" if "eureka" in n else "exoTEDRF", f"G{m[1]}H", int(m[3])), []).append(ecsv(z.read(n)))
    return {k: np.vstack(sorted(v, key=lambda a: a[0, 0])) for k, v in out.items()}


NRS = ("NRS1", "NRS2")


def visit(V, pipeline, grating, number, i):
    return segments(V[pipeline, grating, number], G395H if grating == "G395H" else G235H)[i]
