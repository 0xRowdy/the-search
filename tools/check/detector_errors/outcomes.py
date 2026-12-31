"""Note 27: what the check says of false finds and of added gases, from the lines of `drive ... errors` and `drive ... added`.

    python3 -I tools/check/detector_errors/outcomes.py errors FOLDER     files PLANET_KIND_PPM_CHUNK and issue-POINTS_CHUNK, 50 spectra in each
    python3 -I tools/check/detector_errors/outcomes.py added FOLDER      one file for each planet
"""
import collections, math, pathlib, re, sys
SAID = ("EXPLAINED", "OPEN", "SURVIVED")
ISSUE = ["jump:0:3.3:200", "jump:0:3.3:-200", "jump:1:4.4:200", "jump:1:4.4:-200", "slope:0:200", "slope:0:400", "slope:0:-200", "slope:0:-400"]


def low(k, n, z=1.645):
    """The lower end of the 90% Wilson interval of k in n."""
    p = k / n
    return (p + z * z / 2 / n - z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)) / (1 + z * z / n)


def row(name, got, spectra):
    n = sum(got.values()); e, o, s = (got[x] for x in SAID)
    if not n: return f"{name:34} {spectra:5} spectra, no finds"
    return f"{name:34} {spectra:5} spectra, finds {n:4}: explained {e:4} ({100*e/n:3.0f}%), not run {o:4} ({100*o/n:3.0f}%), survived {s:3} ({100*s/n:3.0f}%). Not survived {100*(e+o)/n:5.1f}%, at least {100*low(e+o, n):.0f}%"


folder = pathlib.Path(sys.argv[2])
if sys.argv[1] == "errors":
    cells, spectra, gases, missed = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter(), []
    for f in sorted(folder.iterdir()):
        cell, chunk = f.name.rsplit("_", 1)
        lines = f.read_text().splitlines()
        of = lambda i: (cell, ISSUE[(50 * int(chunk) + i) % 8]) if cell.startswith("issue") else tuple(cell.split("_"))
        for i in range(int(lines[0].split()[1])): spectra[of(i)] += 1
        for l in lines:
            w = l.split()
            if w[0] == "FIND":
                cells[of(int(w[2]))][w[5]] += 1; gases[w[3], w[5]] += 1
                if w[5] == "SURVIVED": missed.append((of(int(w[2])), l.split("|")[0]))
    groups = [("50 ppm", lambda c: c[-1] == "50"), ("100 ppm", lambda c: c[-1] == "100"), ("the issue's table", lambda c: c[0].startswith("issue"))]
    groups += [(f"{k}s of {t} ppm", lambda c, k=k, t=t: c[1:] == (k, t)) for t in ("50", "100") for k in ("slope", "jump")]
    groups += [(f"{c}, all", lambda k, c=c: k[0] == c) for c in ("issue-felix", "issue-holmberg")]
    for name, belongs in groups: print(row(name, sum((v for k, v in cells.items() if belongs(k)), collections.Counter()), sum(v for k, v in spectra.items() if belongs(k))))
    print()
    for k in sorted(spectra): print(row(" ".join(k), cells[k], spectra[k]))
    print("\nBy gas:", ", ".join(f"{g} {s.lower()} {n}" for (g, s), n in sorted(gases.items())))
    for m in missed: print("survived:", *m)
else:
    total, worst = collections.Counter(), []
    for f in sorted(folder.iterdir()):
        for l in f.read_text().splitlines():
            m = re.match(r"ADDED (\S+) (\d+) air (\d+) found (\d+) explained (\d+) open (\d+)", l)
            if not m: continue
            gas, height, air, n, e, o = m[1], *map(int, m.groups()[1:])
            if air or not n: continue
            for k in ("all", f.name, gas, f"{height} ppm", (f.name, gas)): total[k, "n"] += n; total[k, "e"] += e; total[k, "o"] += o
            worst.append((e / n, f.name, gas, height, n, e, o))
    names = sorted({k for k, _ in total}, key=lambda k: (isinstance(k, tuple), str(k)))
    for k in names:
        n, e, o = (total[k, x] for x in "neo")
        print(f"{' '.join(k) if isinstance(k, tuple) else k:26} found {n:5}, explained {e:4} ({100*e/n:4.1f}%), not run {o:5} ({100*o/n:4.1f}%), survived {n-e-o:5} ({100*(n-e-o)/n:4.1f}%)")
    print("\nMost explained, of the cells with at least 20 of 100 found:")
    for x in sorted((w for w in worst if w[4] >= 20), reverse=True)[:12]: print(f"  {x[1]} {x[2]} {x[3]} ppm: found {x[4]}, explained {x[5]} ({100*x[0]:.0f}%), not run {x[6]}")
