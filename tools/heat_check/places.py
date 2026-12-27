"""How far AllWISE's place for a star is from Gaia's, in units of AllWISE's own error. Tests the limit MATCHED in
heat/chance.blood; docs/research/05-reproducing-hephaistos.md quotes the result.

    the-search heat --json > report.json
    uv run --no-project python -I tools/heat_check/places.py DIR report.json

Asks Gaia's archive three questions, 0.4 MB in all, and keeps the answers in DIR.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

MATCHED, REACH = 5.361, 6.5
# Bits of `xm_flag` (Gaia DR3 documentation, 15.2): AllWISE's one source is several stars for Gaia, or matched only
# after special treatment.
RESOLVED, SPECIAL = 4, 32 + 64
ASK = """select g.source_id,g.ruwe,n.xm_flag,n.angular_distance,w.ra_error,w.dec_error from gaiadr3.gaia_source as g
join gaiadr3.allwise_best_neighbour as n on n.source_id=g.source_id
join gaiadr1.allwise_original_valid as w on w.allwise_oid=n.allwise_oid where """


def ask(path, where):
    if not path.exists():
        query = " ".join((ASK + where).split())
        part = path.with_suffix(".part")
        form = ["REQUEST=doQuery", "LANG=ADQL", "FORMAT=csv", "QUERY=" + query]
        subprocess.run(["curl", "--disable", "-fsS", "--max-time", "120", "-o", part] + [a for f in form for a in ("--data-urlencode", f)] + ["https://gea.esac.esa.int/tap-server/tap/sync"], check=True)
        part.rename(path)
    return list(csv.DictReader(path.open()))


def show(name, rows):
    apart = [float(r["angular_distance"]) for r in rows]
    far = [a / max(float(r["ra_error"]), float(r["dec_error"])) for a, r in zip(apart, rows)]
    bins = [sum(lo <= a < hi for a in apart) for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 99))]
    beyond = [r for r, f in zip(rows, far) if f > MATCHED]
    several = sum(int(r["xm_flag"]) & RESOLVED > 0 for r in beyond)
    print(f"{name}: {len(rows)} stars, {len(beyond)} of them more than {MATCHED} errors away, the farthest {max(far):.1f}")
    print(f"  {several} of those {len(beyond)} are several stars for Gaia")
    print(f"  0 to 0.1 arcseconds {bins[0]}, to 0.2 {bins[1]}, to 0.3 {bins[2]}, to 0.5 {bins[3]}, farther {bins[4]}")


def group(detection):
    checks = {c["name"]: c for c in detection["checks"]}
    if checks["nebula"]["outcome"] == "Explained":
        return None
    beside = checks["heat beside the star"]
    if beside["outcome"] != "Explained":
        return "no shift seen"
    shift = re.search(r"W3 is ([0-9.]+) arcseconds off", beside["detail"])
    return "heat beside the star" if shift and float(shift[1]) < REACH else None


folder, report = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())["report"]
folder.mkdir(parents=True, exist_ok=True)
some = [r for k in (0, 1) for r in ask(folder / f"random-{k}.csv", f"g.random_index>={k}000000 and g.random_index<{k + 1}000000 and g.parallax>=3.2")]
show("random stars, RUWE under 1.4", [r for r in some if r["ruwe"] and float(r["ruwe"]) < 1.4 and int(r["xm_flag"]) & SPECIAL == 0])
groups = {d["target"]["name"].split()[-1]: group(d) for d in report["detections"]}
found = ask(folder / "found.csv", "g.source_id in (" + ",".join(sorted(i for i, g in groups.items() if g)) + ")")
for name in ("no shift seen", "heat beside the star"):
    show("the search, " + name, [r for r in found if groups[r["source_id"]] == name])
