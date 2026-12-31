"""Counts for docs/research/23 what `tools/check/chance_dips` printed.

    python3 -I chance_dips.py FOLDER      FOLDER holds one file for each run, named after its WAY, such as shuffled_1.txt or memory-order_1.txt
"""
import collections, math, pathlib, sys

FAINT, SCORES, LEVELS = (3, 5, 7, 8, 9, 10), (3, 4, 5, 6, 7, 8, 9), (.5, .1, .05, .01, .002)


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

ways = sorted(w for w in rounds if not w.startswith("memory-") and w != "sides")
dips = {way: [(float(w[5]), int(w[9]) + int(w[10]), w[13] == "open", w[3]) for w in lines[way] if w[4] == "dip" and w[13] != "-"] for way in ways}
own = {star for *_, star in dips.get("order", [])}
for title, chosen in (("Dips that no check explains", lambda d: d[2]), ("The same without the stars that have a dip in the real order", lambda d: d[2] and d[3] not in own), ("All dips", lambda d: True)):
    print(f"\n{title}, in one search of the 16 strips. After the bar: with a score of at least 10 to the power")
    print(" " * 30, *(f"{n:>6} faint" for n in FAINT), " |", *(f"{t:>8}" for t in SCORES))
    for way in ways:
        some, r = [d for d in dips[way] if chosen(d)], rounds[way]
        print(f"  {way:14} {r:5} rounds ", *(f"{sum(d[1] >= n for d in some) / r:12.4f}" for n in FAINT), " |", *(f"{sum(d[0] >= t for d in some) / r:8.4f}" for t in SCORES))
        if r >= 400:
            print(f"  {'at most (95%)':27}", *(f"{at_most(k) / r:12.4f}" if (k := sum(d[1] >= n for d in some)) < 300 else " " * 12 for n in FAINT), " |",
                  *(f"{at_most(k) / r:8.4f}" if (k := sum(d[0] >= t for d in some)) < 300 else " " * 8 for t in SCORES))

print("\nFades and vanished stars in one search, and how many of them no check explains")
for way in ways:
    for kind in ("fade", "vanished"):
        some = [w for w in lines[way] if w[4] == kind]
        if some: print(f"  {way:14} {kind:8} {len(some) / rounds[way]:.4f}  {sum(w[13] == 'open' for w in some) / rounds[way]:.4f}  ({len(some)} in {rounds[way]} rounds)")

if "order" in dips and "shuffled" in dips:
    print("\nThe dips of the real order that no check explains, and how many as strong come up with the nights shuffled")
    for score, faint, is_open, star in sorted(dips["order"], reverse=True):
        if is_open: print(f"  {star} score {score:.2f}, {faint} faint measurements: {sum(d[2] and d[0] >= score for d in dips['shuffled']) / rounds['shuffled']:.2f}")

if "sides" in lines:
    faint3, faint5, bright3, bright5 = (sum(int(w[k]) for w in lines["sides"]) for k in range(5, 9))
    print(f"\nNights in one band that are 3 deviations or more too faint: {faint3}, too bright: {bright3}. 5 or more: {faint5} and {bright5}")

if {"memory-order", "memory-shuffled", "shuffled"} <= set(rounds):
    print("\nIf as many stars drift as the memory allows, going by how many are above 99.8% of their orders, for pairs up to 3.5, 10.5 and 30.5 days.")
    print("Dips with 9 or more faint measurements and fades that no check explains, in one search. In brackets: at most (95%)")
    nights = {w[3]: int(w[4]) for w in lines["memory-order"]}
    groups = [{s for s, n in nights.items() if a < n <= b} for a, b in ((0, 20), (20, 40), (40, 9999))]
    kinds = {"dips": lambda w: w[4] == "dip" and w[13] == "open" and int(w[9]) + int(w[10]) >= 9, "fades": lambda w: w[4] == "fade" and w[13] == "open"}

    def above(way, stars, k):
        p = [(int(w[5 + k]) + 1) / 1000 <= .002 for w in lines[way] if w[3] in stars]
        return sum(p), len(p)

    def shares(way, stars, k):
        """The share of these stars that drift, and at most, if those that do not are like stars with their nights shuffled."""
        (n, of), (m, all_m), (d, all_d) = above("memory-order", stars, k), above("memory-shuffled", stars, k), above("memory-" + way, stars, k)
        return [(x / of - m / all_m) / (d / all_d - m / all_m) for x in (n, at_most(n))]

    for way in ways:
        if "memory-" + way not in rounds or not way.startswith("drift-0.9"): continue
        print(f"  {way:14} share of all stars:             ", *("{:.3f} ({:.3f})".format(*shares(way, set(nights), k)) for k in range(3)))
        print(f"  {'':14} of the {len(groups[2])} with over 40 nights:", *("{:.3f} ({:.3f})".format(*shares(way, groups[2], k)) for k in range(3)))
        for name, chosen in kinds.items():
            per = lambda v, stars: sum(chosen(w) for w in lines[v] if w[3] in stars) / rounds[v]
            both = [[sum(f * per(way, g) + (1 - f) * per("shuffled", g) for g in groups for f in [shares(way, g, k)[most]]) for most in (0, 1)] for k in range(3)]
            print(f"  {'':14} {name:5} if all drift {per(way, set(nights)):.4f}, and like this: ", *("{:.4f} ({:.4f})".format(*b) for b in both), f"  {100 * per(way, groups[2]) / per(way, set(nights)):.0f}% from stars with over 40 nights")
