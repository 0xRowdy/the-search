"""Counts for docs/research/23 what `tools/check/chance_dips` printed.

    python3 -I chance_dips.py FOLDER      FOLDER holds one file for each run, named after its WAY, such as shuffled_1.txt or memory-order_1.txt
"""
import collections, math, pathlib, sys

NIGHTS, SCORES, LEVELS = (3, 5, 7, 8, 9, 10), (3, 4, 5, 6, 7, 8, 9), (.5, .1, .05, .01, .002)


def at_most(n):
    """The upper limit at 95% on what is expected if n were seen (Poisson)."""
    lo, hi = 0.0, 10.0 + 3 * n
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sum(math.exp(-m + k * math.log(m) - math.lgamma(k + 1)) for k in range(n + 1)) > .05 else (lo, m)
    return hi


rounds, lines = collections.Counter(), collections.defaultdict(list)
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.txt")):
    for line in f.read_text().splitlines():
        w = line.replace(",", "").split()
        if w[0] == "#": rounds[w[4]] += int(w[-1]) - int(w[-3]) + 1
        else: lines[w[0]].append(w)

print("Stars whose nights close in time are more alike than in all but this share of other orders")
for way in sorted(w for w in rounds if w.startswith("memory-")):
    for k, days in enumerate((3.5, 10.5, 30.5)):
        p = [(int(w[5 + k]) + 1) / 1000 for w in lines[way]]
        print(f"  {way:24} {len(p):6} up to {days:4} days ", *(f"{c}: {100 * sum(x <= c for x in p) / len(p):.1f}%" for c in LEVELS))

    print(" " * 29, f"in more than 5% of the orders for all three: {100 * sum(all(int(k) >= 50 for k in w[5:8]) for w in lines[way]) / len(lines[way]):.1f}%")

ways = sorted(w for w in rounds if not w.startswith("memory-"))
dips = {way: [(float(w[5]), int(w[9]) + int(w[10]), w[13] == "open", w[3]) for w in lines[way] if w[4] == "dip" and w[13] != "-"] for way in ways}
own = {star for *_, star in dips.get("order", [])}
for title, chosen in (("Dips that no check explains", lambda d: d[2]), ("The same without the stars that have a dip in the real order", lambda d: d[2] and d[3] not in own), ("All dips", lambda d: True)):
    print(f"\n{title}, in one search of the 16 strips. After the bar: with a score of at least 10 to the power")
    print(" " * 30, *(f"{n:>5} nights" for n in NIGHTS), " |", *(f"{t:>8}" for t in SCORES))
    for way in ways:
        some, r = [d for d in dips[way] if chosen(d)], rounds[way]
        print(f"  {way:14} {r:5} rounds ", *(f"{sum(d[1] >= n for d in some) / r:12.4f}" for n in NIGHTS), " |", *(f"{sum(d[0] >= t for d in some) / r:8.4f}" for t in SCORES))
        if r >= 400:
            print(f"  {'at most (95%)':27}", *(f"{at_most(k) / r:12.4f}" if (k := sum(d[1] >= n for d in some)) < 300 else " " * 12 for n in NIGHTS), " |",
                  *(f"{at_most(k) / r:8.4f}" if (k := sum(d[0] >= t for d in some)) < 300 else " " * 8 for t in SCORES))

print("\nFades and vanished stars in one search, and how many of them no check explains")
for way in ways:
    for kind in ("fade", "vanished"):
        some = [w for w in lines[way] if w[4] == kind]
        if some: print(f"  {way:14} {kind:8} {len(some) / rounds[way]:.4f}  {sum(w[13] == 'open' for w in some) / rounds[way]:.4f}  ({len(some)} in {rounds[way]} rounds)")

if "order" in dips and "shuffled" in dips:
    print("\nThe dips of the real order that no check explains, and how many as strong come up with the nights shuffled")
    for score, nights, is_open, star in sorted(dips["order"], reverse=True):
        if is_open: print(f"  {star} score {score:.2f}, {nights} nights faint: {sum(d[2] and d[0] >= score for d in dips['shuffled']) / rounds['shuffled']:.2f}")
