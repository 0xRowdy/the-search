# 07. Which satellites were overhead, and did one of them send this tone?

The radio channel searches six scans of the star GJ 447 (Ross 128) from Green Bank, 2016 May 24, 00:54 to 01:28 UTC.
Some of the tones that nothing else explains lie between 1618 and 1627 MHz, where Iridium's satellites send. This
note says whether old orbits can settle that (issue #18), how the check works, and what it said.

**In short.** Orbits from the right weeks can be had without an account, and they are good enough: at 1622 MHz they
give the Doppler shift of most Iridium satellites to a few hundred hertz, and the channels are 41.667 kHz apart. Five
tones are left there. They do not look like tones that a satellite sends. They look like thin slices of bursts that
are 35 kHz wide, one burst here and another there, which a straight line happens to cross. The check explains **none
of the five**. Until 28 December 2026 it explained one, 1619.361118 MHz, but only because bursts fill the whole band
around it in two of the scans, and the check took their power for noise. Now it compares the spectra of a scan
([below](#where-bursts-fill-the-band)), and the tone has S/N 2.6, 22 and 50 left, where 8 is the limit. In each of the
five, in at least one scan, more is left than the limit allows that no satellite in our lists accounts for. In the
control, the same scans with the roles of target and elsewhere swapped, it explains none of 9 tones, before 4. In 11
of the 20 ways to call three of the six scans the target it explains 1 of 63 tones, before 14. The same goes for the
six tones that satellites alone explained in our reports on Wolf 359 and Lalande 21185: none still is. What is left of
all these tones is broad and most likely satellites' too, so this is no argument for them. They are open. Outside
Iridium's band the check cannot run. One tone is left there, and it is also there when the telescope points elsewhere.

**After that, the search changed once more.** All scans have to fit one drift now ([decision
0005](../adr/0005-explaining-a-radio-tone.md)). Three of the five tones are left, at 1626.466, 1626.434 and 1623.798
MHz, and the check explains none of them. Everything below is about the five.

**Do not lean on the number of explained tones.** For the same scans it was 5 of 14, then 0 of 5 and 1 of 5 while we
repaired this check, and now it is 0 of 5. Which tones the search leaves is partly luck: with its noise measured in
slightly other blocks it is 11 or 3, mostly others, and the check explains none of those. Whether satellites sent
1619.361118 MHz is open. Without their bursts it has S/N 2.3, 2.7 and 2.6 left in a narrow line, where 3 is the limit,
and chance alone moves such a number by 1. Added up over the three scans, that is 4.3. The search picks lines that are
bright by chance, so this is no detection.

**Until December 2026 this note said 5 of 14 tones, and 9 of 24 in the control. That was wrong four times over:**

- **Most of those tones were made by the search itself.** When it took a bright line out, it raised the quiet
  samples along that line to the mean of the scan. This gave S/N to whatever crossed there ([decision
  0004](../adr/0004-radio-noise-is-local.md)). With that repaired, 12 of the 14 are no longer found.
- **The check took the noise 1.41 times too large**, and so its limits were 1.41 times too easy ([issue
  64](https://github.com/0xRowdy/the-search/issues/64)).
- **It took the level of the noise too low**, by 1.6% where there are no bursts. This works the other way: a line
  with nothing on it had an S/N of up to 3.4 of the 8 allowed ([review of the repair of the
  noise](https://github.com/0xRowdy/the-search/pull/72#issuecomment-8132884358)).
- **It took bursts for noise** where they fill the band ([issue 76](https://github.com/0xRowdy/the-search/issues/76)).

With all of this put right, and no limit moved, the check explains none of the 14, and none in the control. With only
the last mistake left it was 3 and 7. The repaired search finds only one of the five that we published as explained,
now at 1619.361118 MHz.

## Where the orbits come from

| | |
|---|---|
| Lists used | [CelesTrak](https://celestrak.org) of 2016 [May 7](https://web.archive.org/web/20160507190630id_/http://celestrak.com:80/NORAD/elements/iridium.txt) and [June 8](https://web.archive.org/web/20160608015935id_/http://celestrak.com/NORAD/elements/iridium.txt) (Iridium, 17 days before the scans and 14 after) and [May 19](https://web.archive.org/web/20160519123223id_/http://www.celestrak.com:80/NORAD/elements/geo.txt) (geostationary), as the Internet Archive kept them. SHA-256 in `cli/orbits.blood` |
| Terms | The data are the US Space Command's. Its [documentation page](https://www.space-track.org/documentation) gives everyone permission to pass on two-line elements if the source is named. The report names it. We link to the lists and fetch them, and keep only the lines of three satellites in the code: Iridium 39 for `verify`, Iridium 98 and GOES 13 for the tests |
| What is missing | The Archive keeps a copy when it happens to, some weeks apart. Satellites whose orbits are not published are missing, and one that was moved between two lists can be in the wrong place in both. So a list can say who was up, never that nobody was |

Space-Track itself has the full history, but it needs an account, so it is not used.

## How wrong an old orbit is

`tools/check/orbit_error.py` carries two lists to the time of the scans, one forward and one back, and compares
them over 39 minutes. It uses Vallado's own SGP4 and skyfield, not our code.

| Satellites | Lists | Seconds along the track: median, nine in ten below, worst | Degrees on the sky | Hertz |
|---|---|---|---|---|
| Iridium, 780 km up | May 7 and June 8 | 1.1, 5.0, 60 | 0.46, 1.2, 24 | 291, 677, 14,966 at 1622 MHz |
| GPS, 20,200 km | May 8 and May 29 | 2.9, 5.6, 36 | 0.04, 0.06, 0.4 | 1.5, 3.6, 14 at 1575 MHz |
| GLONASS, 19,100 km | May 8 and May 26 | 0.9, 1.9, 25 | 0.01, 0.02, 0.3 | 1.6, 2.1, 16 at 1602 MHz |
| Geostationary | May 19 and June 19 | 64, 153, 3251 | 0.21, 0.53, 13 | 1.3, 3.4, 12 at 1540 MHz |

Degrees and hertz are the most each satellite was off while above Green Bank. Three things follow for Iridium:

- **Age matters.** One list carried forward 32 days is off by 5.2 s in the median and by less than 15.8 s for nine in
  ten, or 640 and 2530 Hz. Carried 7 days it is off by 0.2 and 1.0 s, or 75 and 250 Hz. The check uses no list more
  than 20 days old.
- **Satellites that work are moved, and are harder to place than dead ones:** over 32 days 7.3 s against 0.7 s in the
  median. Iridium 39 was moved between the two lists and is the worst, 60 s.
- An error of 1000 Hz covers nine in ten satellites. That is the check's tolerance.

## What the satellites send

**Iridium** (ICAO, [Manual for AMS(R)S, Part II, version
4.0](http://web.archive.org/web/20220201175537id_/https://www.icao.int/safety/acp/Inactive%20working%20groups%20library/ACP-WG-M-Iridium-8/IRD-SWG08-IP05%20-%20AMS(R)S%20Manual%20Part%20II%20v4.0.pdf),
SHA-256 `365ae1a988f8473a04949315fd2d27e3423b63dc342eb2558fbc3388816557b3`, section 2):

- 252 channels side by side, 41.667 kHz each, from 1616 MHz. In use were those from 1618.33 MHz on. The top 12, from
  1626.0 MHz, only go down to Earth. In the others satellite and phone take turns.
- Bursts of 8.28 ms, four up and four down in a frame of 90 ms, and 20.32 ms for the top 12. So a channel comes down
  for a tenth to a good third of the time, and only while somebody uses it.
- 25,000 symbols a second, smoothed so that a burst is flat to 7.5 kHz from its centre and gone at 17.5 kHz.

[ECC Report 171](https://docdb.cept.org/download/656), section 4.2, says that the system began at 1621.35 MHz
and "has additionally been authorised in the USA and a number of other countries worldwide to operate down to
1617.775 MHz". The check begins there.

**GOES**, the weather satellites, relay reports from buoys and river gauges at 1694.5 and 1694.8 MHz, each 0.4 MHz
wide, day and night (NTIA, [Federal Spectrum Use Summary 1675-1695
MHz](https://www.ntia.gov/files/ntia/publications/compendium/1675.00-1695.00_01DEC15.pdf), table 1).

**Geostationary phone satellites** between 1525 and 1559 MHz: we found no public list of which channel was on when, or
how wide it was.

### Could a tone that drifts by 4 Hz/s be an Iridium satellite?

Not as one tone. From Green Bank, during the scans, every Iridium satellite that was up drifted downwards, by up to
329 Hz/s. Slower than 4.2 Hz/s, about the most the search looks for, it was only close to the horizon, for less than
two minutes. One scan takes five. And 2 of the 5 tones drift upwards, which none of them did.

What the search follows is something else. In each scan of the target, four fifths of what such a "tone" has above
the noise is in one to six of the 16 spectra, mostly in one to three. In 13 of the 15 cases, five tones in three
scans, at least 85% of it lies in bursts with the shape given above on a satellite's channel, and the next bright
spectrum holds another burst. The search takes any straight line on which the sum is high, and among thousands of
bursts there are always some.

## Do the bursts lie on Iridium's channels?

Yes, once the Doppler shift is taken out, and not at other times:

- **One satellite.** In four spectra of the second scan of GJ 447, 111 of 119 bursts between 1619.9 and 1623.0 MHz lie
  within 1000 Hz of a channel of Iridium 39, on an orbit 17 days old. It was 10 to 23 degrees high and 40 to 47
  degrees away from the star: a satellite does not have to be near the beam to be heard. With the satellite moved to
  40 wrong times, 10 to 67 minutes away, 7 do on average, and at most 56. `the-search verify satellites` repeats this.
- **All of them.** We measured 2824 bursts in all six scans, 1617.8 to 1625.9 MHz, against the channels of every
  satellite that was up. Each burst is compared with each of them, on both lists, which gives 17,654 offsets. 5713 are
  within 2.1 kHz of a channel, and evenly spread it would be 1765. With the satellites moved by 25 minutes it is 535
  of 16,039.

## The check

For each tone in a band of the table in `radio/overhead.blood` that nothing else explains, the radio channel now says
which satellites of the systems there were up in each scan and which came nearest to where the telescope pointed. For
Iridium it goes on:

1. In every spectrum of every scan of the target, look for the shape of a burst around the tone and measure its
   centre.
2. The spectrum is a satellite's if that centre is within 1000 Hz of where the satellite's motion puts one of its
   channels at any moment of the 18 seconds. A satellite high in the sky moves its channels by up to 6 kHz in that
   time.
3. The tone is `Explained` if this holds in **every** scan of the target when those spectra are left out: the power
   on its line has an S/N below the search's limit, which is 8; no narrow line is left (S/N below 3 above the
   channels right beside it); and enough spectra are left that a steady tone as strong as the one found would have
   shown. The first is stricter than the search. It counts all power above the level of the noise, and the search takes
   broad power out first. So its numbers are not the S/N that the search gives the tone.
4. In the spectra that were left out, the tone must not be narrower than a burst can be. In no scan may the power on
   its line have an S/N of 3 or more above the power 17 to 40 Hz beside it ([where this limit comes
   from](#how-narrow-a-line-can-a-burst-make)).
5. The level of the noise has to be known. If too few spectra of a scan agree on it, nobody can tell noise from bursts
   there, and nothing is explained.
6. The same is asked with the satellites at 40 wrong times. If more than 2 of them do as well, the fit says nothing.

**A line with nothing on it has to get S/N 0, and scatter by 1.** Every mistake in this check broke that rule. It is
a test in `radio/overhead_tests.blood`, and [what empty lines get](#what-a-line-with-nothing-on-it-gets) is
measured below. It takes two things, the scatter of the noise and its level.

- **The scatter is measured, not worked out.** It depends on how many samples were added up: 1 / √(18 s × 2.8 Hz) =
  0.140 of the level in one polarisation, and 0.099 in the files of Breakthrough Listen, which add up two ([Lebofsky
  et al. 2019](https://arxiv.org/abs/1906.07391)). No header says so. In all the files we have, `nifs` is 1, which is
  how many polarisations are kept apart, and not how many were added. So the check uses the function that the search
  uses, the median distance from the median. A copy of this in Python, around the 14 tones of the target and the
  control, gives 0.100 in the median and 0.096 to 0.105 for nine in ten.
- **Both are taken where the fewest bursts are, and not from channels that were picked for being quiet.** The band
  around the tone, some 27,000 channels, is cut into bins of 64. Every other channel says which tenth of the bins is
  the quietest, and the channels between those are measured. Then the same with their parts swapped. Channels picked
  by their own power lie below the level of the noise, and by how much depends on how many of the bins are free of
  bursts. They also scatter too little, by 3%, or 5% in bins of 16.
- **The spectra of a scan are compared.** In 29% of the real spectra less than a tenth of the bins is free of bursts,
  and then even the quietest tenth is bursts. So a level may be at most 2% above that of the quietest spectrum of the
  same scan. If it is higher, that of the quietest one counts. The receiver itself drifts by up to 1.7% within a scan:
  we measured it in the three scans of the target from 1627.6 to 1631.5 MHz, where hardly any bursts are. And a
  quarter of the spectra, at least 4, have to lie within these 2%. [What that does](#where-bursts-fill-the-band).
- **The level is the mean of the noise.** One narrow line would pull a mean up, so it is worked out from the median:
  noise added up over many samples follows a gamma distribution, whose median lies a third of scatter² / mean below
  its mean ([Choi 1994](https://doi.org/10.1090/S0002-9939-1994-1195477-8)).
- **What is beside a line**, 57 to 997 Hz away, is a plain mean, as in step 4. Inside a burst nobody knows how the
  power is spread, and there a median lies far below the mean.

**How the way to take the level from one spectrum was chosen.** The result was known. The review that found the levels
too low had also said what fair ones give for the tones: 4 of the 5 published ones explained, 1 of today's 5, and 4 of
9 in the control. So we wrote down what is asked of the levels, compared four ways to take them by empty lines alone,
and [published the rule](https://github.com/0xRowdy/the-search/commit/aea862a) before the check saw a tone with it.
The way to choose was: the one whose worst mean, over all the empty lines in the tables below, is nearest to 0.
Between the best two that was close, 4.7 against 5.0 (the tables are from a later run, with other random numbers).

**How the comparison of spectra was chosen.** Again the result was known, so again by empty and SIMULATED lines alone.
The [rule and the limits](https://github.com/0xRowdy/the-search/issues/76#issuecomment-8144835431) by which it would
be judged were published first, then [how it
did](https://github.com/0xRowdy/the-search/issues/76#issuecomment-8145133090) on new lines, and only then it saw a
tone. It has not changed since, and neither have the 8, the 3 and the other limits.

Where channels are wider than 11.7 Hz, too few of them lie 17 to 40 Hz beside a tone to tell a line from a burst.
There the check is `NotRun` and says so. A spectrum without any scatter counts as lost data.

In every other case the answer is `NotRun`, with the reason. It is never `Survived`: our list may lack a satellite,
and that must not make a tone look better. If the lists cannot be fetched or are too old, or the telescope is not
Green Bank or Parkes, it is `NotRun` too. The report names each list that could not be fetched, because even one
changes the result (see the table below). It also says that completeness does not include this check: a tone counts
as found if it is in every scan of the target and not heard elsewhere, whatever the other checks say.

**Choices that are ours, made with the first 14 tones in view.** 1000 Hz comes from the table above. The contrast from
which a bump counts as a burst (0.1), the S/N of 3 for a line that is left, and 2 of 40 wrong times are round numbers.
A first version compared a burst only with where the channel was in the middle of the spectrum. On a cut of the band
with 9 of the 14 tones it explained 2, and the next one 3, both with too much noise. We added the motion because it is
a known effect, after seeing that it was the reason for some misses. The range of 17 to 40 Hz in step 4 comes from a
[review of the first version](https://github.com/0xRowdy/the-search/pull/36#issuecomment-8124536363), which had
measured it on the five tones that were explained then. It hardly mattered. With one thing in step 4 changed, and the
level still taken from each spectrum by itself:

| Changed in step 4 | Explained of the 5 tones | In the control, of 9 |
|---|---|---|
| nothing | 1 | 4 |
| compared with 9 to 31 / 17 to 28 / 17 to 60 / 31 to 54 / 60 to 159 Hz beside the line | 1 / 1 / 1 / 1 / 1 | 4 / 4 / 3 / 4 / 4 |
| S/N below 1 / 1.5 / 2 / 4 / any | 1 / 1 / 1 / 1 / 1 | 1 / 3 / 3 / 4 / 4 |

### How narrow a line can a burst make?

Step 4 is there because a transmitter that is on only while satellites send would otherwise be explained by them
([issue 52](https://github.com/0xRowdy/the-search/issues/52)). Its limit follows from noise and from how a burst
scatters.

- **Where it compares.** What lasts 20.32 ms, the longest burst, is at least about 1 / 20.32 ms = 49 Hz wide, and
  8.28 ms make 121 Hz. So 17 to 40 Hz beside its peak a burst still has much of its power. (That it is this range
  was chosen with the tones in view, see above.) A steady tone has less than 0.4% of its own there: a channel is 2.8
  Hz wide, and six channels away what spills over is 1 / (5.5 π)² at most. A tone that lies across two channels, or
  drifts through ten, is compared as a whole.
- **Noise.** The mean of n channels on the line and of the 18 beside it differ by chance by √(1/n + 1/18) times the
  scatter of one channel. That is measured, as said above, and it grows with the power there.
- **The burst itself.** Its data are as good as random, and the spectrum of one stretch of a random signal is not
  smooth. In each channel it scatters by as much as it is strong (Press et al., *Numerical Recipes*, [section
  13.4](https://phys.uri.edu/nigh/NumRec/bookfpdf/f13-4.pdf)). Many bursts in one spectrum scatter less, but nothing
  tells how many there were. So we allow for one: a scatter as large as all the power that the burst adds.
- **The limit.** The two scatters are added as squares. The spectra of a scan are averaged, each weighed by 1 /
  scatter², so that a faint burst counts for more than a strong one. The result is an S/N, and its limit is the 3
  that step 3 already had for a narrow line in the other spectra.

So a line in **faint** bursts has to beat the noise, as anywhere else, and a line in one **strong** burst has to
have four times the power beside it. How often does a burst do that by itself, in one channel, without noise? In
SIMULATED bursts (`tools/check/bursts.py`), with 118,920 channels for each kind but the last, which has 23,784:

| Bursts | Share of the channels with more than 4 times the power beside them | Most |
|---|---|---|
| one of 8.28 ms | under 0.01% | 4.7 times |
| four of 8.28 ms in a row, 90 ms apart | 0.2% | 5.1 |
| the same, and all four carry the same data | 7.5% | 15 |
| one of 20.32 ms | 1.8% | 7.6 |
| four of 8.28 ms in each 0.35 s of a whole spectrum | 0 | 1.5 |

**How a line fares.** `tools/check/narrow_lines.py`, a copy of the check in Python, puts SIMULATED lines into the
real scans at 720 places, on only in spectra with a satellite's burst. Of those that steps 1 to 3 explain, step 4
leaves explained:

| S/N of the line in each scan | Drift up to 0.16 Hz/s | 0.16 to 3.9 Hz/s | Until 28 December 2026 |
|---|---|---|---|
| 8 | 0 of 55 | 1 of 12 | 1 of 299 and 11 of 197 |
| 15 | 0 of 60 | 0 of 14 | 0 of 340 and 2 of 225 |
| 30 | 0 of 60 | 0 of 14 | 0 of 343 and 2 of 228 |
| 50 | 0 of 60 | 0 of 14 | 0 of 343 and 2 of 228 |
| 100 | 0 of 60 | 0 of 14 | 0 of 343 and 0 of 228 |

Far fewer get as far as step 4 now, because the level has to be known in all three scans. [More
places](#where-bursts-fill-the-band) give the same picture.

S/N here is that of all the power on the line. The search follows one channel in each spectrum, so of a line that
crosses several it sees less.

A line 25 to 50 Hz wide has much of its own power 17 to 40 Hz away, so step 4 misses it. With the levels as they were,
at S/N 15, 200 of the 340 slow ones stayed explained if they are 25 Hz wide, and 339 if they are 50 Hz wide. The
search follows few that wide: 3 of 128 at 50 Hz in the [review of this
step](https://github.com/0xRowdy/the-search/pull/55#issuecomment-8129754909).

**What real bursts do.** With each three of the six scans called the target, in all 20 ways, the search of #72 finds
121 tones that come down to this check. With the levels as they were until 28 December 2026, all other steps explained
31 of them, and step 4 let all 31 stand. The largest S/N that one of them had in the bursts of a scan was 2.6, and for
half of them it was at most 0.8. (The 20 ways share scans, so these are fewer than 31 separate tests.) We asked the
check of today in 11 of the ways: each split of the six scans once, and the control. There it explains 1 of 63 tones,
before 14.

### How much the limits matter

**This table is from the check as it was until 28 December 2026,** when it took the level from each spectrum by
itself. It shows how much hung on the limits then. Today the first row is 0 and 0.

The program, with one number changed at a time. The control is the same six scans with the roles swapped. In
brackets: how many separate signals that is (see below).

| Changed | Explained of the 5 tones (4 signals) | In the control, of 9 (7) |
|---|---|---|
| nothing | **1 (1)** | **4 (3)** |
| any number of wrong times allowed | 1 (1) | 4 (3) |
| a burst is flat to 5 / 10 kHz | 2 (2) / 1 (1) | 5 (4) / 4 (3) |
| a burst is gone at 15 / 20 kHz | 1 (1) / 1 (1) | 2 (2) / 4 (3) |
| tolerance 500 / 700 / 850 / 1200 / 3000 Hz | 0 / 1 (1) / 1 (1) / 1 (1) / 3 (3) | 4 (3) / 4 (3) / 4 (3) / 4 (3) / 6 (4) |
| S/N left below 5 / 7 / 7.5 / 8.5 / 12 | 0 / 1 (1) / 1 (1) / 1 (1) / 1 (1) | 4 (3) in each |
| S/N of the narrow line below 2 / 2.5 / 3.5 / 4 | 0 / 0 / 1 (1) / 1 (1) | 2 (2) / 3 (3) / 4 (3) / 5 (4) |
| contrast 0.05 / 0.075 / 0.125 / 0.2 | 1 (1) / 1 (1) / 1 (1) / 0 | 5 (4) / 5 (4) / 4 (3) / 3 (2) |
| satellites where they were 30 / 10 / 5 / 2 s before | 0 / 0 / 1 (1) / 1 (1) | 0 / 4 (3) / 4 (3) / 4 (3) |
| satellites where they were 2 / 5 / 10 / 30 s after | 1 (1) / 1 (1) / 1 (1) / 0 | 4 (3) / 4 (3) / 0 / 0 |
| only the list of May 7 / of June 8 | 1 (1) / 0 | 4 (3) / 0 |
| the levels as they were / as the review had them | 0 / 1 (1) | 4 (3) / 4 (3) |
| the noise 1.41 times too large, as it was | 1 (1) | 5 (4) |

So for 1619.361118 MHz the limits did decide. It was open if any of several was a little tighter. It took the right
orbits: with the satellites 30 seconds off, nothing was explained in either role.

### What a line with nothing on it gets

`tools/check/empty_lines.py` measures it in Python, for lines that cross 1, 7 and 27 channels in a spectrum (the last
is a drift of 4.2 Hz/s). All numbers are the S/N of a scan of 16 spectra. The limit is 8 above the noise, and 3 above
what is beside the line. We compared four ways to take the levels from one spectrum: as they were; the same, raised by
what they are too low if there is only noise (the review's); the level where most bins lie; and the one described
above, in each spectrum by itself. "Now" is that last one with the spectra of a scan compared.

**SIMULATED** noise and bursts, S/N above the level of the noise, each ± 0.06:

| Of the band in bursts | Channels | As it was | Raised | Where most bins lie | By itself | **Now** |
|---|---|---|---|---|---|---|
| none | 1 / 7 / 27 | 0.6 / 1.7 / 3.4 | 0.0 / 0.0 / 0.1 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | **0.0 / 0.0 / 0.0** |
| 45% | 1 / 7 / 27 | 0.4 / 0.8 / 1.6 | -0.3 / -0.9 / -1.7 | -0.8 / -4.2 / -4.9 | 0.0 / -0.1 / -0.3 | **0.0 / -0.1 / -0.3** |
| 90% | 1 / 7 / 27 | -0.3 / -0.8 / -1.9 | -0.9 / -2.5 / -5.2 | -6.2 / -16 / -29 | -0.1 / -0.2 / -0.6 | **-0.1 / -0.2 / -0.6** |

Below 0 is the dangerous side: something could be there and not be seen. These bursts leave gaps, because they end 6.7
kHz short of the next channel's. So even in the row "90%" a tenth of the band is free. In the real band several
satellites with different shifts often fill the gaps ([below](#where-bursts-fill-the-band)). Above what is beside the
line it was 0.1 to 0.8 and is now -0.1 to 0.1. In the middle of a faint burst it was 2.2 / 5.8 / 12, and is now 0.2 /
0.8 / 1.2, ± 0.5 at most. The S/N of a single spectrum outside bursts scatters by 0.99 to 1.03.

**Real scans.** In 1406 to 1418 MHz nobody may send, so there are no bursts. The last row is from Iridium's band:

| Where | Channels | As it was | Raised | Where most bins lie | By itself | **Now** |
|---|---|---|---|---|---|---|
| the inner four fifths of a coarse channel | 1 / 7 / 27 | 0.7 / 1.8 / 3.6 | 0.1 / 0.1 / 0.3 | 0.0 / -0.1 / 0.0 | 0.1 / 0.2 / 0.3 | **0.1 / 0.2 / 0.4** |
| its two edges, a tenth each | 1 / 7 / 27 | 2.6 / 7.4 / 14 | 1.9 / 5.7 / 11 | 0.4 / 1.0 / 1.7 | 2.5 / 7.3 / 14 | **2.5 / 7.4 / 14** |
| beside the five tones, spectra without a burst there | as the tones | 6.5 | 3.1 | 2.8 | 4.6 ± 0.1 | **21.6 ± 0.6** |

Among real bursts none of them gives 0. What is left there is mostly real power, in bursts that are too faint or too
many to be seen as such. While each spectrum was asked by itself, most of it passed for noise. Now it counts, and it
leaves tones open.

- **At the edges of a coarse channel**, which is 2.93 MHz wide, the receiver's response slopes, and the quietest
  tenth of the band is lower than the rest. An empty steep line there is above the limit. This only leaves tones
  open. Of the 14 tones one lies there, 1621.696801 MHz in the control, and it has more left in a narrow line than
  the limit allows too.
- **Beside the five tones**, on lines parallel to them and 60 to 1000 Hz away, the S/N above what is beside the line
  was 0.8 in spectra without a burst and 21 in a burst. It is now -0.2 ± 0.1 and -0.2 ± 0.9.
- **In step 4** an empty line gets 0.2 to 0.3 of the 3 allowed, because a spectrum in which there happens to be more
  beside the line counts for less. We left it, because weights that leave this out would hide wide lines.

## What it said about the tones that are left

The program ran on a cut of the six files, 1617.05 to 1631.92 MHz. It finds the same five tones there as the full
search did, with the same S/N, and as many in the control. None of the five lies above 1626.5 MHz, but the cut has
to reach higher. The search reads the band in windows. It measures noise in blocks of 1024 channels, and counts
these from a little above each window. In a cut nothing is above the first window, so its blocks lie elsewhere.
If the cut ends at 1628.95 MHz, the three tones at 1626.4 MHz are explained: they seem to be there when the
telescope points elsewhere.

What is left of each without the satellites' bursts, in the three scans of the target. In bold: over the limit.

| Tone, MHz | Hz/s | S/N in all (limit 8) | in a narrow line (3) | in the bursts, step 4 (3) | Until 28 December 2026, in all |
|---|---|---|---|---|---|
| 1626.465704 | -4.0 | **15.0** / **14.3** / **16.5** | 1.6 / 2.6 / -0.8 | -0.9 / 1.1 / 0.3 | 13.4 / 14.3 / 7.8 |
| 1626.434102 | 4.1 | **8.7** / **9.7** / **39.4** | -0.6 / -1.0 / -0.3 | 2.7 / 1.6 / -0.5 | 5.0 / 8.3 / 23.8 |
| 1626.433892 | 4.1 | **11.5** / **9.1** / **162** | 2.9 / 0.5 / **66** | 0.5 / 0.5 / -0.3 | 7.5 / 9.1 / 144 |
| 1623.798266 | -4.0 | 2.0 / **27.5** / **38.7** | 0.8 / -0.4 / -1.7 | -0.1 / 0.0 / 0.0 | 2.0 / 22.3 / 2.5 |
| 1619.361118 | -4.1 | 2.6 / **21.9** / **49.8** | 2.3 / 2.7 / 2.6 | -0.1 / 0.3 / 0.1 | 2.6 / 3.8 / 6.3, and so explained |
| 1694.587128 | -0.1 | cannot run | | | |

The result is "not run" for all six. In the third scan of the first five, too few spectra agree on the level of the
noise.

For 1694.587128 MHz we do not know on which channels GOES sent. GOES 13 was up, 45 degrees high and 9 degrees from
where the telescope pointed. The report names only the first scan that fails. The other numbers come from the program
with its results printed. The copy of the check in Python agrees with them to 0.01, in all three scans of the 14 tones
of the target and the control.

- **How close it is.** By chance each S/N in the table scatters by 1. Each of the five is 8 or more over the limit in at
  least one scan, so no result here turns with a little.
- **In the control** the four that were explained have S/N 9.9 to 16.8 left in the worst of their scans. 1620.937629
  MHz is the closest, open by 1.9.
- **Which tones are left is partly luck.** This was measured with the check as it was. The [review of the repaired
  search](https://github.com/0xRowdy/the-search/pull/68) let the blocks for the noise begin 256 and 512 channels
  earlier, and most tones were others. We asked this check about those too. It leaves all 11 and all 3 open. One of
  them, 1622.911023 MHz, fails only at step 4. Decision 0005 has 10 and 3, and 10 in the control where we have 13
  below. It gives what `false-alarms-nearby` counts, and that leaves out tones for which `off-source` could not run:
  one on the target and three in the control. We count every tone that nothing else explains.
- **The 5 tones are 4 signals.** Lines closer than 1.5 kHz count as one signal here, as in [decision
  0005](../adr/0005-explaining-a-radio-tone.md), and two are 210 Hz apart.
- "Not run" says nothing in favour of a tone. In each of the 5, in at least two of the three scans, most of the
  power is in bursts on Iridium's channels. And "explained" says that satellites can account for it, not that they
  sent it.
- **1694.587128 MHz is also there when the telescope points elsewhere.** By hand, not by the program: a smooth
  curve through the tone in the three scans of the target alone runs through the same line in all three others, at
  35, 5 and 16 times the scatter of the 760 paths beside it, counting only spectra without bursts. So it does not
  come from the star. In the full search the program's own check of this did not run, because bursts cross the
  track. On a cut of the 3 MHz around it, it does run, and explains the tone.

**The control.** With the roles swapped, the search looks for tones that are heard only when the telescope points
elsewhere. It counts 10 in the whole band and 9 in this cut. Nothing else explains these 9, and satellites explain
none of them, before 4.

**Do satellites account for less on the target than on the control?** This check cannot say: it explains nothing in
either. Before, over three sets of blocks for the noise, it was 1 of 14 signals on the target and 8 of 19 in the
control, and chance alone would do that or more in 1 of 33 cases. With the first set of blocks, all of them came from
the level of the noise. We have not asked the check of today about the other two.

One of the control tones, at 1621.697 MHz, lies in a row of bursts in the scan at 00:59 UTC. They are 41.67 kHz apart,
drift by -114 Hz/s and fit no Iridium satellite of either list, dead ones included. It could be one that both lists
put in the wrong place. We do not know.

## What the check gets wrong

### Where bursts fill the band

The level comes from the quietest tenth of the 421 bins around a tone. If less than that is free of bursts, it is the
level of bursts, and what is above it looks smaller than it is. Until 28 December 2026 the check asked each spectrum
by itself. The [second review](https://github.com/0xRowdy/the-search/pull/72#issuecomment-8135772256) of the repair of
the noise compared it with the four emptiest spectra of the same scan, at the same place, from 1617.9 to 1626.4 MHz:

| Scan of the target | Spectra in which less than a tenth of the bins is free | The level there was too high by, median |
|---|---:|---:|
| 1 | 4% | 7% |
| 2 | 22% | 9% |
| 3 | 61% | 21% |
| all | 29% | 16% |

For a line over 27 channels, 16% is S/N 8 in one spectrum. And the four emptiest spectra are too high as well. In the
third scan it is 3.4% in the median and up to 8%, because hardly any spectrum there is free. That is against a second
reference: the receiver's response at the place, from all three scans, times the gain of each spectrum, measured from
1627.6 to 1631.5 MHz, where hardly any bursts are.

**Now the spectra of a scan are compared.** A level may be at most 2% above that of the quietest one, and at least a
quarter of the spectra, and no fewer than 4, have to lie within that. Otherwise the check is `NotRun` and says why.
`tools/check/full_bands.py` holds this against the second reference, on 6000 lines with nothing on them, at random
places in the real scans, more than 5 kHz from every tone in this note. "By mistake" means that by the reference S/N 8
or more is left in some scan, or 3 in a narrow line.

| | Slow lines (up to 0.16 Hz/s) | Steep ones (up to 4.1) | Limit, set before |
|---|---:|---:|---|
| the reference explains | 428 of 3000 | 78 of 3000 | |
| the check explains | 260 | 65 | |
| of these by mistake | 15, or 0.5% of all lines | 3, or 0.1% | 1% |
| most S/N left in one of them | 9.7 | 8.5 | below 12 |
| the same with the spectra asked one by one: explained / by mistake | 1312 / 887 | 1079 / 1001 | |
| explained with a SIMULATED steady line of S/N 6 to 30 on it | 0 | 0 | 0 |
| the same, S/N 15 or 30, on only during bursts | 0 of 525 | 0 of 136 | 1 in 100 |

(The fifth row is without the limit on how many spectra agree and without the quietest one's level, on the same
lines.) A weak steep line that is on only during bursts can still be explained: 8 of 48 at S/N 6, 4 of 62 at S/N 8 and
1 of 65 at S/N 10.

In SIMULATED bands, where the true level is known, `tools/check/empty_lines.py full` gives how far the level is too
high, in % and in the median:

| Bursts in a spectrum | 0 | 3 | 6 | 10 | 15 | 25 | 40 |
|---|---:|---:|---:|---:|---:|---:|---:|
| each spectrum by itself | 0.0 | 0.1 | 0.3 | 2.4 | 10 | 53 | 130 |
| the spectra compared, where the check can tell | 0.0 | -0.1 | -0.2 | -0.3 | -0.2 | -0.1 | 0.5 |
| scans in which it can tell | 100% | 100% | 100% | 95% | 82% | 23% | 3% |

**The two numbers are ours.** The 2% follows from what the receiver drifts. The 4 was chosen on 4000 other lines. With
others the same 6000 give, explained / by mistake:

| Within | Spectra | Slow | Steep |
|---|---|---:|---:|
| 1% / 1.5% / **2%** / 2.5% / 3% / 5% | 4 | 56/1, 172/5, **260/15**, 311/31, 343/41, 479/103 | 10/0, 50/2, **65/3**, 75/8, 77/9, 92/18 |
| 2% | 1 / 2 / 3 / 5 / 6 | 523/95, 459/77, 336/43, 160/6, 64/0 | 92/15, 85/9, 73/6, 48/3, 23/1 |

**What it does to the tones that we called explained.** Six of them rested on satellites alone in the reports that we
published, five of Wolf 359 and one of Lalande 21185. The old check gives the same six again, and the new one none.
S/N left in all, in the three scans:

| Tone, MHz | Star | Each spectrum by itself | Now |
|---|---|---|---|
| 1623.229413 | Wolf 359 | 0.5 / 1.0 / -1.2 | 7.0 / **12.1** / 6.7 |
| 1623.040504 | Wolf 359 | 1.9 / 0.9 / 3.1 | **12.9** / 0.9 / **14.1** |
| 1622.140830 | Wolf 359 | 2.2 / 1.5 / 0.3 | **8.3** / 7.2 / 1.0 |
| 1621.950023 | Wolf 359 | 4.1 / 2.0 / 5.5 | **15.2** / 3.2 / **17.1** |
| 1618.121365 | Wolf 359 | 2.8 / 0.8 / 8.0 | 7.2 / 2.2 / **14.4** |
| 1624.918523 | Lalande 21185 | 1.6 / 6.9 / -0.5 | **9.0** / **10.8** / -0.5 |

1622.140830 MHz is open by only 0.3, so by chance it could be explained as well. In the last scan of 1624.918523 MHz
too few spectra agree.

In the six scans of Ross 128 the search of #72 finds 63 tones that come down to this check, in 11 of the 20 ways to
call three of them the target: each split once, and the control. Before, 14 were explained, among them 1619.361118 MHz
and the 4 of the control. Now 13 of the 14 are open, with S/N 9.9 to 50 left in the worst of their scans. One is still
explained, 1619.411329 MHz in the first, the fourth and the sixth scan, with 0.1 / 4.8 / 3.5 left. The tones that we
published first have S/N 46 and more left in the three cases that were explained, and in the 7 of their control 9.7 to
17.

**What is left is broad,** and most likely satellites' too: bursts that overlap, so that no centre is found. So it is no
argument for the tones. It says that the number of explained tones came from the level and not from the satellites.

**What it costs.** In two thirds of all empty lines too few spectra agree in at least one scan: in none of 100 in the
first scan of the target, in 31 to 34 in the second and in 65 in the third. A tone there stays open, whoever sent it.
Of the lines that the reference explains, the check still explains 245 of 428 slow ones and 62 of 78 steep ones.

**What it cannot see.** If bursts lift all spectra of a scan by the same, no look at that scan alone can tell, and the
level is too high. In the 15 slow lines that are explained by mistake it is 1.3 to 4.8% above the reference, all in
the third scan. (The 3 steep ones are just at the limit, S/N 7.7 by the check and 8.3 to 8.5 by the reference.) The
second reference would see it. It needs a quiet band near by and other scans of the same place, which not every file
has, so the check does not use it.

### Tones it could explain wrongly

**The two tables here are from the check as it was until 28 December 2026.** What its steps 1 to 3 left open stays
open today, because no level is higher than it was, so the zeros of the steady tones and of those at random hold.
Those that are on only during bursts are up to step 4, which weighs strong bursts a little less now.

So we ran two rows again, with the check and the search of today and other places. Of 240 steady tones of S/N 40 the
search found 96, other checks explained 2, and satellites none of the other 94 (95% limit 3.1%). Of 131 tones of S/N
70 that are on only during bursts it found 25, other checks explained 4, and satellites none of the other 21 (limit
13%).

**Steady tones wrongly explained: none so far.** `tools/check/add_tones.py` adds SIMULATED steady tones to the scans
of the target, between 1617.8 and 1626.4 MHz, among the real bursts. We put in 1440 with S/N 20 to 280. The search
found 790, and other checks explained 90 of them. The rest is what this check can get wrong. The reviewer of the pull
request ([#36](https://github.com/0xRowdy/the-search/pull/36)) did the same with tones and code of their own, S/N 10
to 1000, before the search and the noise were repaired:

| Drift, Hz/s | Ours | 95% limit | The review's | 95% limit |
|---|---|---|---|---|
| up to 0.16 | 0 of 496 | 0.7% | 0 of 1605 | 0.23% |
| 0.16 to 4 (the 5 tones: 4.0 to 4.1) | 0 of 204 | 1.8% | 0 of 882 | 0.42% |

Weak fast tones are the thin part, because the search itself rarely finds them here: of our 360 fast ones up to S/N
40 it found 34.

**Tones that come and go.** The same with SIMULATED tones that are on in 1 to 8 of the 16 spectra of each scan, with
the same S/N in a scan as if they were on all the time:

| On | S/N | Put in | Found | Left for this check | Explained without step 4 | Explained |
|---|---|---|---|---|---|---|
| only during bursts | 10 | 265 | 0 | 0 | 0 | 0 |
| | 20 | 265 | 7 | 7 | 3 | **0** |
| | 35 | 265 | 18 | 18 | 7 | **0** |
| | 70 | 265 | 50 | 47 | 21 | **0** |
| | 140 | 265 | 76 | 64 | 27 | **0** |
| at random | 20 | 240 | 23 | 21 | 0 | 0 |
| | 40 | 240 | 56 | 52 | 0 | 0 |
| | 110 | 240 | 109 | 95 | 0 | 0 |
| always | 20 | 240 | 49 | 47 | 0 | 0 |
| | 40 | 240 | 97 | 91 | 0 | 0 |
| | 140 | 240 | 196 | 172 | 0 | 0 |

So of 136 tones that are on only during bursts, satellites would explain 58 without step 4, and with it none. Of the
168 that come and go at random and the 310 that stay on it is none either way. The same places serve for every S/N,
so these tests are not independent. The largest row of each kind alone gives 95% limits of 5.6%, 3.8% and 2.1%. A
tone that is on in a few spectra is rarely found at all here, and at S/N 10 the search found none, so the weak ones
rest on [the Python copy](#how-narrow-a-line-can-a-burst-make).

### Tones it should explain and does not

All five that are open above, if they are what they look like. It misses a tone if

- bursts fill the band in most spectra of one scan ([above](#where-bursts-fill-the-band)),
- one scan has a burst of a satellite that our lists lack, or put in the wrong place because it was moved,
- two bursts overlap, so that the centre is that of neither,
- several bursts too faint to be seen as such add up to S/N 8,
- it lies near the edge of a coarse channel and is steep (see [above](#what-a-line-with-nothing-on-it-gets)),
- something else, however short, crosses the line in one scan.

**A transmitter from elsewhere that sends in bursts like Iridium's, on Iridium's channels, at the moments when a
satellite is up, would be explained away.** So would a narrow line that is only there while such bursts are, if it
has less than about four times their power beside it. The table above has none of these, and the Python copy found
some among weak fast ones.

**A line right beside a much stronger one looks weaker than it is.** What is beside a line is a mean, so a strong
line within 1 kHz pulls it up. SIMULATED, one of S/N 40 that crosses 27 channels takes 1.6 off the S/N of its
neighbour, and one of S/N 400 takes 15. In the real scans it was more than 0.3 for under 1 in 100 lines, and 16 for
one of 640. A tone can be wrongly explained this way only if what is left of it is above 3 in a narrow line and
still below 8 in all.

**In the top 12 channels, from 1626.0 MHz, it errs the other way.** The bursts there have a line of their own, about
50 Hz wide. Where the tone is steep enough to lie on all of it, we measured S/N of 15 and more above what is beside
it. A tone in them can stay open though a satellite made it. Three of the five tones lie that high. They would stay
open without step 4 too.

**A tone in this band can still not reach `FollowUp`.** The check can only take away.

## Known answers

- **SGP4:** all test cases of [Vallado et al. 2006](https://celestrak.org/publications/AIAA/2006-6753/) (AIAA
  2006-6753), as python-sgp4 carries them: 30 orbits at 588 times, off by at most 4 mm. Three element sets have a
  wrong checksum on purpose and are refused.
- **From the telescope:** heights, distances, range rates and angles from the beam agree with skyfield 1.55, in the
  tests of `satellites/`.
- **In real data:** Iridium 39, above.

## How to get these numbers again

| Numbers | Command |
|---|---|
| SGP4 and Iridium 39 | `the-search verify satellites` |
| How wrong an old orbit is, and the drifts | `tools/check/orbit_error.py OLD NEW MHZ`, with lists from the Archive (its first lines say how) |
| The tones | `tools/check/gj447_cut.py` makes the cuts, and `the-search radio` on the six of them, in order, prints the tones. It fetches the lists itself |
| The control | the same with `!=` for `==` between the two names in `aimed` (`cli/main.blood`). The 20 ways: with three scans named there |
| The first 14 and 24 tones | the check of today in the search of commit 945e2fc, which still raised samples. In the control it leaves 25: 1624.668732 MHz was put down to a copy then, and [no longer is](09-copies-by-chance.md) |
| The noise in other blocks | the same with 256 or 512 added to `margin` in `search_window` (`radio/survey.blood`) |
| How much the limits matter | the same with one number changed in `radio/overhead.blood`: a constant at the top, `min_snr` in `nothing_left`, or the `0.0` given to `passes`: -10 puts the satellites where they were 10 s before. In `spot`, for the noise as it was: `clear` is √(`h.tsamp` × `width` × `n`). For the levels as they were: `quiet` is `bins[bins.len() / 10]` with the bins in order, `scatter` that of all channels in the bins up to it, and `around` the median of the same channels as now |
| Tones wrongly explained, and those that come and go | `tools/check/add_tones.py` |
| How narrow a line a burst makes | `tools/check/bursts.py` |
| How a line fares | `tools/check/narrow_lines.py` |
| Where bursts fill the band | `tools/check/full_bands.py` with the cut and the two lists, and `tools/check/empty_lines.py full` for SIMULATED bands. For the check as it was, let `one_scan` in `radio/overhead.blood` return `(own, true)` |
| What an empty line gets | `tools/check/empty_lines.py`: alone for SIMULATED noise, with `gj447_cut.py OUTDIR 171 174` for the band without bursts, with the cut and the five tones for lines beside them. `tests` gives the S/N that the tests in `radio/` expect |
| Which of them the check explains without step 4 | the same without `s.narrow < LEFT_OVER` in `account_for` (`radio/overhead.blood`) |

The files are at `https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/`, each name after
`spliced_blc0001020304050607_guppi_57532_` and before `.gpuspec.0000.h5`: `03272_GJ447_0009`,
`03613_HIP56677_0010`, `03953_GJ447_0011`, `04295_HIP56682_0012`, `04637_GJ447_0013` and `04976_HIP56691_0014`. We
have not run this version on the whole files, only on the cut.

The 2824 bursts, the line at 1694.587 MHz, the scatter around the 14 tones, the wide lines, what a strong line does
to its neighbour, what an empty line gets in step 4, and the first version of the check came from scripts that are
not kept here.

To check scans of another date, add the nearest lists to `kept_lists` in `cli/orbits.blood`, with their SHA-256.
