"""outcome DIAG.json SCATTER FROM STEP [explained]: what the draft of note 24 says for the hidden tones in the real lists of a band, with no copy planted, outcome by outcome.
SCATTER `now` is the check as it is in the program, to see whether this script says the same. With `explained` it asks the listed real tones that the program calls explained by `lookalikes`, and no others.
Every STEPth tone from FROM on, so that several can run at the same time."""
import sys, math, json, re
import numpy as np
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0]); sys.dont_write_bytecode = True
import rule as R, chance as C
KEEN, ONCE_IN_300 = 0.9, 2.713
def steps_over(rows): return 2 ** math.ceil(math.log2(max(rows))) - 1   # drifts are counted over the length padded to a power of two
def med(a, b, c): return sorted((a, b, c))[1]
def moved(on): d = [on[q][-1] - on[q][0] for q in ("chan", "low", "high")]; return abs(med(*d))
def turns(on):
    out = []; a = 0
    for i in range(len(on) + 1):
        if i < len(on) and not on[i]: continue
        if i > a: out.append((a, i))
        a = i + 1
    return out
def in_three(k, on, path):
    still = 3 + 2 * k["on"]["wide"][0]; w = k["would"]; least = k["snr"]
    for a, b in turns(on):
        best = 0.0; left = [i for i in range(len(on)) if i < a or i >= b]
        for i in left:
            if on[i]: continue
            for j in left:
                if abs(path[j][0] - path[i][0]) <= still: continue
                for m in left:
                    if m not in (i, j): best = max(best, min(w[i], w[j], w[m]))
        least = min(least, best)
    return least
def open_still(k, D, path, mhz):
    """Why nobody can tell although no match counts, as the program has it. Empty if the tone passes."""
    on, rows = D["on"], D["rows"]
    if moved(k["on"]) <= 3 + k["on"]["wide"][0]: return "it moves too little"
    there = in_three(k, on, path); part = there / k["snr"]
    if not there / (k["snr"] * math.sqrt(max(rows) / sum(r for r, x in zip(rows, on) if x))) >= KEEN: return "a copy needs" if there > 0 else "a copy could not be found"
    if not there >= R.FOUND + ONCE_IN_300 * math.sqrt(1 + part * part): return "a copy as loud"
    return "only" if mhz < 100 else ""
def width(D):
    """How much of the band has usable data in every scan, MHz, as the report says."""
    text = json.dumps(D["report"]); assert "weaker than S/N 8.0 in a scan" in text; return float(re.search(r"Of the band ([\d.]+) MHz", text)[1])
def outcome(k, D, M, could, most, mhz):
    """The outcome, its reason, the matches that count, and what the comparison with other drifts said. `could(k, rows)`: which matches agree in strength; None: all do."""
    on, rows = D["on"], D["rows"]; over = steps_over(rows); turns = [over / (n - 1) for n in rows]; F = lambda c: D["f0"] + D["foff"] * c
    if moved(k["on"]) <= 3 + k["on"]["wide"][0]: return "N", "it moves too little", 0, None
    path = R.path_of(k["on"], on, D["starts"], over * D["tsamp"]); c, a = R.matches(k["on"], D["heard"], on, path, F, turns); strength = could and (lambda x: could(k, x))
    left = len(c) if could is None or not len(c) else int(strength(a).sum())
    if left:
        own, tried, well = o = C.odds(C.Trail(k["on"], M, on, path, F, strength, turns), most); return ("E", "", left, o) if tried and well + 1 <= .01 * (C.OTHERS + 1) else ("N", "they could be there by chance", left, o)
    why = open_still(k, D, path, mhz); return ("N", why, 0, None) if why else ("S", "", 0, None)
def explained(D):
    """The real tones that the report lists and calls explained by `lookalikes`, with their outcomes there."""
    out = []
    for d in D["report"]["report"]["detections"]:
        said = {c["name"]: c["outcome"] for c in d["checks"]}
        if said["lookalikes"] != "Explained": continue
        at = float(re.search(r"at ([\d.]+) MHz", d["summary"])[1]); near = sorted(D["listed"], key=lambda k: abs(k["mhz"] - at)); snr = float(re.search(r"S/N ([\d.]+)", d["summary"])[1])
        k = min((k for k in near if abs(k["mhz"] - at) < 2e-6), key=lambda k: abs(k["snr"] - snr)); assert abs(k["snr"] - snr) < .1
        out.append(dict(k, checks={q: "S" if v == "Survived" else "E" if v == "Explained" else "N:" + v["NotRun"]["why"] for q, v in said.items()}))
    return out
def by_strength(D, scatter): return lambda k, a: np.any([R.could_be(k["on"]["snr"], np.maximum([o[0] for o in k["off"]], 0) + 2.33, D["on"], a, scatter, q) for q in (1, 2, 3)], axis=0)
if __name__ == "__main__":
    D = R.load(sys.argv[1]); now = sys.argv[2] == "now"; first, step = int(sys.argv[3]), int(sys.argv[4]); real = len(sys.argv) > 5; could = None if now else by_strength(D, float(sys.argv[2])); M = C.moving(D["heard"]); rows = []
    mhz = width(D)
    T = [k for k in (explained(D) if real else D["tones"]) if k.get("kind") != 9 or now][first::step]
    for k in T:
        o, why, left, odds = outcome(k, D, M, could, 392, mhz); said = k["checks"]["lookalikes"]
        rows.append(dict(level=k.get("level"), kind=k.get("kind"), mhz=k["mhz"], outcome=o, why=why, left=left, odds=odds and [float(x) for x in odds], said=said, others=[q for q, v in k["checks"].items() if q != "lookalikes" and v != "S"], same=said[0] == o and (o != "N" or said[2:].startswith(why))))
    json.dump(rows, sys.stdout)
