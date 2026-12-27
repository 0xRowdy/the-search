# 07. Which satellites were overhead, and did one of them send this tone?

The radio channel searched six scans of the star GJ 447 (Ross 128) from Green Bank, 2016 May 24, 00:54 to 01:28 UTC,
and left 16 tones that it could not explain. 14 of them lie between 1618 and 1626 MHz, where Iridium's satellites
send. This note says whether old orbits can settle that (issue #18), how the check works, and what it said.

**In short.** Orbits from the right weeks can be had without an account, and they are good enough: at 1622 MHz they
give the Doppler shift of most Iridium satellites to a few hundred hertz, and the channels are 41.667 kHz apart. The
14 do not look like tones that a satellite sends. They look like thin slices of bursts that are 35 kHz wide, one burst
here and another there, which a straight line happens to cross. The check explains **5 of the 14**. The other 9 stay
open, because in one scan something is left that no satellite in our lists accounts for. For the two tones outside
Iridium's band it cannot run. One of those is also there when the telescope points elsewhere.

## Where the orbits come from

| | |
|---|---|
| Lists used | [CelesTrak](https://celestrak.org) of 2016 [May 7](https://web.archive.org/web/20160507190630id_/http://celestrak.com:80/NORAD/elements/iridium.txt) and [June 8](https://web.archive.org/web/20160608015935id_/http://celestrak.com/NORAD/elements/iridium.txt) (Iridium, 17 days before the scans and 14 after) and [May 19](https://web.archive.org/web/20160519123223id_/http://www.celestrak.com:80/NORAD/elements/geo.txt) (geostationary), as the Internet Archive kept them. SHA-256 in `cli/orbits.blood` |
| Terms | The data are the US Space Command's. Its [documentation page](https://www.space-track.org/documentation) gives everyone permission to pass on two-line elements if the source is named. The report names it. We link to the lists and fetch them, and keep only the two lines of one satellite in the code |
| What is missing | The Archive keeps a copy when it happens to, some weeks apart. Satellites whose orbits are not published are missing, and one that was moved between two lists can be in the wrong place in both. So a list can say who was up, never that nobody was |

Space-Track itself has the full history, but it needs an account, so it is not used.

## How wrong an old orbit is

`tools/check/orbit_error.py` carries two lists to the time of the scans, one forward and one back, and compares them over 39 minutes. It
uses Vallado's own SGP4 and skyfield, not our code.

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

[ECC Report 171](https://docdb.cept.org/download/656), section 4.2, gives the band as it was used in Europe, from
1617.775 MHz.

**GOES**, the weather satellites, relay reports from buoys and river gauges at 1694.5 and 1694.8 MHz, each 0.4 MHz
wide, day and night (NTIA, [Federal Spectrum Use Summary 1675-1695
MHz](https://www.ntia.gov/files/ntia/publications/compendium/1675.00-1695.00_01DEC15.pdf), table 1).

**Geostationary phone satellites** between 1525 and 1559 MHz: we found no public list of which channel was on when, or
how wide it was.

### Could a tone that drifts by 4 Hz/s be an Iridium satellite?

Not as one tone. From Green Bank, during the scans, every Iridium satellite that was up drifted downwards, by up to
329 Hz/s. Slower than 4.2 Hz/s, about the most the search looks for, it was only close to the horizon, for less than
two minutes. One scan takes five. And 2 of the 14 tones drift upwards, which none of them did.

What the search follows is something else. In each scan of the target, four fifths of what such a "tone" has above the
noise is in one to six of the 16 spectra, mostly in one to three. There it nearly always lies in a burst with the
shape given above, and the next bright spectrum holds another burst. The search takes any straight line on which the
sum is high, and among thousands of bursts there are always some.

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
3. The tone is `Explained` if this holds in **every** scan of the target: without those spectra the tone would not
   have been found (below the search's own S/N); no narrow line is left in them (S/N below 3 above the channels right
   beside it); and there are enough of them that a steady tone as strong as the one found would have shown.
4. The same is asked with the satellites at 40 wrong times. If more than 2 of them do as well, the fit says nothing.

In every other case the answer is `NotRun`, with the reason. It is never `Survived`: our list may lack a satellite,
and that must not make a tone look better. If the lists cannot be fetched or are too old, or the telescope is not
Green Bank or Parkes, it is `NotRun` too.

**Choices that are ours, made with these tones in view.** 1000 Hz comes from the table above. The contrast from which
a bump counts as a burst (0.1), the S/N of 3 for a line that is left, and 2 of 40 wrong times are round numbers. A
first version compared a burst only with where the channel was in the middle of the spectrum. On a cut of the band
with 9 of the 14 tones it explained 2, and the present one explains 3. We added the motion because it is a known
effect, after seeing that it was the reason for some misses.

## What it said about the 16 tones

The program ran on a cut of the six files: coarse channels 100 to 103, 1617.05 to 1628.95 MHz. It finds the same 14
tones there as the full search did, and no others. (Without channel 100 five of them come out differently: the search
measures noise in windows of one coarse channel and also reads a little on either side.)

| Tone, MHz | Hz/s | Result | Why |
|---|---|---|---|
| 1622.553741, 1622.455775 | -3.5, -2.0 | **Explained** | bursts of Iridium 21, 39, 72, 80 and 98. At 40 wrong times never |
| 1623.849070, 1623.848787 | -3.7, -3.6 | **Explained** | 21, 39, 40, 53, 72, 80 and 98. Never |
| 1619.361115 | -4.1 | **Explained** | 39, 40, 52, 53 and 80. Never |
| 1618.874318, .874015, .873995, .873505 | -4.1 to -3.4 | not run | in the third scan S/N 8.3 is left in 8 spectra, and 8 is the limit. None of it is in a narrow line |
| 1623.798261 | -3.9 | not run | in the second scan S/N 15.7 is left in 5 spectra, none of it in a narrow line |
| 1625.300570, 1625.300201 | -4.1 | not run | in the second scan there is no burst but a line that lasts for 2 spectra and smears over 100 Hz in each |
| 1619.851501, 1619.850540 | 3.2, 3.6 | not run | in the second scan there is no burst but a faint line, S/N 7 to 8, nearly all in one spectrum |
| 1555.516503 | -0.5 | cannot run | we do not know on which channels the satellites there sent |
| 1694.587128 | -0.1 | cannot run | the same for GOES. GOES 13 was up, 45 degrees high and 9 degrees from where the telescope pointed |

- The first four that are left miss the limit by 0.3. We saw that and did not move the limit.
- "Not run" says nothing in favour of a tone. In each of the 14, in at least two of the three scans, most of the power
  is in bursts on Iridium's channels.
- **1694.587128 MHz is also there when the telescope points elsewhere.** By hand, not by the program: a smooth curve
  through the tone in the three scans of the target alone runs through the same line in all three others, at 35, 5 and
  16 times the scatter of the 760 paths beside it, counting only spectra without bursts. So it does not come from the
  star. In the full search the program's own check of this did not run, because bursts cross the track. On a cut of this
  one coarse channel it does run, and explains the tone.

**The control says the same.** With the roles swapped, the search looks for tones that are heard only when the
telescope points elsewhere. It counts 26 in the whole band and 25 in this cut. Nothing else explains 24 of them, and
satellites explain 9 of those, 38%. Of the 14 tones of the target they explain 36%. That is what one expects if
neither has to do with the star.

8 of the 15 control tones that are left lie between 1621.68 and 1621.74 MHz. In the scan at 00:59 UTC there is a row
of bursts there, 41.67 kHz apart, that drifts by -114 Hz/s and fits no Iridium satellite of either list, dead ones
included. It could be one that both lists put in the wrong place. We do not know.

## What the check gets wrong

**Tones wrongly explained: 0 of 270.** We added 720 SIMULATED steady tones of S/N 15, 20 and 30 to the scans of the
target, between 1617.1 and 1625.9 MHz, among the real bursts. The search found 280, other checks explained 10 of them,
and satellites none. So the rate is below 1.4% (95%). Two thirds drifted by less than 0.16 Hz/s. Of the faster ones
only 21 were left to ask about.

**Tones it should explain and does not:** at least the nine above, if they are what they look like. It misses a tone
if

- one scan has a burst of a satellite that our lists lack, or put in the wrong place because it was moved,
- two bursts overlap, so that the centre is that of neither,
- something else, however short, crosses the line in one scan.

**A transmitter from elsewhere that sends in bursts like Iridium's, on Iridium's channels, at the moments when a
satellite is up, would be explained away.** So would a tone that is only there while such bursts are. That is the
price of any check like this.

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
| The tones | `the-search radio` on the six files below, in this order. It fetches the lists itself |

The files are at `https://bldata.berkeley.edu/pipeline/AGBT16A_999_200/holding/`, each name after
`spliced_blc0001020304050607_guppi_57532_` and before `.gpuspec.0000.h5`: `03272_GJ447_0009`, `03613_HIP56677_0010`,
`03953_GJ447_0011`, `04295_HIP56682_0012`, `04637_GJ447_0013` and `04976_HIP56691_0014`. We have not run this version on
the whole files, only on the cut.

The cuts, the 2824 bursts, the first version of the check and the simulated tones came from scripts that are not kept
here.

To check scans of another date, add the nearest lists to `kept_lists` in `cli/orbits.blood`, with their SHA-256.
