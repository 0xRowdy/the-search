# 07. Which satellites were overhead, and did one of them send this tone?

The radio channel searches six scans of the star GJ 447 (Ross 128) from Green Bank, 2016 May 24, 00:54 to 01:28 UTC.
Some of the tones that nothing else explains lie between 1618 and 1627 MHz, where Iridium's satellites send. This
note says whether old orbits can settle that (issue #18), how the check works, and what it said.

**In short.** Orbits from the right weeks can be had without an account, and they are good enough: at 1622 MHz they
give the Doppler shift of most Iridium satellites to a few hundred hertz, and the channels are 41.667 kHz apart. Five
tones are left there. They do not look like tones that a satellite sends. They look like thin slices of bursts that are
35 kHz wide, one burst here and another there, which a straight line happens to cross. The check explains **none of the
five**. Until 28 December 2026 it explained one, 1619.361118 MHz, but only because bursts fill the whole band around it
in two of the scans, and the check took their power for noise. Now it compares the spectra of all three scans, with the
receiver's drift taken out ([below](#where-bursts-fill-the-band)), and the tone has S/N 2.8, 24 and 53 left, where 8 is
the limit. In each of the five, in at least one scan, more is left than the limit allows that no satellite in our lists
accounts for. In the control, the same scans with the roles of target and elsewhere swapped, it explains none of 9
tones, before 4. In all 20 ways to call three of the six scans the target it explains 6 of 121 tones, before 31. Of the
six tones that satellites alone explained in our reports on Wolf 359 and Lalande 21185, one still is, at 1622.140830
MHz, and five are open. What is left of the open ones is broad and most likely satellites' too, so this is no argument
for them. **The check often cannot tell:** on 11% of empty lines in the scans of Ross 128, 36% in those of Wolf 359 and
48% in those of Lalande 21185, bursts hide the level of the noise. A tone there stays open, whoever sent it. Outside
Iridium's band this check cannot run, and GPS has [one of its own](11-tones-from-gps.md). One tone is left there, and
it is also there when the telescope points elsewhere.

**After that, the search changed once more.** All scans have to fit one drift now ([decision
0005](../adr/0005-explaining-a-radio-tone.md)). Three of the five tones are left, at 1626.466, 1626.434 and 1623.798
MHz, and the check explains none of them. Since the noise is measured around each channel ([decision
0004](../adr/0004-radio-noise-is-local.md)) three others are left, at 1619.361, 1619.528 and 1624.351 MHz, and it
explains none of these either. Everything below is about the five.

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
| Lists used | [CelesTrak](https://celestrak.org) of 2016 [May 7](https://web.archive.org/web/20160507190630id_/http://celestrak.com:80/NORAD/elements/iridium.txt) and [June 8](https://web.archive.org/web/20160608015935id_/http://celestrak.com/NORAD/elements/iridium.txt) (Iridium, 17 days before the scans and 14 after) and [May 19](https://web.archive.org/web/20160519123223id_/http://www.celestrak.com:80/NORAD/elements/geo.txt) (geostationary), as the Internet Archive kept them. Their addresses and SHA-256 are in `cli/orbits.blood`, and those of the lists of GPS satellites |
| Terms | We may pass the lists on if we name the source ([its words](#may-we-pass-the-lists-on)). The report names it |
| Where they are now | The six lists come with the program, in `cli/orbit_lists.blood`, 118 KB. Nothing is fetched. Until version 0.4.1 the program got them from the Internet Archive, which sometimes answered "too many requests". Then a list was missing, and two people got different reports for the same scans |
| What is missing | The Archive keeps a copy when it happens to, some weeks apart. Satellites whose orbits are not published are missing, and one that was moved between two lists can be in the wrong place in both. So a list can say who was up, never that nobody was |

Space-Track itself has the full history, but it needs an account, so it is not used.

### May we pass the lists on?

Yes, for the orbits. Read on 2026-12-30:

- **US Space Command**, whose data these are, on its [documentation page](https://www.space-track.org/documentation), under "Redistribution of Basic SSA Information": "USSPACECOM has provided
  express blanket approval for transfer/redistribution of basic SSA data and services accessed via www.Space-Track.org conditioned on appropriate citation. Publications of analysis based on
  USSPACECOM data also require appropriate citations. Basic SSA data are Two-Line Elements (TLEs) and Orbital Mean-element Messages (OMMs); SATCAT; and Satellite Decay and Reentry Data."
- The user agreement on the same page forbids to pass data on "without prior express approval". The sentence above is that approval.
- It does not say what citation is "appropriate". So we name both the US Space Command and Space-Track.org.
- One sentence there sounds the other way, under "Contact Us": "For permission to redistribute space-track data, information outside of what space-track provides, requests for launch
  support, and requests for Conjunction Assessment, please submit an Orbital Data Request." We read it as meant for data that the approval does not cover, because the approval names two-line
  elements.
- **CelesTrak**, which made the lists, passes on data of Space-Track, and says so: it "has received continuing authority to redistribute Space Track data 'until superseded by formal
  updated documentation signed out by either the AFSPC/A3 or 14 AF/CC.'" ([notice of 2007 May 16](https://celestrak.org/NORAD/elements/notice.php)). That is a permission for CelesTrak and not
  for us, and we do not rely on it. To the orbits it adds only which satellites are in a list, and marks such as `[+]` for one that works. On its [usage
  policy](https://celestrak.org/usage-policy.php) and the pages that we read we found no terms for copies.
- **The Internet Archive** only kept the copies. Nobody of us has read its [terms](https://archive.org/about/terms.php): the page needs JavaScript. Its [help page on
  rights](https://help.archive.org/help/rights/) says that they require people to use the collections "at their own risk and ensure that such use is non-infringing and in accordance with all
  applicable laws".

The source is named in each report that uses a list, in `cli/orbit_lists.blood`, in the README and here.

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
GPS it then looks for the other lines of a satellite's code ([note 11](11-tones-from-gps.md)). For Iridium it goes on:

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
5. The level of the noise has to be known. If too few spectra of the target agree on it, nobody can tell noise from
   bursts there, and nothing is explained. On empty lines that is so for 11% in the scans of Ross 128, 36% in
   those of Wolf 359 and 48% in those of Lalande 21185.
6. The same is asked with the satellites at 40 wrong times. If more than 2 of them do as well, the fit says nothing.

**A line with nothing on it has to get S/N 0, and scatter by 1.** Every mistake in this check broke that rule. It is
a test in `radio/overhead_tests.blood`, and [what empty lines get](#where-bursts-fill-the-band) is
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
- **The spectra of all three scans are compared.** In 29% of the real spectra less than a tenth of the bins is free of
  bursts, and then even the quietest tenth is bursts. But the receiver's response at one place is the same in all scans
  once its gain is taken out, to about 0.25%. The gain drifts by up to 8.7% within a scan, and by the same from 1610 to
  1632 MHz, to within 0.2%: we measured both in 18 scans. So the check takes the gain of each spectrum from 1627.6 to
  1631.5 MHz, where hardly anybody sends. It is the median in each of nine places over that of all spectra of the target
  there, and of these nine the median. Bursts can only add to the noise. So the lowest spectra and those up to 1% above
  them are noise, and their mean, times the gain, is the level in every spectrum. An eighth of all spectra with data, at
  least 4, have to be among them. [What that does](#where-bursts-fill-the-band).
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

**How the comparison of spectra was chosen.** Again the result was known, so again by empty and SIMULATED lines alone,
and each time the rule and its limits were published first, in [issue
76](https://github.com/0xRowdy/the-search/issues/76):

- **The first rule was wrong.** It compared the spectra of one scan and took up to 2% for drift, because we had seen
  1.7% at most, in three scans of one star. The [review](https://github.com/0xRowdy/the-search/pull/95) found that
  other scans drift by up to 8.7%. There this rule took the receiver for bursts.
- **Today's rule** was [published](https://github.com/0xRowdy/the-search/issues/76#issuecomment-8147594548) before it
  saw a known tone, or any line in the scans of Wolf 359 and Lalande 21185, by which it was judged. On the [first 8000
  lines](https://github.com/0xRowdy/the-search/issues/76#issuecomment-8148009982) one limit was broken: step 4 left 18
  of 506 steep SIMULATED lines of S/N 15 explained that are on only during bursts. In all 18 the bursts alone have S/N
  13 to 217 in every scan. So the search finds a tone there without the line too, and the line is hidden under it. We
  [changed that limit](https://github.com/0xRowdy/the-search/issues/76#issuecomment-8148089977) to lines that would not
  be found without what we put in, and judged everything again on 8000 other lines. A change to step 4 that we had
  announced in between was wrong, and we took it back.

It has not changed since, and neither have the 8, the 3 and the other limits.

Where channels are wider than 11.7 Hz, too few of them lie 17 to 40 Hz beside a tone to tell a line from a burst.
There the check is `NotRun` and says so. A spectrum without any scatter counts as lost data.

In every other case the answer is `NotRun`, with the reason. It is never `Survived`: our list may lack a satellite,
and that must not make a tone look better. If we have no list from near the date of the scans, or the telescope is not
Green Bank or Parkes, it is `NotRun` too. The lists come with the program, because even one that is missing
changes the result (see the table below). The report also says that completeness does not include this check: a tone counts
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
| 8 | 1 of 87 | 1 of 14 | 1 of 299 and 11 of 197 |
| 15 | 0 of 98 | 0 of 16 | 0 of 340 and 2 of 225 |
| 30 | 0 of 98 | 0 of 16 | 0 of 343 and 2 of 228 |
| 50 | 0 of 98 | 0 of 16 | 0 of 343 and 2 of 228 |
| 100 | 0 of 98 | 0 of 16 | 0 of 343 and 0 of 228 |

Far fewer get as far as step 4 now, because bursts are no longer taken for noise. [Lines in other
scans](#where-bursts-fill-the-band) show where step 4 ends: where the bursts are strong enough to be a tone by
themselves, 9 of 200 steep lines of S/N 15 stay hidden under them.

S/N here is that of all the power on the line. The search follows one channel in each spectrum, so of a line that
crosses several it sees less.

A line 25 to 50 Hz wide has much of its own power 17 to 40 Hz away, so step 4 misses it. With the levels as they were,
at S/N 15, 200 of the 340 slow ones stayed explained if they are 25 Hz wide, and 339 if they are 50 Hz wide. The
search follows few that wide: 3 of 128 at 50 Hz in the [review of this
step](https://github.com/0xRowdy/the-search/pull/55#issuecomment-8129754909).

**What real bursts do.** With each three of the six scans called the target, in all 20 ways, the search of #72 finds
121 tones that come down to this check. With the levels as they were until 28 December 2026, all other steps explained
31 of them, and step 4 let all 31 stand. The largest S/N that one of them had in the bursts of a scan was 2.6, and
for half of them it was at most 0.8. (The 20 ways share scans, so these are fewer than 31 separate tests.) The check of
today explains 6 of the 121.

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

**Now the spectra of all scans are compared,** with the receiver's gain taken out, as said [above](#the-check).

**How far the gain drifts.** The highest level over the lowest within a scan, from 1629.7 to 1631.5 MHz of the whole
files, in the order of the scans (target, elsewhere, target, ...):

| Star | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Ross 128 | 1.2% | 8.5% | 1.6% | 6.4% | 0.3% | 6.1% |
| Wolf 359 | 7.2% | 7.3% | 0.9% | 3.5% | 7.1% | 7.0% |
| Lalande 21185 | 0.2% | 5.3% | 0.2% | 0.3% | 0.6% | 1.1% |

Nine other parts of these files, between 1405 and 1670 MHz, move with it, among them three from 1405 to 1423 MHz, where
nobody may send. So it is the receiver.

**How well it does.** `tools/check/full_bands.py` holds the check against a second reference that it does not use: the
response at a place from all six scans, with the gain taken from 1611 to 1614 MHz of the whole files. The lines have
nothing on them. They lie at random places, each group all over the band, and more than 5 kHz from every tone in this
note. "By mistake" means that by the reference S/N 8 or more is left in some scan, or 3 in a narrow line. 1000 lines
in each group, explained / of these by mistake:

| Scans | Slow lines (up to 0.16 Hz/s) | Steep ones (up to 4.1) | Cannot tell | With each spectrum by itself: slow, steep |
|---|---:|---:|---:|---|
| Ross 128, target (the rule was chosen here) | 135 / 0 | 23 / 0 | 10%, 12% | 438 / 295, 312 / 288 |
| Ross 128, elsewhere (the rule was chosen here) | 462 / 0 | 197 / 0 | 12%, 14% | 542 / 42, 433 / 227 |
| Wolf 359, target | 389 / 0 | 161 / 0 | 36%, 35% | 580 / 32, 417 / 208 |
| Wolf 359, elsewhere | 379 / 2 | 148 / 2 | 26%, 32% | 542 / 38, 406 / 205 |
| Lalande 21185, target | 261 / 0 | 61 / 1 | 47%, 48% | 597 / 82, 441 / 343 |
| Lalande 21185, elsewhere | 235 / 0 | 58 / 0 | 52%, 52% | 532 / 58, 366 / 271 |

| What was asked | Limit, set before | Result |
|---|---|---|
| mistakes in each of the eight groups of Wolf 359 and Lalande 21185 | 1% | 0.2% at most, 5 of 8000 in all. With each spectrum by itself 1237 |
| most S/N left in one of them | below 12 | 8.4 |
| SIMULATED steady lines of S/N 6 to 30 | none explained | none |
| SIMULATED lines of S/N 15 or 30, on only during bursts that have no S/N 10 of their own in some scan | 1 in 100 | 0 of 1385 at S/N 15, 0 of 1386 at S/N 30 |
| the same where the bursts have S/N 10 by themselves in all scans | none | 9 of 346 and 0 of 347: the line is hidden under the bursts |
| true level under SIMULATED bursts in real, quiet band | off by 1% | -0.5 to +0.6% |
| lines there with nothing put in, over 1 to 27 channels, away from the edges of a coarse channel | S/N 0 ± 1 | at 96 places 0.2 to 1.05 in single scans, so over the limit by a hair, and at 480 others 0.1 to 0.84. As much where the gain drifts by 7.5% as where it drifts by 0.2% |

**Step 6 is left out in both tables,** for the check of today and the one before. So 1237 is more than the program
would have explained by mistake. In the [second
review](https://github.com/0xRowdy/the-search/pull/95#pullrequestreview-6530777640), on other lines, step 6 took away
about a third of the old mistakes: 712 were left of 1040.

**Weaker lines that are on only during bursts can still be explained,** the steep ones above all, and most of all under
bursts that have S/N 10 by themselves in all three scans. How many are, of those that would be without step 4, in the
scans of Wolf 359 and Lalande 21185:

| S/N of the line | Slow, without those under such bursts | Slow, all | Steep, without those under such bursts | Steep, all |
|---:|---:|---:|---:|---:|
| 6 | 16 of 879 | 38 of 939 | 10 of 184 | **73 of 313** |
| 8 | 1 of 1081 | 11 of 1198 | 2 of 222 | **50 of 405** |
| 10 | 0 of 1132 | 6 of 1267 | 1 of 232 | **37 of 429** |

**What this test can show.** The limits of the level were fixed before any known tone was run. But the first review had
already published what comes out for the six tones below, so they do not test the rule. Only the empty lines do. And the
second 8000 lines lie in the same scans and at the same 112 places as the first, so they were no longer unseen data. That
matters most for the limit of step 4, which we had changed in between.

So the second review tried the rule on two stars that nobody had used, HIP 56238 and HIP 46843. With `full_bands.py`, 2
of 6000 empty lines were explained by mistake, both among 1000 steep ones (0.2%), with S/N 8.6 left at most. With the
reviewer's own copy of the check, all six steps and another reference, it was 4 of 2400, where the old check had 366.
But of 3262 more steep lines in the target scans of HIP 46843 it was 43, or **1.3%** (95%: 1.0 to 1.8%), with S/N 9.3
left at most. The level there is at most 0.44% above that reference, and nobody can say which of the two references is
nearer to the truth. So read the limit of 1% as "about 1%, and always close to S/N 8". Step 4 was not judged there with
its limit of 1 in 100.

How far the level is too high under SIMULATED bursts, in the median over the same six sets of scans, and how often it
can be told:

| Bursts in a spectrum | 0 | 3 | 10 | 20 | 40 |
|---|---:|---:|---:|---:|---:|
| each spectrum by itself, % | 0.0 | 0.1 | 3.0 | 17 | 114 |
| the spectra compared, where the check can tell, % | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 |
| how often it can tell | 100% | 100% | 96% | 77% | 46% |

**The numbers in the rule are ours.** The 1% has to be more than the 0.3% by which chance moves one spectrum and the
0.25% by which the response does. The eighth and the 4 were chosen on 3000 other lines in the scans of Ross 128,
target and elsewhere. Explained / by mistake there:

| Within | Spectra that agree | Target | Elsewhere | Cannot tell |
|---|---|---:|---:|---:|
| **1%** | **an eighth** | **139 / 0** | **488 / 0** | **12%, 13%** |
| 1.5% | an eighth | 146 / 1 | 503 / 1 | 5%, 7% |
| 1% | 4 | 142 / 0 | 504 / 0 | 5%, 7% |
| 1%, each scan by itself | 4 | 17 / 0 | 177 / 2 | 94%, 63% |
| 2%, each scan by itself, gain left in (the first rule) | a quarter | 86 / 5 | 419 / 3 | 71%, 20% |
| each spectrum by itself | | 575 / 430 | 701 / 182 | 0% |

**What it does to the tones that we called explained.** Six of them rested on satellites alone in the reports that we
published, five of Wolf 359 and one of Lalande 21185. The old check gives the same six again. **One of them still is
explained, 1622.140830 MHz, and five are open.** S/N left in all, in the three scans:

| Tone, MHz | Star | Each spectrum by itself | The first rule, drift taken for bursts | Now |
|---|---|---|---|---|
| 1623.229413 | Wolf 359 | 0.5 / 1.0 / -1.2 | 7.0 / **12.1** / 6.7 | 5.2 / **11.5** / 2.9 |
| 1623.040504 | Wolf 359 | 1.9 / 0.9 / 3.1 | **12.9** / 0.9 / **14.1** | **9.6** / 1.9 / **9.1** |
| 1622.140830 | Wolf 359 | 2.2 / 1.5 / 0.3 | **8.3** / 7.2 / 1.0 | 6.7 / 6.3 / 1.3 |
| 1621.950023 | Wolf 359 | 4.1 / 2.0 / 5.5 | **15.2** / 3.2 / **17.1** | **13.0** / 4.0 / **10.9** |
| 1618.121365 | Wolf 359 | 2.8 / 0.8 / 8.0 | 7.2 / 2.2 / **14.4** | 4.3 / 2.1 / **10.2** |
| 1624.918523 | Lalande 21185 | 1.6 / 6.9 / -0.5 | **9.0** / **10.8** / -0.5 | **10.9** / **10.6** / -0.3 |

By chance each of these numbers scatters by 1. So 1622.140830 MHz, explained by 1.3, could as well be open. For
1623.040504 MHz only 4 of the 48 spectra agree on the level, where it takes 6. So it stays open whatever is left, and
its numbers may be too low. For the others 6 to 24 agree.

**All 20 ways** to call three of the six scans of Ross 128 the target give the search of #72 121 tones that come down to
this check. Before, 31 were explained, among them 1619.361118 MHz and the 4 of the control. Now 6 are, and none that was
open before. S/N left in all, in the three scans, and how many of the 48 spectra agree on the level:

| Scans | Tone, MHz | Each spectrum by itself | Now | Agree |
|---|---|---|---|---:|
| 1, 4, 6 | 1619.411329 | 0.1 / -1.6 / -0.2 | 0.5 / 4.4 / 2.5 | 15 |
| 2, 3, 4 | 1625.916302 | 4.7 / 1.9 / -1.1 | 5.7 / 2.5 / -0.2 | 22 |
| 2, 3, 4 | 1625.882390 | 2.1 / 6.4 / -1.5 | 5.4 / 7.0 / -0.6 | 23 |
| 2, 3, 5 | 1618.071083 | -0.4 / 1.0 / -0.6 | 0.2 / 2.5 / 4.6 | 19 |
| 2, 4, 5 | 1625.876115 | 1.9 / -0.2 / 0.5 | 2.9 / 1.2 / 3.5 | 9 |
| 2, 4, 5 | 1625.834889 | 0.6 / 0.8 / 0.3 | 3.3 / 1.9 / 3.3 | 11 |

None of them is in the first, third and fifth scan, which really point at the star, or in the control. The other 25
have S/N 8.1 to 87 left in the worst of their scans. The closest are two lines 187 Hz apart at 1625.262 MHz, open by
0.1. The 14 tones that we published first are all open, with S/N 27 and more left in the worst of their scans (3 were
explained), and so are the 25 of their control, with 8.5 and more (7 were explained, now with 10.8 to 15.5).

**What is left is broad,** and most likely satellites' too: bursts that overlap, so that no centre is found. So it is no
argument for the tones. It says that most explained tones came from the level and not from the satellites.

**What it costs.** On empty lines too few spectra agree in 11% of the cases in the target scans of Ross 128, in 36% in
those of Wolf 359 and in 48% in those of Lalande 21185. A tone there stays open, whoever sent it. Of the 2645 lines of
the two other stars that the reference explains, the check still explains 1687. Where many channels are busy, as in
the third scan of Ross 128, hardly any spectrum is free, but the other scans tell what the noise is.

**What it cannot see.** If bursts lift nearly all spectra of all three scans by the same, to within 1%, the level is
too high. Somebody who sends in more than half of the quiet part in some spectra makes their gain too high. And files
that do not hold 1627.6 to 1631.5 MHz cannot be asked: there the check is `NotRun` and says so. A spectrum without data
around the tone or in the quiet part is left out.

### Tones it could explain wrongly

**The two tables here are from the check as it was until 28 December 2026.** The level is lower now where bursts were
taken for noise, and nowhere more than 1% higher. So more is left of nearly every tone, and what steps 1 to 3 left
open hardly gets explained today. Those that are on only during bursts are up to step 4, which weighs strong bursts a
little less now.

So we ran two rows again, with the check and the search of today and other places. Of 240 steady tones of S/N 40 the
search found 96, other checks explained 2, and satellites none of the other 94 (95% limit 3.1%). Of 131 tones of S/N
70 that are on only during bursts it found 25, other checks explained 4, and satellites none of the other 21 (limit
13%).

**Some lines are explained now that were open before.** With a lower level fewer wrong times fit too, so step 6 stops
less. None of the tones in this note is such a case, but empty lines are: in the [second
review](https://github.com/0xRowdy/the-search/pull/95#pullrequestreview-6530777640) 157 of 4800, out of 671 that the
check explains now. By the reviewer's reference all 157 are explained rightly. So the check explains less than before
in sum, but not in every single case.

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

- bursts fill the band in more than seven eighths of the spectra of its three scans
  ([above](#where-bursts-fill-the-band)),
- the files do not hold the quiet band from 1627.6 to 1631.5 MHz,
- one scan has a burst of a satellite that our lists lack, or put in the wrong place because it was moved,
- two bursts overlap, so that the centre is that of neither,
- several bursts too faint to be seen as such add up to S/N 8,
- it lies near the edge of a coarse channel and is steep (see [above](#where-bursts-fill-the-band)),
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

## Are the open tones steady?

No. The release [results-4](https://github.com/0xRowdy/the-search/releases/tag/results-4) leaves 14 tones open between 1616 and
1626.5 MHz, in the scans of four stars. `tools/check/slices.py` follows each of them through the 16 spectra of each scan,
straight from the files. It shares no code with the program, but the lines are those that the program followed.
The release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) leaves 11 of them open and one more, at
1619.465223 MHz. The three others, 1624.350863, 1624.351598 and 1621.463025 MHz, it explains: in one scan each is the echo of a louder
signal 2.93 MHz lower ([issue 201](https://github.com/0xRowdy/the-search/issues/201)). The table has all 15.

- **In all 45 scans the two strongest spectra hold at least 80% of the line's power.** Of a steady tone they would hold an eighth
  and some noise. It can be more than 100%, where the rest lies below what is beside it.
- **In the other 14 spectra nothing is left**, S/N -1.9 to 1.9. In one scan it is 5.8, because there four spectra are strong.
- **It would show a steady tone.** A SIMULATED one, as strong in all as the line and equally strong in every spectrum, was added to
  the same spectra at 8 places beside it. It leaves S/N 7.6 to 267 (medians), and 5.7 where it is worst.

| Tone, MHz | In the scans of | Two strongest spectra, at least | S/N of the other 14, in the star's three scans | SIMULATED steady tone, median | The lowest of 8 |
|---|---|---:|---:|---:|---:|
| 1619.361106 | Ross 128 | 99% | 1.7 / 0.4 / -0.3 | 189.1 / 71.0 / 8.5 | 181.4 / 63.7 / 6.3 |
| 1619.465223 | Ross 128 | 96% | -0.1 / 0.3 / 1.2 | 54.1 / 205.9 / 25.5 | 45.1 / 199.3 / 25.0 |
| 1619.528069 | Ross 128 | 90% | 0.0 / 0.3 / 5.8 | 267.2 / 122.6 / 33.0 | 236.5 / 103.0 / 29.7 |
| 1624.350863 | Ross 128 | 91% | 1.1 / 0.2 / 1.2 | 15.1 / 16.8 / 135.5 | 12.7 / 14.4 / 126.1 |
| 1622.591754 | Barnard's star | 95% | 1.4 / 0.2 / 0.6 | 9.0 / 58.4 / 17.8 | 7.2 / 53.6 / 16.2 |
| 1622.754696 | Barnard's star | 94% | 0.9 / -0.2 / 0.5 | 10.2 / 20.2 / 13.0 | 9.6 / 18.9 / 11.8 |
| 1624.218100 | Barnard's star | 93% | 1.6 / 0.9 / -0.7 | 33.2 / 9.8 / 15.1 | 31.8 / 8.7 / 12.2 |
| 1626.126680 | Barnard's star | 96% | 0.2 / -0.4 / -0.3 | 12.1 / 26.9 / 99.6 | 8.8 / 22.9 / 96.1 |
| 1626.126924 | Barnard's star | 95% | -0.9 / 0.7 / -1.2 | 10.5 / 10.4 / 38.5 | 7.5 / 9.5 / 34.8 |
| 1619.467540 | Wolf 359 | 96% | -0.8 / -0.6 / -1.3 | 61.7 / 16.9 / 9.2 | 49.9 / 14.5 / 7.6 |
| 1621.741477 | Wolf 359 | 80% | -0.8 / 0.7 / -0.4 | 7.6 / 52.9 / 13.7 | 5.7 / 48.4 / 12.5 |
| 1624.351598 | Wolf 359 | 99% | -0.3 / 0.1 / -1.2 | 64.0 / 14.8 / 15.0 | 61.4 / 14.1 / 12.3 |
| 1626.436963 | Wolf 359 | 93% | 0.5 / 0.1 / 1.4 | 14.4 / 8.4 / 28.8 | 12.4 / 7.7 / 26.3 |
| 1621.463025 | Lalande 21185 | 99% | 1.9 / -1.9 / -0.4 | 236.2 / 10.8 / 76.5 | 224.8 / 10.2 / 68.9 |
| 1624.965646 | Lalande 21185 | 101% | -1.0 / 0.4 / -0.1 | 19.9 / 34.9 / 26.9 | 16.6 / 33.6 / 24.7 |

So each of them is a few short bursts that happen to lie on one line, in a band where satellites send such bursts all the time.
**This does not say who sent them.** A sender that is on for some seconds in each scan would look the same.

## The tone at 1694.587 MHz

**It is also there when the telescope points beside the star**, so it does not come from Ross 128. This was done by
hand, not by the program, on 27 December 2026. A smooth curve through the tone in the three scans of the star alone runs
through the same line in all three others, at 35, 5 and 16 times the scatter of the 760 paths beside it. Only spectra
without bursts were counted.

- **Found a second time.** The [reviewer of
  results-4](https://github.com/0xRowdy/the-search/pull/171#issuecomment-8183053955) followed it with their own code. In
  the scans beside the star it has S/N 37, 7.8 and 14.0, and the most at 200 other places near by is 4.3.
- **The program cannot tell.** Bursts cross the track in the scans beside the star, so its own check did not run, then
  and in results-4. On a cut of the 3 MHz around the tone it did run, and explained it.
- **Who sends it is not known.** It lies among the weather satellites, but we do not know on which channels GOES sent.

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
| The noise in other blocks | the same with 256 or 512 added to `margin` in `search_window` (`radio/survey.blood`), in version 0.2.0. Later ones have [no blocks for the noise](../adr/0004-radio-noise-is-local.md) |
| How much the limits matter | the same with one number changed in `radio/overhead.blood`: a constant at the top, `min_snr` in `nothing_left`, or the `0.0` given to `passes`: -10 puts the satellites where they were 10 s before. In `spot`, for the noise as it was: `clear` is √(`h.tsamp` × `width` × `n`). For the levels as they were: `quiet` is `bins[bins.len() / 10]` with the bins in order, `scatter` that of all channels in the bins up to it, and `around` the median of the same channels as now |
| Tones wrongly explained, and those that come and go | `tools/check/add_tones.py` |
| How narrow a line a burst makes | `tools/check/bursts.py` |
| Whether the open tones are steady | `tools/check/slices.py`, with the scans of the star |
| How a line fares | `tools/check/narrow_lines.py` |
| Where bursts fill the band | `tools/check/full_bands.py` with the cut, piece 105 of the same files and the two lists, `SEED=78`, and `FIRST=1` for the scans elsewhere. `gj447_cut.py` makes both cuts for Ross 128, and for the other stars with their files named in it. For the check as it was, give `spot` in `Surrounds.spots` the `own` and `scatter` of each spectrum, and let `response_of` count every spectrum as alike |
| What an empty line gets | `tools/check/empty_lines.py`: alone for SIMULATED noise, with `gj447_cut.py OUTDIR 171 174` for the band without bursts, with the cut and the five tones for lines beside them. `tests` gives the S/N that the tests in `radio/` expect |
| Which of them the check explains without step 4 | the same without `s.narrow < LEFT_OVER` in `account_for` (`radio/overhead.blood`) |

The files are at `https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/`, each name after
`spliced_blc0001020304050607_guppi_57532_` and before `.gpuspec.0000.h5`: `03272_GJ447_0009`,
`03613_HIP56677_0010`, `03953_GJ447_0011`, `04295_HIP56682_0012`, `04637_GJ447_0013` and `04976_HIP56691_0014`. We
have not run this version on the whole files, only on the cut.

Wolf 359 is GJ 406 there: `01166_GJ406_0003`, `01508_HIP52542_0004`, `01850_GJ406_0005`, `02193_HIP52547_0006`,
`02535_GJ406_0007` and `02883_HIP52554_0008`. Lalande 21185 is GJ 411, with `57542_` for `57532_`: `84369_GJ411_0003`,
`84744_HIP52936_0004`, `85092_GJ411_0005`, `85446_HIP52941_0006`, `85812_GJ411_0007` and `86169_HIP53002_0008`.

The 2824 bursts, the line at 1694.587 MHz, the scatter around the 14 tones, the wide lines, what a strong line does
to its neighbour, what an empty line gets in step 4, and the first version of the check came from scripts that are
not kept here.

To check scans of another date, add the nearest lists to `kept_lists` in `cli/orbits.blood`, with their SHA-256, and their lines to
`cli/orbit_lists.blood`.
