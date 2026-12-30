"""Is an open tone among the bursts of Iridium's satellites steady, or made of a few bursts? The section "Are the open tones steady?" in
docs/research/07-satellites-overhead.md. Reads the scans themselves and shares no code with the program.

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I slices.py STAR FOLDER

STAR is gj447, gj699, gj406 or gj411, FOLDER holds the six scans of its search (radio-STAR.json of the release results-4 has their addresses, 77 GB).
For each scan of the star it follows the tone's line through the 16 spectra, as wide as the line smears in one of them, and prints
  top     how much of the line's power, beyond what lies beside it, is in the two strongest of the 16 spectra
  rest    the S/N of the other 14 together, each measured against the 512 channels to both sides in the same spectrum
  steady  the same `rest` for a SIMULATED tone that is equally strong in all 16 spectra and as strong as the line in all, added at 8 places beside it: median, lowest"""
import glob, sys
import h5py, hdf5plugin, numpy as np

# What the program followed: MHz in the first spectrum of the star's three scans, and the channels that the line moves by until the last one. From a build of
# version 0.3.0 that prints them, and for 1619.465223 MHz of version 0.4.0.
TONES = {
    "gj447": [[(1624.350863, -390), (1624.353004, -391), (1624.355222, -392)], [(1619.528069, 391), (1619.524961, 391), (1619.521908, 392)],
              [(1619.361106, 392), (1619.358322, 391), (1619.355937, 361)], [(1619.465223, 392), (1619.462529, 391), (1619.459419, 392)]],
    "gj699": [[(1626.126924, 376), (1626.124287, 391), (1626.121564, 392)], [(1626.126680, 392), (1626.123904, 391), (1626.121145, 392)],
              [(1624.218100, 391), (1624.215426, 364), (1624.212808, 382)], [(1622.754696, 380), (1622.752156, 375), (1622.749737, 391)],
              [(1622.591754, 392), (1622.589361, 391), (1622.586786, 390)]],
    "gj406": [[(1626.436963, 392), (1626.434034, 389), (1626.431043, 363)], [(1624.351598, 376), (1624.347864, 390), (1624.343803, 391)],
              [(1621.741477, 392), (1621.738585, 392), (1621.735832, 392)], [(1619.467540, 390), (1619.465424, 391), (1619.462881, 366)]],
    "gj411": [[(1624.965646, 392), (1624.962572, 392), (1624.959377, 392)], [(1621.463025, 392), (1621.460822, 364), (1621.458270, 390)]],
}
SIDE = 512       # channels to each side that a spectrum is measured against
ROOM = 3000      # channels read to each side of the line's first place


def spread(x): return 1.4826 * np.median(abs(x - np.median(x)))


def look(path, mhz, steps):
    with h5py.File(path, "r") as f:
        d = f["data"]
        first = round((mhz - d.attrs["fch1"]) / d.attrs["foff"])
        x = d[:, 0, first - ROOM:first + ROOM + 1].astype(float)
    n = len(x)
    wide = abs(steps) // (n - 1) + 1
    mean = np.array([np.convolve(row, np.ones(wide) / wide, "valid") for row in x])  # mean[r, c]: channels c to c + wide - 1
    at = [round(ROOM + steps * r / (n - 1) - (wide - 1) / 2) for r in range(n)]

    def measure(by, add=0.0):
        """The power and the S/N in each spectrum of a line that lies `by` channels beside the tone's."""
        power, snr = [], []
        for r in range(n):
            a = at[r] + by
            beside = np.r_[mean[r, a - SIDE - wide:a - wide], mean[r, a + wide:a + wide + SIDE]]
            power.append(mean[r, a] + add - np.median(beside))
            snr.append(power[-1] / spread(beside))
        order = np.argsort(power)[::-1]
        return sum(power), np.array(power)[order], np.array(snr)[order]

    total, power, snr = measure(0)
    rest = lambda s: s[2:].sum() / (n - 2) ** 0.5
    steady = sorted(rest(measure(by, total / n)[2]) for by in (-450, -350, -250, -150, 150, 250, 350, 450))
    return power[:2].sum() / total, rest(snr), np.median(steady), steady[0]


if __name__ == "__main__":
    scans = sorted(glob.glob(sys.argv[2] + "/*.h5"))
    assert len(scans) == 6, scans
    for lines in TONES[sys.argv[1]]:
        said = [look(scans[2 * k], *line) for k, line in enumerate(lines)]
        print(f"{lines[0][0]:.6f} MHz", *(f"scan {2 * k + 1}: top {100 * t:.0f}%, rest {r:.1f}, steady {s:.1f} ({low:.1f})" for k, (t, r, s, low) in enumerate(said)), sep=" | ", flush=True)
