"""Note 27: how large are slopes and jumps inside a detector, in published spectra of planets' air? Compares transits, instruments and reductions, detector by detector.

    python3 -I tools/check/detector_errors/errors.py DATA HU.zip     needs numpy, 10 seconds; for DATA and HU.zip see spectra.py
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *
from spectra import *

S = load(sys.argv[1]); V = visits(sys.argv[2])
def part(p, n, i=0): return segments(S[p, n][3], S[p, n][2])[i]
def cut(a, like): return a[(a[:, 0] + a[:, 1] / 2 > like[0, 0] - like[0, 1] / 2) & (a[:, 0] - a[:, 1] / 2 < like[-1, 0] + like[-1, 1] / 2)]

def transits(pipe, jedi):
    g = [(f"K2-18 b G395H {NRS[i]}, {pipe}", [(f"visit {v}", visit(V, pipe, "G395H", v, i)) for v in (1, 2, 3)]) for i in (0, 1)]
    g += [(f"K2-18 b G235H {NRS[i]}, {pipe}", [(f"visit {v}", visit(V, pipe, "G235H", v, i)) for v in (1, 2)]) for i in (0, 1)]
    g += [(f"L 98-59 c G395H {NRS[i]}, {jedi}", [(f"visit {v}", part("L 98-59 c", f"visit {v} {jedi}", i)) for v in (1, 2)]) for i in (0, 1)]
    return g

first, second = transits("Eureka", "Eureka"), transits("exoTEDRF", "JEDI")
others = [(f"WASP-39 b {NRS[i]}", [("PRISM Carter", cut(part("WASP-39 b", "PRISM Carter"), part("WASP-39 b", "G395H Alderson", i))), ("G395H", part("WASP-39 b", "G395H Alderson", i))]) for i in (0, 1)]
others += [(f"K2-18 b G235H {NRS[i]}", [("NIRISS M23", cut(part("K2-18 b", "NIRISS Madhusudhan"), part("K2-18 b", "G235H Hu 2 transits", i))), ("G235H Hu", part("K2-18 b", "G235H Hu 2 transits", i))]) for i in (0, 1)]
others += [(f"LHS 1140 b G235H {NRS[i]}", [("NIRISS", cut(part("LHS 1140 b", "NIRISS Cadieux"), part("LHS 1140 b", "G235H Damiano", i))), ("G235H", part("LHS 1140 b", "G235H Damiano", i))]) for i in (0, 1)]
star = [("TRAPPIST-1 d PRISM", [(f"visit {v}", part("TRAPPIST-1 d", f"visit {v}")) for v in (1, 2)]), ("TRAPPIST-1 e PRISM", [(f"visit {v}", part("TRAPPIST-1 e", f"visit {v}")) for v in (1, 2, 3, 4)])]
same = [("WASP-39 b PRISM", [(n, part("WASP-39 b", "PRISM " + n)) for n in ("Carter", "Rustamkulov")])]
for i in (0, 1):
    same.append((f"TOI-270 d {NRS[i]}", [(n, part("TOI-270 d", "G395H " + n, i)) for n in ("Holmberg", "Felix")]))
    for v in (1, 2): same.append((f"L 98-59 c {NRS[i]} visit {v}", [(n, part("L 98-59 c", f"visit {v} {n}", i)) for n in ("Eureka", "JEDI")]))
    same.append((f"K2-18 b G395H {NRS[i]} visit 1", [("M23", part("K2-18 b", "G395H Madhusudhan", i)), ("Luque", part("K2-18 b", "G395H Luque", i))] + [(p, visit(V, p, "G395H", 1, i)) for p in ("Eureka", "exoTEDRF")]))
    for v in (2, 3): same.append((f"K2-18 b G395H {NRS[i]} visit {v}", [(p, visit(V, p, "G395H", v, i)) for p in ("Eureka", "exoTEDRF")]))
    for v in (1, 2): same.append((f"K2-18 b G235H {NRS[i]} visit {v}", [(p, visit(V, p, "G235H", v, i)) for p in ("Eureka", "exoTEDRF")]))
same.append(("K2-18 b NIRISS", [(n, part("K2-18 b", "NIRISS " + n)) for n in ("Madhusudhan", "Luque")]))
same.append(("K2-18 b MIRI", [(n, part("K2-18 b", "MIRI " + n)) for n in ("JExoRES", "JexoPipe", "SPARTA", "exoTEDRF", "Eureka")]))
no_gas = [(f"{p} {n}{' ' + NRS[i] if S[p, n][2] else ''}", part(p, n, i)) for p, n in S if p in ("L 98-59 c", "LHS 1140 b") or p.startswith("TRAPPIST") for i in range(2 if S[p, n][2] else 1)]

out = pairs("Different transits, same instrument", first) + pairs("The same transits, other pipeline", second)
out += pairs("Different transits, different instruments", others) + pairs("Different transits, TRAPPIST-1 (the star changes too)", star)
out += pairs("Same transit, other reduction", same) + flat("Planets without a gas found, against a flat line", no_gas)
size("Different transits, same instrument, Eureka", first); size("Different transits, same instrument, exoTEDRF and JEDI", second)
size("Different transits, other instruments", others); size("TRAPPIST-1", star)
size("Different transits, all but TRAPPIST-1", first + others)
size("Same transit, other reduction, without MIRI", [g for g in same if "MIRI" not in g[0]]); size("Same transit, other reduction, MIRI", [g for g in same if "MIRI" in g[0]])
quiet = [(n, [("", p)]) for n, p in no_gas if "TRAPPIST" not in n and "JEDI" not in n]
size("L 98-59 c and LHS 1140 b against a flat line", quiet, against_flat=True)
size("TRAPPIST-1 against a flat line", [(n, [("", p)]) for n, p in no_gas if "TRAPPIST" in n], against_flat=True)
