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

**A line beside a brighter one is only dropped if it can be its spill.** A plain Fourier transform puts 1 / (pi d)^2 of a tone's power into a channel d channels away. Up to version 0.3.0
every line was dropped that lay where this gives S/N 1/4 or more, however strong it was: 35 channels to each side of a tone of S/N 2,802. So of two equally strong tones there
only one was left, in each scan the one that the noise made stronger, and mostly no drift fitted all three
([issue 172](https://github.com/0xRowdy/the-search/issues/172)). Now a line inside that zone stays if it is stronger than S/N 10 and than 40 times 1 / (pi d)^2 of the brighter one, and
when a bright line is taken out, such a line beside it stays in the data. Lines that touch are one signal as before, so a pair is followed whichever of its lines is the louder.

The 40 comes from real lines. These are the 18 above S/N 10,000 in the scans of Ross 128 between 1532.414 and 1533.900 MHz, on both sides
(`tools/check/close_tones.py skirts`):

| Channels away | 2 | 3 | 5 | 8 | 9 | 10 | 11 | 12 | 20 | 30 | 44 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Power there over 1 / (pi d)^2 of the line, middle line, the stronger side | 0.8 | 0.8 | 0.7 | 0.9 | 1.8 | 15 | 3.4 | 1.4 | 0.9 | 0.8 | 0.8 |
| Nine of ten lines have less than | 1.4 | 1.3 | 1.2 | 1.6 | 3.8 | 20 | 13 | 2.1 | 1.5 | 1.2 | 1.3 |

So the formula holds, but for one thing: **almost every bright line has two companions about 28 Hz away, one on each side**, mostly with 1 to 2% of its power. They are there beside the lines of
different transmitters, in the scans of Lalande 21185 of another night, beside the receiver's own spike at 1500 MHz (0.6 to 2%), and beside the carrier of Voyager 1, received at 8.4 GHz (2.4% in the scan
of 2015, 24 to 26 times the formula, and 0.7 to 1.1% in those of 2020). So they are the telescope's. We do not know what makes them. The two lines of issue 172 are such companions, of the spike
between them. With 40, companions still count as spill. Lines of a modulated signal, as of GPS, are far broader than the formula: half as strong 5 channels away. What is more than 40 times too
strong now counts as a line, and is joined to the same signal.

40 is not far above all that the receiver does. Its spike at 1300 MHz has companions of 0.6 to 8.7% in 18 scans of Lalande 21185, Wolf 359 and Ross 128, 6 to 86 times the formula on the stronger side
and more than 40 times in eight of them. There they count as lines, and the spike as a signal 12 to 22 channels broad. It is still one tone in each star, heard elsewhere, as before.

SIMULATED pairs, S/N 20 to 3,000 in one scan, 3 to 100 channels apart, steady and drifting up to 40 channels in a scan:

| | Pairs | Both followed, before and now | Only one | None |
|---|---:|---:|---:|---:|
| Equally strong, inside the zone | 612 | 100, now 569 | 168, now 21 | 344, now 22 |
| 1:2 to 1:100, inside the zone, the weaker one above 40 times the formula | 1584 | 240, now 1462 | 1344, now 122 | 0, now 0 |
| The same, below it | 756 | 1, now 3 | 755, now 753 | 0, now 0 |
| Further apart than the zone | 1908 | 1724, now 1733 | 95, now 86 | 89, now 89 |

Most of the pairs still lost have a tone of S/N 20 that drifts 40 channels in a scan, which is too faint when it is alone too.

In 34 cuts of the scans of Ross 128, Wolf 359 and Lalande 21185, the skirts do not come back. Tones followed, with time on one core and no simulated tones:

| | 0.3.0 | Now | Of these new ¹ | Gone ¹ | Not heard elsewhere | Processor time |
|---|---:|---:|---:|---:|---:|---:|
| 1532.4 to 1533.9 MHz, crowded | 2444 | 2621 | 178 | 1 | 0, now 0 | 94 s, now 28 s |
| 1575.4 to 1576.2 MHz, GPS | 987 | 933 | 15 | 69 | 0, now 0 | 101 s, now 59 s |
| 1623.6 to 1626.6 MHz, Iridium | 11 | 11 | 0 | 0 | 1, now 1 | 51 s, now 38 s |
| 1417.8 to 1420.8 MHz, quiet | 5 | 5 | 0 | 0 | 0, now 0 | 10.3 s, now 10.3 s |
| 30 others | 2296 | 2315 | 24 | 5 | 16, now 17 | 325 s, now 214 s |

¹ No tone within 30 Hz in the other list.

Of the 217 new tones 216 have at least 107 times the power there that the formula gives of any line beside them, so they are no skirts. The other is the pair of issue 172, whose
bright line the search leaves out as the receiver's. Of the 178 in the crowded cut 165 have a line above S/N 10 at 3 to 6 channels from them in the first scan, as only 464 of all 2444 old ones do: these
are the close lines that got lost. All but one of the 217 are heard elsewhere too. That one moves as fast as the search goes, among the bursts of satellite phones, where the old
search has two like it. In GPS a line of the code often gave several tones side by side, and now gives one: 159 of the old tones had another within 100 Hz, and now 74 have. Nine old ones
have nothing within 100 Hz of them now, and eight new ones had nothing there before.

In the whole search of Lalande 21185, from 1024 to 1926 MHz, 54,255 tones were followed and now 54,418 are. 448 of them had none within 100 Hz before, and 48 of the old ones have none
now. **Some of those 48 are lost tones.** Ten were in the first scan inside a signal that is still followed, and 38 were not. 30 of the 38 lie in the bands of navigation satellites, mostly
with a drift that differs from scan to scan, so the old track was hardly one signal. Four others are broad.
But the last four are thin steady tones, there in all three scans:

- 1556.060199 and 1556.088370 MHz. From one scan to the next the search took the signal whose place and drift fit best, however strong it was. With more lines beside a tone it took one of S/N 9 or 10
  instead of the tone, which had S/N 45 and 17, and that one was not there in the third scan. S/N counts now, see below, and both are followed again.
- 1535.339560 MHz. Two lines 4 channels apart look like one with 5 steps of drift in the third scan. Before, the signal was broader in the second scan, and such a change was allowed.
- 1547.441848 MHz. In the third scan it has S/N 8.0, just enough. A steep line of S/N 9.9 that crosses it there now takes two of its 16 samples.

Far more are won than lost. The [review](https://github.com/0xRowdy/the-search/pull/178#issuecomment-8187121809) made its own list of 20,767 steady tones in 13 other cuts: 16,249 of them were followed
before and 17,807 are now, 34 of them only before. All 496 are heard elsewhere too. The five tones that are not heard elsewhere are the same as before, and 78 are left with the roles of target and elsewhere swapped, as before.

It takes less time because a hit is measured again only without the lines that can have spilled into it.

SIMULATED tones, added one at a time to those cuts, come back as often as before: 1,308 of 2,800, and 1,310 with 0.3.0. In the crowded cut it is 221 of 560 and in the quiet one 588 of 1,120, both times;
in the Iridium one 499 of 1,120 and not 501.

**What is still missed.** One of two lines that are closer than their strengths allow: 3 channels (8 Hz) if they are up to 2 times apart in strength, 7 channels for 12 times, 10 for 25, 20 for 100.
A companion that drifts another way than the bright line is only found if it shows before that line is taken out. A telescope that adds more than 40 times
the formula to its lines would have its skirts counted as lines. And the completeness in a report is that of single tones, which the report says.

**How far a track may bend is worked out where the tone is.** The turning Earth changes the drift of a tone of frequency f by at most SPIN³ · RADIUS · f / c each second, with
SPIN = 7.292115 × 10⁻⁵ rad/s and RADIUS = 6,378,136.6 m ([IERS Conventions 2010](https://www.iers.org/fileadmin/SharedDocs/Publikationen/EN/IERS/Publications/tn/TechnNote36/tn36_015.pdf), tables 1.2 and 1.1): that is 8.25 × 10⁻¹⁵ f. So over a time t a tone can leave a straight line by half
of that times t². Until [issue 210](https://github.com/0xRowdy/the-search/issues/210), f was the middle of the file. In a file of all of L band that allowed too much at the lower end and too little at the
upper one, and a cut could give another answer than the whole:

| Frequency of the tone, MHz | From a straight line after 30 minutes, channels of 2.84 Hz | With the middle of 1,475 MHz for all |
|---:|---:|---:|
| 1,026 | 4.8 | 7.0 |
| 1,475 | 7.0 | 7.0 |
| 1,926 | 9.1 | 7.0 |

Now f is the frequency of the tone, wherever the file begins and ends. This is the most for a telescope and a star on the equator. Elsewhere it is less, by the telescope's distance from the Earth's axis and the cosine of the declination:
at Green Bank 0.7845 of it at most. The limit does not go by that. It may only err by following too much.

`tools/check/bent_tones.py`, which shares no code with the program, makes SIMULATED tones that bend as much as that. Followed through all scans of the target, with the middle for all and now:

| SIMULATED tones of S/N 40 | 1,026 MHz | 1,475 MHz | 1,926 MHz |
|---|---:|---:|---:|
| Scans of 5 minutes, as far apart as those of Wolf 359. The most on the equator, of 387 each | 385 → 385 | 384 → 384 | 382 → 387 |
| Scans of 30 minutes. The most on the equator, of 387 each | 253 → 248 | 211 → 211 | 0 → 193 |
| Of these, the ones that drift by 0.5 Hz/s at most | 249 → 244 of 249 | 208 → 208 of 240 | 0 → 189 of 232 |
| Scans of 30 minutes. The most at Green Bank, those that drift by 0.5 Hz/s at most | 252 → 252 of 252 | 244 → 244 of 244 | 185 → 241 of 241 |

- *Long scans.* In scans of 30 minutes the program searches for drifts of up to 0.5 Hz/s, as the report says. 138, 147 and 155 of the 387 tones drift faster in the middle of a scan. Of those that do not, 5, 32 and 43 are still
  lost if they bend as on the equator. Each scan shows them, as the review below found, but a tone that bends within a scan can lie three steps off the straight line that fits it best, and beside the bend only two are allowed. With two steps more 232 of 240 and
  218 of 232 are followed at 1,475 and 1,926 MHz. The [review of #211](https://github.com/0xRowdy/the-search/pull/211#issuecomment-8210652446) simulated it on its own: with the most that Green Bank can see, the old limit lost 30 of 122 tones at 1,926 MHz, and now none is lost.
- *Short scans.* There the drift is known only roughly. That leaves more room than the bend itself, and for SIMULATED tones little changes. But the change of the drift is counted in whole steps. In the scans of Ross 128 a thin tone may change it by three of
  them from 1,870 MHz on and by two below. With the middle it was two everywhere. So from 1,915 to 1,926 MHz 557 tones are followed there now, and 54 before. All 557 are heard elsewhere too.

Four coarse channels in the real scans of each of three stars, searched as part of the whole file and as a cut of their own, without SIMULATED tones:

| | Followed, whole and cut, before | Now | Only in the sum and only at the target, before | Now |
|---|---:|---:|---:|---:|
| Wolf 359, 1170 to 1182 MHz | 5513, 5512 | 5512, 5512 | 1430, 1433 | 1433, 1433 |
| Ross 128, 1525 to 1537 MHz | 12489, 12528 | 12528, 12529 | 197, 197 | 197, 197 |
| Lalande 21185, 1692 to 1704 MHz | 9, 9 | 9, 9 | 4, 4 | 4, 4 |

Now whole and cut have the same tones with the same S/N, but for the last 0.2 MHz at either end of a cut, where the channels beyond it are missing. In the cut of Ross 128 one tone more is followed there, two of the sum are others, and one of
the sum that is also heard elsewhere is missing, 0.13 MHz from the end. With one coarse channel more on either side all are the same (review of #211).

**S/N helps to choose how a track goes on, but rules nothing out.** A signal may be off in place and in drift, each by 1 at the most, and the one with the smallest sum was taken. Beside a tone that stands
still, a faint line can win that by a hair ([issue 185](https://github.com/0xRowdy/the-search/issues/185)). Now 0.3 times the natural logarithm of how much louder or fainter it is than expected is added, so 3 times as loud, or a third,
counts 0.33. If the track so chosen does not reach the last scan, it is made once more from the beginning with place and drift alone. So every signal of the
first scan that was followed before still is. But its track can go another way, and a few that were right before are not now: in 134 cuts of its own the
[review](https://github.com/0xRowdy/the-search/pull/187#issuecomment-8192533558) counts 27 such tones of 24,641, and 895 that are followed rightly only now.

We compared that with two other ways. "Steady tones" are peaks of S/N 15 or more within 3 channels of the same place in the raw samples of all three scans of the target, found without the search. For the count by
chance each scan but the first was shifted by another 9,000 to 71,000 channels, so that nothing real lines up. No SIMULATED tones were added:

| | Before | S/N counts, once | **S/N counts, then without it** | Every next best signal is tried |
|---|---:|---:|---:|---:|
| Three stretches of 0.38 MHz around the lost tones: tones followed | 2,853 | 2,888 | **2,893** | 3,000 |
| of 2,734 steady tones | 1,897 | 1,993 | **1,994** | 1,997 |
| not heard elsewhere, and with the roles swapped | 0, 1 | 0, 1 | **0, 1** | 0, 1 |
| 37 other cuts of three stars, some of which overlap: tones followed | 6,826 | 6,795 | **6,832** | 6,867 |
| of 5,455 steady tones | 3,892 | 3,943 | **3,943** | 3,943 |
| signals followed before and not now | | 37 | **0** | 0 |
| not heard elsewhere, and with the roles swapped | 18, 19 | 18, 19 | **18, 19** | 22, 21 |
| By chance, 37 cuts shifted in three ways: tones followed | 2,984 | 2,942 | **3,048** | 3,463 |
| not heard elsewhere, and with the roles swapped | 269, 255 | 267, 261 | **270, 262** | 294, 272 |

So the price is 2% more tracks by chance, and one more in 269 that is not heard elsewhere. Counting S/N once loses real lines: those of a GPS satellite grow from S/N 30 to 290 from one scan to the next, and a faint
neighbour is more like them. Trying every next best signal finds hardly more steady tones, but 16% more tracks by chance, and in the real cuts four more tones that are not heard elsewhere. All four lie among the bursts of
satellite phones from 1618 to 1620 MHz and move as fast as the search goes.

Whole searches of three stars, 1024 to 1926 MHz, say the same:

| | Before | **Now** | Every next best signal is tried |
|---|---:|---:|---:|
| Tones followed: Ross 128 | 61,148 | **61,318** | 61,774 |
| Wolf 359 | 54,184 | **54,290** | 55,049 |
| Lalande 21185 | 54,418 | **54,512** | 54,935 |
| Not heard elsewhere, in the same order | 5, 10, 5 | **5, 10, 5** | 6, 13, 5 |
| The same with the roles swapped | 3, 9, 35 | **3, 9, 35** | 4, 9, 36 |

The 370 tones more are all heard elsewhere too, and the 20 that are not are the same as before. With the roles swapped one tone of Wolf 359 went and another came. Of the tones followed before, 2,786 (1.6%) now go through another
signal in at least one scan.

A second go needs no more trials in the chance of a track. They count every place and drift that the next signal could have had, whichever is taken. With SIMULATED lines at random places, in 2 of 1,000
pairs of a channel and a drift, they allow for 442 tracks. There were 153 with place and drift alone, and there are 155 now.

The 0.3 is not finely tuned. Counted once, 0.1, 0.3 and 1 find 1,961, 1,994 and 2,001 of the steady tones in the three stretches, and 2,815, 2,820 and 2,826 of 4,037 in three
of the other cuts. Before it was 1,897 and 2,818. Taking the loudest signal finds fewer than before: 1,797 and 2,793. (Those numbers are from a copy of the tracking in Python, which rounds S/N to one decimal.)

SIMULATED tones come back exactly as often as before, 1,434 of 3,199 in five of these cuts, crowded and quiet, and in the same processor time. So none of them is lost,
but none was of the kind that is won here either, and the completeness in a report does not show it. In SIMULATED noise alone nothing reaches S/N 8, so there is nothing to follow either way.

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

¹ Over blocks from 32 places. The noise in the lines themselves keeps the factor above 1.

² The cut had 5 more. How far a drift may bend was worked out for the middle of a file then, 1475 MHz for the whole and 1533 MHz for the cut. With one
number for both, the lists were the same. Now it is worked out where the tone is (see above).

**What it costs.** Two cuts of the scans of Ross 128, measured by the [review of #145](https://github.com/0xRowdy/the-search/pull/145#issuecomment-8175943751) on three
cores of a shared machine. The quiet one was run three times and the crowded one twice, and these are the middle values:

| | 0.2.0, blocks | Around each channel |
|---|---:|---:|
| Quiet cut, 2^20 channels, with its simulated tones, processor time | 53.2 s | 60.2 s |
| The same, on the clock with three threads | 21.7 s | 28.1 s |
| The same, peak memory | 1041 MiB | 1281 MiB |
| Crowded cut, 1532.4 to 1533.9 MHz, without them, processor time | 128 s | 94 s |

These are for one window on three threads. The noise of the scans of a window is measured one after the other, on one thread, so there the quiet cut takes 30% longer on
the clock and not 13%. A whole file has many windows, which run side by side, so it should be nearer to 13% there. That was not timed. Measuring the scans of a
window side by side would win most of it back.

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

**Channels without power are left out, and do not end what is measured together.** Files can have single channels set to zero, where interference was masked. The noise of the
others comes from the nearest 1,024 channels that have power. A gap of 1,024 channels or more is not looked across, because what lies behind it says little about the level
here. A stretch between such gaps with fewer than 256 channels gets no noise at all, so nothing is found there and the report counts it as not searched. The spread of 256
values is known to 7%, that of a handful is often far too small. In SIMULATED noise, in stretches with a gap to each side, 186 of 2000 with 4 channels had a signal above S/N 8,
51 of 2000 with 8, 10 of 2000 with 16, and none of 1500 with 64 or with 256. We first ended a stretch at every zero. Six SIMULATED scans of flat noise, 131,072
channels, with the same single channels at zero in each:

| Channels at zero | | 0.2.0 | A zero ends a stretch | Now |
|---|---|---:|---:|---:|
| 658 (0.5%) | signals above S/N 8 in the three scans of the target | 0 | 8 | 0 |
| | simulated tones that come back, of 147 | 73 | 75 | 76 |
| 6519 (5%) | signals | 0 | 620 | 0 |
| | tones that come back | 51 | 35 | 66 |
| 6544 (5%), another draw | signals | 0 | 515, and one tone, heard elsewhere too | 0 |
| | tones that come back | 48 | 37 | 65 |

Eight channels or more at zero side by side count as lost data. They still cost the whole blocks of 1,024 channels that they touch. In a file without such channels nothing
changes. The reports of four real cuts of Ross 128 and Lalande 21185, and of one of them with made-up losses, each with every tone that was followed, are the same to the
byte, in the same time to within 0.3%.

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
has lines with the same drift. But its lines lie on each other's tracks, so it cannot be told what is on one of them, and up to version 0.4.1 the count of swapped tones took such a
tone for one that is not heard on the star. Now it is counted apart ([0005](0005-explaining-a-radio-tone.md)).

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

**What is missed now.** What fills more than half of the 1,024 channels, about 1.4 kHz, is taken for noise. The first, third and fourth point were measured by the
[review of #145](https://github.com/0xRowdy/the-search/pull/145#issuecomment-8175943751), all with SIMULATED signals.

- *A broad signal with sharp edges is lost as a whole from about 1.4 kHz on*, and not only in its middle. Noise-like humps with flat tops, as strong as the noise, that drift by 60
  channels, in one scan. Reported at all:

  | Width, channels (kHz) | 0.2.0 | Now |
  |---|---:|---:|
  | 300 (0.8) | 125 of 125 | 125 of 125 |
  | 450 (1.3) | not run | 37 of 37 |
  | 500 (1.4) | 67 of 125 | 0 of 125 |
  | 800 (2.2) | 102 of 125 | 0 of 125 |
  | 1000 (2.8) | 37 of 37 | 0 of 125 |
  | 1500 (4.2) | 22 of 33 | 0 of 114 |
  | 2500 (7.0) | 9 of 19 | 0 of 67 |

  A thin tone inside such a hump is followed in 462 of 463 cases if the hump has 800 channels or more. From 300 to 600 it stays hidden, as before.
- *One without sharp edges suffers from 1 kHz on.* `tools/check/broad_signals.py` puts 960 signals into the scans of Ross 128, in the protected band from 1415 to 1423 MHz. Of those
  shaped like a bell and 1000 Hz wide at half height 15 of 32 came back and now 9, of those 1500 Hz wide 5 of 32 and now none. Of all others it is 590 and now 592 of 896. The review
  has 19 and 8, and 11 and 0, for the two kinds of bell in other draws. Among the satellite phones hardly any of them came back before either
  ([0005](0005-explaining-a-radio-tone.md)).
- *A weak tone within about 0.6 kHz of a step in the noise is missed.* Tones of S/N 14 beside a step of 26%, as at 1609.863 MHz, 80 at each distance:

  | Channels from the step | −400 | −200 | −100 | −20 | +20 | +100 | +200 | +400 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | 0.2.0 | 50 | 19 | 14 | 9 | 33 | 27 | 28 | 40 |
  | Now | 80 | 0 | 0 | 0 | 0 | 0 | 7 | 80 |

  Version 0.2.0 had 108 to 231 false signals in each of these scenes, some of its finds among them. Now there are none.
- *A signal that is broader elsewhere than on the target can pass for one that is not heard elsewhere.* With 440 channels on the target and 600 elsewhere 13 of 13 do, and 5 of 14 with
  0.2.0. With 300 and 700 it is 13 of 13 and 3 of 13, with 400 in both 0 and 0. In the three stars above there are fewer tones not heard elsewhere than before, so it is not common.

**Before, that hung on luck.** 1533.561353 MHz in Ross 128 lies in a signal that fills 90% of the channels around it. In the first scan it had S/N 172
in the best of 32 places of the blocks and 3 in the middle one, and now it has 4. Version 0.2.0 followed 70 tones above S/N 100 in those scans with nothing
within 300 Hz of them now, all heard elsewhere too. 47 of them have S/N below 8 in the first scan now, and 45 of these had that in the middle place of the
blocks. The loudest of all, S/N 14,549, was a line at the edge of a broad signal: 7949 in the first scan in the best place, 45 in the middle one, 24 now
(`tools/check/local_noise.py tones`, for a list from a build that also prints every tone followed).

**The S/N of a few broad lines still hangs on the largest drift.** The noise does not. But which of several lines through a broad signal is taken out first can change with it. Of 919
signals among the lines of GPS satellites, searched up to 300 and up to 392 steps, 913 have the same S/N in both. The other 6 differ by a factor of 0.58 to 1.40, and all are 30 to 100
channels broad (the same review).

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
