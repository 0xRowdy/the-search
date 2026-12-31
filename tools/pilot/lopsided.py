"""How lopsided a dip has to be until numbers tell it from an even one (docs/research/20-volunteer-pilot.md, "What the first judges told us"). Takes half a minute.

  uv run --no-project --with numpy==2.4.0 --with matplotlib==3.10.8 python3 -I tools/pilot/lopsided.py roman-1.json roman-2.json

It puts SIMULATED dips in place of all open ones that pictures.py can show, as deep, long and noisy as these. One side is 1, 1.5, 2, 3 and 4 times as long as the
other. Measured is how far the light lies from its mirror image in the picture: the mean distance within 1.6 half lengths of the low part around the mirror line, in
units of the middle step from one measurement to the next. "Apart" is a dip that lies further from it than 90 in 100 of the even ones. This says nothing about what
people see. The seeds are fixed and serve for nothing else."""
import importlib.util, os, sys
import numpy as np

spec = importlib.util.spec_from_file_location("pictures", os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures.py"))
pictures = importlib.util.module_from_spec(spec); spec.loader.exec_module(pictures)


def lopsided(times):
    """An even dip whose second side is stretched to so many times the length of the first."""
    bottom = 2 / (1 + times) - 1
    def shape(x): return pictures.even(np.where(x < bottom, (x - bottom) / (bottom + 1), (x - bottom) / (1 - bottom)))
    return shape


def distance(p):
    h, y = (np.array(p["light"][k]) for k in ("hours", "light"))
    middle, half, _ = pictures.lowest_part(h, y)
    at = pictures.mirror(h, y, middle, half)
    near = (abs(h - at) <= 1.6 * half) & (2 * at - h >= h[0]) & (2 * at - h <= h[-1])
    return np.mean(abs(y[near] - np.interp(2 * at - h[near], h, y))) / np.median(abs(np.diff(y)))


def main(reports):
    opened, _, _, ordinary = pictures.read(reports)
    limit = None
    print("| Times as long | SIMULATED dips | Distance, middle case | Apart, of 100 |\n|---:|---:|---:|---:|")
    for times in (1, 1.5, 2, 3, 4):
        made = [pictures.Maker(17 * i + 3, ordinary).dip(lopsided(times), donor, False) for i, donor in enumerate(opened)]
        found = np.array([distance(p) for p in made if p])
        if limit is None: limit = np.percentile(found, 90)
        print(f"| {times} | {len(found)} | {np.median(found):.2f} | {100 * np.mean(found > limit):.0f} |")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
