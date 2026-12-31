"""Note 27: how often random errors make a gas, from files random_PLANET_KIND_PPM.txt with the lines of `drive ... quick`.

    python3 -I tools/check/detector_errors/rates.py FOLDER
"""
import collections, pathlib, sys
for f in sorted(pathlib.Path(sys.argv[1]).glob("random_*.txt"), key=lambda p: (p.stem.split("_")[1], p.stem.split("_")[2], int(p.stem.split("_")[3]))):
    by = collections.OrderedDict()
    for l in f.read_text().splitlines():
        w = l.split()
        if len(w) < 21: continue
        by.setdefault(w[0], []).append(max((float(v), k) for k, v in (x.split("=") for x in w[1:])))
    if not by: continue
    b = [x for v in by.values() for x in v]; s = sorted(x for x, _ in b); n = len(s)
    print(f"{f.stem[7:]:24} {len(by)} errors x {n // len(by)} noises: best gas ln B median {s[n//2]:5.1f}, 95% {s[int(.95*n)]:5.1f}, false gas in {100*sum(x >= 10.87 for x in s)/n:4.1f}% of all, from {sum(any(x >= 10.87 for x, _ in v) for v in by.values())} of the errors  {collections.Counter(g for x, g in b if x >= 10.87).most_common(3)}")
