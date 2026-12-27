# 0004: The radio channel measures noise where it is used

turboSETI, the usual tool, takes one noise figure for a whole coarse channel and keeps only the
brightest hit within 784 channels. Its figure includes the receiver's rolloff, so it is typically 3.25
times too large ([Choza et al. 2024](https://arxiv.org/abs/2312.03943)), and a weak tone beside
bright interference is dropped without a word.

We measure the median and the median absolute deviation of every 1,024 channels (about 3 kHz). We widen
steep lines to cover the channels they cross during one spectrum. Instead of dropping what lies near a
bright line, we take the bright line out and search again behind it, up to three times.

**What is taken out is only ever lowered.** Its samples get the mean level of the noise over the scan, and one that is
already below that stays as it is. In a burst the spectra without it lie below the mean. Raised to it, they gave S/N to
every line that crosses them, and tones were made of nothing. We compared the lines in the six scans of Ross 128
([0005](0005-explaining-a-radio-tone.md)) from 1617 to 1629 MHz, where satellite phones send, with plain sums of the raw samples
along the same lines, in which what was taken out counts as the median of its own spectrum there:

| | Every sample set to the mean | Only lowered |
|---|---:|---:|
| Lines found at once: S/N more than 1 too high | 5 of 13,820 | 5 of 13,820 |
| Lines found behind brighter ones: S/N more than 1 too high | 50,117 of 60,271 | 121 of 21,383 |
| Lines found behind brighter ones: S/N below 7.9 by the plain sum, where a line needs 8 | 39,563 of 60,271 | 195 of 21,383 |
| Tones from 1024 to 1926 MHz that pass `off-source` | 15 | 5 |
| Tones there that are left with the roles of target and elsewhere swapped | 26 | 10 |
| SIMULATED tones among those bursts that come back, S/N 20 and 40 | 552 of 1440 | 588 of 1440 |

A [second program](https://github.com/0xRowdy/the-search/pull/68#issuecomment-8131506445) found the same without assuming any level for what was taken out:
48,447 of the 60,271 lines claimed more than all the power on them gives, and now 30 of 21,383 do.

Three consequences:

- Our S/N is **not** turboSETI's. The same tone scores several times higher here, so thresholds and
  published S/N values cannot be compared directly.
- turboSETI's method stays in the code (`Method.TurboSeti`, `legacy_noise`) for one purpose: to
  reproduce its published Voyager 1 numbers exactly in `the-search verify`.
- In even noise a weak line loses a little where it crosses a brighter one, because the samples below the mean stay: of 1280
  SIMULATED tones 1126 come back, against 1130 if every sample is set to the mean. In the real scans, at eight places between 1024 and
  1926 MHz, it is 4429 against 4431 of 8904. A steep line that crosses a bright one which hardly drifts loses most, up to 0.7 in S/N. Near
  the limit that is a lot: of 1530 SIMULATED tones of S/N 60 that cross one of S/N 10,000, 220 come back and not 532. In a real scan
  of the band around 1555 MHz it is 436 and not 452 of 512.
