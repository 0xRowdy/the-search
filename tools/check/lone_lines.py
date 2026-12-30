"""Which of the tones that only three scans added up show are faint, lone lines? For docs/results.md: the tones at the star, and, by the same limits, those that a
search with the roles of the scans swapped lists. It looks into the scans themselves and shares no code with the program.

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/lone_lines.py measure REPORT FOLDER OUT [swapped]    2 to 20 minutes with one core for 100 tones
    python3 -I tools/check/lone_lines.py count OUT [OUT...]                     a second

REPORT is what `the-search radio --json` says about the six scans in FOLDER. These must have the archive's names, `..._0009.gpuspec.0000.h5`: the number says which was
first. `swapped`: it is the report of a search in which scans 2, 4 and 6 are those of the target. The program does not offer that. Two lines in `survey_measuring`
(radio/survey.blood) make a build that does: `let on = [!x for x in on]` as the first, and, to save time, 0 for `SAMPLED` where it is called, which leaves out the
simulated tones. The two numbers of tones in its report must be those of the usual report, exchanged.

Below, "its scans" are the three that were added up, and "the others" the three between them.
`measure` lays the best path through its scans near the frequency and the drift of the report, a little steeper or flatter, straight or bent, and writes down for each tone:

  explained  a check of the report explains it, among them the echo of a line one coarse channel away, or its status is Noise
  stands     its S/N in its scans together, against the 2,000 paths beside it
  others     the S/N on the same path in each of the others
  half       how few of the 48 spectra of its scans hold half of its power
  louder     how many other lines at least as loud there are within 1,000 channels, 2.8 kHz
  near       how many other tones of the list there are within 0.1 MHz
  comb       lines at whole multiples of a spacing from it, 60, 300 and 900 to each side, without the tone. The spacing, 60 to 1,600 Hz, is the best in its own
             scans. Then: the S/N of these lines in the others together, and the 99th percentile of what they have there at the other places between two lines

`count` gives each tone the first name that fits, in the order of `RULES`. What gets none counts as a faint, lone line. It ends with the counts for other limits (`OTHER`).

The limits were chosen before any tone of a swapped search was looked at, by somebody who knew those at the star. What is left still needs an eye: the program
does not see that lines wander together (1424.790929 MHz of Lalande 21185), or that a line is in the other scans too but off the path (1183.293584 MHz of Barnard's star),
or that a tone lies among many faint lines whose pattern it is not on (1442.833254 MHz of Ross 128)."""
import glob, json, re, sys

SIDE, REACH = 1000, 1500                # channels to each side that a path is measured against, and more for its drift
TEETH = (60, 300, 900)
LIMITS = dict(others=3.0, half=3, stands=5.0, louder=2, near=3, comb=4.0)
OTHER = [("others", 2.5), ("others", 4.0), ("half", 2), ("half", 5), ("stands", 4.0), ("stands", 6.0), ("louder", 1), ("louder", 3), ("louder", 99), ("near", 2), ("near", 5), ("near", 99), ("comb", 3.0), ("comb", 5.0)]
RULES = [
    ("explained by the report", lambda t, m: t["explained"]),
    ("there in the other scans", lambda t, m: max(t["others"]) >= m["others"]),
    ("burst", lambda t, m: t["half"] <= m["half"]),
    ("does not stand out", lambda t, m: t["stands"] < m["stands"]),
    ("crowd of lines", lambda t, m: t["louder"] >= m["louder"]),
    ("one of a group of tones", lambda t, m: t["near"] >= m["near"]),
    ("comb", lambda t, m: any(s >= max(m["comb"], p) for _, _, s, p in t["comb"])),
]


def name(tone, limits): return next((n for n, fits in RULES if fits(tone, limits)), None)


