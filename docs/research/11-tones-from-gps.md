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

All are in [`tools/check/gps_lines.py`](../../tools/check/gps_lines.py), which shares no code with the program. Tests 2
and 4 follow the track that test 1 gives. Test 3 needs no orbit.

**1. The orbit.** From two-line elements five days older than the scans, for the middle of the first spectrum (a line is
about 40 Hz wide, a channel of the data 3 Hz):

| | Above a whole kHz from 1575.42 MHz | Hz/s |
|---|---:|---:|
| the two tones | 59 | -0.315 |
| GPS BIIR-11 (PRN 19) | 55 | -0.313 |
| GPS BIIR-5 (PRN 28), the next nearest of ten that were up | 44 | -0.340 |

Alone this proves little. With ten satellites up, one of them is as near as 4 Hz in about 1 of 12 cases by chance.

**2. The code in the scans.** Each satellite has its own code, so its own pattern of strong and weak lines. We took the
power of the 6,999 lines from 2.2 to 9.2 MHz below 1575.42 MHz along the track of the satellite, left out the two tones'
own lines, and asked how well their ranks follow the pattern of its code. The control is the same code turned: every
line gets the strength of the line 1 to 1022 places further. The numbers are standard deviations above those 1022 wrong
turns. In brackets: how many of them fit as well.

| | Star | Elsewhere | Star | Elsewhere | Star | Elsewhere |
|---|---:|---:|---:|---:|---:|---:|
| PRN 19 | 15.5 (0) | **4.9 (0)** | 15.5 (0) | **10.1 (0)** | 18.8 (0) | **9.7 (0)** |

So this satellite is in every scan, whatever the telescope points at. Another one, PRN 6, is in all six as well.

**3. The spacing.** Around 1569.8 MHz lies a lobe of the code's spectrum with 1023 lines. A code of plus and minus ones
has equally strong lines at k and 1023 - k, so the brightest line of a lobe has a twin. The brightest two of PRN 19 in
that lobe are 237 kHz apart. That is so for none of the other 31 codes. With the Doppler shift from test 1 the tones are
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
- **The program now does tests like 1, 2 and 4 by itself** (below). Until then it said `NotRun` for such tones. No status hung on
  it: with a check that did not run no tone reaches `FollowUp`.

## What the program does now

For a tone from 1559 to 1610 MHz, `known-transmitters` asks each GPS satellite that was up in every scan of the target
([`radio/gps.blood`](../../radio/gps.blood)):

1. **Place.** Which line of its code would the tone be? Does the whole signal, from its lowest line to its highest, lie
   within 100 Hz of where the orbit puts that one?
2. **Strength.** How strong are the 127 lines on each side of it, on the tone's own track, moved by 1 to 127 kHz? By
   them, how strong should the tone's own line be? It needs at least half of the S/N that the tone was found with.
3. **Pattern.** Do their strengths follow the code better than the same code turned by any number of lines, 1 to 1022?

If one satellite passes all three in every scan of the target, the tone is `Explained`. If not, the check is `NotRun`
and says why. It is never `Survived`. The report adds that `NotRun` does not rule GPS out: GPS sends other signals there,
and the check misses many lines of this one. A signal of its own on a satellite's line, up to about as strong as that
line, would look the same as the line, and the report says that too. It also says how far from its place the tone is.

