"""Note 27: one row for each error from the lines of `drive ... quick`: how often a gas passes, and which.

    python3 -I tools/check/detector_errors/table.py LINES [LN_B]
"""
import collections, sys
rows = collections.OrderedDict()
for l in open(sys.argv[1]):
    w = l.split()
    if len(w) < 21: continue
    b = {k: float(v) for k, v in (x.split("=") for x in w[1:])}
    rows.setdefault(w[0], []).append(max(b.items(), key=lambda kv: kv[1]))
line = float(sys.argv[2]) if len(sys.argv) > 2 else 10.87
for k, v in rows.items():
    s = sorted(x for _, x in v); n = len(s)
    who = collections.Counter(g for g, x in v if x >= line).most_common(3)
    print(f"{k:22} n {n:3} best gas ln B median {s[n//2]:6.1f} ({s[n//20]:5.1f} to {s[-1-n//20]:5.1f}), at least {line}: {100*sum(x >= line for x in s)/n:3.0f}%  {', '.join(f'{g} {c}' for g, c in who)}")
