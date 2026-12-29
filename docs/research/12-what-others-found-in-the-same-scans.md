# 12. What others found in the same scans

The radio reports of the release [results-2](https://github.com/0xRowdy/the-search/releases/tag/results-2) list tones in public scans of
four stars from the Green Bank Telescope. Others searched the same scans before us. This note says whose lists can be had, and compares them
with ours. Looked at on 2026-12-28. This is part of [issue 60](https://github.com/0xRowdy/the-search/issues/60).

**In short:**

- **Three papers and a data set of December 2026 have lists that cover our scans.** The fullest one has the wrong name: `sband2019.tar.gz`
  of Price et al. 2020 holds L band as well as S band, with every hit down to S/N 10 in all 30 scans of our five searches. It may be used
  and quoted under CC BY 4.0.
- **Our loud tones are theirs.** Of the 500 loudest tones that we list, 321 have a hit within 30 Hz in the list of 2020, where chance gives
  about 2. Of the 300 for the three stars in the list of 2017 it is 243, where chance gives 1. All of them drift alike. The others lie
  outside of what these lists can have, or beside something louder.
- **1532.887377 MHz, Barnard's star, which is open in our report, is probably a sender near the telescope or one that stands still in the
  sky.** A line is there on 175 of 176 days, whatever star was looked at, and also elsewhere in the same hour, 2 Hz from the track.
- **1694.587128 MHz, Ross 128, stays without a known sender, but it is not the star.** [Note 07](07-satellites-overhead.md) followed it by
  hand through all three scans elsewhere. 2% of the scans of other places have a line near it, on 63 of 176 days, where seven of eight
  places nearby have next to none. The band belongs to weather satellites that stand still in the sky, but our tone drifts.
- **Barnard's six steep tones in L band, from 1619.57 to 1626.13 MHz, stay as open as they were.** They are not in the list of 2020, but
  five of the six are too steep for it.
- **Tones that are there only when the telescope points at the star are mostly satellites.** That goes for all 12 in the list of 2017 and
  for 27 of 34 in that of 2020: 22 are lines of the GPS satellite PRN 19, which [note 11](11-tones-from-gps.md) found in the same scans, and
  five are lines of two GLONASS satellites. Another one is there elsewhere too. Six are left, where chance gives about 4.
- **None of the 18 events of 2020 in our scans is left open.** Seven are lines of PRN 19, two are lines of the GLONASS satellites, and eight
  join hits that do not drift alike, so they are no tones at all. The last one, 1535.101128 MHz, is in all three scans elsewhere too, where
  the list hides it behind a louder line 1.1 kHz away.
- **A known answer for a crowded band comes out of it**: 224 hits in one scan, which we repeated exactly, and 12 tones on the star only
  against 7 elsewhere only in six scans, of which we repeated the part that we had, 6 against 1. See
  [below](#known-answers-for-a-crowded-band).

Nobody claims a signal from another world in any of these lists, and nothing here suggests one.

## What exists

| Search | List | Licence | Our scans |
|---|---|---|---|
| [Enriquez et al. 2017](https://arxiv.org/abs/1709.03491): S/N 20, up to 2 Hz/s | Every hit, 10.8 GB: [`All_hits_turbo_seti.csv`](http://blpd0.ssl.berkeley.edu/lband2017/All_hits_turbo_seti.csv), from [this page](https://seti.berkeley.edu/lband2017/downloads.html). The paper's 11 events are of other stars | CC BY 4.0 | All 18 of Wolf 359 (GJ 406), Lalande 21185 (GJ 411) and Ross 128 (GJ 447). Barnard's star (GJ 699) was not among its 692 stars |
| [Price et al. 2020](https://arxiv.org/abs/1906.07750): S/N 10, up to 4 Hz/s | Events, that is, hits in all scans of the star and none elsewhere: [L band](https://seti.berkeley.edu/listen2019/lband2019_events.csv), [S band](https://seti.berkeley.edu/listen2019/sband2019_events.csv) | None given on the page | 18 events in our scans of L band. None in those of S band |
| The same | Every hit: [doi:10.5281/zenodo.7600403](https://doi.org/10.5281/zenodo.7600403), `sband2019.tar.gz`, 2.67 GB. [See below](#the-archive-of-2020) | CC BY 4.0 | All 30 |
| [Ma et al. 2023](https://arxiv.org/abs/2301.12670), a trained model, up to 10 Hz/s | The windows of 11.6 kHz that it picked, a file per star: [GitHub](https://github.com/PetchMa/ML_GBT_SETI/tree/7b165930c03cfa4a0c6ab344aca2e0eb543dd783/GBT_pipeline). The paper's 8 signals are of other stars | None given | All 24 in L band |
| A search for flashes, December 2026: S/N 8, signals that last 1 to 16 spectra | 13.4 million signals of 721 scans: [doi:10.5281/zenodo.25506374](https://doi.org/10.5281/zenodo.25506374) | CC BY 4.0 | All but Barnard's star in L band and one scan elsewhere in S band |
| A second look at 1,457 dropped hits of Price et al., December 2026 | [doi:10.5281/zenodo.25565636](https://doi.org/10.5281/zenodo.25565636) | CC BY 4.0 | Five hits of Barnard's star from 2460.12 to 2462.77 MHz, S band. Three are closed as bursts, two open. Its authors: "An open signal is not a candidate" |

These do not have our scans:

- [Margot et al.](https://doi.org/10.5061/dryad.wm37pvn0b) (also [2016](https://doi.org/10.5068/D1309D),
  [2017](https://doi.org/10.5068/D1Z964), [2018 and 2019](https://doi.org/10.5068/D1937J)): every signal, CC0, but from observations of
  their own, of other stars, from 1.15 to 1.73 GHz.
- [Choza et al. 2024](https://arxiv.org/abs/2312.03943): galaxies. We found a table of the observations and no list of hits.
- [Wlodarczyk-Sroka et al. 2020](https://arxiv.org/abs/2006.09756): more stars in the beams of Price et al., no new hits.
- A search for pulses that repeat, [doi:10.5281/zenodo.24763396](https://doi.org/10.5281/zenodo.24763396), used the session of Barnard's
  star in S band, but looked for something else in coarser data.

VizieR's search did not answer, so we do not know whether it has more.

**Whose data are quoted here.** The hits of 2017 are by Enriquez et al., the archive of 2020 by Danny C. Price, the flash search by John
Honan and the second look by Luiz Persechini, as their records name them. All four are under [CC BY
4.0](https://creativecommons.org/licenses/by/4.0/). We changed the frequencies of 2017 by 4 Hz, the size of the drifts in the first two and
their sign in the second, as told below.

### The archive of 2020

`sband2019.tar.gz` says that it holds S band, in its name and in its description. Half of it is L band: 13,120 lists of hits, next to 13,487
of S band. We read it once from start to end, on 2026-12-28, and kept the lists of our 30 scans, 22 MB, and from the others only counts, day
by day. [Issue 86](https://github.com/0xRowdy/the-search/issues/86) asks whether our stars are in it. They are. It also has scans in S band
that we did not search, of Lalande 21185 (2016 September 29), Wolf 359 (October 10) and Ross 128 (November 3).

**Terms.** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): it may be copied, quoted and changed, and parts of it may go into this
repository. Whoever does that names the authors and the DOI, links the licence and says what was changed. The tables of events come without
a licence, but they are not needed: all 18 events in our scans can be made again from the archive.

**Four traps** for the next reader:

- The drift has the wrong sign. The table of events has the other one for the same hits, and so has every loud tone of ours that drifts.
- Nearly every scan is in it twice, under the same name. We count files and days, not scans.
- It hides more than the list of 2017. That dropped a tone if anything louder lies within 287 channels, this one within 575 (1.63 kHz). So
  it goes down to S/N 10 and still has only 54 to 63% of the hits of 2017 in the same scans, within 30 Hz. "No hit" in it does not mean that
  nothing was heard.
- The same file is at [doi:10.5281/zenodo.6933919](https://doi.org/10.5281/zenodo.6933919) too. There is no need to read that one.

## What can be compared

- **Frequency.** All lists give it as the telescope recorded it, not corrected for the Earth's motion. Those of 2017 are 4 Hz below ours and
  those of 2020 for the same line. We add that.
- **Near means 30 Hz.** A channel is 2.8 Hz and a line of GPS about 40 Hz wide, so two programs may well choose places that far apart.
- **Chance** is measured by moving our tones by 100 random distances from 2 to 60 kHz, none within 0.1 kHz of a whole kHz, because the lines
  of GPS are 1 kHz apart. For the flashes and for other days it is eight distances from 2.3 to 7.4 kHz. The windows of Ma et al. are wide,
  so there it is twelve distances from 23 to 101 kHz. These numbers are rough: single moves differ a lot.
- **Drift.** The program that both searches used, turboSETI, then gave steep drifts a wrong label: a line that moves by 15b + j channels in
  a scan (j from 0 to 15) was listed as one that moves by 16b + j. That fits Voyager 1 too, where it listed 39 and 41 for 37 and 39 ([note
  01](01-technosignature-landscape.md)). So -0.3153 Hz/s in the list of 2017 and -0.3054 in the list of 2020 are the same slope, -0.315.
  Corrected for that, theirs and ours differ by at most two steps of 0.0105 Hz/s in all 243 pairs with 2017 and all 321 with 2020.
- **S/N cannot be compared** ([ADR 0004](../adr/0004-radio-noise-is-local.md)). Theirs is measured against the noise of a whole coarse
  channel of 2.9 MHz with all that is in it, ours against 3 kHz around the tone. For 224 tones in both lists ours is 4.2 times theirs
  (median; 9 in 10 lie between 1.9 and 28.5), with theirs added up over the three scans as ours is. For 258 tones in the archive of 2020 it
  is 4.4 times (1.7 to 26.3).

## Our tones in their lists

**The loud ones**, which we list because they are also heard elsewhere:

| | Wolf 359 | Lalande 21185 | Ross 128 | Barnard's star, L | Barnard's star, S |
|---|---:|---:|---:|---:|---:|
| Our loudest | 100 | 100 | 100 | 100 | 100 |
| **2017**: hits in the three scans of the star | 5477, 5265, 5593 | 4343, 4759, 4733 | 6098, 6347, 6917 | not in it | not in it |
| Hits in the three elsewhere | 6851, 5628, 5418 | 3815, 4403, 5138 | 8914, 5472, 11337 | | |
| Ours with a hit within 30 Hz in the first scan (by chance) | 75 (0.3) | 82 (0.3) | 86 (0.5) | | |
| The rest: within 287 channels (814 Hz) of a hit | 20 | 17 | 11 | | |
| Left over | 5 | 1 | 3 | | |
| **2020**: hits in the three scans of the star | 5394, 5722, 5704 | 5003, 5266, 5879 | 6471, 7269, 6934 | 3535, 3416, 3202 | 1561, 1617, 1716 |
| Hits in the three elsewhere | 7058, 5904, 5701 | 4877, 5056, 6400 | 8427, 6288, 9020 | 3118, 3419, 3440 | 1613, 1877, 1546 |
| Ours with a hit within 30 Hz in the first scan (by chance) | 66 (0.3) | 74 (0.3) | 75 (0.4) | 76 (0.3) | 30 (0.6) |
| The rest: within 575 channels (1.63 kHz) of a hit | 27 | 20 | 16 | 8 | 54 |
| Left over | 7 | 6 | 9 | 16 | 16 |

**Why some are left over.** Their search drops a tone if anything louder lies within 287 or 575 channels, whether that is itself in the list
or not. So a tone can be missing though no hit is near.

- *2020, 54 tones.* 51 of them lie between one and two such distances from a hit, most 2.0 kHz away in families of lines. The other three
  are 2188.454038, 2188.455038 and 2197.162506 MHz, S band. We applied the rule to the scan itself (`lines`): they have S/N 402, 485 and
  1017, and within 575 channels something reaches 9130, 758 and 1504, which is not in the list either. For the 51 the same is likely and not
  checked.
- *2017, 9 tones.* Five lie below 1089.8 MHz, where that list starts. 1541.048077 and 1533.490936 MHz of Wolf 359 are in the list of 2020
  with S/N 19.9 and 17.9, and that of 2017 starts at 20. 1539.903753 MHz drifts by -3.6 Hz/s, and that search stopped at 2. 1539.931697 MHz
  of Ross 128 lies 549 channels from a hit, so it is probably hidden like the 51.

**The 38 that we could not show to be heard elsewhere:**

| List | Tones it could have | Has them in a scan of the star | By chance | Has them elsewhere | By chance |
|---|---:|---:|---:|---:|---:|
| 2017, S/N 20 | 16 | 0 | 0.1 | 1 | 0.0 |
| 2020, S/N 10 | 24 | 2, each in one scan | 0.1 | 2 | 0.1 |
| Flashes, S/N 8 | 30 | 12, of these 6 in two scans | 1.1 | 3 | 0.0 |
| Ma et al., windows | 37 | 13 | 6.8 | cannot say | |

- "Has them" means within 30 Hz of the track and with the same drift, to 0.03 Hz/s for the lists of 2017 and 2020. For the flashes it is
  0.06 Hz/s, or one channel over the length of the signal if that is more.
- **That the list of 2017 has none is no surprise.** Ours have S/N 18 to 46 over three scans, and their numbers are some four times lower.
  13 more drift faster than their 2 Hz/s. Elsewhere it has one, 1173.949500 MHz of Wolf 359 in one scan (S/N 60.8), just within the 30 Hz.
  At 1694.587128 MHz, Ross 128, it has a hit on the track elsewhere (33.5) that drifts differently, as a crossing line does. For both our
  `off-source` check says `NotRun`, because another signal crosses the track.
- **Three tones of Ross 128 are heard elsewhere as well**, in the list of flashes: 1536.473999 MHz in one scan (S/N 15.9), 1533.552855 in
  two (22.1 and 34.8) and 1532.887266 in one (17.1). There they last 2 to 4 of the 16 spectra and drift as ours do. Our `off-source` check
  was `NotRun` for all three, because another signal crosses the track. Two were already `Rejected` and one `Noise`, so no verdict changes.
- **The list of 2020 has two of them elsewhere.** One is **1532.887377 MHz of Barnard's star**, in the first scan elsewhere, 2 Hz from the
  track, S/N 63.1. In the next four scans, on the star and not, a line is there 50 to 55 Hz higher. The other is 1173.949500 again. On the
  star it has 1175.401496 (S/N 18.7) and 1694.587128 MHz (10.2), each in the first scan only.
- **None of Barnard's other tones in L band is in it.** The six steep ones lie from 1619.57 to 1626.13 MHz, and five of them drift faster
  than its 4 Hz/s. 1533.551420 MHz has a line 1.1 kHz away in every scan, near enough to hide it. Nor is 1928.503200 MHz, S band, in it.
- **Three tones of Wolf 359 have a stronger neighbour.** 30 to 80 Hz below 1173.949500, 1175.401496 and 1178.683495 MHz a line stands in
  nearly all six scans, on the star and elsewhere. All three are `Rejected`.
- **The two GPS lines of note 11** are among the six in two scans, 1569.912059 MHz with S/N 24.5 and 32.1 and 1569.675059 MHz with 20.2 and
  28.6. That list does not have them elsewhere either. A line too weak for one ON-OFF test is too weak for another like it.
- **The windows of Ma et al. say little.** 13 where chance gives 6.8 is some excess, but a window is 11.6 kHz wide and may have been picked
  for something else. Ten of the 13 are steep tones between 1618 and 1627 MHz. Iridium's satellites send from 1616 to 1626.5 MHz ([note
  07](07-satellites-overhead.md)).

**The same place on other days.** A sender near the telescope is there whatever star is looked at. The archive of 2020 has scans of 176 days
in L band, from 2016 January 1 to 2018 November 30. So for each of our 38 that drifts by less than 0.15 Hz/s we asked on how many of these
days a scan of another star, or beside one, has a hit within 150 Hz:

| Tone, MHz | Star, status in our report | Days | The same, moved by eight distances | Files, of about 13,100 | Scans of 2017 |
|---|---|---:|---|---:|---:|
| **1532.887377** | Barnard's star, `Unvetted` | **175 of 176** | 0, 0, 0, 1, 1, 0, 1, 0 | 9,618 | 18 of 18 |
| 1532.887266 | Ross 128, `Rejected` | 151 | 0, 1, 0, 1, 0, 0, 0, 0 | 4,470 | 5 of 12 |
| 1178.683495 | Wolf 359, `Rejected` | 108 | 26 to 45 | 3,194 | 6 of 12 |
| 1175.401496 | Wolf 359, `Rejected` | 106 | 46 to 60 | 2,754 | 7 of 12 |
| 1173.949500 | Wolf 359, `Rejected` | 100 | 33 to 54 | 2,304 | 6 of 12 |
| **1694.587128** | Ross 128, `Unvetted` | **63** | 0, 1, 2, 1, 3, 2, 1, 19 | 275 | none |

- **1532.887377 MHz** is most likely a steady sender near the telescope, or one that stands still in the sky. The line is there on all days
  but one. We asked this for 17 tones, and busy places are not rare: of the 80 moved places from 1530 to 1537 MHz two have a hit on more
  than 90% of the days. So the best evidence is the hit elsewhere in the six scans of our search, 2 Hz from the track.
- **1694.587128 MHz**: 275 files are 2% of all. Strewn at random over the scans they would touch some 89 days, so 63 days suggest that the
  sender comes and goes. Table 6 of the paper gives the band from 1675 to 1695 MHz to the GOES weather satellites, which stand still in the
  sky. Our tone drifts by -0.116 Hz/s, and the hits nearest to it in the scans elsewhere, at 1694.587105 MHz, by -0.02 and 0.00. So the
  sender is not known. That it is not the star is known from [note 07](07-satellites-overhead.md).
- **For the other 11 it says little.** They are hit on 0 to 86 days, and so are some of the places a few kHz away.

**What is left open.** 18 of the 38 are `Unvetted` in our reports: the two GPS lines of note 11, the two above, twelve steep tones between
1618 and 1627 MHz, and 1533.422016 and 1928.503200 MHz, which these lists do not settle. No status changes by itself: the program does not
read these lists.

## Their tones in our reports

**Events of 2020.** 18 are in scans that we searched: 12 of Lalande 21185, 5 of Barnard's star in L band, 1 of Ross 128, none of Wolf 359.
Two more, at 2184 MHz, are in scans that we did not search.

We made them again from the archive by the paper's rule: a hit that drifts, hits in the other two scans no further from its track than it
drifts in ten minutes, and none within 600 Hz in the three scans elsewhere. **All 18 come back.** So one can look at the three hits that
each event joins:

| Event, MHz | Star | Hz/s in the three scans | What it is |
|---|---|---|---|
| 1575.209057 | Lalande 21185 | -0.32, -0.33, -0.32 | PRN 19. In our report: 1575.209060, S/N 1041.9, `Explained`, heard elsewhere |
| 1574.004056, 1574.956057, 1575.024058, 1575.563058, 1575.631057, 1575.816056 | Lalande 21185 | -0.32 or -0.33 each time | PRN 19: 56 to 58 Hz above a whole kHz from 1575.42 MHz |
| 1604.675549 | Ross 128 | -0.64, -0.77, -0.83 | A line of the GLONASS satellite COSMOS 2477, see [below](#lines-of-glonass). The list of 2017 has a hit elsewhere, 3 Hz from the track, S/N 25.4 |
| 1603.673976 | Barnard's star | -0.92, -0.85, -0.75 | A line of COSMOS 2460 |
| 1555.600329 | Lalande 21185 | 2.42, -0.01, -0.01 | Different lines |
| 1675.926589, 1675.934282, 1675.936205, 1676.025631 | Lalande 21185 | 2.35, 2.64, -0.63 and the like | Different lines, in the band of weather satellites |
| 1626.128055, 1626.132484, 1626.137886 | Barnard's star | 3.96, -3.91, 1.47 and the like | Different lines |
| 1535.101128 | Barnard's star | 0.01, 0.00, 0.00 | Heard elsewhere as well, see below |

- **Eight of the 18 are coincidences of place.** The rule asks for hits near the track and not for the same drift. In a crowded band
  something is always near a steep track.
- **Chance gives some 40% of what the rule finds.** On the star it finds 53 events in the five searches, where chance gives 23. With the
  roles swapped it is 47, where chance gives 18. The table has 18 of the 53. The paper leaves out what lies in the notch filter, 1200 to
  1341 MHz (section 3.4), which takes two more. For the other 33 we did not find the reason. Many are lines of the same satellites.
- **1535.101128 MHz is in all six scans.** The list has it only on the star. We applied the paper's rule to the scans themselves (`lines`):

| | star | elsewhere | star | elsewhere | star | elsewhere |
|---|---:|---:|---:|---:|---:|---:|
| Hz from 1535.101128 MHz | 0 | +3 | +6 | +9 | +11 | +11 |
| S/N on the scale of the list | 72.7 | **33.5** | 102.0 | **48.6** | 77.5 | **81.3** |
| Of the line 1.1 kHz below | 60.0 | 55.0 | 64.6 | 56.3 | 73.9 | 88.6 |

Elsewhere the line below is the louder one, so the list drops ours. All 98 published hits within 28 kHz come back with the same S/N to 2%.
The piece of the file that we read holds only part of the coarse channel, so the scale is fitted to those hits.

**Why are they not listed?** We fetched one piece of the six scans of Lalande 21185, 1575.427 to 1578.400 MHz (309 MB of the 90 GB), and ran
the released program v0.1.1 on it. It followed 1,565 tones through the scans of the star, and heard **every one elsewhere too**. Of the 100
that it lists, 1575.563058 and 1575.631059 MHz are events of 2020. Elsewhere they reach S/N 44 and 147. So at least these are missing from
the full report only because it lists the 100 loudest, and the other lines of PRN 19 probably too. The eight coincidences could not be
listed: our search asks for one track through all scans. The last three have S/N 12 to 102 in the list of 2020, where ours is some four
times theirs, and the quietest of the 100 have S/N 914 for Ross 128 and 2314 for Barnard's star. So they are most likely too quiet for our
list.

**Which 100 are the loudest depends on more than loudness.**

- They are picked by the S/N in the first scan, but the report prints that of all scans together. So it can leave out a tone and list
  quieter ones ([issue 109](https://github.com/0xRowdy/the-search/issues/109)).
- We measure the noise in blocks of 1024 channels, and between the lines of GPS it matters where a block starts. 1575.631 MHz has S/N 668 in
  the first scan with the blocks of the cut, and 297 with those of the whole file ([issue
  103](https://github.com/0xRowdy/the-search/issues/103)).

Neither changes a verdict here: every tone that is not heard elsewhere is listed, and all these are far above any threshold.

Both are mended since. The 100 are picked by the S/N of all scans together, the one that is printed. The noise is measured around each channel ([decision 0004](../adr/0004-radio-noise-is-local.md)), and by the same reckoning 1575.631 MHz has S/N 577 in the first
scan in any cut. The numbers in this note are from before.

**Hits that are there only when the telescope points at the star.** We took every hit that drifts and has S/N 25 in the list of 2017, as
that paper did for its events, or S/N 10 in that of 2020. Then we asked for hits along its track in the other two scans of the star (no
further from it than it drifts in one scan, or 12 Hz) and for none within 600 Hz of the track in the three elsewhere, as the paper of 2020
did. Then the same with the roles swapped. In brackets is what chance gives:

| | 2017: star only | Elsewhere only | 2020: star only | Elsewhere only |
|---|---:|---:|---:|---:|
| Wolf 359 | 0 (0.0) | 1 (0.0) | 0 (0.4) | 13 (0.2) |
| Lalande 21185 | **12** (0.2) | **7** (1.0) | **26** (2.2) | **41** (1.4) |
| Ross 128 | 0 (0.2) | 0 (0.2) | 5 (1.2) | 4 (1.1) |
| Barnard's star, L band | not in it | | 3 (0.6) | 4 (0.7) |
| Barnard's star, S band | not in it | | 0 (0.0) | 0 (0.0) |

**2017.** All 19 of Lalande 21185 lie between 1574.88 and 1576.06 MHz, and orbits of five days before (those of note 11) say what they are:

| | Above a whole kHz from 1575.42 MHz | Hz/s |
|---|---:|---:|
| the 12 | 55 to 58 | -0.315 to -0.326 |
| PRN 19, in the first scan of the star | 55 | -0.313 |
| the 7 | 149 to 154 | -0.420 to -0.441 |
| PRN 6, in the first scan elsewhere | 151 | -0.428 |

No other satellite that was up fits either group in both numbers. Note 11 found both in all six scans, by their codes. So what the two lists
show as "only on the star" and "only elsewhere" are satellites that are always there, and pass a bar of S/N 20 in some scans and not in
others. The table of 11 events in the paper of 2017 has none of the 12. We do not know why.

**2020.** Of the 34 on the star only, 28 are explained:

- 21 are lines of PRN 19, 56 to 59 Hz above a whole kHz from 1575.42 MHz.
- 1217.370043 MHz, Lalande 21185, is PRN 19 too. It lies 10.23 MHz, the rate of the satellite's second code, below its second carrier of
  1227.60 MHz (IS-GPS-200N, which note 11 links). The orbit gives 42.9 Hz above that place and -0.242 Hz/s, and the hit has 43 and -0.242.
  Our report has it as 1217.370046 MHz, S/N 1111.3, `Explained`: heard elsewhere, up to S/N 77.6.
- 1604.651549, 1604.675549 and 1604.828550 MHz, Ross 128, and 1603.673976 and 1603.691975 MHz, Barnard's star, are lines of GLONASS.
- 1535.101128 MHz, Barnard's star, is heard elsewhere too, as told above.

Six are left, where chance gives 4.4 for all 34: 1400.035807, 1529.355510, 1676.009284 and 1676.016977 MHz for Lalande 21185, and
1307.390899 and 1676.077226 MHz for Ross 128.

Of the 62 elsewhere only, 31 are lines of PRN 6, 145 to 155 Hz above a whole kHz, and six are lines of GLONASS. 1173.002861 and 1174.032362
MHz are probably PRN 6 as well, at its third carrier of 1176.45 MHz. A code there repeats every 20 ms
([IS-GPS-705J](https://www.navcen.uscg.gov/sites/default/files/pdf/gps/IS-GPS-705J.pdf), section 3.3.2.3), so its lines are 50 Hz apart, and
without the Doppler shift both lie within 1.1 Hz of one. Ten of the 13 of Wolf 359 are two sets of lines that hardly drift, whole kHz apart:
five from 1172.0 to 1175.6 MHz and five from 1573.9 to 1575.9 MHz. A navigation satellite that stands still in the sky would look like that.
This is a guess.

### Lines of GLONASS

Each of these satellites has a carrier of its own, 1602 MHz and a multiple of 562.5 kHz. A code that repeats every millisecond puts lines at
whole kHz from it, and a square wave that turns every 10 ms moves them 50 Hz to each side ([interface document, edition
5.1](http://gauss.gge.unb.ca/GLONASS.ICD.pdf), sections 3.2.1, 3.3.1.1 and 3.3.2.2). So the orbit says where the lines must be (`orbits`).
We took all hits of 2020 within 0.6 MHz of a carrier that drift as its satellite does:

| Scans of | Satellite, carrier | Such hits in the six scans | Within 10 Hz of its lines | The same, lines moved |
|---|---|---:|---:|---:|
| Ross 128 | COSMOS 2477, 1604.8125 MHz | 809 | **796** | 0 |
| Lalande 21185 | COSMOS 2514, 1604.25 MHz | 665 | **659** | 0 |
| Barnard's star | COSMOS 2460, 1603.6875 MHz | 383 | **376** | 0 |

All three were 41 to 44 degrees up, and are heard on the star and elsewhere. All five hits on the star only and all six elsewhere only are
among their lines, 42 to 53 Hz from a whole kHz. One of them, 1604.593240 MHz, drifts by -0.74 Hz/s where the satellite has -0.68. In the
scans of Barnard's star themselves, both lines of COSMOS 2460 are on its track in all three scans elsewhere.

**"Only" is a matter of the bar.** For 10 of the 31 on the star only, in the three searches that both lists have, the list of 2017 has a hit
on the track elsewhere. With the roles swapped it is 18 of 58.

## Known answers for a crowded band

Issue 60 asks for a published list of tones from a crowded band, because Voyager's quiet one never tests a count above 0 elsewhere.

**1. The hits in one coarse channel.** Coarse channel 136 from the top of the band, 1524.90 to 1527.83 MHz, is part of a satellite band. It
lies in one piece of the file, 52 MB for each scan.

| Scan | Published hits | Repeated | S/N | Of these drift |
|---|---:|---:|---|---:|
| 57542_84369_GJ411_0003 | 224 | 224 | 20.19 to 1694.96 | 34 |
| 57542_84744_HIP52936_0004 | 193 | 193 | 20.08 to 1450.08 | 11 |

`again` shares no code with our program or theirs. It finds the same hits, none more and none fewer, at the same channel to one, with the
same drift, and S/N equal to 0.1%. It takes: the noise of the whole coarse channel, from the middle 90% of its values; labels up to 203
steps of 0.00985 Hz/s; one hit within 287 channels to each side; and the spike in the middle of the channel left in.

**2. Tones on the star only and elsewhere only.** 12 against 7, by the rule above, all in coarse channel 119 (1574.71 to 1577.64 MHz) of the
six scans of Lalande 21185. This is the count above 0 that issue 60 wants. The channel lies in two pieces of the file, 618 MB for the six
scans.

We repeated it for the upper piece, from 1575.427 MHz up, three quarters of the channel (`crowd`):

| | Published | Repeated |
|---|---:|---:|
| Hits in the six scans | 342, 362, 389, 426, 440, 475 | 342, 361, 387, 426, 440, 475 |
| On the star only | 6 | the same 6 |
| Elsewhere only | 1 | the same one, 1575.573153 MHz |

Drift and S/N are the same for all 2,431. Of the three that are missing one lies 14 channels from where the piece ends, and two have a
louder place exactly 287 channels away, at the edge of what counts as near. **One thing is borrowed:** the noise of a whole coarse channel
cannot be had from a part, so its middle and its spread, two numbers for each scan, are fitted to the S/N of the published hits. With both
pieces that would not be needed. The counts for the lower quarter, 6 and 6, are not repeated.

## What it means for the search

- **A list of all tones that were followed would settle what is left open here.** Our reports leave out some 214,000 of L band.
- **What the same telescope heard on other days explains tones.** The archive of 2020 covers 176 days in L band. For 1532.887 MHz it says at
  once what our six scans could not. A table of the places that are hit on many days could be made from it and go with the program, under
  the terms above. That takes one more pass over the file: we kept such counts only for the places of our 38 tones.
- **To be near the track is not enough.** Eight of 18 published events fall apart once the drift is compared. Our search asks for one track.
- **Orbits explain more than GPS.** The program could ask GLONASS's lines the same question as [issue
  77](https://github.com/0xRowdy/the-search/issues/77) asks for GPS.
- **Satellites cause both columns of the ON-OFF count**, the one for the star and the control. Lines of one satellite come in groups, so
  they should not be counted one by one, as issue 60 says already.

## Again

    pip install numpy==2.5.5 pyarrow==27.0.0 h5py==3.16.0 hdf5plugin==7.1.0 sgp4==2.27
    python3 -I tools/check/published_hits.py lists FOLDER radio-*.json      # 40 MB, needs none of these packages
    python3 -I tools/check/published_hits.py archive FOLDER radio-*.json    # 2.67 GB, once, 40 minutes; 62 MB stay. Needs none of these packages
    python3 -I tools/check/published_hits.py flashes FOLDER radio-*.json    # 75 MB, some minutes: the server is slow
    python3 -I tools/check/published_hits.py orbits FOLDER radio-*.json     # after archive
    python3 -I tools/check/published_hits.py lines FOLDER radio-*.json      # after archive; 0.7 GB
    python3 -I tools/check/published_hits.py again FOLDER                   # 105 MB
    python3 -I tools/check/published_hits.py crowd FOLDER                   # 320 MB

Python 3.14 works. For 3.15 h5py 3.16.0 has no wheel. `radio-*.json` are the five radio reports of results-2. The script asks for the parts
of the large files that have our scans, and checks them. The pieces of the scans that `again`, `crowd` and `lines` fetch carry no checksum.

| What | Bytes | SHA-256 |
|---|---|---|
| Hits of 2017, Wolf 359 and Ross 128 | 2479084378 to 2508071643 | `eac9609784c33bc69c6df2a1756d7084083cd64e3d83501ba4b22506df70ed56` |
| Hits of 2017, Lalande 21185 | 3641142898 to 3651174419 | `32f9b28809c55a123863df3990013e37c846d3b74cc6c5bc008756acca9e3056` |
| Hits of 2020, `sband2019.tar.gz` | all 2,667,735,955 | `6a7b1754356b922ee5927999483e7e1b953572fb1a137722382c18190f288486`, and the MD5 that the archive gives, `4f6bc082ca294ec4e3fb06a8bc3b0b45` |
| Events of 2020, L band | all | `86ffab24a0725d2f6b5f722973b8a419ac3eeaa3208ac1f18dd0e1f92ac9dcda` |
| Events of 2020, S band | all | `37e7f97b41dedfcdfb00c96805aee2ae148b51ccc64a534a9ba034c31e3950df` |
| Ma et al., `GJ406-93.csv` | all | `f04a06e85249e52115e42ef6d861ec5022a5c85953be51cb38d5a589f7d0e377` |
| Ma et al., `GJ411-142.csv` | all | `0b09fe500e0ce01ae544831407352bc092330d6e272fd0e4a058ead4df79506e` |
| Ma et al., `GJ447-94.csv` | all | `4c714a4b704a6ac0798d865998c7bb2495e06db83c4ba1438d5a85a7209316e4` |
| Ma et al., `GJ699-1625.csv` | all | `37b610cde6ca438f4898e4a3006a01e5af05597032013990c7d2897020101a8c` |
| Flashes, 23 files in the archive | | checked by the archive's own CRC-32 |
| Orbits of GPS, 2016 May 29 | all | `f8c517ffb5ba74ba3df1811d3471792e89471f929e0c0245b12dcf6e59a7ebb3` |
| Orbits of GLONASS, CelesTrak's `glo-ops.txt` in the Internet Archive, 2016 March 10 | all | `3f07fff818e95c306a783cb406cd3ac47120bc3b76a4439e0b00c19177cfc941` |
| The same, 2016 May 26 | all | `b4ead959346290b1713484395ab61f2f5682aa379b0fd2324c2788709ae4e3bf` |
| Channels of COSMOS 2477, 2514 and 2460, which are 5, 4 and 3, from the [IGS table](https://files.igs.org/pub/station/general/igs_satellite_metadata.snx), release 2448. They are written in the script | all | `d1ada57f40aac6720682e3ffa0a1b7e09752091801b18ac418f59074a699a45e` |

The run of our program on the piece of 309 MB, the noise for other starts of a block, how far left-over tones lie from a hit, the share of
busy places and the lines of COSMOS 2460 in the scans elsewhere are not in the script. The data of Breakthrough Listen are at the [Berkeley
SETI Research Center](https://seti.berkeley.edu/opendata). The addresses of the scans are in the reports.
