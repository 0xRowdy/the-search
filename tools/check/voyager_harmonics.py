"""Does Voyager 1 send at the odd harmonics of its 22.5 kHz subcarrier in the scans of 2020? Shares no code with the program.

    pip install numpy==2.4.0 h5py==3.16.0 hdf5plugin==7.1.0
    python3 tools/check/voyager_harmonics.py FOLDER

FOLDER holds the six files of https://bldata.berkeley.edu/voyager_2020/single_coarse_channel/ (docs/research/01, "Known answer 2").

The telemetry is put on a square wave of 22.5 kHz (R. Ludwig and J. Taylor, "Voyager Telecommunications", DESCANSO Design and Performance Summary
Series, article 4, JPL 2002, section 2.2.4), and a square wave holds the odd harmonics and no even ones. We follow the carrier, which is loud, and add up
the power at the same distance from it in all spectra. That needs no search: the places are known beforehand.
"""
import glob, sys
import h5py, hdf5plugin, numpy as np

SUBCARRIER, WIDE = 22500.0, 600.0  # Hz. 160 bits in a second are sent as 320 symbols (same source), which spread each harmonic over some 600 Hz.

scans = []
for path in sorted(glob.glob(sys.argv[1] + "/*VOYAGER-1_00*.h5")):
    with h5py.File(path, "r") as h:
        d = h["data"]
        scans.append((d.attrs["tstart"] * 86400, float(d.attrs["tsamp"]), d.attrs["fch1"] * 1e6, d.attrs["foff"] * 1e6, d[:, 0, :].astype(np.float32)))
assert len(scans) == 6, "six files are needed"
start = scans[0][0]
t, f = [], []
for n, (at, step, first, chan, power) in enumerate(scans):
    if n % 2: continue
    near = int(round((8419.5427e6 - 0.38 * (at - start) - first) / chan))
    for row in range(len(power)):
        t.append(at - start + (row + .5) * step)
        f.append(first + chan * (near - 150 + np.argmax(power[row, near - 150:near + 150])))
path = np.polyfit(t, f, 2)
print(f"carrier: {path[2] / 1e6:.6f} MHz at the start, {path[1]:.4f} Hz/s, off the curve by {np.std(np.polyval(path, t) - f):.1f} Hz")

def added(which):
    """All spectra of these scans added up along the carrier, 200 kHz to either side, each scan in units of its own noise."""
    total = 0
    for at, step, first, chan, power in which:
        half = int(2e5 / abs(chan))
        one = np.zeros(2 * half + 1)
        for row in range(len(power)):
            mid = int(round((np.polyval(path, at - start + (row + .5) * step) - first) / chan))
            one += power[row, mid - half:mid + half + 1][::int(np.sign(chan))]
        total = total + one / np.median(one)
    return total, abs(chan)

for name, which in (("target", scans[::2]), ("elsewhere", scans[1::2])):
    total, chan = added(which)
    n = int(WIDE / chan)
    sums = np.convolve(total, np.ones(n), "same")
    hz = (np.arange(len(total)) - len(total) // 2) * chan
    out = []
    for k in range(1, 9):
        for sign in (-1, 1):
            at = sign * k * SUBCARRIER
            beside = sums[(abs(hz - at) > 1000) & (abs(hz - at) < 6000)][::n]  # independent blocks
            mid, spread = np.median(beside), 1.4826 * np.median(abs(beside - np.median(beside)))
            out.append(f"{sign * k:+d}: {(sums[np.argmin(abs(hz - at))] - mid) / spread:.1f}")
    print(f"{name}, S/N within {WIDE:.0f} Hz at so many times 22.5 kHz from the carrier: " + ", ".join(out))
