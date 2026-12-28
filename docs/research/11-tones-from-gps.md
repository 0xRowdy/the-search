# 11. Two tones from Lalande 21185 that were GPS

The radio channel searched six scans of the star Lalande 21185 (GJ 411) from Green Bank, 2016 June 3, 23:26 to June 4,
00:01 UTC. Two tones came out that looked better than any other so far:

| | |
|---|---|
| Where | 1569.912059 and 1569.675059 MHz, 237.000 kHz apart |
| How they move | both by -0.315 Hz/s, which is faster than the turning Earth moves a tone there |
| Heard | in all three scans of the star, S/N 45.6 and 41.5. In none of the three scans elsewhere, S/N 4.4 at most |
| False alarms nearby | `Survived`: no other such tone from 1559 to 1610 MHz, in either role |
| Known transmitters | `NotRun`: navigation satellites use the band, and the program has no list of them |

So the program said `Unvetted`, not fully checked. This note finishes that check by hand.

**In short.** Both are lines of the satellite GPS BIIR-11 (PRN 19). It was 69 degrees up and 24 degrees from the star.
Three things say so that do not depend on each other: its orbit, the pattern of its code in the scans, and which lines of
that code are the brightest. **It is also in the three scans that point elsewhere.** There the two lines were too weak
to be heard one by one, and so the ON-OFF test passed them.

## What gave it away

237.000 kHz is a whole number of kilohertz. The civil code of GPS is 1023 chips long and repeats every millisecond
([IS-GPS-200](https://www.gps.gov/technical/icwg/)). A signal that repeats every millisecond has all its power in lines
1 kHz apart. The data on it, 50 bits a second, make each line about 100 Hz wide. Ours are 136 and 133 Hz wide, and lie 59
Hz above a whole number of kilohertz from GPS's 1575.42 MHz.

## Three tests

All are in [`tools/check/gps_lines.py`](../../tools/check/gps_lines.py), which shares no code with the program.

**1. The orbit.** From two-line elements five days older than the scans, for the start of the first one:

| | Above a whole kHz from 1575.42 MHz | Hz/s |
|---|---:|---:|
| the two tones | 59 | -0.315 |
| GPS BIIR-11 (PRN 19) | 55 | -0.313 |
| GPS BIIR-5 (PRN 28), the next nearest of ten that were up | 44 | -0.340 |

Alone this proves little. With ten satellites up, one of them is as near as 4 Hz in about 1 of 12 cases by chance.

**2. The code in the scans.** Each satellite has its own code, so its own pattern of strong and weak lines. We took the
power of the 6,999 lines from 2.2 to 9.2 MHz below 1575.42 MHz along the track of each satellite, left out the two
tones' own lines, and asked how well they follow the pattern of its code. In brackets: how many of the 31 other codes fit
the same track as well.

| | Star | Elsewhere | Star | Elsewhere | Star | Elsewhere |
|---|---:|---:|---:|---:|---:|---:|
| PRN 19, S/N | 42.7 (0) | **7.4 (0)** | 42.2 (0) | **19.0 (0)** | 58.1 (0) | **18.1 (0)** |

So the satellite is in every scan, whatever the telescope points at. A plain sum of all lines, without the pattern, does
not show this: in the scans elsewhere the lines of other satellites hide it.

**3. The brightest lines.** Around 1569.8 MHz lies the sixth lobe of the code's spectrum, with 1023 lines. From the code
alone, without any data:

| Tone, MHz | Line | Of the 1023 lines of PRN 19 there | Its own S/N in the six scans |
|---|---:|---|---|
| 1569.912059 | -5508 | the brightest | **31** / -1 / **8** / 2 / **48** / 3 |
| 1569.675059 | -5745 | the second brightest | **32** / -1 / **9** / 2 / **46** / 4 |

## What it means for the search

- **A satellite can pass the ON-OFF test.** It comes in from the side, 24 degrees off, and how strongly depends on where the
  telescope points. Here it was up to 6 times stronger in one scan of the star than in another, and by chance weakest in
  the scans 5 to 7 degrees beside it.
- **`false-alarms-nearby` did not help.** It found no other such tone in the band, and said itself that this does not show
  that the band is quiet.
- **The program can learn this.** The orbits are public, and the code is short. Until then it goes on saying `NotRun` for
  such tones ([issue 77](https://github.com/0xRowdy/the-search/issues/77)). No status hangs on it: with a check that did
  not run no tone reaches `FollowUp`.

## Again

Scans: the six in `radio-gj411.json` of the release [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2), with their
addresses and SHA-256. Orbits: CelesTrak's list of 2016 May 29, [as the Internet Archive kept
it](https://web.archive.org/web/20160529155151id_/http://celestrak.com:80/NORAD/elements/gps-ops.txt), SHA-256
`f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3`. The orbits are the US Space Command's.

    pip install sgp4==2.27 numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/gps_lines.py gps-ops.txt 1569.912059,1569.675059 SCANS...    # a quarter of a minute
