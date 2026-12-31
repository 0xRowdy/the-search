"""Note 27: SIMULATED errors for `drive`, one spectrum in each line. In every detector of a planet a slope, or a jump at a random place, of normal size. Without SEED all
sizes have the same random numbers, so only the size grows. With it each file has its own.

    python3 -I tools/check/detector_errors/faults.py DATA OUT COUNT [SEED]     needs numpy; writes OUT/PLANET_KIND_PPM
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spectra import *

S = load(sys.argv[1]); out = pathlib.Path(sys.argv[2])
SETS = {"TOI-270-d": ["G395H Felix", "NIRISS Felix"], "K2-18-b": ["G395H Hu 3 transits", "G235H Hu 2 transits", "NIRISS Madhusudhan", "MIRI JExoRES"],
        "L-98-59-c": ["visit 1 JEDI", "visit 2 JEDI"], "LHS-1140-b": ["NIRISS Cadieux", "G235H Damiano", "G395H Damiano"], "WASP-39-b": ["PRISM Rustamkulov", "G395H Alderson", "MIRI Powell"]}
for name, versions in SETS.items():
    planet = next(p for p, _ in S if p.replace(" ", "-") == name)
    parts = [m for v in versions for m in segments(S[planet, v][3], S[planet, v][2])]
    for kind in ("slope", "jump"):
        for tau in (25, 50, 100, 200):
            rng = np.random.default_rng([int(sys.argv[4]), sum(map(ord, name)), kind == "jump", tau] if len(sys.argv) > 4 else 254); lines = []
            for _ in range(int(sys.argv[3])):
                one = []
                for i, m in enumerate(parts):
                    z = rng.normal(); k = rng.integers(3, len(m) - 2)
                    one.append(f"slope:{i}:{z * tau:.1f}" if kind == "slope" else f"jump:{i}:{(m[k-1, 0] + m[k, 0]) / 2:.4f}:{z * tau:.1f}")
                lines.append(",".join(one))
            (out / f"{name}_{kind}_{tau}").write_text("\n".join(lines) + "\n")
    print(name, len(parts), "detectors", [len(m) for m in parts])
