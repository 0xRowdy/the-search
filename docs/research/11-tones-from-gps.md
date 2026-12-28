# 11. Two tones in the scans of Lalande 21185 that were GPS

The radio channel searched six scans of the star Lalande 21185 (GJ 411) from Green Bank, 2016 June 3, 23:26 to June 4,
00:01 UTC. Two tones came out that looked better than any other so far:

| | |
|---|---|
| Where | 1569.912059 and 1569.675059 MHz, 237.000 kHz apart |
| How they move | both by -0.315 Hz/s, which is faster than the turning Earth moves a tone there |
| Heard | in all three scans of the star, S/N 45.6 and 41.5. In none of the three scans elsewhere, S/N 4.0 and 4.3 at most |
| False alarms nearby | `Survived`: no other such tone from 1559 to 1610 MHz, in either role |
| Known transmitters | `NotRun`: navigation satellites use the band, and the program has no list of them |
| Lookalikes | `NotRun`: 7,992 other tones move the same way, so some lie at any spacing by chance |

So the program said `Unvetted`, not fully checked. This note finishes that check by hand.

**In short.** Both are lines of the satellite GPS BIIR-11 (PRN 19). It was 69 degrees up and 24 degrees from the star.
Its orbit gives the place and the drift of the two tones, its code gives their spacing, and its other lines give their
strength. **It is also in the three scans that point elsewhere.** There the two lines were too weak to be heard one by
one, and so the ON-OFF test passed them.

## What gave it away

237.000 kHz is a whole number of kilohertz. The civil code of GPS is 1023 chips long and repeats every millisecond
([IS-GPS-200N](https://www.navcen.uscg.gov/sites/default/files/pdf/gps/IS-GPS-200N.pdf), table 3-Ia has the codes). A
signal that repeats every millisecond has all its power in lines 1 kHz apart. Both tones lie 59 Hz above a whole number of
kilohertz from GPS's 1575.42 MHz, so they are lines of such a signal if its sender moves so as to shift
them by 59 Hz, or by 59 Hz and some whole kilohertz.

## Four tests

All are in [`tools/check/gps_lines.py`](../../tools/check/gps_lines.py), which shares no code with the program. Tests 2 and 4
follow the track that test 1 gives. Test 3 needs no orbit.

**1. The orbit.** From two-line elements five days older than the scans, for the middle of the first spectrum (a line is about 40 Hz
wide, a channel of the data 3 Hz):

| | Above a whole kHz from 1575.42 MHz | Hz/s |
|---|---:|---:|
| the two tones | 59 | -0.315 |
| GPS BIIR-11 (PRN 19) | 55 | -0.313 |
| GPS BIIR-5 (PRN 28), the next nearest of ten that were up | 44 | -0.340 |

Alone this proves little. With ten satellites up, one of them is as near as 4 Hz in about 1 of 12 cases by chance.

**2. The code in the scans.** Each satellite has its own code, so its own pattern of strong and weak lines. We took the
power of the 6,999 lines from 2.2 to 9.2 MHz below 1575.42 MHz along the track of the satellite, left out the two tones'
own lines, and asked how well their ranks follow the pattern of its code. The control is the same code turned: every line
gets the strength of the line 1 to 1022 places further. The numbers are standard deviations above those 1022 wrong turns. In
brackets: how many of them fit as well.

| | Star | Elsewhere | Star | Elsewhere | Star | Elsewhere |
|---|---:|---:|---:|---:|---:|---:|
| PRN 19 | 15.5 (0) | **4.9 (0)** | 15.5 (0) | **10.1 (0)** | 18.8 (0) | **9.7 (0)** |

So this satellite is in every scan, whatever the telescope points at. Another one, PRN 6, is in all six as well.

**3. The spacing.** Around 1569.8 MHz lies a lobe of the code's spectrum with 1023 lines. A code of plus and minus ones has
equally strong lines at k and 1023 - k, so the brightest line of a lobe has a twin. The brightest two of PRN 19 in that
lobe are 237 kHz apart. That is so for none of the other 31 codes. With the Doppler shift from test 1 the tones are
exactly these two lines, -5508 and -5745 kHz from 1575.42 MHz.

**4. The strength.** The 305 strong lines nearest to each tone say how strong the tone should be if it belongs to the
same satellite. S/N, as they say and as it is:

| Tone, MHz | Star | Elsewhere | Star | Elsewhere | Star | Elsewhere |
|---|---:|---:|---:|---:|---:|---:|
| 1569.912059 | 44 / 36 | 2 / -1 | 11 / 8 | 4 / 2 | 59 / 60 | 3 / 3 |
| 1569.675059 | 41 / 36 | 1 / -1 | 10 / 9 | 4 / 2 | 54 / 56 | 3 / 4 |

Nothing is left over for another source.

An independent review repeated this with its own code and with the orbits that the satellites themselves sent that day, and
[came to the same answer](https://github.com/0xRowdy/the-search/pull/78#issuecomment-8140542423).

## What it means for the search

- **A satellite can pass the ON-OFF test.** It comes in from the side, and how strongly depends on where the telescope
  points. PRN 19 was 23.8, 23.7 and 25.6 degrees from that direction in the scans of the star, and 30.0, 31.4 and 31.9 in
  the others: all three places elsewhere lie on the side of the star away from the satellite. With such a layout a
  satellite can pass again and again.
- **Its louder lines did not pass.** Two much louder ones, at 1575.209060 and 1575.190059 MHz, have the same drift and were
  heard elsewhere too, at up to S/N 88 and 289. Closer to the two tones the lines -4485, -4722 and -3462 are louder as well. In
  the three scans elsewhere together they reach S/N 6.5, 5.2 and 6.3, the two tones 2.4 and 2.2. So what passes is a line loud
  enough for the scans of the star and too weak for the others.
- **`false-alarms-nearby` did not help.** It found no other such tone in the band, and said itself that this does not show
  that the band is quiet.
- **The program can learn this.** The orbits are public, and the code is short. Until then it goes on saying `NotRun` for
  such tones ([issue 77](https://github.com/0xRowdy/the-search/issues/77)). No status hangs on it: with a check that did
  not run no tone reaches `FollowUp`.

## Again

Scans: the six in `radio-gj411.json` of the release [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2),
with their addresses and SHA-256. Orbits: CelesTrak's list of 2016 May 29, [as the Internet Archive kept
it](https://web.archive.org/web/20160529155151id_/http://celestrak.com:80/NORAD/elements/gps-ops.txt), SHA-256
`f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3`. The orbits are the US Space Command's.

    pip install sgp4==2.27 numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/gps_lines.py gps-ops.txt 1569.912059,1569.675059 SCANS...    # under a minute