def count(paths):
    lists = [(json.load(open(p))) for p in paths]
    names = [n for n, _ in RULES] + [None]
    print("limits:", LIMITS)
    for p, tones in zip(paths, lists):
        got = [name(t, LIMITS) for t in tones]
        print(f"{p}: {len(tones)} tones; " + "; ".join(f"{n or 'FAINT, LONE LINE'} {got.count(n)}" for n in names))
        for t, n in zip(tones, got):
            if n is None: print(f"    {t['mhz']:.6f} MHz {t['drift']:+.3f} Hz/s, S/N {t['snr']}: " + ", ".join(f"{k} {t[k]}" for k in ("stands", "each", "others", "half", "louder", "near", "comb")))
    for k, v in OTHER:
        print(f"with {k} {v} for {LIMITS[k]}: " + " ".join(str(sum(name(t, {**LIMITS, k: v}) is None for t in tones)) for tones in lists))


def measure(report, folder, out, swapped):
    import h5py, hdf5plugin, numpy as np
    spread = lambda x, *a: 1.4826 * np.median(abs(x - np.median(x, *a, keepdims=True)), *a, keepdims=True)
    sigmas = lambda x: (x - np.median(x)) / spread(x)
    H = [h5py.File(p, "r")["data"] for p in sorted(glob.glob(folder + "/*.h5"), key=lambda p: re.search(r"_(\d{4})\.gpuspec", p)[1])]
    assert len(H) == 6
    A = [{k: float(d.attrs[k]) for k in ("fch1", "foff", "tstart", "tsamp")} for d in H]
    own, rest = ((1, 3, 5), (0, 2, 4)) if swapped else ((0, 2, 4), (1, 3, 5))
    begin, width, tsamp = A[own[0]]["tstart"], A[0]["foff"] * 1e6, A[0]["tsamp"]      # width: Hz of a channel, below 0
    times = [(a["tstart"] - begin) * 86400 + np.arange(d.shape[0]) * tsamp for a, d in zip(A, H)]
    span = times[own[2]][-1]
    K = np.arange(-SIDE, SIDE + 1)

    j = json.load(open(report)); tones = []
    for d, s in zip(j["report"]["detections"], j["statuses"]):
        if not d["summary"].startswith("Only in three"): continue
        q = re.search(r"at ([\d.]+) MHz drifting by ([-+\d.]+) Hz/s, S/N ([\d.]+)", d["summary"])
        why = [c["name"] for c in d["checks"] if "Explained" in c["outcome"]] + (["noise"] if s == "Noise" else [])
        tones.append(dict(mhz=float(q[1]), drift=float(q[2]), snr=float(q[3]), explained=why))

    def path(f0, v):
        """The scans around a tone, each spectrum in units of its own noise, and what adds one up along a path."""
        B = []; wide = max(1, round(abs(v * tsamp / width)))
        for d, a, t in zip(H, A, times):
            here = (f0 - a["fch1"]) / a["foff"]; lo = round(here + v * t[len(t) // 2] * 1.0 / width) - 2 * REACH
            x = d[:, 0, lo:lo + 4 * REACH + 1].astype(float); x = np.array([np.convolve(r, np.ones(wide) / wide, "same") for r in x])
            B.append(((x - np.median(x, 1, keepdims=True)) / np.maximum(spread(x, 1), 1e-9), here - lo))
        def along(i, dv, bend, K):
            t = times[i]; at = np.round((v + dv) * t / width + 4 * bend * (t / span) * (t / span - 1) + B[i][1]).astype(int)
            return np.take_along_axis(B[i][0], np.clip(at[:, None] + K[None, :], 0, 4 * REACH), 1)
        return along

    def lines(f0, v):
        """Each scan added up along the drift, 900 times 1,600 Hz to each side, in units of the noise. What is loud counts no more than 5."""
        R = int((TEETH[-1] + 1) * 1600 / -width) + 700; P = []
        for d, a, t in zip(H, A, times):
            at = np.round((f0 - a["fch1"]) / a["foff"] + v * t / width).astype(int); lo = max(at.min() - R, 0); hi = min(at.max() + R + 1, d.shape[2]); x = d[:, 0, lo:hi].astype(np.float32); y = np.zeros(2 * R + 1)
            for r, c in enumerate(at):
                k = np.arange(c - R, c + R + 1); q = x[r, np.clip(k - lo, 0, hi - lo - 1)]
                b = np.median(q[:len(q) // 64 * 64].reshape(-1, 64), 1); b = np.interp(np.arange(len(q)), np.arange(len(b)) * 64 + 32, b); y += np.clip((q - b) / np.maximum(np.median(b), 1e-9), -1, 1)
            P.append(np.clip(sigmas(np.convolve(sigmas(y), np.ones(2), "same")), -4, 5).astype(np.float32))
        return sum(P[i] for i in own), sum(P[i] for i in rest), R

    def comb(f0, v):
        mine, theirs, R = lines(f0, v); out = []
        for n in TEETH:
            k = np.r_[-n:0, 1:n + 1]; S = np.arange(60, 1600, -width / n * 0.7)
            add = lambda prof, s, off=0: prof[R + off + np.round(np.outer(s, k) / width).astype(np.int32)].sum(1)
            best = S[np.argmax(np.concatenate([add(mine, s) for s in np.array_split(S, max(len(S) // 4000, 1))]))]
            level = add(theirs, S[::max(len(S) // 20000, 1)]); mid, sd = np.median(level), spread(level)[0]
            tries = best + np.arange(-2, 3) * -width / n * 0.35; half = int(best / -width / 2)
            places = {o: max((add(theirs, tries, o) - mid) / sd) for o in range(-half, half + 1)}
            out.append((round(float(best), 3), n, round(float(max(places[o] for o in (-1, 0, 1))), 1), round(float(np.percentile([p for o, p in places.items() if abs(o) > 4], 99)), 1)))
        return out

    for t in tones:
        along = path(t["mhz"], t["drift"]); best = None
        for dv in np.arange(-6, 7) * -width / span:
            for bend in range(-8, 9, 2):
                z = sigmas(sum(along(i, dv, bend, K).sum(0) for i in own)); k = SIDE - 6 + np.argmax(z[SIDE - 6:SIDE + 7])
                if best is None or z[k] > best[0]: best = (z[k], dv, bend, K[k], z)
        top, dv, bend, k0, z = best
        each = [round(float(sigmas(along(i, dv, bend, K + k0).sum(0))[SIDE]), 1) for i in range(6)]
        rows = np.sort(np.concatenate([along(i, dv, bend, np.array([k0]))[:, 0] for i in own]))[::-1]
        # Other lines: stretches above half of its height that reach its height somewhere. The one that it lies in itself counts if something else in it is louder.
        up = np.r_[False, z >= top / 2, False]; edge = np.flatnonzero(up[1:] != up[:-1]).reshape(-1, 2); louder = 0
        for a, b in edge:
            away = abs(K[a:b] - k0) > 6
            louder += bool(away.any() and z[a:b][away].max() >= top)
        t.update(stands=round(float(top), 1), each=[each[i] for i in own], others=[each[i] for i in rest], half=int(np.searchsorted(np.cumsum(rows), rows.sum() / 2) + 1), louder=louder,
                 near=sum(abs(u["mhz"] - t["mhz"]) <= 0.1 for u in tones) - 1, comb=[])
        loosest = dict(others=4.0, half=2, stands=4.0, louder=99, near=99, comb=99.0)
        if name(t, loosest) is None: t["comb"] = comb(t["mhz"], t["drift"])
        print(t, flush=True)
    json.dump(tones, open(out, "w"), indent=0)


if __name__ == "__main__":
    if sys.argv[1] == "measure": measure(*sys.argv[2:5], sys.argv[5:] == ["swapped"])
    else: count(sys.argv[2:])
