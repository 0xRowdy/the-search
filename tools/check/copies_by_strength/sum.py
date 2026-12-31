"""sum FILE...: adds up what band.py wrote."""
import sys, json, collections, math
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
def wil(h, n, z=1.96):
    if not n: return "-"
    p = h / n; m = (p + z*z/2/n) / (1 + z*z/n); d = z * math.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n); return f"{h}/{n} = {100*p:.0f}% ({100*(m-d):.0f}-{100*(m+d):.0f})"
print(len(rows), "tones that pass every other check")
for lv in (20, 30, 45, 70):
    for name, kinds in (("slow", (0, 1)), ("fast", (2,))):
        T = [r for r in rows if r["level"] == lv and r["kind"] in kinds]
        if T: print(f"  S/N {lv} {name}: without a match now {wil(sum(r['fits'] == 0 for r in T), len(T))}, with the draft {wil(sum(r['left'] == 0 for r in T), len(T))}, and the check passed {wil(sum(r['free'] for r in T), len(T))}; matches median {sorted(r['fits'] for r in T)[len(T)//2]}, left {sorted(r['left'] for r in T)[len(T)//2]}")
for name in ("alike", "more"):
    T = [r for r in rows if name in r]; free = [r for r in T if r["free"]]
    print(f"one copy planted, {name}: of all {len(T)} tones", dict(collections.Counter(r[name] for r in T))); print(f"   of those that would pass without the copy, noticed: {wil(sum(r[name] == 'noticed' for r in free), len(free))}")
