# 0007: A radio tone is also found if three scans show it only together

Until now a tone counted as found if the search saw it in each scan of the target by itself, with S/N 8 or more. Three equally long scans that are
added up along the path of a tone have S/N 8 together when it has 4.6 in each. So most of what the data hold stayed below the threshold of the
single scan ([issue 161](https://github.com/0xRowdy/the-search/issues/161)). To add them we have to know where the tone is in each, so we try every path.

**Found now means one of two things.** Either each scan of the target shows the tone by itself, as before
([0005](0005-explaining-a-radio-tone.md)). Or the three together show it along one path (`radio/together.blood`). The first way stays, and nothing in it changes. A
tone that jumps, or bends more than we try, is found by it alone.

**A sum says less, so more is asked of it.** One loud scan can carry a sum, and interference is often there in one scan and not in the next. A line passes only if

- all three scans together have S/N 8, the same as is asked of one scan;
- each scan has S/N 1.2 or more, and a quarter of that in the loudest;
- the two others together still have S/N 5 without the loudest;
- it has all that without the samples that belong to clearly louder lines, as in the search of one scan. "Clearly" is 1/0.6 times as loud in that scan. Otherwise a path
  that crosses something loud collects its power;
- it drifts, as in the search of one scan.

This does not prove that the tone was there each time. A tone of S/N 12 in two scans and none in the third can still pass, with a little noise in the third. So the
S/N in each scan is kept beside that of the sum, and a check that needs the tone in every scan has to look at it.

**Which paths.** Neighbouring drifts end one channel apart after all three scans. Wide and steep lines are looked for in channels averaged by 2, 4 and so on up to 128, with the
noise measured again each time. So the search costs about twice what the narrowest lines cost, and not 256 times. The widest signals it fits fill 640 channels.
Each scan is summed by the same tree as in the search of one scan. Its lines step from channel to channel at other moments than a straight one does. In the tests that costs two faint
tones 6% of their S/N. One that is 40 channels wide and hardly drifts lost 18%, because only widths of 32 and 64 are tried there.

**Three bends, and what they lose.** The turning Earth changes the drift of every tone from the sky while we look, and so does the motion of the planet it comes from. We try no
bend, and one to either side. In six scans of five minutes at 1.4 GHz one step is the most that the Earth does. This is the share of SIMULATED tones that pass, 100 for each
number (so ± 0.05), S/N in all three scans together, with a random drift of up to two channels in a spectrum:

| Bend, times the Earth's largest | S/N 12, 3 bends | S/N 12, 7 bends | S/N 16, 3 bends | S/N 16, 7 bends |
|---:|---:|---:|---:|---:|
| 0 | 0.59 | 0.59 | 0.99 | 0.99 |
| 1 | 0.54 | 0.54 | 0.99 | 0.99 |
| 2 | 0.33 | 0.64 | 0.97 | 1.00 |
| 3 | 0.05 | 0.58 | 0.51 | 1.00 |
| 5 | 0.00 | 0.05 | 0.08 | 0.49 |

The motion of a planet bends a tone from there by at most so many times what the Earth does:

| TRAPPIST-1 d | TRAPPIST-1 e | TRAPPIST-1 f | TRAPPIST-1 g | Proxima b |
|---:|---:|---:|---:|---:|
| 7.8 | 3.0 | 1.1 | 0.6 | 0.8 |

So with three bends we lose nearly all faint tones from TRAPPIST-1 e while its motion bends them most. Seven would follow them. In the study for issue 161 seven gave no more
false alarms in 23 real channels, and took 1.57 times as long. The number is one constant (`BENDS`), and
[issue 165](https://github.com/0xRowdy/the-search/issues/165) has what is needed to decide it. Both tables are from `tools/check/added_scans.py bends`, which shares no code with the program.

The step hangs on how long the scans take from beginning to end, not on the frequency. The bend by the Earth grows with the frequency: at 10 GHz it is up to seven steps, and three bends
cover only a small part of that. The Earth's part can be worked out and taken out first (issue 165).

**What else it cannot find.** Tones that are off in one of the scans, or that jump. Signals wider than 640 channels, 1.8 kHz. Pulses count by their mean strength only ([issue 166](https://github.com/0xRowdy/the-search/issues/166)). And nothing is added unless there are three
scans of the target, equally long.

The module is not used by the program yet. How many tones it finds there, how many false alarms it gives, also with the roles of target and elsewhere swapped, and what it costs will be measured in
the change that calls it, and written here.
