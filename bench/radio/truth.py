"""Truth table and quiet-channel list for the completeness test. Uses only the two scans, no search tool.

    truth.py injected.h5 control.h5 truth.csv quiet.csv

The control is the same observation without injections, so injected - control is the injected power itself.

truth.csv, one row per injection:
  f_start_mhz, drift_hz_s, width_ch, zscore   as stored in the file under /setigen
  snr_1ch    injected power summed along the true track in the best single channel, over the noise of such sums
  snr_box    the same for the best boxcar of 1..64 channels (noise scaled by sqrt(width)); box_ch is that width
  bg_snr     highest control-only path sum (true drift) within 20 channels of the track, in the same units
Noise is 1.4826*MAD of control path sums at the true drift, within 1000 channels of the track.

quiet.csv, one row per coarse channel: number of fine channels with an outlier in the control scan. A channel is quiet if
no fine channel exceeds 8 sigma in the 16-spectrum sum or 10 sigma in any one spectrum. Sigma and baseline are local
(1024-channel blocks). Outer 5% on each side and 16 channels around DC are not used for this decision.
"""
import csv, sys
from multiprocessing import Pool

import h5py, hdf5plugin, numpy as np  # noqa: F401  (hdf5plugin registers the bitshuffle filter on import)

NF = 1 << 20
inj, ctl, out_truth, out_quiet = sys.argv[1:]


def robust(x, axis=-1):
    m = np.median(x, axis=axis, keepdims=True)
    return m, 1.4826 * np.median(np.abs(x - m), axis=axis, keepdims=True)


def coarse(c):
    with h5py.File(inj) as a, h5py.File(ctl) as b:
        A, B, g = a["data"], b["data"], a["setigen"]
        fch1, foff, dt, nt = B.attrs["fch1"], B.attrs["foff"], B.attrs["tsamp"], B.shape[0]
        t = [g[k][...] for k in ("start_frequency", "drift_rate", "signal_width", "zscore")]
        pad = 4096  # so that tracks near a coarse-channel edge keep their neighbours
        lo, hi = max(0, c * NF - pad), min(B.shape[2], (c + 1) * NF + pad)
        y = B[:, 0, lo:hi].astype("f8")
        d = A[:, 0, lo:hi].astype("f8") - y
    rows = []
    for i, (f, dr, w, z) in enumerate(zip(*t)):
        k0 = (f - fch1) / foff
        if int(k0) // NF != c:
            continue
        slope = dr * dt / (foff * 1e6)
        start = int(round(k0)) - lo
        r = np.arange(nt)[:, None]
        k = np.arange(-1000, 1001)[None, :]
        idx = np.clip(start + k + np.rint(slope * (r + 0.5)).astype(int), 0, y.shape[1] - 1)
        bg, sig = y[r, idx].sum(0), d[r, idx].sum(0)
        med, sigma = (float(v[0]) for v in robust(bg))
        boxes = [(np.convolve(sig, np.ones(n), "same").max() / (sigma * n ** 0.5), n) for n in range(1, 65)]
        snr_box, box = max(boxes)
        rows.append([i, c, f"{f:.9f}", f"{dr:.6f}", int(w), f"{z:.4f}", f"{sig.max() / sigma:.3f}", f"{snr_box:.3f}", box,
                     f"{(bg[980:1021].max() - med) / sigma:.2f}"])
    own = y[:, c * NF - lo:(c + 1) * NF - lo]
    keep = np.ones(NF, bool)
    keep[:NF // 20] = keep[-NF // 20:] = False
    keep[NF // 2 - 16:NF // 2 + 17] = False

    def outliers(x, cut):
        m, s = robust(x.reshape(*x.shape[:-1], -1, 1024))
        return ((x.reshape(*x.shape[:-1], -1, 1024) - m) / s).reshape(x.shape) > cut
    n_sum = int((outliers(own.sum(0), 8) & keep).sum())
    n_row = int((outliers(own, 10).any(0) & keep).sum())
    f_lo, f_hi = sorted((fch1 + c * NF * foff, fch1 + (c + 1) * NF * foff))
    return rows, [c, f"{f_lo:.4f}", f"{f_hi:.4f}", n_sum, n_row, int(n_sum == 0 and n_row == 0)]


if __name__ == "__main__":
    with h5py.File(ctl) as b:
        n = b["data"].shape[2] // NF
    with Pool(8) as p:
        res = p.map(coarse, range(n), chunksize=1)
    with open(out_truth, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("id,coarse,f_start_mhz,drift_hz_s,width_ch,zscore,snr_1ch,snr_box,box_ch,bg_snr".split(","))
        w.writerows(sorted(r for rows, _ in res for r in rows))
    with open(out_quiet, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("coarse,f_lo_mhz,f_hi_mhz,outliers_sum,outliers_row,quiet".split(","))
        w.writerows(q for _, q in res)
