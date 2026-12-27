"""How far wrong an old list of orbits is, and how fast a satellite's tone drifts: docs/research/07-satellites-overhead.md.
Written on sgp4 (Vallado's own code) and skyfield, not on satellites/, so that it checks that too.

    pip install sgp4==2.27 skyfield==1.55
    python3 -I orbit_error.py OLD.txt NEW.txt MHZ [NAME...]     lists from before and after the scans of GJ 447

Both lists are carried to the 39 minutes from the start of the first scan and compared there. With names, only satellites whose name starts so."""
import sys
import numpy as np
from skyfield.api import EarthSatellite, load, wgs84

C = 299792.458
ts = load.timescale(builtin=True)
GBT = wgs84.latlon(38.433129, -79.839835, elevation_m=807.43)  # NRAO, GBT Proposer's Guide
STEP = 15.0
WHEN = ts.utc(2016, 5, 24, 0, 54, 32 + np.arange(0, 2341, STEP))  # MJD 57532.03787


def read(path):
    rows = [r.rstrip() for r in open(path, encoding="ascii") if r.strip()]
    sats = [EarthSatellite(rows[i + 1], rows[i + 2], rows[i].strip(), ts) for i in range(0, len(rows), 3)]
    return {s.model.satnum: s for s in sats}


def seen(sat):
    """Height in degrees, km/s away from the telescope, and the direction."""
    d = (sat - GBT).at(WHEN)
    p, v = d.position.km, d.velocity.km_per_s
    return d.altaz()[0].degrees, (p * v).sum(0) / np.sqrt((p * p).sum(0)), d


old, new = read(sys.argv[1]), read(sys.argv[2])
hz = float(sys.argv[3]) * 1e6
rows, drifts = [], []
for n in sorted(set(old) & set(new)):
    a, b = old[n], new[n]
    if sys.argv[4:] and not a.name.startswith(tuple(sys.argv[4:])):
        continue
    pa, pb = a.at(WHEN), b.at(WHEN)
    speed = np.sqrt((pb.velocity.km_per_s**2).sum(0))
    along = ((pa.position.km - pb.position.km) * pb.velocity.km_per_s).sum(0) / speed**2
    up_a, va, da = seen(a)
    up_b, vb, db = seen(b)
    up = up_b > 0
    drift = -hz / C * np.gradient(va, STEP)
    sky = da.separation_from(db).degrees[up].max() if up.any() else np.nan
    rows.append((b.epoch.tt - a.epoch.tt, np.median(abs(along)), sky, (abs(va - vb) * hz / C)[up].max() if up.any() else np.nan))
    if (up_a > 0).any():
        slow = STEP * (abs(drift[up_a > 0]) < 4.2).sum()
        drifts.append((drift[up_a > 0].min(), drift[up_a > 0].max(), slow, up_a.max(), a.name))
r = np.array(rows)
print(f"{len(r)} satellites, lists {np.median(r[:, 0]):.1f} days apart")
for i, what in enumerate(("seconds along the track", "degrees on the sky, at most while up", f"Hz at {hz / 1e6:.0f} MHz, at most while up"), 1):
    x = r[np.isfinite(r[:, i]), i]
    print(f"  {what:40s} median {np.median(x):8.3f}   nine in ten below {np.quantile(x, 0.9):8.3f}   worst {x.max():9.3f}")
print("drift while up, Hz/s, and seconds of it below 4.2 Hz/s:")
for lo, hi, slow, top, name in sorted(drifts, key=lambda x: -x[3]):
    print(f"  {name:24s} up to {top:4.1f} degrees  {lo:8.2f} to {hi:8.2f}  {slow:4.0f} s")
