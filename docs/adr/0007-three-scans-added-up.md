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
it stays as it is. Rarely that path is one channel off in one of the scans, and then the line that the search of this scan has for the same tone counts as louder and takes its samples: 1 of 128 SIMULATED tones with
S/N 14 in each scan and none of 128 with S/N 10. The search of each scan by itself finds a tone as loud as that anyway.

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
than one of the averaged channels it is found in. So lines eight or more channels wide that move by no more than their width are laid again, channel by channel, with place, movement and
width free. They drift only if the square of their S/N is more by 16 than that of the best line that stands still: 4 sigma for one free number. Else a signal that stands still would seem to drift, by the noise at its edges.

SIMULATED signals found, of 24 each. The turning Earth alone gives up to 0.16 Hz/s at 1.4 GHz. Of 408 as broad that stand still, with S/N 7, 12 or 30 in each scan, none seems to drift.

| Width, channels | S/N in each scan | 0.02 to 0.08 Hz/s | 0.08 to 0.15 Hz/s |
|---:|---:|---:|---:|
| 20 | 9 | 24 | 24 |
| 40 | 9 | 23 | 24 |
| 100 | 9 | 14 | 24 |
| 100 | 20 | 24 | 24 |
| 200 | 20 | 23 | 24 |

That loses some faint slow signals. In [the review](https://github.com/0xRowdy/the-search/pull/167#issuecomment-8180976504) lines were laid again from a width of 4 channels on, and 135 of 240 signals were found that are 4 to 10
channels wide, with S/N 6 in each scan and 0.006 to 0.023 Hz/s; without it, 177. For the narrowest it gained nothing: of 160 that are 4 and 6 channels wide and stand still 5 seem to drift either way. So it begins at 8.
Then 256 of 320 slow ones 4 and 6 channels wide are found, and 233 if it begins at 4.

**One broad signal is one line.** Few widths are tried, so a broad signal sticks out on one or both sides of the line that fits it best. If it is loud, what sticks out is a line of its own, and a narrow one that seems to drift
even if the signal stands still. So a line that stays within half the width of a louder one from it, in the middle of all three scans, belongs to that one. SIMULATED: of 160 loud signals, 100 to 200 channels
wide, that stand still, 16 seemed to drift before and none does now; of 120 that drift, 41 gave two to four lines, and now each gives one. The price is a faint tone that runs beside a loud broad signal so close.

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
cover only a small part of that. The Earth's part can be worked out and taken out first (issue 165). Three bends cover one step and a half to either side. If the Earth can do more at the highest frequency of the files, the report says so. How much it can do goes
with the telescope's distance from the Earth's axis and with the cosine of the declination, and is less at most hours. In scans that take as long as those of Lalande 21185 it is 1.53 steps at 1926 MHz for a telescope and a star on the
equator, but 0.97 from Green Bank at that star's 36 degrees. For Wolf 359 it is 1.09 and for Ross 128 1.10. In the S band of Barnard's star, up to 2721 MHz, it is 1.63, and there the report says so. Where it does not know the
telescope or the declination, it gives the number for the equator and says that. A tone that bends a little more than the paths do is not lost at once, as the first table shows, but a faint one can be.

**What else it cannot find.** Tones that are off in one of the scans, or that jump. Signals wider than about 400 channels, 1.1 kHz. Pulses count by their mean strength only ([issue 166](https://github.com/0xRowdy/the-search/issues/166)). And nothing is added unless there are three
scans of the target, equally long.

## In the report

The tones that each scan shows come first, and nothing about them changes. Behind them stand at most 100 that only the sum shows and that are quiet elsewhere, each marked "Only in three
scans added up". The report says how many there are in all, and how many there are if the roles of target and elsewhere are swapped. Where the two numbers are alike, such a list means nothing.
On the web page (`the-search page`) they have a heading of their own with both numbers beside it, and count neither as "Not fully checked" nor as anything else. `the-search about` says both numbers before the first of them.

**Which hundred.** First those from the bands (`radio/bands.blood`, or what lies between two of them) with the fewest false alarms, and among equally many the loudest. Tones where the receiver is not known to hear come after all of these (below). A false alarm is any tone that comes up with the roles
swapped, whether each scan shows it or only the sum. `false-alarms-nearby` gives those apart of which nobody can tell whether they are at the target too. The first version listed the loudest. But interference is louder than what the sum is made for. In the observation below the 100th had S/N 14.0, and a
SIMULATED tone with S/N 8 in each scan has 8 to 12 in the sum. So of all the faint tones that the program found nobody would have seen one. [The review](https://github.com/0xRowdy/the-search/pull/175#issuecomment-8187059514) compared three orders
in that observation, before [#178](https://github.com/0xRowdy/the-search/pull/178):

| Order | Listed, of the 35 outside four crowded bands | Listed from one comb at 1600 MHz | Chance of a faint tone (S/N 8.5 to 12.5 in the sum) anywhere in the band to be listed |
|---|---:|---:|---:|
| S/N | 0 | 27 | 0% |
| False alarms as loud in the band, then S/N | 35 | 11 | 83% |
| All false alarms in the band, then S/N | 35 | 0 | 83% |

**What the receiver is not known to hear comes last** ([issue 205](https://github.com/0xRowdy/the-search/issues/205)). Such a tone may have come in some other way than from the sky ([0005](0005-explaining-a-radio-tone.md)), so its place in the list is better given to another. It is not left out, because a signal
from the target could still be in there. The report says how many of the quiet tones they are, and how many of those with the roles swapped.

Up to 0.4.0 they had no order of their own, and in the six scans of Wolf 359 (GJ 406) of 2016 May 24 that went wrong. Green Bank's receiver has a filter from 1200 to 1340 MHz. At 1305 to 1307 MHz a pattern of lines flickers in all six scans, but is faint in the second scan of elsewhere. So with the
roles swapped it seldom shows: from 1300 to 1350 MHz there are 382 quiet tones and only 22 false alarms, and this band came first:

| 0.4.0 → now | Wolf 359 | Lalande 21185 | Ross 128 |
|---|---:|---:|---:|
| Listed, where the receiver is not known to hear | 97 → 0 | 25 → 0 | 25 → 0 |
| SIMULATED tones with S/N 8 in the longest scan that came back and had no room | 180 → 116 | 132 → 132 | 124 → 109 |
| the same with room, so they count as found | 363 → 427 of 1,272 | 423 → 423 of 1,224 | 401 → 416 of 1,280 |
| SIMULATED tones of all nine strengths without room | 798 → 490 | 534 → 510 | 548 → 483 |

"Now" is worked out beside the program, from every quiet tone, false alarm and SIMULATED tone that a build of 0.4.0 printed. The old order, worked out the same way, gives the 100 tones and the numbers in each of the three reports of 0.4.0. The list for Wolf 359 still says little about this star: of the quiet
tones where the receiver hears, only 3 lie outside of the bands of satellites in our table. The other 97 places go to 1610 to 1626.5 and 1670 to 1710 MHz.

**They still count as false alarms, for the whole of their band.** A filter or the end of what a receiver hears can lie in the middle of a band. To leave out the false alarms on the far side could only let more tones pass `false-alarms-nearby`. The price is
that they push down the tones of the same band that are heard. For Wolf 359 and Ross 128 the list and what has room would be the same without them. For Lalande 21185 they cost something: 217 of the 326 false alarms from 1164 to 1300 MHz lie
behind the filter. Without them 30 of the 180 tones that are heard there, those from S/N 11.2 on, would take the places of 30 from 1518 to 1559 MHz. Now none is listed, however loud. 534 SIMULATED tones would then have no room, not 510, but
all 24 lie at 1528 to 1531 MHz. None was put from 1164 to 1200 MHz, so what a faint tone loses there was not measured.

**Found means listed.** A SIMULATED tone that only the sum shows counts as found if it would also get into that list. The report says how many more came back that the list has no room for, by strength. So its numbers are lower than the search deserves in a crowded band, and right for what a reader gets to see.

**None of them can reach `FollowUp`.** `seen-every-time` is always `NotRun` for a tone of the sum. S/N 8 along its path in each scan does not say that it is one tone: that can be three bursts. Whether each scan shows
it is what the search from scan to scan asks, and it did not find it. So a tone that only the sum shows stays `Unvetted` at best, and has to be observed again first.

**What the checks say of them.** `false-alarms-nearby` counts false alarms of both kinds in the band ([0005](0005-explaining-a-radio-tone.md)). In a crowd the noise comes out too high, so there `Survived` of `off-source` says little as long as
[issue 177](https://github.com/0xRowdy/the-search/issues/177) is open.

**A path that borrows its power.** In a comb of lines a path can step from one tooth to the next in the time between two scans of the target. The scans elsewhere lie half-way in time, so there it runs between two teeth, and is quiet by construction
([issue 176](https://github.com/0xRowdy/the-search/issues/176)). So for each scan of the target we take the signals that the path meets and that are also in a scan elsewhere, each where its own drift takes it. We leave out all samples that they fill. If the path meets such a
signal in all three scans, and what is left would not pass as a line of the sum, it is not listed. It asks no strength of the signals elsewhere, because the teeth of the comb it was found on are three times as loud in the first scan as later.

**Not listed is not explained.** The limits of the sum are for whole scans, and the others can take so many samples that a real tone fails too. So what is left is counted up to whole scans, as high as noise allows once in 300 times for each, and never above what the whole path has, with the samples that belong to louder lines. If that
is still too little for a tone, or not there each time, `off-source` says `Explained`. If not, it says `NotRun`: what is left may be from a steady tone. Where no sample of a scan is left, nothing is known of that scan. The check gives the S/N left in each scan and from what share of the samples, and
the report counts these paths apart from those that are heard elsewhere, says of how many we cannot tell whether anything of their own is there, and names the three loudest of those.

By numbers alone, of 4.9 million SIMULATED steady tones that would be found with nothing in their way, this calls at most 0.7 in 100 explained in any of 1,548 settings. Of paths with nothing of their own it calls 97 in 100 explained if 20 to 90% of the samples are left in each scan
(`tools/check/own_power.py`, which shares no code with the program). The search itself must not get in the way: it gives a path only the samples that louder lines leave. The first version took the S/N of that part for the most that a tone can have, and called 6 of
the 20 SIMULATED tones explained that it left out in some real scans. With the S/N of the whole path it calls none of them that ([second look](https://github.com/0xRowdy/the-search/pull/192#issuecomment-8196326523)).
What is left of a path is still never taken higher than what the search had of it. Without that, 3 more of the 392 paths below would stay open and not be explained. They would not be listed either way.

The six scans of GJ 699 of 2016 March 10, before (`4bdb291`) and after (`7d797b4`). "Quiet" are tones that only the sum shows and that are quiet elsewhere. "Swapped" are false alarms of both kinds, as `false-alarms-nearby` counts them:

| MHz | Quiet, before | Swapped, before | Quiet, after | Swapped, after |
|---|---:|---:|---:|---:|
| 1518 to 1559 | 682 | 706 | 424 | 440 |
| 1559 to 1610 | 318 | 316 | 186 | 125 |
| of these in the comb, 1600.1 to 1600.5 | 107 | | 5 | |
| 1610 to 1626.5 | 235 | 247 | 232 | 246 |
| 1670 to 1710 | 31 | 11 | 31 | 10 |
| the rest of the band | 36 | 25 | 35 | 24 |
| all | 1,302 | 1,305 | 908 | 845 |

The one that goes in the rest of the band stood first in the list, at 1187.565 MHz with S/N 60. In the spectra its path is pieced together from two bright lines, one that drifts steadily and one that wanders, and both are there in all six scans.
That is what a person sees. The check could not test it: of S/N 15.7, 40.7 and 46.2 in the three scans 15.7, 0.0 and 40.8 are left, from 100%, 0% and 72% of the samples ([review](https://github.com/0xRowdy/the-search/pull/192#issuecomment-8194244328)). So it is not listed, and not explained.

**In another observation.** The rule was chosen on the comb and tried on two other stretches of this observation. So we searched another one as well, the six scans of GJ 699 of 2016 October 28 from 1818 to 2721 MHz: 574 quiet tones of the sum become 536, and 281 with the roles swapped become 253. 30 borrow their power there, and 29 of them stay open.
All 26 from 2170 to 2200 MHz go, where satellite phones send, and 12 of the 25 from 2360 to 2483.5. There the rule does little, because most of what is left is something else: 494 of the 536 lie between 1920 and 1930 MHz, up to 142 of them within 0.33 MHz. The United States give that band to
unlicensed devices such as cordless phones (47 CFR 15.301). We read nothing into there being twice as many as with the roles swapped.

It does not catch all. Five paths in the comb are still quiet elsewhere, and three of them are in the list, with drifts of one tooth from scan to scan.

**What it costs.** In the first observation 7,035 of 11,880 SIMULATED tones come back, with the rule and without it. In 27 single stretches of real scans it is 23,524 of 39,717 instead of 23,525, and in 24 made-up scenes no number changes. But those are all tones that were put in, and most have nothing
in their way. The review counted only what the sum finds, where it is crowded or beside something strong, with code of its own:

| SIMULATED tones | Found by the sum | Taken away by the rule |
|---|---:|---:|
| 5 crowded real stretches, up to 0.16 Hz/s | 1,356 | 0 |
| 7 crowded real stretches, 0.16 to 1.5 Hz/s | 1,883 | 31 |
| 4 crowded real stretches, 1.5 to 4.1 Hz/s | 590 | 4 |
| beside a strong transmitter that is always on: 35 channels from a line of S/N 3000, or 12 and 20 from the edge of a broad one of S/N 300 | 63 | 18 |
| further from either, up to 100 channels | 132 | 0 |

So a real tone can be lost that crosses something which is there all the time, in each of the three scans, or runs close beside something strong. A tone that meets such signals in one or two scans only is safe. A loud one is not: one of S/N 24.1 was lost with 14.3 left, because in one scan
no sample was left. In return more SIMULATED tones get into the list than are lost, because less interference is in their way: 6,630 instead of 6,489 in the first observation.

**A known answer.** Voyager 1 puts its telemetry on a square wave of 22.5 kHz, so it has to send at the odd harmonics too ([research note 01](../research/01-technosignature-landscape.md), "Known answer 2"). In the cadence of 2020 only the sum
shows six tones, and with the roles swapped none. Four of the six are the flanks of the two sidebands, which every scan shows already. **Two are new: the third harmonic above the carrier and the fifth below it.** `the-search verify radio` asks for
both, and that nothing is listed away from an odd harmonic.

It also shows a loss. The third harmonic below the carrier is louder than any of the six, S/N 21.3 in the sum. It is not listed, because `off-source` calls it "also there", for S/N 4.5 in one scan elsewhere. A script that
shares no code with the program (`tools/check/voyager_harmonics.py`) sees nothing there in the scans elsewhere, S/N -0.7. So a real line of Voyager 1 is lost, and we do not know why ([issue 186](https://github.com/0xRowdy/the-search/issues/186)). It is not the rule for all broad lines: of 796 SIMULATED ones that the sum shows, 20 to 215 channels wide and with nothing elsewhere,
none was called "also there". The fifth above the carrier is not found at all. So the known answer shows that the sum finds a signal that no scan shows, and that it makes up nothing beside it. It does not show how much is missed. The table below does.

**What it finds.** SIMULATED tones in the six scans of GJ 699 of 2016 March 10 (1126.5 to 1876.5 MHz, Green Bank), followed or found in the sum, and not heard elsewhere. S/N is that in each scan. "Before" is the search of each scan by itself, "sum" is with the sum, and
"listed" leaves out what the list of a hundred has no room for. Only "listed" is what the report calls found:

| S/N in each scan | up to 0.04 Hz/s: before | sum | listed | 0.04 to 0.16: before | sum | listed | 0.16 to 4.1: before | sum | listed |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 |  | 2% | 2% |  | 3% | 3% |  | 0 | 0 |
| 6.5 |  | 35% | 28% |  | 31% | 24% |  | 0.3% | 0.3% |
| 8 | 0 | 85% | 68% | 0 | 77% | 60% | 0 | 4% | 3% |
| 11 | 8% | 91% | 83% | 6% | 96% | 87% | 0 | 11% | 9% |
| 15 | 85% | 94% | 92% | 84% | 96% | 95% | 2% | 27% | 22% |
| 20 | 94% | 95% | 95% | 95% | 95% | 95% | 12% | 49% | 41% |
| 30 | 93% | 93% | 93% | 95% | 96% | 95% | 38% | 92% | 83% |
| 45 | 95% | 96% | 96% | 95% | 95% | 95% | 90% | 98% | 97% |

336, 328 and 656 tones for each strength. "Before" is measured at `3586f51`, and "listed" with the rule for borrowed power, which adds up to 12 points to it. "Sum" is from `92c2f35`, before #178, which moved the other two columns by two tones at most. S/N 5 and 6.5 were not measured before, and nothing was found at 8. A fast tone spreads over more channels, so it has less S/N in the search than this. What the sum loses at any strength fell on
interference. What the list loses lies in three bands of satellites with more than 100 false alarms each: 405 SIMULATED tones of all strengths came back there and were not listed.

In 24 made-up scenes that played no part in choosing the rules (the generator of [#155](https://github.com/0xRowdy/the-search/pull/155), seeds 170 and 171) the program finds 607 of 864 SIMULATED tones, and 262 without the sum. It lists 5 as quiet elsewhere that nobody put in
as tones of the target, and 1 without the sum.

**False alarms.** In that observation the sum shows 43,164 tones (`7d797b4`). 41,864 are also elsewhere, and 392 more borrow their power. Of 290 of these we cannot say whether anything of their own is there (`31ac913`). **908 are quiet elsewhere, and with the roles swapped 818 are.** So being quiet elsewhere means nothing there by itself.
All but 35 of the 908 lie in four bands of satellites (`radio/bands.blood`). The table under "A path that borrows its power" has them band by band.

In 19 single stretches of 2^20 channels of the same kind of data (3 MHz, as wide as a coarse channel) that played no part in choosing the rules there is none, in either role. In the five that did there are 45, 1, 1, 0 and 0, and 144, 0, 0, 0
and 0 with the roles swapped. The 45 and the 144 are both in the one from 1546.4 to 1549.4 MHz of the observation above.

**What is listed.** All 35 from outside the four bands, then the 31 from 1670 to 1710 MHz, and the 34 loudest from 1559 to 1610. `fixed-to-the-ground` explains 15 of the 100, and the other 85 stay `Unvetted`. For 51 `off-source` could not be tested, because another signal crosses the path.

- The 35 come from some ten places. 15 lie within 0.12 MHz near 1452.7 MHz and drift alike, 5 near 1373.88 MHz, 4 near 1442.7, 3 near 1464.9 and 3 near 1627. Five are alone.
- We looked at one from each of these ten places in the spectra. One lies on something broad that wanders through all six scans (1183.29 MHz), one on
  bursts that are in all six (1626.72), and one on two bursts of a single spectrum, in the second and the third scan of the target (1373.88). Seven are narrow, move by 0.021 Hz/s at most, and are too faint to be seen by eye.
- Between 1435 and 1518 MHz there are 24, and 6 with the roles swapped. All 24 are nearly still, and 15 of them look like one case, so the difference is smaller than it seems. We read nothing into it.
- In the five searches of results-5 (0.4.1) six of the 500 listed tones are faint, lone lines. Of the 500 that a search with the roles swapped lists by the same rule two are, and two more less surely ([results](../results.md#tones-that-only-three-scans-added-up-show)). Chance alone easily makes such a difference. So a faint line of the sum that is quiet elsewhere and has nothing around it is by itself no sign of the target.

**The loudest hundred**, which the first version listed, all lie in the four bands. We looked at 40 of them in the spectra, the 20 loudest and 20 drawn from the rest:

- 35 are paths through something broader or something that switches: a carrier of many lines, a burst, or a comb at 1600 MHz, where most step from one tooth to the next.
- 5 are narrow and almost still, and so are 8 more of the 100. Each is one of many such lines: between 59 and 795 of them were on at once within 0.1 MHz. Eight belong to two groups, near 1531.95 and 1540.3 MHz, that were on in the first
  and the second scan of the target and almost gone in all others, the third of the target too (near 1540.3 MHz 246, 0, 222, 16, 12 and 6 lines in the six scans). The lines of a group come and go together, so they are one case and not eight.

We have no list of these satellites for 2016.

**What it costs.** The whole observation, six files of 256 coarse channels, took 2,147 s of processor time without the sum (`3586f51`) and 3,071 s with it (`4bdb291`, 1.43 times), 469 and 655 s on the clock with five threads, and 3.4 and 4.3 GB of memory of its own, on an AMD
Ryzen 7 9800X3D that was busy with other work too. One stretch of 2^20 channels by itself, with one thread and its simulated tones, takes 49 s of processor time instead of 25 when it is quiet, and 183 instead of 104 in the most crowded we have, from 1546.4 to 1549.4 MHz.
The rule for borrowed power adds nothing that can be measured: a stretch with 2,169 tones of the sum takes 23.8 s with it and without it (one thread, no simulated tones).
