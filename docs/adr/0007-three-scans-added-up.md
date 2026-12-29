# 0007: A radio tone is also found if three scans show it only together

Until now a tone counted as found if the search saw it in each scan of the target by itself, with S/N 8 or more. Three equally long scans that are
added up along the path of a tone have S/N 8 together when it has 4.6 in each. So most of what the data hold stayed below the threshold of the
single scan ([issue 161](https://github.com/0xRowdy/the-search/issues/161)). To add them we have to know where the tone is in each, so we try every path.

**Found now means one of two things.** Either each scan of the target shows the tone by itself, as before
([0005](0005-explaining-a-radio-tone.md)). Or the three together show it along one path (`radio/together.blood`). The first way stays, and nothing in it changes. A
tone that jumps, or bends more than we try, is found by it alone.

**A sum says less, so more is asked of it.** One loud scan can carry a sum, and interference is often there in one scan and not in the next. A line passes only if

- all three scans together have S/N 8, the same as is asked of one scan;
- each scan has a quarter of the S/N of the loudest one, or more;
- the two others together still have S/N 5 without the loudest;
- it has all that without the samples that belong to clearly louder lines, as in the search of one scan. "Clearly" is 1/0.6 times as loud in that scan. Otherwise a path
  that crosses something loud collects its power;
- it drifts, as in the search of one scan.

This does not prove that the tone was there each time. Of 238 SIMULATED tones with S/N 12 in two scans and nothing in the third 72 still pass, because some path nearby has
enough noise in the third. If a loud line crosses there it is 21 of 238. So the S/N in each scan is kept beside that of the sum, and a check that needs the tone in every scan has
to look at it.

**What noise does.** In 308 stretches of 2^20 channels of SIMULATED noise like that of Green Bank's fine files, three scans each, no line has S/N 8. That is as much as one whole observation: 902 MHz are 308 coarse channels of 2.93 MHz.
The loudest has 7.3; 40 have 6.5 or more, 4 have 7 or more, and none has 7.5. The tail of a normal curve falls by another factor of 2000 from 7 to 8. The review came to about 0.01 lines with S/N 8 in as many
stretches, to a factor of a few, from its own count at lower S/N. So what the search lists is interference or a signal, and hardly ever noise.

**Which line stands for a tone.** Many paths lie on one tone, and the loudest of them that passes stands for it. That is decided before the samples of louder lines are left out, so it can be a path
that a loud line helped, and then too little is left of it. In the review of the module 118 of 133 crossed tones were found, and 129 if it is decided afterwards. But then twice as many false lines are found too, so
it stays as it is.

**Which paths.** Neighbouring drifts end one channel apart after all three scans. Wide and steep lines are looked for in channels averaged by 2, 4 and so on up to 128, with the
noise measured again each time. So the search costs about twice what the narrowest lines cost, and not 256 times.
Each scan is summed by the same tree as in the search of one scan. Its lines step from channel to channel at other moments than a straight one does. In the tests that costs two faint
tones 6% of their S/N. One that is 40 channels wide and hardly drifts lost 18%, because only widths of 32 and 64 are tried there.

The widest lines fill two of the widest averaged channels, so 256 channels or 715 Hz. Broader signals are found while a line of 256
channels has enough of them, and while they do not pass for noise themselves, which is measured in the 1024 channels around ([0004](0004-radio-noise-is-local.md)). SIMULATED, S/N 12 in each scan, so 20.8 in all, 24
of each width:

| Width, channels | 64 | 128 | 200 | 256 | 320 | 400 | 500 | 640 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Found | 24 | 24 | 24 | 24 | 24 | 20 | 5 | 0 |

**Drifting or standing still.** A narrow line drifts if it moves by half a step or more in a scan. That is 0.03 channels in a spectrum, or 2.3 from the first scan to the third at Green Bank. A broad and slow one moves less
than one of the averaged channels it is found in. So lines four or more channels wide that move by no more than their width are laid again, channel by channel, with place, movement and
width free. They drift only if the square of their S/N is more by 16 than that of the best line that stands still: 4 sigma for one free number. Else a signal that stands still would seem to drift, by the noise at its edges.

SIMULATED signals found, of 24 each. The turning Earth alone gives up to 0.16 Hz/s at 1.4 GHz. Of 408 as broad that stand still, with S/N 7, 12 or 30 in each scan, 2 seem to drift. In [the review](https://github.com/0xRowdy/the-search/pull/167#issuecomment-8180976504)
20 of 280 with S/N 30 in each scan did, 100 and 200 channels wide: a narrow remnant at the edge of a loud signal is not laid again. And a loud broad signal that does drift can give several lines.

| Width, channels | S/N in each scan | 0.02 to 0.08 Hz/s | 0.08 to 0.15 Hz/s |
|---:|---:|---:|---:|
| 20 | 9 | 24 | 24 |
| 40 | 9 | 23 | 24 |
| 100 | 9 | 14 | 24 |
| 100 | 20 | 24 | 24 |
| 200 | 20 | 23 | 24 |

**What that costs.** Slow signals 4 to 10 channels wide are lost more often. In the review 135 of 240 with S/N 6 in each scan and 0.006 to 0.023 Hz/s were found, and 177 before.

A tone that turns round, so that its bend takes back its drift, can move less than 2.3 channels too. Then it counts as standing still. In the review that was so for 19 of 55 tones that drift by 0.02 to 0.1
channels in a spectrum against the Earth's bend.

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

**What else it cannot find.** Tones that are off in one of the scans, or that jump. Signals wider than about 400 channels, 1.1 kHz. Pulses count by their mean strength only ([issue 166](https://github.com/0xRowdy/the-search/issues/166)). And nothing is added unless there are three
scans of the target, equally long.

The module is not used by the program yet. How many tones it finds there, how many false alarms it gives, also with the roles of target and elsewhere swapped, and what it costs will be measured in
the change that calls it, and written here.
