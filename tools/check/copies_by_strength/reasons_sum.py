import sys, json
import numpy as np
rows = [r for f in sys.argv[1:] for r in json.load(open(f))]
for lv in (45, 70):
    for name, kinds in (("slow", (0, 1)), ("fast", (2,))):
        T = [r for r in rows if r["level"] == lv and r["kind"] in kinds]; print(f"S/N {lv} {name}: {len(T)} tones, places that match by movement alone: median {int(np.median([r['all'] for r in T]))}")
        for s in T[0]["by"]: print(f"   scatter {s}: free {sum(r['by'][s] == 0 for r in T)} (as loud alike only {sum(r['alike'][s] == 0 for r in T)}); places left, median: {int(np.median([r['by'][s] for r in T]))}; in at least 3, 4, 5, 6 scans {[int(np.median([r['six'][s][m] for r in T])) for m in range(4)]}, free {[sum(r['six'][s][m] == 0 for r in T) for m in range(4)]}")
