"""outcomes FILE...: adds up what outcome.py wrote. The bar of note 24 asks how often `Explained` is said with no copy, and which share passes every check."""
import sys, json, collections, math
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
def wil(h, n, z=1.96):
    if not n: return "-"
    p = h / n; m = (p + z*z/2/n) / (1 + z*z/n); d = z * math.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n); return f"{h}/{n} = {100*p:.1f}% ({100*max(m-d,0):.1f}-{100*(m+d):.1f})"
T = [r for r in rows if r["why"] != "it moves too little"]; print(len(rows), "tones found,", len(T), "of them move enough;", dict(collections.Counter((r["outcome"], r["why"]) for r in rows)))
kinds = (("slow", (0, 1)), ("fast", (2,)), ("all", (0, 1, 2)))
for name, want in (("all that were found", lambda r: True), ("those that pass every other check", lambda r: not r["others"])):
    for speed, k in kinds: Q = [r for r in T if want(r) and r["kind"] in k]; print(f"  Explained with no copy, {name}, {speed}: {wil(sum(r['outcome'] == 'E' for r in Q), len(Q))}; as the program is now {wil(sum(r['said'] == 'E' for r in Q), len(Q))}")
for lv in (20, 30, 45, 70):
    for speed, k in kinds: Q = [r for r in rows if r["level"] == lv and r["kind"] in k]; print(f"  S/N {lv} {speed}: found {len(Q)}, pass every check {sum(r['outcome'] == 'S' and not r['others'] for r in Q)}, as now {sum(r['said'] == 'S' and not r['others'] for r in Q)}")