It does not run within 1.1 MHz of 1575.42 MHz. The lines of all satellites are strong there, so a tone that lies on one
is too easily put down to it. The first version of the rule was tried on 95 SIMULATED tones that were put on such lines,
moving with them, and explained 8. [The second review](https://github.com/0xRowdy/the-search/pull/82#pullrequestreview-6530130184)
tried today's rule there, with its own copy and the scans of Lalande 21185: it explains 59 of 624 tones on satellites'
lines, but only 1 of 628 at random places and drifts. Our copy in Python has 125 of 2400 and 2 of 4200, at S/N 8 to 50.

Nor does it run with channels wider than 50 Hz.

**The rule changed after a review.** The first version was [written
down](https://github.com/0xRowdy/the-search/issues/77#issuecomment-8140771468) before the program read a scan of Lalande
21185. It did not test the place. This note said that if the place were off, so would be the lines beside the tone. That
is wrong if something else lies on one of those lines. [The
review](https://github.com/0xRowdy/the-search/pull/82#issuecomment-8144540689) put a tone and one louder neighbour into
the scans of Lalande 21185, and the program explained the tone by a satellite whose line was 300 Hz away. It also
explained a signal 300 Hz wide by a line. The rule above is the second version, also [written
down](https://github.com/0xRowdy/the-search/issues/77#issuecomment-8144882264) before anything was measured with it.
But by then the first had met the two tones, so what it says of them is no blind test. Its numbers:

- *100 Hz.* Data of 50 bits a second spread a line out as sinc squared. Nothing is left 50 and 100 Hz from its middle,
  with a second peak at 72 Hz. Orbits up to three weeks old are at most 14 Hz off ([note
  07](07-satellites-overhead.md)). The signals that it explains in the scans of Ross 128 reach at most 81 Hz, even if it
  is allowed to run near the carrier.
- *127 lines*, an eighth of the code, so that all of them pass the receiver much as the tone does. With 511 the tone's
  line came out too weak.
- *Half.* So whatever else is on the line is no stronger than the line. With 0.4 a copy of the first rule in Python
  explained 111 of the 128 moving tones of Ross 128, with 0.5 98 and with 0.6 79.
- *A weighted median* tells how strong the line should be: lines that hold half of the code's power there are at least
  that strong for their shares. The first version used least squares, and one very loud line decides those. To leave out
  the loudest line is not enough, as this Python test on SIMULATED tones shows. How many of 900 are explained, if so
  many of the code's strongest lines hold a signal 10 to 100 times louder than the tone:

| Loud neighbours | 1 | 2 | 3 | 5 |
|---|---:|---:|---:|---:|
| least squares | 40 | 161 | 322 | 496 |
| the same without the loudest line | 0 | 29 | 162 | 405 |
| weighted median | 0 | 0 | 0 | 0 |

**The two tones.** Both are explained by PRN 19, as the lines -5508 and -5745, and by no other check. S/N by the other
lines, and as found, in the three scans of the star:

| Tone, MHz | | | |
|---|---:|---:|---:|
| 1569.912059 | 26.3 / 25.2 | 8.3 / 10.1 | 45.5 / 43.7 |
| 1569.675059 | 22.4 / 20.0 | 7.0 / 8.5 | 41.7 / 43.3 |

`the-search verify satellites` repeats this from 27 MB of the original files. The noise there is measured in other
blocks, so the tones have S/N 24.8, 9.7 and 44.7, and 21.3, 8.6 and 41.8. Since the noise is measured
[around each channel](../adr/0004-radio-noise-is-local.md), they have 26.4, 9.7 and 44.1, and 20.0, 8.3 and 43.2, in any cut. It also compares their places: the program has
their brightest parts 0.2 to 2.8 Hz from the line, `tools/check/gps_lines.py` at most 2 Hz. The two are twins: 5508 and 5745 are 6 x 1023
less 630 and 393, and 630 + 393 = 1023. So the two rows are nearly one finding, not two.

**The band from 1559 to 1610 MHz.** We ran the program on this band of the three cadences. The two tones are the only
ones that this check alone explains, so they are the only ones whose status it changes. All other tones that the reports
of the whole band list there keep the status they had without it. Outside the band the check does not run. The first
rule was also run on the whole bands, 1.0 to 1.9 GHz, and changed nothing else either.

**Steady tones that are not GPS.** SIMULATED ones, put into cuts of the real scans with S/N 10 to 50
(`tools/check/gps_tones.py`). What the check costs is the tones that it explains and nothing else does. The plan allows 1
in 100 in each row.

| Scans of | Where | Put in | Found | Nothing else explains | This check explains | 95% limit |
|---|---|---:|---:|---:|---:|---:|
| Ross 128 | at random places and drifts | 6324 | 3295 | 3182 | 0 | 0.09% |
| | on lines of satellites that were up, moving as they do | 6324 | 1694 | 1167 | 0 | 0.26% |
| | the same, with 1 to 3 neighbours 10 to 100 times louder | 2108 | 561 | 382 | 0 | 0.78% |
| Wolf 359 | at random | 6324 | 3248 | 3127 | 0 | 0.10% |
| | on lines | 6324 | 1612 | 1098 | 0 | 0.27% |
| | with louder neighbours | 2108 | 532 | 364 | 0 | 0.82% |
| Lalande 21185 | at random | 1297 | 602 | 545 | 0 | 0.55% |
| | on lines | 2594 | 678 | 465 | 0 | 0.64% |
| | with louder neighbours | 2594 | 662 | 460 | 0 | 0.65% |

One more tone, on a line in Ross 128, was explained by a satellite and by another check too.

The cuts are 1563.5 to 1587.3 MHz of the first two, and 1557.6 to 1572.5 of Lalande 21185, where satellites are
strongest. The second set of tones on lines there, and of those with louder neighbours, was added after the first had
given 0 with a limit of 1.3%. The second review worked out what that does: if the true rate were above the limit, we
would still have published such a limit in at most 5.0% of cases. So the limits hold.

**What these samples leave out.**

*The strips beside the carrier in Lalande 21185.* The search is very slow near the carrier there, so we ended the cut
3 MHz below it. But the check does run in 1.9 MHz of what we left out, up to 1574.32 MHz, and again from 1576.52 MHz up.
The lines are stronger there. The second review went through all lines of the ten satellites from 1.1 to 3 MHz on both
sides of the carrier, 34,130 lines, with its own copy of the rule. We repeated that with ours, on 38,020 lines. This is
the share of lines on which a star's tone of S/N 10, moving as the line does, would be explained. "Quiet" means that
nothing is heard elsewhere either (S/N below 5), so that no other check would catch the tone:

| From the carrier | Explained: review | ours | Explained and quiet: review | ours |
|---|---:|---:|---:|---:|
| 1.1 to 1.6 MHz | 3.1 to 3.4% | 2.3% | 0 to 0.02% | 0 to 0.08% |
| 1.6 to 2.2 MHz | 0.9 to 1.2% | 1.2 to 1.3% | 0 to 0.05% | 0 to 0.03% |
| 2.2 to 3.0 MHz | 0.5 to 0.7% | 0.9 to 1.0% | 0 to 0.03% | 0.08 to 0.11% |

So the check explains more tones by mistake there than in our samples, up to 3.4% of those that sit on a line. But the
satellite is heard elsewhere too, and other checks catch nearly all of them.

*Tones of S/N 8 to 10*, though the search begins at 8 and weak tones are the easiest to explain. In the same strips, at
S/N 8, both copies have at most 0.2% of the lines explained with S/N below 4.5 elsewhere, and at most 0.5% with S/N
below 6.

*Searches without scans that point elsewhere.* All rates here need such scans. With one scan of the star alone nothing
else catches a tone on a satellite's line. The second review gave the program one scan of the star with SIMULATED tones on
lines that its copy leaves open when it has all six scans. The program found 33 and explained 7 by this check alone. By
the two copies 3.5 to 6.8% of the lines that they went through would explain a tone of S/N 10 in the first scan alone,
and up to 12% in the third.

No tone was lost to the check in these samples. One can be: a signal that lies on a satellite's line and is about as
strong as it. The first review counted how many places are like that, strong in every scan of the star and quiet elsewhere,
from 8.9 MHz below the carrier to 6 MHz above: 0.12% of the satellites' lines in the scans of Lalande 21185, and 0.005%
in those of Ross 128.

**What it misses.** That depends on how far from the carrier one looks. Beside the part where it does not run it knows
most of the real tones that move, and further out few. These are all that the search follows, from 1559 MHz up:

| Scans of | MHz | Move by more than 0.1 Hz/s | Of these within 1.1 MHz of the carrier | Of the others explained | Move less | Of these explained |
|---|---|---:|---:|---:|---:|---:|
| Ross 128 | the cut | 128 | 119 | 4 of 9 | 1298 | 0 |
| Wolf 359 | the cut | 373 | 328 | 5 of 45 | 1224 | 0 |
| Lalande 21185 | the cut, up to 1572.5 | 561 | none | 16 of 561 | 172 | 0 |
| | 1572.46 to 1574.45 | 467 | 43 | **371 of 424** | 0 | |
| | 1576.39 to 1578.65 | 504 | 58 | **362 of 446** | 0 | |

The second review was the first to look at the strip below the carrier, and counted 381 of 438. The last two rows are our
own run. In both strips the explained tones belong to PRN 6 and PRN 19, the two satellites that test 2 finds in all six
scans.

Within 1.1 MHz of the carrier the check would explain 101 of the 119 in Ross 128 if it ran there. In the three cuts 590
others stay open. Of these 332 lie on no line of the civil code of a satellite that was up, 253 are more than twice as
strong as that code makes the line, and 5 fit a turn of the code as well. GPS sends other codes in the same band, which
this check does not know. Of all the tones in this table only the two of Lalande 21185 need the check. Other checks
explain all the rest, mostly because they are heard elsewhere too.

These counts, and those of SIMULATED tones, are from a build with three changes: it lists every tone, asks this check
also about tones that another check explains, and measures no completeness.

**Other dates.** A list of orbits must be from within 20 days. There are three for GPS, of 2016 March 10, May 29 and
November 7, which cover the scans searched so far. For any other date the check is `NotRun`, "no list of the GPS
satellites from within 20 days", until a list is added in [`cli/orbits.blood`](../../cli/orbits.blood).

Not covered: the other signals of GPS, and GLONASS, Galileo and BeiDou ([issue
77](https://github.com/0xRowdy/the-search/issues/77)).

## Again

Scans: the six in `radio-gj411.json` of the release [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2),
with their addresses and SHA-256. Orbits: CelesTrak's list of 2016 May 29, [as the Internet Archive kept
it](https://web.archive.org/web/20160529155151id_/http://celestrak.com:80/NORAD/elements/gps-ops.txt), SHA-256
`f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3`. The orbits are the US Space Command's.

    pip install sgp4==2.27 numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I tools/check/gps_lines.py gps-ops.txt 1569.912059,1569.675059 SCANS...    # under a minute

The scans with SIMULATED tones: `tools/check/gj447_cut.py` cuts pieces 114 to 121 of Ross 128. For the others we cut the
same pieces of Wolf 359, and 119 to 123 of Lalande 21185, in the same way. Then `tools/check/gps_tones.py`:

| | `random` | `line` | `loud` |
|---|---|---|---|
| Ross 128 | seeds 1 to 3 | 1 to 3 | 9 |
| Wolf 359 | 1 to 3 | 1 to 3 | 1 and 2, tones 22 kHz apart |
| Lalande 21185 | 1 | 1 and 2 | 1 and 2 |

The 8 of 95 near the carrier are from the first rule, pieces 116 to 119 of Ross 128 and seeds 1 to 8 of `bright`, which
puts each tone on a satellite's line.
