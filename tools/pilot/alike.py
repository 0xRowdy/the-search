"""Asks whether anything but the shape of the light tells a SIMULATED dip from an open one. Run on what pictures.py made:

  uv run --no-project --with numpy==2.4.0 --with scipy==1.17.0 --with pillow==12.1.0 python3 -I tools/pilot/alike.py OUT [OUT ...]

For each number it prints the middle value in both groups and the chance that a SIMULATED picture has a larger one than an open dip (0.5: no
difference), with the P value of a Mann-Whitney test. With 19 numbers one P below 0.05 is to be expected. Give several OUT, made with other seeds, to see small
differences: their pictures are put together, and then it also asks whether all numbers at once tell more: it learns the best sum of them from all OUT but
one, and tries it on that one.

Left out are B, which has no dip to compare, and the eight real eclipses: they are brighter than most open dips, and everybody can see that."""
import json, sys
import numpy as np
from PIL import Image
from scipy.stats import mannwhitneyu, rankdata

# These may differ: the shapes of A and C are not those of the open dips.
DIP = ["steps in the dip, against those", "largest loss (%)", "length (hours)", "middle (hour)", "size of the file (bytes)"]
FILE = ["form of the file", "place in the order"]


def numbers(p, light, path):
    h, y, e = (np.array(light[k]) for k in ("hours", "light", "error"))
    five = np.array([np.median(y[max(0, i - 2):i + 3]) for i in range(len(y))])
    k = int(np.argmin(five)); level = 1 - 0.25 * (1 - five[k]); a = b = k
    while a > 0 and five[a - 1] < level: a -= 1
    while b < len(y) - 1 and five[b + 1] < level: b += 1
    dip = np.zeros(len(y), bool); dip[a:b + 1] = True
    far = (h < h[a] - 0.5) | (h > h[b] + 0.5)
    if far.sum() < 20: far = ~dip
    step = lambda m: 1.4826 * np.median(abs(np.diff(y)[m[1:] & m[:-1]])) / 2 ** 0.5
    image = Image.open(path)
    return {
        "measurements": len(y), "longest gap (hours)": np.diff(h).max(), "measurements per hour in the dip": dip.sum() / max(h[b] - h[a], 0.1),
        "error far from the dip (%)": 100 * np.median(e[far]), "error in the dip, against the others": np.median(e[dip]) / np.median(e[far]),
        "spread of the errors": np.percentile(e, 90) / np.percentile(e, 10), "scatter far from the dip (%)": 100 * 1.4826 * np.median(abs(y[far] - np.median(y[far]))),
        "scatter against the error": 1.4826 * np.median(abs(y[far] - np.median(y[far]))) / np.median(e[far]), "steps between neighbours far from it (%)": 100 * step(far),
        "steps in the dip, against those": step(dip) / step(far), "highest point (% above usual)": 100 * (y.max() - 1), "points 5 errors off, far from the dip": np.mean(abs(y[far] - np.median(y[far])) > 5 * e[far]),
        "level before, against after (%)": 100 * abs(np.median(y[h < h[a] - 0.5]) - np.median(y[h > h[b] + 0.5])) if (h < h[a] - 0.5).sum() > 5 and (h > h[b] + 0.5).sum() > 5 else np.nan,
        "largest loss (%)": 100 * (1 - five[k]), "length (hours)": h[b] - h[a], "middle (hour)": (h[a] + h[b]) / 2,
        "size of the file (bytes)": path.stat().st_size, "place in the order": int(p["picture"]),
        "form of the file": hash((image.size, image.mode, tuple(sorted((k, str(v)) for k, v in image.info.items())), path.stat().st_mtime)) % 1000,
    }


def main(folders):
    from pathlib import Path
    real, made, sets = [], [], []
    for i, d in enumerate(map(Path, folders)):
        light = json.loads((d / "light.json").read_text())
        for p in json.loads((d / "key.json").read_text())["pictures"]:
            if p["group"] != "open" and (p["group"] == "explain" or p["answer"] == "B" or p["origin"] == "Real"): continue
            n = numbers(p, light[p["picture"]], d / "upload" / f"{p['picture']}.png")
            simulated = p["origin"] == "SIMULATED"
            (made if simulated else real).append(n)
            sets.append((i, simulated, n))
    print(f"{len(real)} open dips and {len(made)} SIMULATED ones\n\n| | Open dips | SIMULATED | Larger if SIMULATED | P |\n|---|---:|---:|---:|---:|")
    for k in real[0]:
        a, b = (np.array([n[k] for n in g], float) for g in (real, made))
        a, b = a[np.isfinite(a)], b[np.isfinite(b)]
        t = mannwhitneyu(b, a)
        print(f"| {k} | {np.median(a):.4g} | {np.median(b):.4g} | {t.statistic / len(a) / len(b):.2f} | {t.pvalue:.2g} |")
    if len(folders) < 3: return
    which, is_made = np.array([s[0] for s in sets]), np.array([s[1] for s in sets])
    print("\nTogether, tried on the set they were not learned from:")
    for said, names in (("everything but the dip", [k for k in real[0] if k not in DIP + FILE]), ("the dip itself too", [k for k in real[0] if k not in FILE])):
        x = np.array([[s[2][k] for k in names] for s in sets], float)
        x = np.where(np.isfinite(x), x, np.nanmedian(x, axis=0))
        x = np.array([rankdata(c) / len(c) for c in x.T]).T     # ranks, so that no odd one decides
        found = []
        for i in range(len(folders)):   # Fisher's linear discriminant
            a, b = x[(which != i) & ~is_made], x[(which != i) & is_made]
            best = np.linalg.solve(np.cov(a.T) + np.cov(b.T) + 1e-6 * np.eye(x.shape[1]), b.mean(0) - a.mean(0))
            a, b = x[(which == i) & ~is_made] @ best, x[(which == i) & is_made] @ best
            found.append(mannwhitneyu(b, a).statistic / len(a) / len(b))
        print(f"- {said}: {np.mean(found):.2f} ({min(found):.2f} to {max(found):.2f})")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
