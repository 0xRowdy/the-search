"""How much stronger than what lies 17 to 40 Hz beside it can one channel be in a burst of Iridium's? The table under "How
narrow a line can a burst make?" in docs/research/07-satellites-overhead.md. SIMULATED bursts of random data, without noise,
as Breakthrough Listen's fine spectra see them.

    pip install numpy
    python3 -I bursts.py"""
import numpy as np

WIDTH = 2.835503418  # of a channel, Hz. One Fourier transform takes 1 / WIDTH = 0.353 s, and one spectrum holds 51
SYMBOLS = 25000  # a second, and the bursts below in seconds: ICAO, AMS(R)S Manual, Part II, version 4.0, section 2
ROW = [0.02, 0.11, 0.20, 0.29]  # when four bursts begin, in frames of 90 ms
channels = np.arange(-1500, 1501)  # all in the flat part of a burst
near, far = int(np.ceil(17 / WIDTH)), int(40 / WIDTH)
beside = (np.abs(np.arange(-far, far + 1)) >= near) / (2 * (far - near + 1))
rng = np.random.default_rng(1)


def spectrum(begins, lasts, same):
    out, data = np.zeros(len(channels), complex), None
    for begin in begins:
        n = int(lasts * SYMBOLS)
        if data is None or not same: data = 1j ** rng.integers(0, 4, n)
        out += np.exp(-2j * np.pi * np.outer(channels * WIDTH, begin + np.arange(n) / SYMBOLS)) @ data
    return abs(out) ** 2


for name, begins, lasts, same, transforms, times in (
    ("one of 8.28 ms", [0.1], 0.00828, False, 1, 40),
    ("four of 8.28 ms", ROW, 0.00828, False, 1, 40),
    ("four of 8.28 ms with the same data", ROW, 0.00828, True, 1, 40),
    ("one of 20.32 ms", [0.1], 0.02032, False, 1, 40),
    ("four of 8.28 ms in each transform of a spectrum", ROW, 0.00828, False, 51, 8),
):
    ratio = []
    for _ in range(times):
        power = sum(spectrum(begins, lasts, same) for _ in range(transforms))
        ratio.append(power[far:-far] / np.convolve(power, beside, "valid"))
    ratio = np.concatenate(ratio)
    print(f"{name}: of {len(ratio)} channels {np.mean(ratio > 4):.2%} above 4 times, most {ratio.max():.1f} times")
