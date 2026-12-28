"""Second, fully simulated check: 80 equal chirps, -10 to +10 Hz/s, ideal S/N 103.9 (README_multichirp.txt on the server).

    multichirp.py <dir with <tool>.{dat,csv,json}>  > multichirp.csv

Truth is not stored in the file. It is taken from the README: 80 chirps equally spaced over 6002.20-6003.80 MHz and
-10 to +10 Hz/s. The README does not say where on the track the frequency is. A fit of (reported - truth) on drift gives
2.8 s for seticore and turboSETI, 3.0 s for hyperseti (half a spectrum is 2.9 s) and 22.9 s for seticore2 (half the scan is
22.9 s), so it is the frequency at the start of the scan.
"""
import csv, glob, os, sys
import numpy as np
import hits

NT, DT, FOFF = 8, 5.726623061333328, 2.7939677238464355e-06
f = np.linspace(6002.20, 6003.80, 80)
d = np.linspace(-10, 10, 80)
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("tool,hits,recovered,total,recovered_abs_drift_le_1,total_le_1,recovered_gt_5,total_gt_5,median_snr_le_1,median_snr_gt_5".split(","))
for p in sorted(glob.glob(sys.argv[1] + "/*.dat") + glob.glob(sys.argv[1] + "/*.csv") + glob.glob(sys.argv[1] + "/*.json")):
    tool = os.path.basename(p).rsplit(".", 1)[0]
    h = hits.load(p, tool, (NT - 1) * DT / 2)
    best = np.full(80, np.nan)
    for i in range(80):
        s = h["snr"][(abs(h["f_mid"] - f[i] - d[i] * NT * DT / 2 / 1e6) < 40 * FOFF) & (abs(h["drift"] - d[i]) < 0.6)]
        if len(s):
            best[i] = s.max()
    ok, lo, hi = ~np.isnan(best), abs(d) <= 1, abs(d) > 5
    med = lambda s: f"{np.nanmedian(best[s]):.1f}" if ok[s].any() else ""
    w.writerow([tool, len(h), ok.sum(), 80, ok[lo].sum(), lo.sum(), ok[hi].sum(), hi.sum(), med(lo), med(hi)])
