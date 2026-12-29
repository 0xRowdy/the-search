# 0004: The radio channel measures noise where it is used

turboSETI, the usual tool, takes one noise figure for a whole coarse channel and keeps only the
brightest hit within 784 channels. Its figure includes the receiver's rolloff, so it is typically 3.25
times too large ([Choza et al. 2024](https://arxiv.org/abs/2312.03943)), and a weak tone beside
bright interference is dropped without a word.

We measure, for each channel, the median and the median absolute deviation of the 1,024 channels around it (about 3 kHz). We widen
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

**The noise is that around each channel, not that of a block.** Up to version 0.2.0 it was measured in blocks of 1,024 channels, counted from
where the reading began. That place hangs on the largest drift and the length of the cadence. So a cut of a file, or another set-up, gave the same tone
another S/N ([issue 103](https://github.com/0xRowdy/the-search/issues/103)). Lines of a GPS satellite in the first scan of Lalande 21185, S/N in that scan
alone, by `tools/check/local_noise.py`, which shares no code with the program:

| Line, MHz | Whole file, up to 0.2.0 | Blocks counted from channel 0 of the file | Blocks from every place: least, median, most | Around each channel |
|---|---:|---:|---:|---:|
| 1575.631057 | 297 | 668 | 282, 556, 776 | 577 |
| 1575.650057 | 278 | 381 | 255, 342, 425 | 287 |
| 1575.436056 | 387 | 319 | 312, 376, 495 | 334 |
| 1575.563058 | 171 | 228 | 151, 191, 236 | 173 |
| 1575.816056 | 82 | 78 | 62, 79, 88 | 87 |

We tried two ways out. Blocks counted from channel 0 of the file are two changed lines. The noise around each channel keeps 1,024 values in order and
changes one of them from one channel to the next. Between them:

| | Blocks from channel 0 | Around each channel |
|---|---:|---:|
| A cut has the S/N of the whole file | only if it begins with a whole block | wherever it begins |
| Tones from 1532.43 to 1533.88 MHz in the scans of Ross 128 with the same S/N in a cut and in the whole file | up to 0.2.0: 0 of 2191 | 2302 of 2302 ² |
| Two lines that a GPS satellite sends equally strong differ in S/N by a factor of, in the middle case and in nine of ten (271 pairs) | 1.18, 1.53 ¹ | 1.14, 1.38 |
| SIMULATED noise with nothing in it, flat: signals above S/N 5 in three scans of 2^19 channels | 202 | 189 |
| The same with the fall at the edge of a coarse channel | 413 | 231 |
| Signals above S/N 8, where we search, in that | 0 | 0 |
| SIMULATED tones put into that and found again, of 595 | 313 | 316 |
| Processor time for a quiet piece of Ross 128, 2^20 channels, with its simulated tones | 53 s | 60 s |
| The same for a crowded one, 1532.4 to 1533.9 MHz, without them | 127 s | 94 s |

¹ Over blocks from 32 places. The noise in the lines themselves keeps the factor above 1.

² The cut has 5 more. How far a drift may bend is worked out for the middle of a file, 1475 MHz for the whole and 1533 MHz for the cut. With one
number for both, the lists are the same.

**Why the blocks lost.** They make cuts agree only by custom: the place is still arbitrary, and between strong lines the S/N follows it. On a slope the
level of a block is too low at one end and too high at the other, which gives false signals. And where the level takes a step inside a block, the
smaller side gets any S/N at all: see below. Blocks that overlap by three quarters still spread from 520 to 614 for the first line of the table.

A real step is where two coarse channels meet at 1609.863 MHz in a scan of M 31, `blc73_guppi_58832_16209_MESSIER031_0057`: the level is 26% higher on one side
([issue 142](https://github.com/0xRowdy/the-search/issues/142)). Where two others meet at 1674.316 MHz it is 6%. We searched the three coarse channels around each.
Tones reported within 4,096 channels of the step, by the least S/N asked for:

| | 10 | 8 | 6.95 | 6 |
|---|---:|---:|---:|---:|
| 1609.863 MHz, 0.2.0 | 4, up to S/N 25.8 | 2 | 2 | 3 |
| 1609.863 MHz, around each channel | 0 | 0 | 0 | 0 |
| 1674.316 MHz, 0.2.0 | 0 | 1 | 3 | 4 |
| 1674.316 MHz, around each channel | 0 | 0 | 0 | 0 |

**How much hung on the place of the blocks.** The whole scans of Ross 128, searched with the blocks of version 0.2.0, with those begun 512 channels
earlier, and with the noise around each channel:

| | 0.2.0 | Half a block earlier | Around each channel |
|---|---:|---:|---:|
| Signals above S/N 8 in the scans of the target | 452,965 | 452,298 | 446,063 |
| Tones followed | 59,977 | 59,876 | 59,766 |
| Of these with one of 0.2.0 within 30 Hz | | 57,026 | 57,766 |
| Their S/N over that of 0.2.0, nine of ten | | 0.86 to 1.17 | 0.89 to 1.11 |
| Tones not heard elsewhere | 12 | 6 | 4 |
| The same with the roles of target and elsewhere swapped | 1 | 3 | 4 |

So one tone in twenty came and went with the blocks. Of the 12 not heard elsewhere none kept that verdict when they moved: 9 were not followed any more,
and 3 were heard elsewhere.

**The same in the scans of three stars**, as in the release `results-3`, which was made with 0.2.0, and now:

| | Ross 128 | Wolf 359 | Lalande 21185 |
|---|---:|---:|---:|
| Signals above S/N 8 in the scans of the target | 452,965, now 446,063 | 399,651, now 392,418 | 498,630, now 486,375 |
| Tones followed | 59,977, now 59,766 | 53,549, now 53,261 | 54,537, now 54,255 |
| Tones not heard elsewhere | 12, now 4 | 10, now 10 | 7, now 5 |
| Of these in both lists | 1 | 3 | 2 |
| Of these open | 4, now 4 | 4, now 4 | 5, now 2 |
| Open in both | 1 | 0 | 0 |
| With the roles of target and elsewhere swapped | 1, now 4 | 10, now 8 | 22, now 35 |
| Slow SIMULATED tones that come back, up to 0.16 Hz/s | 2961 of 4480, now 2924 | 2933 of 4424, now 2963 of 4480 | 2865 of 4312, now 2897 |
| Faster ones | 1470 of 4424, now 1476 of 4480 | 1465 of 4424, now 1483 | 1440 of 4256, now 1443 |

Of all the slow ones 66.3% came back and now 66.2%, of the faster ones 33.4% and now 33.5%.

**Why more tones of Lalande 21185 are left with the roles swapped.** Of the 35 now, 18 lie from 1206.3 to 1208.0 MHz, in a band of navigation
satellites. Of the 22 before it is 4. They are lines of one signal: all lie on one grid of 50 Hz, off by 1.0 Hz (rms), and none of 400 sets of random
places comes near that. Without this signal it is 18 and now 17. The signal is not only elsewhere. In the first and third scan of the star it
has lines with the same drift. But its lines lie on each other's tracks, so it cannot be told what is on one of them, and the count of swapped tones takes such a
tone for one that is not heard on the star.

How many are counted hangs on the place of the blocks more than on anything else. We searched 1200 to 1212, 1524 to 1572 and 1616 to 1628 MHz
again with version 0.2.0 and its blocks begun 0, 128, 512 and 640 channels earlier, in builds that also print these tones. The ranges are
where most of them lay in the searches above:

| | 0, as released | 128 | 512 | 640 | Around each channel |
|---|---:|---:|---:|---:|---:|
| Tones with the roles swapped | 19 | 25 | 53 | 40 | 33 |
| Of these in the one signal | 4 | 12 | 34 | 26 | 18 |
| Of all of them, nothing heard in any scan of the star | 7 | 8 | 12 | 7 | 10 |
| Tones not heard elsewhere | 7 | 10 | 15 | 11 | 5 |
| Of these, nothing heard in any scan elsewhere | 5 | 8 | 6 | 10 | 3 |

So the release had the place that gives the fewest swapped tones of the four, by chance. The noise around each channel gives a number
within what blocks give. It left fewer tones that are not heard elsewhere than any of the four. That is one star and three ranges, and Wolf 359 has 10 both times, so we do not say
that it explains more. More cadences would tell, each searched whole with several places of the blocks.

**An open tone among the bursts of Iridium says little, before and now.** Of the 21 tones of the three stars that were open before or are now, and are not open in
both, 20 lie from 1616 to 1626.5 MHz. We looked at each. In one scan the line is hardly above S/N 8, or several lines through one burst do as
well, or what is on the track elsewhere is just loud enough to count or just not. A small change of the noise then decides.

**What is missed now.** A signal that fills more than half of the 1,024 channels, about 1.4 kHz, is taken for noise in its middle, and so are the lines
in it. With blocks that hung on luck. 1533.561353 MHz in Ross 128 lies in a signal that fills 90% of the channels around it. In the first scan it had S/N 172
in the best of 32 places of the blocks and 3 in the middle one, and now it has 4. Version 0.2.0 followed 70 tones above S/N 100 in those scans with nothing
within 300 Hz of them now, all heard elsewhere too. 47 of them have S/N below 8 in the first scan now, and 45 of these had that in the middle place of the
blocks. The loudest of all, S/N 14,549, was a line at the edge of a broad signal: 7949 in the first scan in the best place, 45 in the middle one, 24 now
(`tools/check/local_noise.py tones`, for a list from a build that also prints every tone followed).

Around lost data the channels are still taken in blocks, counted from channel 0 of the file, and the last 512 channels of a cut have the noise of its last 1,024.

**Two lines as loud as each other can change places.** Each sideband of Voyager 1 in 2020 is a pair of lines 321 Hz apart. In the first scan they had S/N 87.5
and 87.7, and 87.4 and 88.1. Now it is 86.4 and 86.3, and 87.9 and 87.3. So `the-search verify` now follows the other two, which are those that turboSETI gives.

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
